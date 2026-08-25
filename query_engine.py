import pandas as pd

from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta


# =========================================================
# DATE RANGE
# =========================================================

def get_start_date(config):

    date_config = config["defaults"]["date_range"]

    range_type = date_config["type"]

    value = int(date_config["value"])

    now = datetime.now()

    if range_type == "rolling_months":

        return now - relativedelta(
            months=value
        )

    elif range_type == "rolling_days":

        return now - timedelta(
            days=value
        )

    elif range_type == "rolling_years":

        return now - relativedelta(
            years=value
        )

    else:

        raise ValueError(
            f"Unsupported date range type: {range_type}"
        )


# =========================================================
# SQL IDENTIFIER VALIDATION
# =========================================================

def validate_identifier(value):

    allowed = (
        "abcdefghijklmnopqrstuvwxyz"
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        "0123456789_"
    )

    if not value:

        raise ValueError(
            "SQL identifier cannot be empty"
        )

    if not all(
        char in allowed
        for char in value
    ):

        raise ValueError(
            f"Invalid SQL identifier: {value}"
        )

    return value


# =========================================================
# CUSTOMER FILTER
# =========================================================

def build_customer_filter(
    customers,
    params
):

    if not customers:

        return "TRUE"

    placeholders = []

    for customer in customers:

        placeholders.append(
            "%s"
        )

        params.append(
            customer
        )

    return (
        "customer IN ("
        + ",".join(placeholders)
        + ")"
    )


# =========================================================
# PROCESS TYPE EXPRESSION
# =========================================================

def process_type_expression():

    return """
        CASE
            WHEN LOWER(run_tag) LIKE '%%manual%%'
            THEN 'Manual'
            ELSE 'Automated'
        END
    """


# =========================================================
# BUILD FILTERS
# =========================================================

def build_filters(
    config,
    report_config,
    params
):

    filters = []

    # -----------------------------------------------------
    # DATE
    # -----------------------------------------------------

    date_column = validate_identifier(
        config["defaults"].get(
            "date_column",
            "inserted_date"
        )
    )

    start_date = get_start_date(
        config
    )

    filters.append(
        f"{date_column} >= %s"
    )

    params.append(
        start_date
    )

    # -----------------------------------------------------
    # CUSTOMERS
    # -----------------------------------------------------

    customers = config.get(
        "customers",
        []
    )

    customer_filter = (
        build_customer_filter(
            customers,
            params
        )
    )

    if customer_filter != "TRUE":

        filters.append(
            customer_filter
        )

    # -----------------------------------------------------
    # DEFAULT FILTERS
    # -----------------------------------------------------

    default_filters = config[
        "defaults"
    ].get(
        "filters",
        {}
    )

    # -----------------------------------------------------
    # REPORT FILTERS
    # -----------------------------------------------------

    report_filters = report_config.get(
        "filters",
        {}
    )

    combined_filters = {}

    combined_filters.update(
        default_filters
    )

    combined_filters.update(
        report_filters
    )

    # -----------------------------------------------------
    # NORMAL FIELD FILTERS
    # -----------------------------------------------------

    for field, value in combined_filters.items():

        field = validate_identifier(
            field
        )

        filters.append(
            f"{field} = %s"
        )

        params.append(
            value
        )

    # -----------------------------------------------------
    # PROCESS TYPE FILTER
    # -----------------------------------------------------

    process_config = report_config.get(
        "process_type"
    )

    if process_config:

        if process_config.get(
            "enabled",
            False
        ):

            process_expression = (
                process_type_expression()
            )

            process_value = (
                process_config.get(
                    "value"
                )
            )

            if process_value:

                filters.append(
                    f"{process_expression} = %s"
                )

                params.append(
                    process_value
                )

    return filters


# =========================================================
# BUILD SQL
# =========================================================

