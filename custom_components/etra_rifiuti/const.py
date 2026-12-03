"""Constants for the ETRA waste collection integration."""

DOMAIN = "etra_rifiuti"

CONF_COMUNE = "comune"
CONF_COMUNE_NAME = "comune_name"
CONF_COMUNE_SLUG = "comune_slug"
CONF_VIA = "via"
CONF_VIA_NAME = "via_name"
CONF_CIVICO = "civico"
CONF_BARRATO = "barrato"
CONF_UTENZA = "utenza"

UTENZA_DOMESTICA = "UTZ-D-1"
UTENZA_NON_DOMESTICA = "UTZ-D-2"

# Icons per waste type (matched on lowercase prefix).
ICONS = {
    "umido": "mdi:food-apple-outline",
    "secco": "mdi:trash-can-outline",
    "plastica": "mdi:bottle-soda-classic-outline",
    "carta": "mdi:newspaper-variant-outline",
    "vetro": "mdi:bottle-wine-outline",
    "verde": "mdi:leaf",
    "pannolini": "mdi:baby-carriage",
}
DEFAULT_ICON = "mdi:recycle"
NONE_ICON = "mdi:check-circle-outline"


def icon_for(waste: str) -> str:
    """Return the icon for a waste type."""
    low = waste.lower()
    for key, icon in ICONS.items():
        if low.startswith(key):
            return icon
    return DEFAULT_ICON
