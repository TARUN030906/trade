import logging
import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import settings

logger = logging.getLogger(__name__)

async def send_email(to: str, subject: str, body: str) -> bool:
    """
    Sends an email using settings SMTP parameters.
    If SMTP_USER or SMTP_HOST are not configured, it logs/prints the email to stdout/logger.
    """
    logger.info(f"--- OUTGOING EMAIL TO: {to} ---")
    logger.info(f"Subject: {subject}")
    logger.info(f"Body:\n{body}")
    logger.info(f"---------------------------------")

    # In development/test or if SMTP settings are missing, return True (mock-success)
    if not settings.SMTP_HOST or not settings.SMTP_USER or not settings.SMTP_PASS:
        logger.info("SMTP host or credentials not configured. Email logged to console.")
        return True

    try:
        message = MIMEMultipart()
        message["From"] = f"{settings.SMTP_FROM_NAME} <{settings.SMTP_FROM}>"
        message["To"] = to
        message["Subject"] = subject
        message.attach(MIMEText(body, "plain"))

        await aiosmtplib.send(
            message,
            hostname=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            username=settings.SMTP_USER,
            password=settings.SMTP_PASS,
            use_tls=settings.SMTP_PORT == 465,
            start_tls=settings.SMTP_PORT == 587,
        )
        logger.info(f"Email successfully sent to {to}")
        return True
    except Exception as e:
        logger.error(f"Failed to send email to {to}: {str(e)}")
        return False
