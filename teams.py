import os

import win32com.client

from dotenv import load_dotenv


# =========================================================
# LOAD ENV
# =========================================================

load_dotenv()


# =========================================================
# SEND EMAIL TO TEAMS
# =========================================================

def send_teams_email(
    subject,
    body,
    attachment=None
):

    # -----------------------------------------------------
    # GET TEAMS CHANNEL EMAIL
    # -----------------------------------------------------

    channel_email = os.getenv(
        "TEAMS_CHANNEL_EMAIL"
    )

    if not channel_email:

        raise ValueError(
            "TEAMS_CHANNEL_EMAIL is missing "
            "in .env"
        )

    # -----------------------------------------------------
    # VERIFY ATTACHMENT
    # -----------------------------------------------------

    if attachment:

        attachment = os.path.abspath(
            attachment
        )

        if not os.path.exists(
            attachment
        ):

            raise FileNotFoundError(
                f"Attachment not found: "
                f"{attachment}"
            )

    # -----------------------------------------------------
    # CONNECT TO OUTLOOK
    # -----------------------------------------------------

    outlook = win32com.client.Dispatch(
        "Outlook.Application"
    )

    # -----------------------------------------------------
    # CREATE EMAIL
    # -----------------------------------------------------

    mail = outlook.CreateItem(0)

    # -----------------------------------------------------
    # RECIPIENT
    # -----------------------------------------------------

    mail.To = channel_email

    # -----------------------------------------------------
    # SUBJECT
    # -----------------------------------------------------

    mail.Subject = subject

    # -----------------------------------------------------
    # HTML BODY
    # -----------------------------------------------------

    mail.HTMLBody = body

    # -----------------------------------------------------
    # ATTACH EXCEL
    # -----------------------------------------------------

    if attachment:

        mail.Attachments.Add(
            attachment
        )

    # -----------------------------------------------------
    # SEND
    # -----------------------------------------------------

    mail.Send()

    return True


# =========================================================
# BUILD TEAMS MESSAGE
# =========================================================

def build_report_message(
    reports,
    report_date
):

    html = f"""
    <html>

    <body>

    <h2>
        📊 Daily Brand Protection Report
    </h2>

    <p>
        <b>Report Date:</b>
        {report_date}
    </p>

    <hr>

    <h3>
        Reports Generated
    </h3>

    <table
        border="1"
        cellpadding="7"
        cellspacing="0"
        style="
            border-collapse: collapse;
            font-family: Arial;
            font-size: 13px;
        "
    >

        <tr>

            <th>
                Report
            </th>

            <th>
                Rows
            </th>

        </tr>
    """

    # =====================================================
    # ADD REPORTS
    # =====================================================

    for report_name, df in reports.items():

        if df is None:

            continue

        try:

            row_count = len(df)

        except Exception:

            row_count = 0

        html += f"""

        <tr>

            <td>
                {report_name}
            </td>

            <td align="right">
                {row_count:,}
            </td>

        </tr>

        """

    # =====================================================
    # FOOTER
    # =====================================================

    html += """

    </table>

    <br>

    <p>
        📎
        <b>
            Detailed Excel report is attached.
        </b>
    </p>

    <p>
        🤖
        <i>
            Generated automatically by
            Brand Protection Reporting Bot.
        </i>
    </p>

    </body>

    </html>
    """

    return html