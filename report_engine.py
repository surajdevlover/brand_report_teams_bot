import pandas as pd


def create_pivot(df, report):

    if df.empty:

        return pd.DataFrame(
            columns=report["dimensions"]
            + ["report_period", "total_cases"]
        )

    dimensions = report["dimensions"]

    pivot = df.pivot_table(
        index=dimensions,
        columns="report_period",
        values="total_cases",
        aggfunc="sum",
        fill_value=0
    )

    pivot = pivot.reset_index()

    # Sort date columns
    fixed_columns = dimensions

    date_columns = [
        col for col in pivot.columns
        if col not in fixed_columns
    ]

    date_columns = sorted(
        date_columns,
        key=lambda x: str(x)
    )

    pivot = pivot[
        fixed_columns + date_columns
    ]

    return pivot


def create_percentage_report(df, report):

    if df.empty:

        return pd.DataFrame()

    dimensions = report["dimensions"]

    # Total per date/customer
    total_df = (
        df.groupby(
            [
                "customer",
                "report_period"
            ]
        )["total_cases"]
        .sum()
        .reset_index()
        .rename(
            columns={
                "total_cases": "period_total"
            }
        )
    )

    merged = df.merge(
        total_df,
        on=[
            "customer",
            "report_period"
        ],
        how="left"
    )

    merged["percentage"] = (
        merged["total_cases"]
        * 100
        / merged["period_total"]
    )

    merged["percentage"] = (
        merged["percentage"]
        .round(2)
    )

    return merged


def generate_report(df, report):

    report_type = report["type"]

    if report_type == "pivot":

        return create_pivot(
            df,
            report
        )

    elif report_type == "percentage":

        return create_percentage_report(
            df,
            report
        )

    else:

        raise ValueError(
            f"Unsupported report type: {report_type}"
        )