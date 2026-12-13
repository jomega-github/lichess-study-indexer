"""
Schema for opening_epd_map.json.

Purpose:
    Maps EPD positions to authoritative Lichess opening names.

"""
# pylint: disable=too-few-public-methods,missing-class-docstring

class OpeningEpdMapSchema:
    """
    Structure:
        {
            "1nbqkb1r/1ppp1ppp/4pn2/1P6/8/8/2PPPPPP/BN1QKBNR b Kk -":
                "A00 Polish Opening: Rooks Swap Line",
            ....
        }

    Invariants:
        - Keys are EPD strings.
        - Values are opening names.
        - Every key must be unique.
        - Every value must be a non-empty string.
    """

    EPD_TYPE = str
    OPENING_NAME_TYPE = str
