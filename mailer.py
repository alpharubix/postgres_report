import logging
import os
import smtplib

from email.message import EmailMessage

logger = logging.getLogger(__name__)

SMTP_HOST = "smtp.zoho.in"
SMTP_PORT = 465

SENDER_EMAIL = "suraj.gupta@r1xchange.com"


def send_email(csv_content: str):
    msg = EmailMessage()

    msg["Subject"] = "Daily PostgreSQL Report"
    msg["From"] = SENDER_EMAIL
    msg["To"] = os.environ["EMAIL_TO"]

    msg.set_content(
        """Hi,

Please find attached today's PostgreSQL report.

Regards,
Automation
"""
    )

    msg.add_attachment(
        csv_content.encode("utf-8"),
        maintype="text",
        subtype="csv",
        filename="dataset_postgres_gcp.csv",
    )

    try:
        with smtplib.SMTP_SSL(
            SMTP_HOST,
            SMTP_PORT,
            timeout=10,
        ) as smtp:
            smtp.login(
                SENDER_EMAIL,
                os.environ["APP_PASSWORD"],
            )

            smtp.send_message(msg)

        logger.info("Email sent successfully.")

    except Exception:
        logger.exception("Failed to send email.")
        raise