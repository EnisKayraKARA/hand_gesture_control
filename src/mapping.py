"""Kamera karesi <-> ekran koordinat esleme yardimcilari."""

ACTIVE_MARGIN = 0.15


def map_to_active_region(x, y, margin=ACTIVE_MARGIN):
    """0-1 kamera koordinatini, kenar bosluklu aktif bolgeden 0-1 ekran koordinatina esler.
    Boylece kullanicinin kamera karesinin tam kenarina kadar el uzatmasi gerekmez."""
    span = 1 - 2 * margin
    nx = (x - margin) / span
    ny = (y - margin) / span
    return nx, ny
