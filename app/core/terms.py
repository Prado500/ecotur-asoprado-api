"""The terms and conditions a tourist accepts when registering (BE-74, ADR-0037).

The text and its version live together, in the code: the three environments serve the same one,
and changing it is a commit and a deployment, never a setting. A new text always takes a new
version: tests/test_terms.py keeps the fingerprint of every version ever served.

The current text is a draft until ASOPRADO delivers its own. The text does not say so: its
version does, and it tells the accounts that accepted the draft from those of the final text.
"""

from typing import NamedTuple


class Terms(NamedTuple):
    """One version of the terms and conditions.

    Attributes:
        version: Its name, stored with each acceptance (users.accepted_terms_version, 40
            characters at most): "borrador-N" for a draft; for the final text, the day it takes
            effect ("2027-02-01").
        text: What the tourist reads: plain text, with a blank line between paragraphs.
    """

    version: str
    text: str


CURRENT_TERMS = Terms(
    version="borrador-1",
    text="\n\n".join(
        (
            "1. Si usted cancela una reserva que no ha pagado, no hay dinero que devolver ni "
            "penalización.",
            "2. Si usted cancela una reserva que ya pagó, se le devuelve el 80 % de lo que pagó "
            "si cancela hasta 36 horas antes, y nada si cancela después. Las 36 horas se cuentan "
            "hacia atrás desde las 23:59 del día anterior al de la reserva. Por ejemplo: para "
            "una reserva del día 3 de un mes, el límite es el día 1 a las 11:59. El 80 % se "
            "devuelve por la pasarela de pagos.",
            "3. Si ASOPRADO cancela una reserva que usted ya pagó, se le devuelve el 100 % de lo "
            "que pagó, por la pasarela de pagos, y se le avisa por correo electrónico.",
            "4. Si usted borra su cuenta y tiene una reserva pagada, se trata como una "
            "cancelación suya: se aplica la regla 2.",
        )
    ),
)
