"""The personal data policy a tourist accepts when registering (BE-98, ADR-0040).

The text and its version live together, in the code, under the rules of the terms (ADR-0037,
point 3): the three environments serve the same one, and changing it is a commit and a
deployment, never a setting. A new text always takes a new version: tests/test_privacy_policy.py
keeps the fingerprint of every version ever served.

The current text is a draft until ASOPRADO delivers its own. The text does not say so: its
version does, and it tells the accounts that accepted the draft from those of the final text.
"""

from typing import NamedTuple


class PrivacyPolicy(NamedTuple):
    """One version of the personal data policy.

    Attributes:
        version: Its name, stored with each acceptance (users.accepted_privacy_policy_version,
            40 characters at most): "borrador-N" for a draft; for the final text, the day it
            takes effect ("2027-02-01").
        text: What the tourist reads: plain text, with a blank line between paragraphs.
    """

    version: str
    text: str


CURRENT_PRIVACY_POLICY = PrivacyPolicy(
    version="borrador-4",
    text="\n\n".join(
        (
            "1. El responsable del tratamiento de sus datos personales es la Asociación de "
            "Usuarios del Distrito de Adecuación de Tierras de Mediana Escala Río Prado "
            '"ASOPRADO". Dirección: Km 1 vía Prado - Purificación. Correo electrónico: '
            "asoprado2008@yahoo.es. Celulares: 318 390 25 25 y 318 415 20 37. Horario de "
            "atención: de 7:00 a. m. a 12:30 p. m. y de 2:00 p. m. a 6:00 p. m.",
            "2. De su cuenta se guardan su cédula, su nombre, su apellido, su correo "
            "electrónico, su celular, si usted lo escribe, y un código calculado a partir de su "
            "contraseña, no la contraseña. También se guarda cuándo verificó su correo, cuándo "
            "se le enviaron los últimos enlaces, y qué versión de esta política y de los "
            "términos y condiciones aceptó, y cuándo.",
            "3. De su actividad se guardan sus reservas y los pagos de esas reservas, con su "
            "valor, sus fechas, su estado y el medio de pago. Si usted cancela una reserva "
            "pagada y se le debe una devolución, se guarda cuánto se le debe, cuándo quedó hecha "
            "y el comprobante que anota ASOPRADO, que puede llevar la cuenta o el celular al que "
            "le devolvió el dinero. También se guarda un historial de lo que pasa con su cuenta, "
            "sus reservas y sus pagos, que lleva su cédula y, cuando un dato cambia, el valor "
            "anterior y el nuevo.",
            "4. Esos datos se usan para crear su cuenta, para que usted inicie sesión, para "
            "escribirle a su correo y para gestionar sus reservas y sus pagos. A su correo se le "
            "envían el enlace que lo verifica, el enlace para cambiar una contraseña olvidada y "
            "el aviso de que su contraseña cambió. Esos mensajes salen por un servicio de correo "
            "externo, que recibe su dirección de correo y su nombre.",
            "5. Los administradores de la aplicación pueden ver y modificar los datos de su "
            "cuenta, y pueden ver sus reservas, con su cédula, y el historial. No ven su "
            "contraseña.",
            "6. Los pagos se hacen en la página de la pasarela de pagos. La aplicación envía a "
            "la pasarela la referencia, el valor y el plazo del pago y el número de su reserva, "
            "y ningún dato personal suyo. Lo que usted escriba en esa página lo recibe la "
            "pasarela.",
            "7. Usted tiene derecho a conocer, actualizar, rectificar y suprimir sus datos "
            "personales, y a revocar la autorización que da al aceptar esta política. También "
            "tiene derecho a pedir prueba de esa autorización, a saber qué uso se les ha dado a "
            "sus datos y a consultarlos sin costo.",
            "8. En la aplicación puede ver los datos de su cuenta, corregir su nombre, su "
            "apellido y su celular, y borrar su cuenta. Su correo electrónico lo cambia "
            "ASOPRADO, si usted lo pide al correo del punto 9: su cuenta queda inactiva hasta "
            "que abra el enlace que llega a la dirección nueva. Borrar la cuenta no suprime sus "
            "datos: quedan guardados.",
            "9. ASOPRADO atiende las peticiones, las consultas y los reclamos sobre sus datos "
            "en el correo atencionalciudadanoasoprado@gmail.com. Escriba a ese correo para "
            "suprimir sus datos, para revocar la autorización o para ejercer cualquiera de los "
            "derechos del punto 7.",
            "10. Esta política rige desde que se publica en esta aplicación. La base de datos "
            "no tiene una fecha de terminación definida.",
        )
    ),
)
