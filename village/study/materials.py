"""Filament IDs for part assignments and approximate preview colours."""

IVORY_WHITE = "bambu-pla-matte-ivory-white"
WHITE_OAK = "bambu-pla-wood-white-oak"
OCHRE_YELLOW = "bambu-pla-wood-ochre-yellow"
BEIGE = "bambu-pla-basic-beige"

FILAMENTS = {
    IVORY_WHITE: {"brand": "Bambu Lab", "family": "PLA Matte", "color": "Ivory White", "preview_hex": "#f2ede1"},
    WHITE_OAK: {"brand": "Bambu Lab", "family": "PLA Wood", "color": "White Oak", "preview_hex": "#d5b68c"},
    OCHRE_YELLOW: {"brand": "Bambu Lab", "family": "PLA Wood", "color": "Ochre Yellow", "preview_hex": "#bf8f42"},
    BEIGE: {"brand": "Bambu Lab", "family": "PLA Basic", "color": "Beige", "preview_hex": "#e3c8ac"},
}

BEIGE_HOUSES = frozenset((6, 9, 17, 23))
STALL_FILAMENTS = {"body": OCHRE_YELLOW, "roof": IVORY_WHITE}
LAMP_FILAMENTS = {"post": BEIGE, "diffuser": None, "cage": BEIGE, "cap": IVORY_WHITE}
PAVING_FILAMENT = IVORY_WHITE
SCENERY_FILAMENTS = {"bench": WHITE_OAK, "snow_caps": IVORY_WHITE}


def preview_color(filament_id):
    return FILAMENTS[filament_id]["preview_hex"]


def house_body_filename(house_id, filament_id):
    color = FILAMENTS[filament_id]["color"].lower().replace(" ", "-")
    return f"house-{house_id:02}-body-{color}.stl"


def part_record(part_id, filament_id, quantity=1, **details):
    return {"part_id": part_id, "filament_id": filament_id, "quantity": quantity, **details}
