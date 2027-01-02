from typing import NamedTuple

from fastapi_mail import ConnectionConfig, FastMail, MessageSchema, MessageType
from pydantic import EmailStr

from app.core.config import Settings, get_settings

# The client's page that takes the new password; this constant is its only copy (ADR-0048).
PASSWORD_RESET_PATH = "/restablecer-contrasena"


# ==========================================
#  SMTP Client Config
# ==========================================
def _smtp_config(settings: Settings) -> ConnectionConfig:
    """Builds the SMTP connection settings from the application settings.

    Account, password, sender, port and server come from Settings (ADR-0013); the sender is
    mail_from when set and the SMTP account otherwise. Transport options stay fixed here.

    Args:
        settings: The validated application settings.

    Returns:
        ConnectionConfig: The configuration the FastMail client is built with.
    """
    return ConnectionConfig(
        MAIL_USERNAME=settings.mail_username,
        MAIL_PASSWORD=settings.mail_password,
        MAIL_FROM=settings.mail_sender,
        MAIL_PORT=settings.mail_port,
        MAIL_SERVER=settings.mail_server,
        MAIL_FROM_NAME="Ecotur Asoprado",
        MAIL_STARTTLS=False,
        MAIL_SSL_TLS=True,
        USE_CREDENTIALS=True,
        VALIDATE_CERTS=True,
    )


fast_mail = FastMail(_smtp_config(get_settings()))


# ==========================================
#  HTML Template
# ==========================================
class _LinkButton(NamedTuple):
    """The button of an email and the texts that go with its link."""

    label: str
    link: str
    fallback: str
    expiry: str


