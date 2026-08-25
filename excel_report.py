import os

import pandas as pd

from openpyxl.styles import Font, Alignment
from openpyxl.utils import get_column_letter


# =========================================================
# TIMEZONE CLEANUP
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
# COLUMN WIDTH
# =========================================================

def auto_adjust_width(
    worksheet
):

    for column_cells in worksheet.columns:

        max_length = 0

        column_letter = (
            get_column_letter(
                column_cells[0].column
            )
        )

        for cell in column_cells:

            try:

                value = cell.value

                if value is None:

                    continue

                length = len(
                    str(value)
                )

                if length > max_length:

                    max_length = length

            except Exception:

                pass

        worksheet.column_dimensions[
            column_letter
        ].width = min(
            max_length + 2,
            50
        )


# =========================================================
# STYLE
# =========================================================

def style_sheet(
    worksheet
):

    for cell in worksheet[1]:

        cell.font = Font(
            bold=True
        )

        cell.alignment = Alignment(
            horizontal="center",
            vertical="center"
        )

    worksheet.freeze_panes = "A2"

    auto_adjust_width(
        worksheet
    )


# =========================================================
# GENERATE EXCEL
# =========================================================

def generate_excel(
    reports,
    output_file
):

    output_directory = (
        os.path.dirname(
            output_file
        )
    )

    if output_directory:

        os.makedirs(
            output_directory,
            exist_ok=True
        )

    with pd.ExcelWriter(
        output_file,
        engine="openpyxl"
    ) as writer:

        for report_name, df in reports.items():

            if df is None:

                continue

            if df.empty:

                continue

            # -------------------------------------------------
            # TIMEZONE CLEANUP
            # -------------------------------------------------

            df = remove_timezone(
                df
            )

            # -------------------------------------------------
            # SHEET NAME
            # -------------------------------------------------

            sheet_name = (
                str(report_name)
                .replace("/", "_")
                .replace("\\", "_")
                .replace("*", "_")
                .replace("?", "_")
                .replace("[", "_")
                .replace("]", "_")
                .replace(":", "_")
            )

            sheet_name = (
                sheet_name[:31]
            )

            # -------------------------------------------------
            # WRITE
            # -------------------------------------------------

            df.to_excel(

                writer,

                sheet_name=sheet_name,

                index=False
            )

            worksheet = (
                writer.book[
                    sheet_name
                ]
            )

            style_sheet(
                worksheet
            )