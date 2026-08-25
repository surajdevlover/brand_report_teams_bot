import os
import traceback
import yaml

from datetime import datetime

from logger import setup_logger

from database import get_connection

from query_engine import (
    execute_report,
    create_pivot
)

from excel_report import (
    generate_excel
)

# =========================================================
# TEAMS / OUTLOOK
# =========================================================

from teams import (
    send_teams_email,
    build_report_message
)


# =========================================================
# LOAD CONFIG
# =========================================================

def load_config(
    config_file="config.yaml"
):

    with open(
        config_file,
        "r",
        encoding="utf-8"
    ) as file:

        return yaml.safe_load(
            file
        )


# =========================================================
# MAIN
# =========================================================

def main():

    logger = setup_logger()

    logger.info(
        "========== REPORT STARTED =========="
    )

    db = None

    connection = None

    try:

        # =================================================
        # CONFIG
        # =================================================

        config = load_config()

        logger.info(
            "Configuration loaded."
        )

        # =================================================
        # DATABASE
        # =================================================

        db = get_connection()

        connection = db.connect()

        logger.info(
            "Database connection successful."
        )

        # =================================================
        # REPORT CONFIG
        # =================================================

        reports_config = config.get(
            "reports",
            []
        )

        # IMPORTANT:
        # reports is a LIST

        if not isinstance(
            reports_config,
            list
        ):

            raise ValueError(
                "config.yaml -> reports "
                "must be a list."
            )

        # =================================================
        # STORE GENERATED REPORTS
        # =================================================

        generated_reports = {}

        # =================================================
        # RUN ALL REPORTS
        # =================================================

        for report_config in reports_config:

            if not isinstance(
                report_config,
                dict
            ):

                logger.warning(
                    "Invalid report configuration. "
                    "Skipping."
                )

                continue

            # -------------------------------------------------
            # ENABLED
            # -------------------------------------------------

            if not report_config.get(
                "enabled",
                True
            ):

                logger.info(
                    "Skipping disabled report."
                )

                continue

            # -------------------------------------------------
            # REPORT NAME
            # -------------------------------------------------

            report_name = report_config.get(
                "name"
            )

            if not report_name:

                report_name = report_config.get(
                    "key",
                    "Unnamed Report"
                )

            logger.info(
                f"Running report: "
                f"{report_name}"
            )

            # -------------------------------------------------
            # EXECUTE QUERY
            # -------------------------------------------------

            raw_df = execute_report(

                connection,

                config,

                report_name,

                report_config,

                logger
            )

            # -------------------------------------------------
            # CREATE PIVOT
            # -------------------------------------------------

            pivot_df = create_pivot(

                raw_df,

                report_config
            )

            # -------------------------------------------------
            # STORE REPORT
            # -------------------------------------------------

            generated_reports[
                report_name
            ] = pivot_df

            logger.info(
                f"Report generated: "
                f"{report_name}"
            )

        # =================================================
        # CHECK REPORTS
        # =================================================

        if not generated_reports:

            raise ValueError(
                "No reports were generated."
            )

        logger.info(
            f"Total reports generated: "
            f"{len(generated_reports)}"
        )

        # =================================================
        # CLOSE DATABASE
        # =================================================

        if db:

            db.close()

            db = None

            connection = None

            logger.info(
                "Database connection closed."
            )

        # =================================================
        # EXCEL CONFIG
        # =================================================

        report_config = config.get(
            "report",
            {}
        )

        output_directory = (
            report_config.get(
                "output_directory",
                "output"
            )
        )

        excel_filename = (
            report_config.get(
                "excel_filename",
                "brand_daily_report.xlsx"
            )
        )

        # =================================================
        # CREATE OUTPUT DIRECTORY
        # =================================================

        os.makedirs(
            output_directory,
            exist_ok=True
        )

        # =================================================
        # EXCEL FILE PATH
        # =================================================

        excel_file = os.path.join(
            output_directory,
            excel_filename
        )

        # =================================================
        # GENERATE EXCEL
        # =================================================

        generate_excel(

            generated_reports,

            excel_file
        )

        logger.info(
            f"Excel report generated: "
            f"{excel_file}"
        )

        # =================================================
        # VERIFY EXCEL FILE
        # =================================================

        if not os.path.exists(
            excel_file
        ):

            raise FileNotFoundError(
                f"Excel file was not created: "
                f"{excel_file}"
            )

        excel_size = os.path.getsize(
            excel_file
        )

        logger.info(
            f"Excel file size: "
            f"{excel_size / 1024:.2f} KB"
        )

        # =================================================
        # TEAMS CONFIG
        # =================================================

        teams_config = config.get(
            "teams",
            {}
        )

        teams_enabled = teams_config.get(
            "enabled",
            True
        )

        # =================================================
        # SEND TO TEAMS
        # =================================================

        if teams_enabled:

            logger.info(
                "Preparing Teams channel report..."
            )

            # -------------------------------------------------
            # CURRENT DATE
            # -------------------------------------------------

            report_date = (
                datetime.now().strftime(
                    "%d-%b-%Y"
                )
            )

            # -------------------------------------------------
            # CREATE TEAMS HTML MESSAGE
            # -------------------------------------------------

            teams_body = build_report_message(

                generated_reports,

                report_date
            )

            # -------------------------------------------------
            # EMAIL SUBJECT
            # -------------------------------------------------

            teams_subject = (
                f"📊 Daily Brand Protection Report - "
                f"{report_date}"
            )

            logger.info(
                "Sending report to Teams channel..."
            )

            # -------------------------------------------------
            # SEND EMAIL TO TEAMS CHANNEL
            # -------------------------------------------------

            send_teams_email(

                subject=teams_subject,

                body=teams_body,

                attachment=excel_file
            )

            logger.info(
                "Teams channel report sent successfully."
            )

        else:

            logger.info(
                "Teams integration is disabled "
                "in config.yaml."
            )

        # =================================================
        # COMPLETED
        # =================================================

        logger.info(
            "========== REPORT COMPLETED =========="
        )

    except Exception as error:

        # =================================================
        # ERROR LOG
        # =================================================

        logger.error(
            f"REPORT FAILED: {error}"
        )

        traceback.print_exc()

        # =================================================
        # CLEANUP DATABASE
        # =================================================

        if db:

            try:

                db.close()

                logger.info(
                    "Database connection closed "
                    "during cleanup."
                )

            except Exception:

                pass

        # =================================================
        # RAISE ERROR
        # =================================================

        raise


# =========================================================
# ENTRY POINT
# =========================================================

if __name__ == "__main__":

    main()