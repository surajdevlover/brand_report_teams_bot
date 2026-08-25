import os

from teams import send_teams_email


EXCEL_FILE = os.path.join(
    "output",
    "brand_daily_report.xlsx"
)


print("=" * 60)
print("TEAMS EXCEL ATTACHMENT TEST")
print("=" * 60)


if not os.path.exists(
    EXCEL_FILE
):

    print(
        f"Excel file not found: "
        f"{EXCEL_FILE}"
    )

    raise SystemExit(1)


try:

    send_teams_email(

        subject=(
            "📊 Test Brand Protection "
            "Excel Report"
        ),

        body="""
        <html>
        <body>

        <h2>📊 Brand Protection Test Report</h2>

        <p>
        Please find the detailed Excel
        report attached.
        </p>

        </body>
        </html>
        """,

        attachment=EXCEL_FILE
    )

    print()
    print(
        "TEST PASSED"
    )

    print(
        "Excel email sent to Teams."
    )


except Exception as e:

    print()
    print(
        "TEST FAILED"
    )

    print(
        type(e).__name__
    )

    print(e)