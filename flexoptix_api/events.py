import logging
import re
from decimal import Decimal, InvalidOperation

import requests
from django.conf import settings

from core.events import OBJECT_CREATED, OBJECT_UPDATED
from core.models import ObjectType

logger = logging.getLogger("flexoptix_api.events")

# Map Flexoptix color names (lowercase) to NetBox 6-char hex codes
COLOR_MAP = {
    "dark red": "aa1409",
    "red": "f44336",
    "pink": "e91e63",
    "rose": "ffe4e1",
    "fuchsia": "ff66ff",
    "purple": "9c27b0",
    "dark purple": "673ab7",
    "indigo": "3f51b5",
    "blue": "2196f3",
    "light blue": "03a9f4",
    "cyan": "00bcd4",
    "teal": "009688",
    "aqua": "00ffff",
    "dark green": "2f6a31",
    "green": "4caf50",
    "light green": "8bc34a",
    "lime": "cddc39",
    "yellow": "ffeb3b",
    "amber": "ffc107",
    "orange": "ff9800",
    "dark orange": "ff5722",
    "brown": "795548",
    "light grey": "c0c0c0",
    "light gray": "c0c0c0",
    "grey": "9e9e9e",
    "gray": "9e9e9e",
    "dark grey": "607d8b",
    "dark gray": "607d8b",
    "black": "111111",
    "white": "ffffff",
}

VALID_LENGTH_UNITS = {"km", "m", "cm", "mi", "ft", "in"}


def _parse_length(value):
    """Parse a length string like '3 m' into (Decimal, unit_str) or (None, None)."""
    match = re.match(r"^\s*([\d.]+)\s*([a-zA-Z]+)\s*$", value)
    if not match:
        return None, None
    try:
        length = Decimal(match.group(1))
    except InvalidOperation:
        return None, None
    unit = match.group(2).lower()
    if unit not in VALID_LENGTH_UNITS:
        return None, None
    return length, unit


def _get_spec(specifications, label):
    """Get the value of a specification by label."""
    for spec in specifications:
        if spec.get("label") == label:
            return spec.get("value")
    return None


def update_cable_from_flexoptix(events):
    """
    EVENTS_PIPELINE handler: update cable color and length from Flexoptix API
    when a cable with a label (serial number) is created or updated.
    """
    cable_ot = ObjectType.objects.get_by_natural_key("dcim", "cable")

    for event in events:
        if event["event_type"] not in (OBJECT_CREATED, OBJECT_UPDATED):
            continue
        if event["object_type"] != cable_ot:
            continue

        cable = event["object"]
        serial_number = cable.label
        if not serial_number:
            continue

        try:
            _update_cable_fields(cable, serial_number)
        except Exception:
            logger.exception(
                "Failed to update cable %s (serial %s) from Flexoptix API",
                cable.pk,
                serial_number,
            )


def _update_cable_fields(cable, serial_number):
    """Fetch Flexoptix data and update cable color/length fields."""
    config = settings.PLUGINS_CONFIG.get("flexoptix_api", {})
    api_base = config.get("api_base", "").rstrip("/")
    api_user = config.get("api_user", "")
    api_password = config.get("api_password", "")

    if not api_base or not api_user or not api_password:
        logger.warning("Flexoptix API plugin not configured, skipping cable update")
        return

    # Authenticate
    token_resp = requests.post(
        f"{api_base}/integration/customer/token",
        json={"username": api_user, "password": api_password},
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        timeout=10,
    )
    token_resp.raise_for_status()
    token = token_resp.json()

    # Fetch serial number info
    serial_resp = requests.get(
        f"{api_base}/flexoptix/serial-number/{serial_number}",
        headers={"Accept": "application/json", "Authorization": f"Bearer {token}"},
        timeout=10,
    )
    serial_resp.raise_for_status()
    data = serial_resp.json()

    if isinstance(data, list):
        item = data[0] if data else None
    else:
        item = data

    if not item:
        logger.info(
            "Flexoptix API returned no data for cable %s (serial %s), skipping update",
            cable.pk,
            serial_number,
        )
        return

    specifications = item.get("product", {}).get("specifications", [])

    update_fields = []

    # Parse length
    length_value = _get_spec(specifications, "Length")
    if length_value:
        length, unit = _parse_length(length_value)
        if length is not None:
            cable.length = length
            cable.length_unit = unit
            update_fields.extend(["length", "length_unit"])

    # Parse color
    color_value = _get_spec(specifications, "Sheath Color")
    if color_value:
        hex_color = COLOR_MAP.get(color_value.lower())
        if hex_color:
            cable.color = hex_color
            update_fields.append("color")
        else:
            logger.warning(
                "Unknown Flexoptix color '%s' for cable %s, skipping color update",
                color_value,
                cable.pk,
            )

    if update_fields:
        cable.save(update_fields=update_fields)
        logger.info(
            "Updated cable %s from Flexoptix: %s",
            cable.pk,
            ", ".join(update_fields),
        )
