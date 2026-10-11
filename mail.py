import logging
import os
import smtplib
from email.message import EmailMessage
from email.utils import formataddr
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent
SUBJECT = "Kingourmet — información"
BODY = (
    "Hola, te adjuntamos el documento informativo de Kingourmet. "
    "¡Esperamos que te resulte útil!"
)

_REQUIRED = (
    "MAIL_HOST",
    "MAIL_PORT",
    "MAIL_USERNAME",
    "MAIL_PASSWORD",
    "MAIL_FROM",
    "MAIL_FROM_NAME",
    "PDF_ATTACHMENT_PATH",
)


class MailDeliveryError(Exception):
    pass


def _settings() -> dict[str, str]:
    values = {key: (os.getenv(key) or "").strip() for key in _REQUIRED}
    if any(not values[key] for key in _REQUIRED):
        raise MailDeliveryError("La configuración de envío es incorrecta.")
    return values


def _attachment_path(configured: str) -> Path:
    path = Path(configured)
    if not path.is_absolute():
        path = PROJECT_ROOT / path
    if not path.is_file():
        raise MailDeliveryError("El documento no está disponible.")
    return path


def send_commercial_pdf(to_email: str) -> None:
    settings = _settings()
    try:
        port = int(settings["MAIL_PORT"])
    except ValueError:
        raise MailDeliveryError("La configuración de envío es incorrecta.") from None
    if not 1 <= port <= 65535:
        raise MailDeliveryError("La configuración de envío es incorrecta.")

    path = _attachment_path(settings["PDF_ATTACHMENT_PATH"])
    message = EmailMessage()
    message["Subject"] = SUBJECT
    message["From"] = formataddr((settings["MAIL_FROM_NAME"], settings["MAIL_FROM"]))
    message["To"] = to_email
    message.set_content(BODY)
    message.add_attachment(
        path.read_bytes(),
        maintype="application",
        subtype="pdf",
        filename=path.name,
    )

    try:
        with smtplib.SMTP_SSL(settings["MAIL_HOST"], port, timeout=30) as smtp:
            smtp.login(settings["MAIL_USERNAME"], settings["MAIL_PASSWORD"])
            smtp.send_message(message)
    except (OSError, smtplib.SMTPException) as exc:
        codes = []
        code = getattr(exc, "smtp_code", None)
        if isinstance(code, int):
            codes.append(code)
        recipients = getattr(exc, "recipients", None)
        if isinstance(recipients, dict):
            for item in recipients.values():
                if isinstance(item, tuple) and item and isinstance(item[0], int):
                    codes.append(item[0])
        logger.error(
            "fallo de envio tipo=%s smtp_code=%s errno=%s",
            type(exc).__name__,
            codes or None,
            getattr(exc, "errno", None),
        )
        raise MailDeliveryError("No se ha podido enviar el mensaje.") from None
