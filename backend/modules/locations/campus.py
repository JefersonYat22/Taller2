"""Named campus zones positioned on the existing illustrated campus plan.

Coordinates are fractions of the plan, not GPS coordinates or measured distances.
"""
import json
from pathlib import Path

CAMPUS_ZONES = json.loads(Path(__file__).with_name("campus.json").read_text(encoding="utf-8"))
BY_NAME = {zone["nombre"]: zone for zone in CAMPUS_ZONES}


def nearby(first, second):
    return ((first["x"] - second["x"]) * 900) ** 2 + ((first["y"] - second["y"]) * 1600) ** 2 <= 250 ** 2