def build_report_sql(
    config,
    report_config
):

    schema = validate_identifier(
        config["database"]["schema"]
    )

    table = validate_identifier(
        config["database"]["table"]
    )

    date_column = validate_identifier(
        config["defaults"].get(
            "date_column",
            "inserted_date"
        )
    )

    dimensions = report_config.get(
        "dimensions",
        []
    )

    date_granularity = report_config.get(
        "date_granularity",
        "month"
    )

    select_parts = []

    group_parts = []

    # -----------------------------------------------------
    # DIMENSIONS
    # -----------------------------------------------------

    for dimension in dimensions:

        dimension = validate_identifier(
            dimension
        )

        if dimension == "process_type":

            expression = (
                process_type_expression()
            )

            select_parts.append(
                f"{expression} AS process_type"
            )

            group_parts.append(
                expression
            )

        else:

            select_parts.append(
                dimension
            )

            group_parts.append(
                dimension
            )

    # -----------------------------------------------------
    # DATE
    # -----------------------------------------------------

    if date_granularity == "day":

        date_expression = (
            f"DATE({date_column})"
        )

    else:

        date_expression = (
            f"DATE_TRUNC("
            f"'month', "
            f"{date_column}"
            f")"
        )

    select_parts.append(
        f"{date_expression} AS report_period"
    )

    group_parts.append(
        date_expression
    )

    # -----------------------------------------------------
    # COUNT
    # -----------------------------------------------------

    select_parts.append(
        "COUNT(*) AS total_cases"
    )

    # -----------------------------------------------------
    # FILTERS
    # -----------------------------------------------------

    params = []

    filters = build_filters(
        config,
        report_config,
        params
    )

    if filters:

        where_clause = (
            "WHERE "
            + " AND ".join(
                filters
            )
        )

    else:

        where_clause = ""

    # -----------------------------------------------------
    # FINAL SQL
    # -----------------------------------------------------

    sql = f"""
        SELECT
            {", ".join(select_parts)}

        FROM
            {schema}.{table}

        {where_clause}

        GROUP BY
            {", ".join(group_parts)}

        ORDER BY
            report_period
    """

    return sql, params


# =========================================================
# REMOVE TIMEZONE
# =========================================================

def remove_timezone(df):

    df = df.copy()

    for column in df.columns:

        try:

            if pd.api.types.is_datetime64_any_dtype(
                df[column]
            ):

                if df[column].dt.tz is not None:

                    df[column] = (
                        df[column]
                        .dt
                        .tz_localize(None)
                    )

        except Exception:

            try:

                converted = pd.to_datetime(
                    df[column],
                    errors="coerce"
                )

                if hasattr(
                    converted.dt,
                    "tz"
                ):

                    if converted.dt.tz is not None:

                        converted = (
                            converted
                            .dt
                            .tz_localize(None)
                        )

                df[column] = converted

            except Exception:

                pass

    return df


# =========================================================
# ADD PERCENTAGE
# =========================================================

def add_percentage(df):

    df = df.copy()

    if df.empty:

        df["percentage"] = pd.Series(
            dtype=float
        )

        return df

    group_columns = [
        "report_period"
    ]

    if "customer" in df.columns:

        group_columns.append(
            "customer"
        )

    totals = (
        df
        .groupby(
            group_columns
        )[
            "total_cases"
        ]
        .transform(
            "sum"
        )
    )

    df["percentage"] = (
        df["total_cases"]
        .div(totals)
        .mul(100)
        .round(2)
    )

    return df


# =========================================================
# EXECUTE REPORT
# =========================================================

def execute_report(
    connection,
    config,
    report_name,
    report_config,
    logger=None
):

    sql, params = build_report_sql(
        config,
        report_config
    )

    if logger:

        logger.info(
            f"Running report: {report_name}"
        )

        logger.info(
            f"\nGenerated SQL:\n{sql}"
        )

        logger.info(
            f"Parameters:\n{params}"
        )

    # -----------------------------------------------------
    # EXECUTE
    # -----------------------------------------------------

    df = pd.read_sql_query(
        sql,
        connection,
        params=params
    )

    # -----------------------------------------------------
    # TIMEZONE FIX
    # -----------------------------------------------------

    df = remove_timezone(
        df
    )

    if logger:

        logger.info(
            f"Raw rows returned: {len(df)}"
        )

    # -----------------------------------------------------
    # PERCENTAGE
    # -----------------------------------------------------

    if report_config.get(
        "percentage",
        False
    ):

        df = add_percentage(
            df
        )

    return df


