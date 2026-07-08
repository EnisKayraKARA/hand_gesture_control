"""Sanal klavye duzeni: ekran piksel koordinatlarinda tus dikdortgenleri."""

ROWS = ["1234567890", "qwertyuiop", "asdfghjkl", "zxcvbnm"]


def build_keyboard_layout(screen_w, screen_h):
    """Ekranin alt-orta bolgesinde bir QWERTY + bosluk/backspace/enter duzeni olusturur.
    Her satirdaki tuslar, satir uzunlugundan bagimsiz olarak panel genisligini esit
    parcalara boler (satirlar arasi tus genisligi farkli olur, tipik klavye gorunumu)."""
    panel_w = screen_w * 0.6
    panel_h = screen_h * 0.32
    panel_x = (screen_w - panel_w) / 2
    panel_y = screen_h - panel_h - 20

    n_rows = len(ROWS) + 1  # +1: bosluk/backspace/enter satiri
    row_h = panel_h / n_rows
    pad = 4

    keys = []
    for r, row in enumerate(ROWS):
        key_w = panel_w / len(row)
        y = panel_y + r * row_h
        for c, ch in enumerate(row):
            x = panel_x + c * key_w
            keys.append({
                "rect": (x + pad, y + pad, key_w - 2 * pad, row_h - 2 * pad),
                "action": "char",
                "value": ch,
                "label": ch,
            })

    # Alt satir: backspace | bosluk (genis) | enter
    y = panel_y + len(ROWS) * row_h
    backspace_w = panel_w * 0.2
    enter_w = panel_w * 0.2
    space_w = panel_w - backspace_w - enter_w

    x = panel_x
    keys.append({
        "rect": (x + pad, y + pad, backspace_w - 2 * pad, row_h - 2 * pad),
        "action": "backspace", "value": None, "label": "<-",
    })
    x += backspace_w
    keys.append({
        "rect": (x + pad, y + pad, space_w - 2 * pad, row_h - 2 * pad),
        "action": "space", "value": None, "label": "BOSLUK",
    })
    x += space_w
    keys.append({
        "rect": (x + pad, y + pad, enter_w - 2 * pad, row_h - 2 * pad),
        "action": "enter", "value": None, "label": "ENTER",
    })

    return keys


def find_key_at(layout, x, y):
    for key in layout:
        kx, ky, kw, kh = key["rect"]
        if kx <= x <= kx + kw and ky <= y <= ky + kh:
            return key
    return None