def _render_email(
    greeting: str,
    paragraphs: tuple[str, ...],
    button: _LinkButton | None = None,
    footer_note: str | None = None,
) -> str:
    """Renders the HTML every email of the application shares.

    The texts are inserted as they come, without escaping: a first name only holds the letters
    and spaces its input schema lets in.

    Args:
        greeting: The heading of the email.
        paragraphs: The texts under the heading, one paragraph each.
        button: The button, followed by its link as text; without it, the email has no link.
        footer_note: The last line of the footer, when the email needs one.

    Returns:
        str: The whole HTML document.
    """
    content = "".join(
        f"""
                <p>{paragraph}</p>"""
        for paragraph in paragraphs
    )
    if button is not None:
        content += f"""

                <div class="btn-container">
                    <a href="{button.link}" class="btn"
                        style="color: #ffffff !important; background-color: #006C49;
                        padding: 14px 32px; border-radius: 6px; font-weight: bold;
                        display: inline-block; text-decoration: none;">{button.label}</a>
                </div>

                <p>{button.fallback}</p>
                <p style="font-size: 12px; color: #006875;
                    word-break: break-all;">{button.link}</p>
                <p><i>{button.expiry}</i></p>"""
    footer = (
        ""
        if footer_note is None
        else f"""
                <p>{footer_note}</p>"""
    )

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            body {{
                font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
                background-color: #F7F9FB;
                margin: 0;
                padding: 0;
            }}
            .container {{
                max-width: 600px;
                margin: 40px auto;
                background-color: #ffffff;
                border-radius: 8px;
                overflow: hidden;
                box-shadow: 0 4px 15px rgba(0,0,0,0.05);
                border: 1px solid #E2E8F0;
            }}
            .header {{ background-color: #006875; padding: 32px; text-align: center; }}
            .header h1 {{ color: #ffffff; margin: 0; font-size: 24px; letter-spacing: 1px; }}
            .content {{ padding: 40px 32px; color: #3B494C; line-height: 1.6; }}
            .content h2 {{ color: #191C1E; font-size: 20px; margin-top: 0; }}
            .btn-container {{ text-align: center; margin: 40px 0; }}
            .btn {{
                background-color: #006C49;
                color: #ffffff;
                padding: 14px 32px;
                text-decoration: none;
                border-radius: 6px;
                font-weight: bold;
                display: inline-block;
            }}
            .footer {{
                background-color: #F2F4F6;
                padding: 24px;
                text-align: center;
                font-size: 12px;
                color: #6B7A7D;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>ECOTUR ASOPRADO</h1>
            </div>
            <div class="content">
                <h2>{greeting}</h2>{content}
            </div>
            <div class="footer">
                <p>© Ecotur Asoprado. Todos los derechos reservados.</p>{footer}
            </div>
        </div>
    </body>
    </html>
    """


async def _send_html(email_to: EmailStr, subject: str, html_content: str) -> None:
    """Hands one HTML message for one recipient to the SMTP client.

    Args:
        email_to: The address of the recipient.
        subject: The subject of the email.
        html_content: The rendered document.

    Raises:
        ValidationError: If email_to is not an email address; nothing is sent.
        ConnectionErrors: If the SMTP server cannot be reached.
    """
    message = MessageSchema(
        subject=subject,
        recipients=[email_to],
        body=html_content,
        subtype=MessageType.html,
    )

    await fast_mail.send_message(message)


# ==========================================
#  Emails
# ==========================================
def _verification_link(base_url: str, token: str) -> str:
    """Builds the client's address that verifies an email with its token."""
    return f"{base_url}/usuarios/verificar-email?token={token}"


async def send_verification_email(
    email_to: EmailStr, first_name: str, token: str, base_url: str
) -> None:
    """Sends the link that verifies the email of a new account.

    Args:
        email_to: The address to verify, which receives the email.
        first_name: The name the email greets.
        token: The email-verification token the link carries.
        base_url: The client's address, without its final slash.

    Raises:
        ValidationError: If email_to is not an email address; nothing is sent.
        ConnectionErrors: If the SMTP server cannot be reached.
    """
    html_content = _render_email(
        greeting=f"¡Hola, {first_name}!",
        paragraphs=(
            """Gracias por unirte a Ecotur Asoprado. Estás a un solo paso de descubrir las
                mejores experiencias bioculturales que tenemos para ti desde Prado, Tolima.""",
            """Para garantizar la seguridad de tu cuenta y activar tu acceso, por favor
                verifica tu dirección de correo electrónico haciendo clic en el siguiente botón:""",
        ),
        button=_LinkButton(
            label="Verificar mi Cuenta",
            link=_verification_link(base_url, token),
            fallback="Si el botón no funciona, copia y pega este enlace en tu navegador:",
            expiry="Este enlace expirará en 15 minutos.",
        ),
        footer_note="Si no solicitaste este registro, puedes ignorar este correo.",
    )

    await _send_html(email_to, "Verifica tu cuenta de Ecotur Asoprado", html_content)


async def send_password_reset_email(
    email_to: EmailStr, first_name: str, token: str, base_url: str
) -> None:
    """Sends the single-use link that replaces a forgotten password (ADR-0048).

    Args:
        email_to: The address of the account, which receives the email.
        first_name: The name the email greets.
        token: The password-reset token the link carries.
        base_url: The client's address, without its final slash.

    Raises:
        ValidationError: If email_to is not an email address; nothing is sent.
        ConnectionErrors: If the SMTP server cannot be reached.
    """
    html_content = _render_email(
        greeting=f"Hola, {first_name}:",
        paragraphs=(
            "Recibimos una solicitud para cambiar la contraseña de su cuenta. "
            "Si fue usted, ponga una nueva aquí:",
        ),
        button=_LinkButton(
            label="Cambiar mi contraseña",
            link=f"{base_url}{PASSWORD_RESET_PATH}?token={token}",
            fallback="Si el botón no funciona, copie y pegue este enlace en su navegador:",
            expiry="Este enlace vence en 15 minutos y sirve una sola vez. "
            "No lo comparta: quien lo tenga puede cambiar su contraseña.",
        ),
        footer_note="Si usted no lo pidió, ignore este correo. "
        "Su contraseña sigue siendo la misma.",
    )

    await _send_html(email_to, "Recupere su contraseña de Ecotur Asoprado", html_content)


async def send_password_changed_email(email_to: EmailStr, first_name: str) -> None:
    """Tells the owner of an account that its password has just changed (ADR-0048).

    It carries no link: whoever did not make the change is told to secure their mailbox first.

    Args:
        email_to: The address of the account, which receives the email.
        first_name: The name the email greets.

    Raises:
        ValidationError: If email_to is not an email address; nothing is sent.
        ConnectionErrors: If the SMTP server cannot be reached.
    """
    html_content = _render_email(
        greeting=f"Hola, {first_name}:",
        paragraphs=(
            "La contraseña de su cuenta acaba de cambiar, "
            "y se cerraron las sesiones que estaban abiertas.",
            "Si fue usted, no tiene que hacer nada más.",
            "Si no fue usted, es probable que alguien haya entrado a su correo. "
            "Cambie primero la contraseña de su correo. "
            "Después, recupere la de su cuenta en la aplicación "
            "y escriba a atencionalciudadanoasoprado@gmail.com.",
        ),
    )

    await _send_html(email_to, "Su contraseña de Ecotur Asoprado cambió", html_content)


async def send_email_change_email(
    email_to: EmailStr, first_name: str, token: str, base_url: str
) -> None:
    """Sends the verification link to the new email an administrator gave a tourist (ADR-0048).

    The link is the one of send_verification_email; only the words change.

    Args:
        email_to: The new address of the account, which receives the email.
        first_name: The name the email greets.
        token: The email-verification token the link carries.
        base_url: The client's address, without its final slash.

    Raises:
        ValidationError: If email_to is not an email address; nothing is sent.
        ConnectionErrors: If the SMTP server cannot be reached.
    """
    html_content = _render_email(
        greeting=f"Hola, {first_name}:",
        paragraphs=(
            "ASOPRADO registró esta dirección como el correo de su cuenta. "
            "Para poder entrar, confirme que es suya:",
        ),
        button=_LinkButton(
            label="Confirmar mi correo",
            link=_verification_link(base_url, token),
            fallback="Si el botón no funciona, copie y pegue este enlace en su navegador:",
            expiry="Este enlace vence en 15 minutos. "
            "Si se le vence, pida otro en la aplicación con este mismo correo.",
        ),
        footer_note="Si usted no tiene una cuenta en Ecotur Asoprado, ignore este correo.",
    )

    await _send_html(email_to, "Confirme su correo en Ecotur Asoprado", html_content)