# =========================================================
# CREATE PIVOT
# =========================================================

def create_pivot(
    df,
    report_config
):

    if df is None:
        return pd.DataFrame()

    if df.empty:
        return df

    pivot_config = report_config.get(
        "pivot"
    )

    if not pivot_config:
        return df

    index = pivot_config.get(
        "index",
        []
    )

    columns = pivot_config.get(
        "columns",
        []
    )

    value = pivot_config.get(
        "value"
    )

    if not index:
        return df

    if not columns:
        return df

    if not value:
        return df

    if value not in df.columns:
        return df

    # =====================================================
    # CREATE PIVOT
    # =====================================================

    pivot_df = pd.pivot_table(
        df,
        index=index,
        columns=columns,
        values=value,
        aggfunc="sum",
        fill_value=0
    )

    pivot_df = pivot_df.reset_index()

    # =====================================================
    # FLATTEN MULTI-INDEX COLUMNS
    # =====================================================

    if isinstance(
        pivot_df.columns,
        pd.MultiIndex
    ):

        flattened = []

        for column in pivot_df.columns:

            parts = []

            for part in column:

                if str(part) not in (
                    "",
                    "None"
                ):

                    parts.append(
                        str(part)
                    )

            flattened.append(
                "_".join(parts)
            )

        pivot_df.columns = flattened

    # =====================================================
    # SORT DATE / MONTH COLUMNS
    # LATEST -> OLDEST
    # =====================================================

    date_columns = []

    for col in pivot_df.columns:

        # Ignore index columns
        if col in index:
            continue

        try:

            parsed_date = pd.to_datetime(
                col,
                errors="coerce"
            )

            if pd.notna(parsed_date):

                date_columns.append(
                    (
                        col,
                        parsed_date
                    )
                )

        except Exception:

            pass

    # =====================================================
    # REORDER DATE COLUMNS
    # =====================================================

    if date_columns:

        date_columns = sorted(
            date_columns,
            key=lambda x: x[1],
            reverse=True
        )

        sorted_date_columns = [
            item[0]
            for item in date_columns
        ]

        # Keep non-date columns
        non_date_columns = [
            col
            for col in pivot_df.columns
            if col not in index
            and col not in sorted_date_columns
        ]

        pivot_df = pivot_df[
            index
            + sorted_date_columns
            + non_date_columns
        ]

    # =====================================================
    # CUSTOMER-WISE ROW SORTING
    #
    # IMPORTANT:
    # DO NOT SORT USING COUNTS
    #
    # Order:
    # 1. Customer A-Z
    # 2. Other index fields A-Z
    #
    # Counts are NOT used for sorting.
    # =====================================================

    sort_columns = []

    # -----------------------------------------------------
    # CUSTOMER FIRST
    # -----------------------------------------------------

    if "customer" in pivot_df.columns:

        sort_columns.append(
            "customer"
        )

    # -----------------------------------------------------
    # OTHER INDEX COLUMNS
    # -----------------------------------------------------

    for column in index:

        if column == "customer":
            continue

        if column in pivot_df.columns:

            sort_columns.append(
                column
            )

    # -----------------------------------------------------
    # APPLY CUSTOMER-WISE SORT
    # -----------------------------------------------------

    if sort_columns:

        pivot_df = pivot_df.sort_values(
            by=sort_columns,
            ascending=True,
            kind="stable"
        )

    # =====================================================
    # RESET INDEX
    # =====================================================

    pivot_df = pivot_df.reset_index(
        drop=True
    )

    # =====================================================
    # REMOVE TIMEZONE
    # =====================================================

    pivot_df = remove_timezone(
        pivot_df
    )

    return pivot_df