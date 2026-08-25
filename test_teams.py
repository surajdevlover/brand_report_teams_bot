from teams import send_teams_email


print("=" * 60)
print("TEAMS EMAIL TEST")
print("=" * 60)


try:

    send_teams_email(

        subject="Test - Brand Protection Python Bot",

        body="""
        <html>
        <body>

        <h2>🧪 Test Message</h2>

        <p>
        This is a test message sent from
        the Python Brand Protection Reporting Bot.
        </p>

        <p>
        If you can see this message in the
        Teams channel, Python → Outlook →
        Teams integration is working.
        </p>

        </body>
        </html>
        """
    )

    print()
    print("TEST PASSED")
    print(
        "Check your Teams channel."
    )


except Exception as e:

    print()
    print("TEST FAILED")
    print(
        type(e).__name__
    )

    print(e)