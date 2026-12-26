"""Building types for town.json. Each type has a width and a draw function.

draw(spec, x, p, season) returns the SVG for one building whose left edge is
at x in its town section. spec is the building's entry from town.json, with
defaults filled in by config.py. Every building stands on the sidewalk at
y=900, and nothing may be drawn above y=550 (the top of the town images).

Some types are drawn at the position they had in the original town and moved
into place with shift(). Their ORIGIN value is the left edge of that drawing.
"""
import math
from .art import (ROKU_LINE, ACCENT, ICON, WHITE, DARK, wall, text, text_width, fit_size, sign, shift, arch,
                  snow_flat, snow_ridge, pumpkins, flower_box, round_tree, is_dark, skewed, bicycle,
                  shadow, shadow_opacity, is_christmas, christmas_lights, scallops, swags, garland, bow, wreath)

def colors(p):
    return p["houseA"], p["houseB"], p["wall2"], p["roof"], p["window"]

# ---------- house ----------
def house_width(s):
    return s["width"] + 16

HOUSE_WINDOW = (40, 38)   # The width and height of a house window

def house_top(s):
    """The y of the top of a house's walls. One-story houses have it at y=730
    to 750, two-story houses at y=680 to 700. The exact height comes from the
    house number, so houses next to each other are not all the same height."""
    return (730 if s["stories"] == 1 else 680) + sum(ord(c) for c in str(s["number"])) % 3 * 10

def house_windows(s, x):
    """The top left corner of each window of a house whose left edge is at x."""
    hx, w = x + 8, s["width"]
    rows = [house_top(s) + 18] + ([762] if s["stories"] == 2 else [])
    return [(wx, wy) for wy in rows for wx in (hx + 10, hx + w - 10 - HOUSE_WINDOW[0])]

def house_draw(s, x, p, season):
    """A house with a pointed roof, two windows on each floor, a door, and a
    number plaque above the door."""
    A, B, W2, R, Wn = colors(p)
    w = s["width"]
    hx = x + 8
    y = house_top(s)
    peak = y - 64
    doorX = hx + w // 2 - 20
    ww, wh = HOUSE_WINDOW
    wins = "".join(f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="{Wn}"/>' + flower_box(season, p, wx, wy + wh, ww)
                   for wx, wy in house_windows(s, x))
    return (f'<rect x="{hx}" y="{y}" width="{w}" height="{900 - y}" fill="{wall(s["color"], p)}"/>'
            f'<polygon points="{hx - 8},{y} {hx + w // 2},{peak} {hx + w + 8},{y}" fill="{R}"/>'
            + shadow([(hx, y), (hx + w, y), (hx + w, y + 10), (hx + 12, y + 10)], p)
            + snow_ridge(season, p, (hx - 6, y - 3), (hx + w // 2, peak - 3), (hx + w + 6, y - 3)) + wins +
            f'<rect x="{doorX}" y="830" width="40" height="70" fill="{R}"/>'
            f'<rect x="{doorX - 2}" y="808" width="44" height="18" rx="3" fill="{R}"/>'
            + shadow([(doorX + 4, 826), (doorX + 42, 826), (doorX + 46, 834), (doorX + 10, 834)], p)
            + text(str(s["number"]), s["font"], s["weight"], fit_size(str(s["number"]), s["font"], s["weight"], 14, 38, 1),
                   doorX + 20, 822, WHITE, 1)
            + pumpkins(season, p, doorX + 50)
            + house_christmas(hx, w, y, peak, p))

def house_christmas(hx, w, y, peak, p):
    """Christmas lights along both edges of a house roof."""
    if not is_christmas(p):
        return ""
    return christmas_lights([(hx - 8, y), (hx + w // 2, peak), (hx + w + 8, y)], p, start=w // 10)

# ---------- shop ----------
def shop_width(s):
    return s["width"] + 8

def awning(season, p, x, w, style, color, stripes):
    """The awning over a shop window, from y=800 to y=828."""
    if style == "none":
        return ""
    if style == "striped":
        n = len(stripes) * 3
        out = ""
        for i in range(n):
            t0, t1 = x + 10 + (w - 20) * i / n, x + 10 + (w - 20) * (i + 1) / n
            b0, b1 = x + w * i / n, x + w * (i + 1) / n
            c = wall(stripes[i % len(stripes)], p) if stripes[i % len(stripes)].upper() in ("#F8FAFC", "#FFFFFF") else stripes[i % len(stripes)]
            out += f'<polygon points="{t0:.1f},800 {t1:.1f},800 {b1:.1f},828 {b0:.1f},828" fill="{c}"/>'
    else:
        out = f'<polygon points="{x + 10},800 {x + w - 10},800 {x + w},828 {x},828" fill="{color}"/>'
    return out + snow_flat(season, p, x + 8, 800, w - 16)

def awning_shadow(p, x, w):
    """The shadow of an awning on the wall, window, and door under it. The sun
    is to the upper left, so the shadow is deeper on the right."""
    return (shadow([(x, 828), (x + w, 828), (x + w, 852), (x + 24, 840), (x, 838)], p)
            + shadow([(x, 828), (x + w, 828), (x + w, 838), (x + 30, 834), (x, 833)], p, 0.6))

def window_books(wx, wy, ww, wh, p, s):
    R = p["roof"]
    colors_ = ["#B5523F", "#4A82A8", "#6B7B3A", "#F6C46A", "#34495E", "#C9D2DA"]
    out = ""
    for row, (top, base) in enumerate([(wy + 6, wy + 24), (wy + 28, wy + 46)]):
        bx = wx + 4 + row * 4
        i = row * 2
        while bx < wx + ww - 10:
            bw = [8, 10, 7, 9][i % 4]
            bh = base - top - [0, 3, 1, 4, 2][i % 5]
            out += f'<rect x="{bx}" y="{base - bh}" width="{bw}" height="{bh}" fill="{colors_[i % len(colors_)]}"/>'
            bx += bw + 2
            i += 1
        out += f'<rect x="{wx}" y="{base}" width="{ww}" height="4" fill="{R}"/>'
    return out

def window_computer(wx, wy, ww, wh, p, s):
    Wn = p["window"]
    cx = wx + ww / 2
    return (f'<rect x="{cx - 18}" y="{wy + 8}" width="36" height="25" rx="2" fill="{ICON}"/><rect x="{cx - 14}" y="{wy + 12}" width="28" height="17" fill="{Wn}"/>'
            f'<rect x="{cx - 3}" y="{wy + 33}" width="6" height="6" fill="{ICON}"/><rect x="{cx - 11}" y="{wy + 39}" width="22" height="3" rx="1" fill="{ICON}"/>'
            f'<rect x="{cx - 22}" y="{wy + 45}" width="44" height="6" rx="1.5" fill="{ICON}"/>')

def window_camera(wx, wy, ww, wh, p, s):
    Wn = p["window"]
    cx, cy = wx + ww // 2, wy + wh // 2 + 2
    return (f'<rect x="{cx - 20}" y="{cy - 10}" width="40" height="24" rx="4" fill="{ICON}"/><rect x="{cx - 15}" y="{cy - 15}" width="11" height="6" rx="1.5" fill="{ICON}"/>'
            f'<rect x="{cx + 8}" y="{cy - 7}" width="8" height="4" rx="1" fill="{Wn}"/>'
            f'<circle cx="{cx}" cy="{cy + 2}" r="8" fill="{Wn}"/><circle cx="{cx}" cy="{cy + 2}" r="5" fill="{ICON}"/>')

def window_palette(wx, wy, ww, wh, p, s):
    """A painter's palette and brush, drawn like an icon. The paint spots and
    thumb hole are cut out in the window color."""
    Wn = p["window"]
    px, py, k = wx + ww / 2 - 6, wy + wh / 2, 0.6
    def pt(dx, dy):
        return f"{px + dx * k:.1f},{py + dy * k:.1f}"
    out = (f'<path d="M{pt(-34, 0)} C{pt(-36, -22)} {pt(10, -26)} {pt(30, -14)} C{pt(42, -6)} {pt(30, 4)} {pt(20, 2)} '
           f'C{pt(8, 0)} {pt(8, 14)} {pt(16, 18)} C{pt(4, 26)} {pt(-30, 24)} {pt(-34, 0)} Z" fill="{ICON}"/>'
           f'<circle cx="{px + 14 * k:.1f}" cy="{py + 8 * k:.1f}" r="{5 * k:.1f}" fill="{Wn}"/>')
    for dx, dy in ((-24, -2), (-14, -14), (2, -16), (18, -10), (-20, 12)):
        out += f'<circle cx="{px + dx * k:.1f}" cy="{py + dy * k:.1f}" r="{4.5 * k:.1f}" fill="{Wn}"/>'
    return out + (f'<line x1="{px + 40 * k:.1f}" y1="{py + 22 * k:.1f}" x2="{px + 62 * k:.1f}" y2="{py - 20 * k:.1f}" stroke="{ICON}" stroke-width="3" stroke-linecap="round"/>'
                  f'<path d="M{pt(60, -16)} L{pt(68, -28)} L{pt(64, -15)} Z" fill="{ICON}"/>')

def window_ice_cream(wx, wy, ww, wh, p, s):
    out = ""
    for i, (c1, c2) in enumerate((("#F2B8C6", "#F6E7B0"), ("#B8E2C8", "#F2B8C6"), ("#F6E7B0", "#B8E2C8"))):
        cx = wx + ww * (i + 1) / 4
        out += (f'<polygon points="{cx - 8:.0f},{wy + 26} {cx + 8:.0f},{wy + 26} {cx:.0f},{wy + 50}" fill="#D9A55B"/>'
                f'<circle cx="{cx:.0f}" cy="{wy + 22}" r="9" fill="{c1}"/><circle cx="{cx:.0f}" cy="{wy + 12}" r="7" fill="{c2}"/>')
    return out

def window_pets(wx, wy, ww, wh, p, s):
    """A fish bowl, a puppy, and a kitten on a small table."""
    base = wy + wh - 12
    out = (f'<rect x="{wx + 4}" y="{base}" width="{ww - 8}" height="4" rx="1" fill="#8C5A3C"/>'
           f'<rect x="{wx + 10}" y="{base + 4}" width="4" height="{wy + wh - base - 4}" fill="#6B4A3A"/>'
           f'<rect x="{wx + ww - 14}" y="{base + 4}" width="4" height="{wy + wh - base - 4}" fill="#6B4A3A"/>')
    fx, fy = wx + 18, base - 14
    out += (f'<circle cx="{fx}" cy="{fy}" r="13" fill="#A9D4EC" fill-opacity="0.9"/><rect x="{fx - 8}" y="{fy - 15}" width="16" height="4" rx="2" fill="#A9D4EC"/>'
            f'<ellipse cx="{fx - 1}" cy="{fy + 1}" rx="5" ry="3" fill="#E8913A"/><polygon points="{fx + 3},{fy + 1} {fx + 8},{fy - 2} {fx + 8},{fy + 4}" fill="#E8913A"/>')
    dx = wx + ww * 0.47
    PUP, PUPD = "#B07A4A", "#7A4E2C"
    out += (f'<ellipse cx="{dx:.0f}" cy="{base - 9}" rx="10" ry="9" fill="{PUP}"/>'
            f'<path d="M{dx - 9:.0f},{base - 8} Q{dx - 17:.0f},{base - 14} {dx - 15:.0f},{base - 20}" stroke="{PUP}" stroke-width="3" fill="none" stroke-linecap="round"/>'
            f'<circle cx="{dx + 6:.0f}" cy="{base - 21}" r="8" fill="{PUP}"/><ellipse cx="{dx + 14:.0f}" cy="{base - 18}" rx="5" ry="3.5" fill="{PUP}"/>'
            f'<ellipse cx="{dx + 2:.0f}" cy="{base - 20}" rx="3" ry="6" fill="{PUPD}"/>'
            f'<circle cx="{dx + 9:.0f}" cy="{base - 23}" r="1.4" fill="#1F2A33"/><circle cx="{dx + 18:.0f}" cy="{base - 19}" r="1.6" fill="#1F2A33"/>'
            f'<rect x="{dx + 2:.0f}" y="{base - 6}" width="4" height="6" rx="1.5" fill="{PUP}"/><rect x="{dx + 7:.0f}" y="{base - 6}" width="4" height="6" rx="1.5" fill="{PUP}"/>')
    kx = wx + ww * 0.78
    KIT, KITD = "#E8913A", "#C8662E"
    out += (f'<path d="M{kx + 7:.0f},{base - 4} Q{kx + 18:.0f},{base - 6} {kx + 14:.0f},{base - 18}" stroke="{KIT}" stroke-width="3" fill="none" stroke-linecap="round"/>'
            f'<ellipse cx="{kx:.0f}" cy="{base - 8}" rx="8" ry="8" fill="{KIT}"/>'
            f'<circle cx="{kx - 3:.0f}" cy="{base - 19}" r="6.5" fill="{KIT}"/>'
            f'<polygon points="{kx - 9:.0f},{base - 22} {kx - 8:.0f},{base - 30} {kx - 3:.0f},{base - 25}" fill="{KIT}"/>'
            f'<polygon points="{kx - 1:.0f},{base - 25} {kx + 3:.0f},{base - 30} {kx + 3:.0f},{base - 21}" fill="{KIT}"/>'
            f'<path d="M{kx - 4:.0f},{base - 12} L{kx + 4:.0f},{base - 12}" stroke="{KITD}" stroke-width="2"/><path d="M{kx - 5:.0f},{base - 7} L{kx + 5:.0f},{base - 7}" stroke="{KITD}" stroke-width="2"/>'
            f'<circle cx="{kx - 6:.0f}" cy="{base - 20}" r="1.2" fill="#1F2A33"/><circle cx="{kx - 1:.0f}" cy="{base - 20}" r="1.2" fill="#1F2A33"/>')
    return out

def window_table(wx, wy, ww, wh, p, s):
    """A table with a checkered tablecloth, a bottle, and a candle."""
    tx, ty = wx + (ww - 96) / 2, wy + 30
    out = ""
    for row in range(2):
        for col in range(8):
            c = "#C0392B" if (row + col) % 2 == 0 else "#F8FAFC"
            out += f'<rect x="{tx + col * 12:.0f}" y="{ty + row * 8}" width="12" height="8" fill="{c}"/>'
    return out + (f'<rect x="{tx + 6:.0f}" y="{ty + 16}" width="4" height="10" fill="#6B4A3A"/><rect x="{tx + 86:.0f}" y="{ty + 16}" width="4" height="10" fill="#6B4A3A"/>'
                  f'<rect x="{tx + 30:.0f}" y="{ty - 16}" width="7" height="16" rx="2" fill="#2F5D3A"/><rect x="{tx + 32:.0f}" y="{ty - 22}" width="3" height="7" fill="#2F5D3A"/>'
                  f'<rect x="{tx + 58:.0f}" y="{ty - 10}" width="4" height="10" fill="#F8FAFC"/><ellipse cx="{tx + 60:.0f}" cy="{ty - 13}" rx="2" ry="3" fill="#F6C46A"/>')

def pizza_slice(cx, cy, k, color, cut):
    """A slice of pizza drawn like an icon, in one color, like the camera and
    the palette: the crust along the top, the cheese coming to a point at the
    bottom, and three slices of pepperoni and a line under the crust cut out
    in the color behind it. (cx, cy) is the center, and k is the size, where 1
    is 40 pixels tall."""
    def pt(dx, dy):
        return f"{cx + dx * k:.1f},{cy + dy * k:.1f}"
    return (f'<path d="M{pt(-17, -13)} L{pt(17, -13)} L{pt(2, 20)} Q{pt(0, 23)} {pt(-2, 20)} Z" fill="{color}"/>'
            f'<path d="M{pt(-20, -13)} Q{pt(-20, -20)} {pt(-13, -20)} L{pt(13, -20)} Q{pt(20, -20)} {pt(20, -13)} '
            f'L{pt(20, -11)} L{pt(-20, -11)} Z" fill="{color}"/>'
            f'<rect x="{cx - 18 * k:.1f}" y="{cy - 12.6 * k:.1f}" width="{36 * k:.1f}" height="{1.6 * k:.1f}" fill="{cut}"/>'
            f'<circle cx="{cx - 6 * k:.1f}" cy="{cy - 5 * k:.1f}" r="{3.6 * k:.1f}" fill="{cut}"/>'
            f'<circle cx="{cx + 5.5 * k:.1f}" cy="{cy - 4 * k:.1f}" r="{3.2 * k:.1f}" fill="{cut}"/>'
            f'<circle cx="{cx:.1f}" cy="{cy + 6 * k:.1f}" r="{2.8 * k:.1f}" fill="{cut}"/>')

def window_pizza(wx, wy, ww, wh, p, s):
    """A slice of pizza, drawn like an icon."""
    return pizza_slice(wx + ww / 2, wy + wh / 2, 1.1, ICON, p["window"])

WINDOWS = {"books": window_books, "computer": window_computer, "camera": window_camera, "palette": window_palette,
           "ice_cream": window_ice_cream, "pets": window_pets, "table": window_table,
           "pizza": window_pizza}

def window_lettering(lines, wx, wy, ww, wh):
    """Gray lettering on a shop window, in one or two lines."""
    lines = [l for l in lines if l][:2]
    if len(lines) == 1:
        size = fit_size(lines[0], "oswald", 600, 18, ww - 12, 2)
        return text(lines[0], "oswald", 600, size, wx + ww / 2, wy + wh / 2 + size * 0.36, ICON, 2)
    small = fit_size(lines[0], "oswald", 500, 11, ww - 12, 3)
    big = fit_size(lines[1], "oswald", 600, 16, ww - 12, 2)
    return (text(lines[0], "oswald", 500, small, wx + ww / 2, wy + 15, ICON, 3)
            + text(lines[1], "oswald", 600, big, wx + ww / 2, wy + 33, ICON, 2))

def paw(x, y, color):
    out = f'<ellipse cx="{x}" cy="{y + 4}" rx="6" ry="5" fill="{color}"/>'
    for dx, dy in ((-7, -4), (-2.5, -8), (2.5, -8), (7, -4)):
        out += f'<ellipse cx="{x + dx}" cy="{y + dy}" rx="2.2" ry="3" fill="{color}"/>'
    return out

def shop_draw(s, x, p, season):
    """A shop: walls, a roof edge, upper windows for each extra story, a sign,
    an awning, a display window, and a door."""
    A, B, W2, R, Wn = colors(p)
    w = s["width"]
    x = x + 4
    top = {1: 712, 2: 652, 3: 600}[s["stories"]]
    out = ""
    if s.get("roof_icon") == "ice_cream":
        cx = x + w / 2
        out += (f'<polygon points="{cx - 8:.0f},{top - 4} {cx + 8:.0f},{top - 4} {cx:.0f},{top + 26}" fill="#D9A55B"/>'
                f'<circle cx="{cx - 6:.0f}" cy="{top - 12}" r="10" fill="#F2B8C6"/><circle cx="{cx + 6:.0f}" cy="{top - 12}" r="10" fill="#B8E2C8"/>'
                f'<circle cx="{cx:.0f}" cy="{top - 22}" r="10" fill="#F6E7B0"/>')
    out += f'<rect x="{x}" y="{top}" width="{w}" height="{900 - top}" fill="{wall(s["color"], p)}"/>'
    for r in {1: [], 2: [top + 20], 3: [top + 18, top + 70]}[s["stories"]]:
        out += (f'<rect x="{x + 24}" y="{r}" width="42" height="38" fill="{Wn}"/>'
                f'<rect x="{x + w - 66}" y="{r}" width="42" height="38" fill="{Wn}"/>')
    out += f'<rect x="{x - 4}" y="{top}" width="{w + 8}" height="14" fill="{R}"/>' + snow_flat(season, p, x - 4, top, w + 8)
    out += shadow([(x, top + 14), (x + w, top + 14), (x + w, top + 22), (x + 8, top + 22)], p)

    # Sign
    sx, sw = x + 18, w - 36
    sign_color = s.get("sign_color") or R
    tcolor = s.get("sign_text_color", WHITE)
    font, weight = s["font"], s["weight"]
    out += f'<rect x="{sx + 5}" y="733" width="{sw}" height="48" rx="4" fill="#000000" fill-opacity="{shadow_opacity(p):.3f}"/>'
    out += f'<rect x="{sx}" y="728" width="{sw}" height="48" rx="4" fill="{sign_color}"/>'
    room, cx = sw - 16, sx + sw / 2
    if s.get("sign_icon") == "paw":
        room -= 26
        cx -= 12
        out += paw(sx + sw - 20, 749, tcolor)
    elif s.get("sign_icon") == "pizza":
        room -= 30
        cx -= 14
        out += pizza_slice(sx + sw - 22, 752, 0.85, tcolor, sign_color)
    if s.get("small_line"):
        small = fit_size(s["small_line"], font, weight, 13, room, 4)
        big = fit_size(s["name"], font, weight, 24, room, 3)
        out += text(s["small_line"], font, weight, small, cx, 746, tcolor, 4) + text(s["name"], font, weight, big, cx, 771, tcolor, 3)
    else:
        size = fit_size(s["name"], font, weight, s.get("sign_size", 28), room, s.get("letter_spacing", 1))
        out += text(s["name"], font, weight, size, cx, 752 + size * 0.34, tcolor, s.get("letter_spacing", 1))

    out += awning(season, p, x, w, s.get("awning", "plain"), s.get("awning_color", ACCENT), s.get("awning_colors", [ACCENT, "#F8FAFC"]))
    wx, wy, ww, wh = x + 12, 838, w - 78, 56
    out += f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="{Wn}"/><rect x="{x + w - 56}" y="834" width="42" height="66" fill="{R}"/>'
    if s.get("window") in WINDOWS:
        out += WINDOWS[s["window"]](wx, wy, ww, wh, p, s)
    if s.get("window_lettering"):
        lines = s["window_lettering"]
        out += window_lettering(lines if isinstance(lines, list) else str(lines).split("\n"), wx, wy, ww, wh)
    if s.get("awning", "plain") != "none":
        out += awning_shadow(p, x, w)
    if is_christmas(p):
        # Lights in small swags along the top of the roof edge, so they stay
        # clear of the sign
        out += christmas_lights(scallops(x - 4, x + w + 4, top + 1, 5), p, start=w // 10)
    return out

# ---------- theater ----------
# A small-town movie theater with a marquee over the entrance. The text on
# the marquee is not part of the image: components/scene/marquee.brs puts a
# label over the board, in the area that marquee_area() gives, so it can show
# today's birthdays and messages. The building's own "text" is shown when
# there are none.
THEATER_TOP = 618          # The top of the walls
MARQUEE_Y = (690, 700, 764, 774)   # The top trim, the board, and the bottom trim
MARQUEE_BOARD = "#F4F1E8"  # The board in daylight
MARQUEE_LIT = "#FFF4D6"    # The board at dusk and night, when it is lit

def theater_width(s):
    # The marquee reaches 6 pixels past the walls on each side
    return s["width"] + 12

def marquee_area(s, x):
    """The area for the text on the marquee, as (left, top, width, height), for
    a theater whose left edge is at x: the board, less 10 pixels on each side."""
    board_x, board_w = x + 10, s["width"] + 12 - 20
    return board_x + 10, MARQUEE_Y[1], board_w - 20, MARQUEE_Y[2] - MARQUEE_Y[1]

# Text sizes for the marquee, largest first. components/scene/marquee.brs uses
# the same sizes and rule.
MARQUEE_SIZES = [30, 26, 22, 18, 15]

def marquee_lines(label, width, height, measure):
    """Picks the largest size in MARQUEE_SIZES at which label fits in the
    marquee text area, and splits it into lines. A size fits when its lines,
    each ROKU_LINE times the size apart, fit in height, and the words fit in
    that many lines of width. measure(text, size) gives the width of text.
    Returns (size, lines); at the smallest size the lines may not all fit."""
    words = label.split()
    for size in MARQUEE_SIZES:
        most = max(1, int(height / (size * ROKU_LINE)))
        lines = []
        for word in words:
            if lines and measure(lines[-1] + " " + word, size) <= width:
                lines[-1] += " " + word
            else:
                lines.append(word)
        if len(lines) <= most and all(measure(l, size) <= width for l in lines):
            return size, lines
    return size, lines

def theater_draw(s, x, p, season):
    """A two-story theater: brick-colored walls, a roof edge, the name on a
    sign, a marquee with a row of bulbs along its top and bottom trim, glass
    doors in the middle, and a poster case on each side. The bulbs and the
    board are lit at dusk and night."""
    A, B, W2, R, Wn = colors(p)
    w = s["width"]
    hx, top = x + 6, THEATER_TOP
    lit = is_dark(p)
    trim = wall(s["trim_color"], p)
    out = f'<rect x="{hx}" y="{top}" width="{w}" height="{900 - top}" fill="{wall(s["color"], p)}"/>'
    out += f'<rect x="{hx - 4}" y="{top}" width="{w + 8}" height="14" fill="{R}"/>' + snow_flat(season, p, hx - 4, top, w + 8)
    out += shadow([(hx, top + 14), (hx + w, top + 14), (hx + w, top + 22), (hx + 8, top + 22)], p)

    # The name sign
    sx, sw = hx + 30, w - 60
    out += f'<rect x="{sx + 5}" y="645" width="{sw}" height="40" rx="4" fill="#000000" fill-opacity="{shadow_opacity(p):.3f}"/>'
    out += f'<rect x="{sx}" y="640" width="{sw}" height="40" rx="4" fill="{s["sign_color"]}"/>'
    size = fit_size(s["name"], s["font"], s["weight"], s.get("sign_size", 28), sw - 20, 3)
    out += text(s["name"], s["font"], s["weight"], size, sx + sw / 2, 660 + size * 0.34, s.get("sign_text_color", WHITE), 3)

    # The marquee
    t0, b0, b1, t1 = MARQUEE_Y
    mx, mw = x, w + 12
    board = MARQUEE_LIT if lit else wall(MARQUEE_BOARD, p)
    out += f'<rect x="{mx}" y="{t0}" width="{mw}" height="{t1 - t0}" fill="{trim}"/>'
    out += f'<rect x="{mx + 10}" y="{b0}" width="{mw - 20}" height="{b1 - b0}" fill="{board}"/>'
    if lit:
        out += f'<rect x="{mx}" y="{t0}" width="{mw}" height="{t1 - t0}" fill="#F6E7B0" fill-opacity="0.10"/>'
    n = (mw - 8) // 14
    for k in range(n + 1):
        bx = mx + 4 + k * (mw - 8) / n
        for by in (t0 + 5, t1 - 5):
            if lit:
                out += (f'<circle cx="{bx:.1f}" cy="{by}" r="5" fill="#F6E7B0" fill-opacity="0.35"/>'
                        f'<circle cx="{bx:.1f}" cy="{by}" r="2.2" fill="#FFF8E0"/>')
            else:
                out += f'<circle cx="{bx:.1f}" cy="{by}" r="2.2" fill="{wall("#E9DFC4", p)}"/>'
    out += snow_flat(season, p, mx, t0, mw)
    out += shadow([(hx, t1), (hx + w, t1), (hx + w, t1 + 10), (hx + 14, t1 + 10)], p)

    # The doors: two pairs of glass doors in a frame
    cx = hx + w // 2
    out += f'<rect x="{cx - 62}" y="806" width="124" height="94" fill="{R}"/>'
    for dx in (-56, -28, 4, 32):
        out += f'<rect x="{cx + dx}" y="814" width="24" height="80" fill="{Wn}"/>'
        out += f'<line x1="{cx + dx + 12}" y1="850" x2="{cx + dx + 12}" y2="858" stroke="{R}" stroke-width="2"/>'

    # A poster case on each side. The posters are colored shapes, with no people.
    for i, px in enumerate((hx + 16, hx + w - 60)):
        poster = wall(["#2B4C7E", "#7E2B4C"][i], p)
        out += f'<rect x="{px}" y="812" width="44" height="66" fill="{trim}"/>'
        out += f'<rect x="{px + 4}" y="816" width="36" height="58" fill="{poster}"/>'
        out += (f'<polygon points="{px + 22},826 {px + 26},836 {px + 36},836 {px + 28},842 {px + 31},852 '
                f'{px + 22},846 {px + 13},852 {px + 16},842 {px + 8},836 {px + 18},836" fill="{wall("#F2C14E", p)}"/>')
        out += f'<rect x="{px + 10}" y="858" width="24" height="4" fill="{wall("#F4F1E8", p)}"/>'
        out += f'<rect x="{px + 14}" y="865" width="16" height="3" fill="{wall("#F4F1E8", p)}"/>'
        if lit:
            out += f'<rect x="{px + 4}" y="816" width="36" height="58" fill="#F6E7B0" fill-opacity="0.18"/>'

    out += pumpkins(season, p, cx + 70)
    if is_christmas(p):
        # Lights along the top of the roof edge, clear of the name sign
        out += christmas_lights(scallops(hx - 4, hx + w + 4, top + 1, 5), p, start=w // 10)
    return out

# ---------- church ----------
def church_width(s):
    return 388 if s["style"] == "steeple" else 262

def church_draw(s, x, p, season):
    A, B, W2, R, Wn = colors(p)
    C = wall(s["color"], p)
    RED, GOLD, BLUE = "#B5523F", "#F6C46A", "#4A82A8"
    font, weight = s["font"], s["weight"]
    if s["style"] == "steeple":
        # A bell tower with a spire, and a nave with three stained glass windows
        ORIGIN = 56
        out = (f'<rect x="166" y="760" width="264" height="140" fill="{C}"/>'
               f'<polygon points="156,762 300,692 440,762" fill="{R}"/>'
               f'<rect x="70" y="690" width="100" height="210" fill="{C}"/>'
               + snow_ridge(season, p, (160, 759), (300, 689), (436, 759)) +
               f'<polygon points="62,692 120,590 178,692" fill="{R}"/>'
               + snow_ridge(season, p, (66, 689), (120, 594), (174, 689)))
        if s["cross"]:
            out += f'<rect x="116" y="556" width="8" height="38" fill="{R}"/><rect x="106" y="566" width="28" height="8" fill="{R}"/>'
        out += (arch(100, 708, 40, 56, R) +
                f'<g stroke="{C}" stroke-width="3"><line x1="104" y1="738" x2="136" y2="738"/><line x1="104" y1="750" x2="136" y2="750"/></g>'
                f'<circle cx="120" cy="790" r="13" fill="{GOLD}"/><circle cx="120" cy="790" r="6" fill="{RED}"/>'
                + arch(98, 826, 44, 74, R)
                + sign(196, 768, 204, 30, R, s["name"], font, weight, s.get("sign_size", 22), 790, 2))
        for wx in (196, 280, 364):
            out += (arch(wx, 806, 36, 66, BLUE) + f'<rect x="{wx+12}" y="826" width="12" height="46" fill="{RED}"/>'
                    f'<circle cx="{wx+18}" cy="822" r="7" fill="{GOLD}"/>'
                    f'<g stroke="{R}" stroke-width="2"><line x1="{wx}" y1="846" x2="{wx+36}" y2="846"/><line x1="{wx}" y1="860" x2="{wx+36}" y2="860"/></g>')
        out += f'<rect x="60" y="892" width="120" height="8" fill="{p["curb"]}"/>' + pumpkins(season, p, 160)
        if is_christmas(p):
            out += (christmas_lights([(156, 762), (300, 692), (440, 762)], p)
                    + christmas_lights([(62, 692), (120, 590), (178, 692)], p, start=2))
    else:
        # A stone church with a square bell tower and pointed windows
        ORIGIN = 502
        out = (f'<rect x="566" y="740" width="190" height="160" fill="{C}"/>'
               f'<polygon points="558,742 661,690 764,742" fill="{R}"/>' + snow_ridge(season, p, (562, 739), (661, 687), (760, 739)) +
               f'<rect x="508" y="640" width="64" height="260" fill="{C}"/>'
               f'<polygon points="502,642 540,596 578,642" fill="{R}"/>' + snow_ridge(season, p, (506, 639), (540, 599), (574, 639)))
        if s["cross"]:
            out += f'<rect x="537" y="570" width="6" height="30" fill="{R}"/><rect x="530" y="578" width="20" height="6" fill="{R}"/>'
        out += (f'<path d="M526,700 L526,676 L540,660 L554,676 L554,700 Z" fill="{R}"/>'
                f'<path d="M524,900 L524,846 L540,826 L556,846 L556,900 Z" fill="{R}"/>'
                + sign(600, 752, 122, 34, R, s["name"], font, weight, s.get("sign_size", 24), 778, 6))
        for wx in (590, 646, 702):
            out += (f'<path d="M{wx},874 L{wx},816 L{wx + 13},798 L{wx + 26},816 L{wx + 26},874 Z" fill="{BLUE}"/>'
                    f'<rect x="{wx + 11}" y="812" width="4" height="62" fill="{GOLD}"/><rect x="{wx}" y="842" width="26" height="3" fill="{R}"/>')
        if is_christmas(p):
            out += (christmas_lights([(558, 742), (661, 690), (764, 742)], p)
                    + christmas_lights([(502, 642), (540, 596), (578, 642)], p, start=2))
    return shift(out, x - ORIGIN)

# ---------- school ----------
def school_width(s):
    return s["width"] + 12

def school_draw(s, x, p, season):
    """A two-story school with a center entrance, the name over the door, and
    an optional cross or bell tower on top."""
    A, B, W2, R, Wn = colors(p)
    w = s["width"]
    x = x + 6
    color = wall(s["color"], p)
    white = wall("#F8FAFC", p)
    cx = x + w // 2
    ex0, ex1 = cx - 70, cx + 70
    gable_top = 636 if s["cross"] else 646
    out = (f'<rect x="{x}" y="700" width="{w}" height="200" fill="{color}"/>'
           f'<rect x="{x - 4}" y="700" width="{w + 8}" height="12" fill="{R}"/>' + snow_flat(season, p, x - 4, 700, w + 8))
    left = [x + 12 + i * 32 for i in range(max(1, (ex0 - x - 12) // 32))]
    right = [ex1 + 8 + i * 32 for i in range(max(1, (x + w - ex1 - 12) // 32))]
    for wx in left + right:
        for wy in (726, 784):
            out += f'<rect x="{wx}" y="{wy}" width="24" height="36" fill="{Wn}"/><rect x="{wx}" y="{wy + 17}" width="24" height="2" fill="{color}"/>'
    out += (f'<rect x="{ex0}" y="672" width="140" height="228" fill="{white}"/>'
            f'<polygon points="{ex0 - 6},672 {cx},{gable_top} {ex1 + 6},672" fill="{R}"/>'
            + snow_ridge(season, p, (ex0 - 4, 669), (cx, gable_top - 3), (ex1 + 4, 669))
            + sign(ex0 + 8, 690, 124, 30, R, s["name"], s["font"], s["weight"], s.get("sign_size", 15), 711, 1) +
            f'<rect x="{ex0 + 26}" y="734" width="36" height="40" fill="{Wn}"/><rect x="{ex1 - 62}" y="734" width="36" height="40" fill="{Wn}"/>'
            + arch(cx - 28, 820, 56, 80, R) + f'<rect x="{cx - 1}" y="836" width="2" height="64" fill="{color}"/>'
            f'<rect x="{ex0 - 6}" y="892" width="152" height="8" fill="{p["curb"]}"/>')
    if s["cross"]:
        out += f'<rect x="{cx - 3}" y="602" width="6" height="36" fill="{R}"/><rect x="{cx - 11}" y="612" width="22" height="6" fill="{R}"/>'
    if s["bell_tower"]:
        out += (f'<rect x="{cx - 14}" y="620" width="28" height="30" fill="{white}"/>'
                f'<path d="M{cx - 8},650 L{cx - 8},634 A8,8 0 0 1 {cx + 8},634 L{cx + 8},650 Z" fill="{R}"/>'
                f'<polygon points="{cx - 18},622 {cx},600 {cx + 18},622" fill="{R}"/>' + snow_ridge(season, p, (cx - 16, 620), (cx, 603), (cx + 16, 620)))
    if is_christmas(p):
        # Lights under the roof edge on each side of the entrance, and along
        # the gable over the entrance
        out += (christmas_lights(scallops(x - 2, ex0, 712, 5), p)
                + christmas_lights(scallops(ex1, x + w + 2, 712, 5), p, start=3)
                + christmas_lights([(ex0 - 6, 672), (cx, gable_top), (ex1 + 6, 672)], p, start=1))
    return out

# ---------- columned hall ----------
def hall_width(s):
    return 500 if s["clock"] else 410

def clock_face(cx, cy, cr, p, R, time):
    hh, mm = (int(v) for v in time.split(":"))
    out = f'<circle cx="{cx}" cy="{cy}" r="{cr}" fill="{p["clockFace"]}" stroke="{R}" stroke-width="3"/>'
    for i in range(12):
        a = math.radians(i * 30)
        r1 = cr - (7 if i % 3 == 0 else 5)
        out += (f'<line x1="{cx + r1 * math.sin(a):.1f}" y1="{cy - r1 * math.cos(a):.1f}" '
                f'x2="{cx + (cr - 3) * math.sin(a):.1f}" y2="{cy - (cr - 3) * math.cos(a):.1f}" stroke="{R}" stroke-width="2"/>')
    for deg, length, width in ((((hh % 12) + mm / 60) * 30, 14, 4), (mm * 6, 21, 3)):
        a = math.radians(deg)
        out += (f'<line x1="{cx}" y1="{cy}" x2="{cx + length * math.sin(a):.1f}" y2="{cy - length * math.cos(a):.1f}" '
                f'stroke="{R}" stroke-width="{width}" stroke-linecap="round"/>')
    return out + f'<circle cx="{cx}" cy="{cy}" r="3" fill="{R}"/>'

def hall_draw(s, x, p, season):
    """A stone building with columns, steps, and the name across the top, like a
    library or a courthouse. With clock on, it has a clock tower."""
    A, B, W2, R, Wn = colors(p)
    font, weight = s["font"], s["weight"]
    fill = s.get("letter_color") or R
    outline = s.get("letter_outline")
    if s["clock"]:
        ORIGIN = 1250
        out = (f'<rect x="1456" y="600" width="88" height="112" fill="{A}"/>'
               f'<rect x="1448" y="592" width="104" height="10" fill="{W2}"/>'
               f'<rect x="1470" y="574" width="60" height="18" fill="{A}"/>'
               + arch(1478, 578, 12, 14, R) + arch(1494, 578, 12, 14, R) + arch(1510, 578, 12, 14, R) +
               f'<polygon points="1462,575 1500,552 1538,575" fill="{R}"/>'
               + snow_ridge(season, p, (1466, 572), (1500, 555), (1534, 572)) + snow_flat(season, p, 1448, 592, 104)
               + clock_face(1500, 636, 28, p, R, s["clock_time"]) +
               f'<rect x="1250" y="888" width="500" height="12" fill="{p["curb"]}"/><rect x="1262" y="876" width="476" height="12" fill="{W2}"/>'
               f'<rect x="1280" y="730" width="440" height="146" fill="{A}"/>'
               f'<polygon points="1262,712 1500,672 1738,712" fill="{B}"/>'
               f'<polygon points="1300,706 1500,680 1700,706" fill="none" stroke="{W2}" stroke-width="4"/>'
               + snow_ridge(season, p, (1266, 709), (1456, 678)) + snow_ridge(season, p, (1544, 678), (1734, 709)) +
               f'<rect x="1270" y="708" width="460" height="24" fill="{W2}"/>')
        size = fit_size(s["name"], font, weight, s.get("sign_size", 18), 440, 2)
        out += text(s["name"], font, weight, size, 1500, 720 + size * 0.36, fill, 2, outline, 2 if outline else 0)
        for cx in (1320, 1392, 1464, 1536, 1608, 1680):
            out += (f'<rect x="{cx-11}" y="740" width="22" height="136" fill="{B}"/>'
                    f'<rect x="{cx-15}" y="732" width="30" height="8" fill="{W2}"/><rect x="{cx-15}" y="868" width="30" height="8" fill="{W2}"/>')
        for wx in (1356, 1428, 1572, 1644):
            out += arch(wx - 15, 760, 30, 80, Wn)
        out += arch(1478, 796, 44, 80, R) + pumpkins(season, p, 1540)
        if is_christmas(p):
            out += (hall_garland([1320, 1392, 1464, 1536, 1608, 1680], 744, p)
                    + christmas_lights([(1262, 712), (1456, 680)], p) + christmas_lights([(1544, 680), (1738, 712)], p, start=2)
                    + christmas_lights([(1448, 602), (1552, 602)], p, start=4))
    else:
        ORIGIN = 1490
        out = (f'<rect x="1490" y="888" width="410" height="12" fill="{p["curb"]}"/><rect x="1500" y="876" width="390" height="12" fill="{W2}"/>'
               f'<rect x="1514" y="744" width="362" height="132" fill="{A}"/>'
               f'<polygon points="1498,728 1695,684 1892,728" fill="{B}"/>'
               f'<polygon points="1530,722 1695,692 1860,722" fill="none" stroke="{W2}" stroke-width="4"/>'
               + snow_ridge(season, p, (1502, 725), (1695, 687), (1888, 725)) +
               f'<rect x="1504" y="724" width="382" height="26" fill="{W2}"/>')
        size = fit_size(s["name"], font, weight, s.get("sign_size", 21), 360, 2)
        out += text(s["name"], font, weight, size, 1695, 737 + size * 0.36, fill, 2, outline, 2 if outline else 0)
        for cx in (1546, 1608, 1670, 1720, 1782, 1844):
            out += (f'<rect x="{cx - 10}" y="756" width="20" height="120" fill="{B}"/>'
                    f'<rect x="{cx - 14}" y="750" width="28" height="7" fill="{W2}"/><rect x="{cx - 14}" y="869" width="28" height="7" fill="{W2}"/>')
        for wx in (1577, 1639, 1751, 1813):
            out += arch(wx - 13, 776, 26, 74, Wn)
        out += arch(1676, 806, 38, 70, R) + pumpkins(season, p, 1630, 876)
        if is_christmas(p):
            out += (hall_garland([1546, 1608, 1670, 1720, 1782, 1844], 758, p)
                    + christmas_lights([(1498, 728), (1695, 684), (1892, 728)], p))
    return shift(out, x - ORIGIN)

def hall_garland(columns, y, p):
    """Garland in swags between the tops of the columns, with a bow on each
    column."""
    out = ""
    for a, b in zip(columns, columns[1:]):
        out += garland(swags(a, b, y, 10, 1), p, 6)
    return out + "".join(bow(cx, y, p, 0.8) for cx in columns)

# ---------- gas station ----------
GAS_ORIGIN = 448
GAS_PARKING = 780   # Center of the parking space under the canopy, in the original drawing

def gas_width(s):
    return 736

def gas_parking(x):
    """The center x of the parking space for a gas station whose left edge is at x."""
    return x - GAS_ORIGIN + GAS_PARKING

def gas_draw(s, x, p, season):
    """A price sign, a canopy over one pump, and a small store. The parked car
    is added by components/scene/cars.brs, at the position from gas_parking()."""
    A, B, W2, R, Wn = colors(p)
    price = "$" + s["price"]
    priceW = text_width(price, "oswald", 500, 22, 1)
    nineW = text_width("9", "oswald", 500, 11)
    priceX = 484 - (priceW + 2 + nineW) / 2
    out = (f'<rect x="480" y="746" width="8" height="154" fill="{W2}"/>'
           f'<rect x="448" y="690" width="72" height="62" rx="4" fill="{R}"/>'
           + text("GAS", "oswald", 700, 20, 484, 714, ACCENT, 2)
           + text(price, "oswald", 500, 22, priceX + priceW / 2, 742, WHITE, 1)
           + text("9", "oswald", 500, 11, priceX + priceW + 2 + nineW / 2, 731, WHITE) +
           f'<rect x="556" y="772" width="12" height="128" fill="{W2}"/><rect x="912" y="772" width="12" height="128" fill="{W2}"/>'
           f'<rect x="520" y="740" width="440" height="34" fill="{R}"/><rect x="520" y="766" width="440" height="8" fill="{ACCENT}"/>'
           + snow_flat(season, p, 520, 740, 440) + snow_flat(season, p, 448, 690, 72))
    size = fit_size(s["canopy_name"], "oswald", 600, 22, 400, 5)
    out += (text(s["canopy_name"], "oswald", 600, size, 740, 762, WHITE, 5) +
            f'<rect x="578" y="886" width="62" height="14" fill="{p["curb"]}"/>'
            f'<rect x="588" y="812" width="40" height="76" fill="{B}"/><rect x="588" y="812" width="40" height="10" fill="{ACCENT}"/>'
            f'<rect x="594" y="828" width="28" height="18" fill="{Wn}"/>'
            f'<path d="M628,836 Q646,840 642,870" stroke="{DARK}" stroke-width="4" fill="none"/>'
            f'<rect x="980" y="770" width="200" height="130" fill="{wall(s["color"], p)}"/><rect x="976" y="770" width="208" height="14" fill="{R}"/>'
            + snow_flat(season, p, 976, 770, 208)
            + sign(1006, 792, 148, 36, s.get("store_sign_color", ACCENT), s["store_name"], s["font"], s["weight"], 22, 818, 2) +
            f'<rect x="996" y="842" width="96" height="50" fill="{Wn}"/><rect x="1110" y="836" width="46" height="64" fill="{R}"/>')
    if is_christmas(p):
        out += (christmas_lights(scallops(520, 960, 774, 6), p)
                + christmas_lights(scallops(976, 1184, 771, 5), p, start=2))
    return shift(out, x - GAS_ORIGIN)

# ---------- drive-through restaurant ----------
def drive_width(s):
    return 322

def drive_draw(s, x, p, season):
    """A restaurant with a colored roof that has the name on it, big windows,
    and a drive-through window with a sign."""
    A, B, W2, R, Wn = colors(p)
    ORIGIN = 776
    RED = s.get("roof_color", "#D62E3C")
    CW = wall(s["color"], p)
    size = fit_size(s["name"], s["font"], s["weight"], s.get("sign_size", 34), 230)
    out = (f'<rect x="784" y="752" width="256" height="148" fill="{CW}"/>'
           f'<polygon points="776,754 1048,754 1032,708 792,708" fill="{RED}"/>' + snow_flat(season, p, 792, 708, 240)
           + text(s["name"], s["font"], s["weight"], size, 912, 731 + size * 0.38, s.get("sign_text_color", WHITE)) +
           f'<rect x="800" y="790" width="70" height="80" fill="{Wn}"/><rect x="882" y="790" width="70" height="80" fill="{Wn}"/>'
           f'<rect x="834" y="790" width="2" height="80" fill="{CW}"/><rect x="916" y="790" width="2" height="80" fill="{CW}"/>'
           f'<rect x="964" y="830" width="34" height="70" fill="{R}"/>'
           f'<rect x="1006" y="806" width="28" height="40" fill="{Wn}"/><rect x="1002" y="798" width="36" height="8" fill="{RED}"/>'
           + snow_flat(season, p, 1002, 798, 36) +
           f'<rect x="1054" y="770" width="4" height="130" fill="{R}"/><polygon points="1046,766 1094,766 1094,786 1046,786" fill="{RED}"/>'
           + text("DRIVE THRU", "oswald", 600, 9, 1070, 780, WHITE, 0.5))
    if is_christmas(p):
        out += christmas_lights(scallops(778, 1046, 754, 6), p, start=1)
    return shift(out, x - ORIGIN)

# ---------- tree ----------
def tree_width(s):
    return 80

TREE_SIZES = [(56, 30), (46, 25), (62, 34)]   # Trunk height and top radius

def tree_draw(s, x, p, season):
    h, r = TREE_SIZES[s.get("size", 0) % len(TREE_SIZES)]
    return round_tree(x + 40, 900, h, r, p, season)

# ---------- radio station ----------
RUST = "#9C4A3A"

def lattice_tower(cx, base, top, base_w, top_w, color, p, levels=5, legs=3, light=True):
    """A steel lattice tower, narrower at the top, with cross bracing and a red
    light on top that is lit at dusk and night. With light off, only the dark
    lamp is drawn; a separate blinking light goes on top of it."""
    out = f'<g stroke="{color}" stroke-linecap="round" fill="none">'
    ys = [base + (top - base) * i / levels for i in range(levels + 1)]
    half = [base_w / 2 + (top_w / 2 - base_w / 2) * i / levels for i in range(levels + 1)]
    out += (f'<line x1="{cx - half[0]:.1f}" y1="{base}" x2="{cx - half[-1]:.1f}" y2="{top}" stroke-width="{legs}"/>'
            f'<line x1="{cx + half[0]:.1f}" y1="{base}" x2="{cx + half[-1]:.1f}" y2="{top}" stroke-width="{legs}"/>')
    for i in range(levels):
        y0, y1, h0, h1 = ys[i], ys[i + 1], half[i], half[i + 1]
        out += (f'<line x1="{cx - h1:.1f}" y1="{y1:.1f}" x2="{cx + h1:.1f}" y2="{y1:.1f}" stroke-width="1.6"/>'
                f'<line x1="{cx - h0:.1f}" y1="{y0:.1f}" x2="{cx + h1:.1f}" y2="{y1:.1f}" stroke-width="1.2"/>'
                f'<line x1="{cx + h0:.1f}" y1="{y0:.1f}" x2="{cx - h1:.1f}" y2="{y1:.1f}" stroke-width="1.2"/>')
    out += f'</g><line x1="{cx}" y1="{top}" x2="{cx}" y2="{top - 10}" stroke="{color}" stroke-width="2"/>'
    if not light:
        out += f'<circle cx="{cx}" cy="{top - 11}" r="2.4" fill="#5B2A22"/>'
    elif is_dark(p):
        out += (f'<circle cx="{cx}" cy="{top - 11}" r="7" fill="#E74C3C" fill-opacity="0.3"/>'
                f'<circle cx="{cx}" cy="{top - 11}" r="2.6" fill="#E74C3C"/>')
    else:
        out += f'<circle cx="{cx}" cy="{top - 11}" r="2" fill="#C0392B"/>'
    return out

def antenna(x, base, height, color):
    """A thin mast with two cross arms."""
    top = base - height
    return (f'<g stroke="{color}" stroke-width="1.6" stroke-linecap="round">'
            f'<line x1="{x}" y1="{base}" x2="{x}" y2="{top}"/>'
            f'<line x1="{x - 9}" y1="{top + 6}" x2="{x + 9}" y2="{top + 6}"/>'
            f'<line x1="{x - 6}" y1="{top + 14}" x2="{x + 6}" y2="{top + 14}"/></g>')

def radio_width(s):
    return 480

def call_letters(s, cx, base, size, p):
    """The call letters in slanted red letters with a black outline and a drop
    shadow. Like the WSQK logo, the first Q is drawn as an O with a lightning
    bolt for its tail."""
    name, font = s["name"], s["font"]
    fill, shade = s["letter_color"], DARK
    label = name.replace("Q", "O", 1)
    body = (text(label, font, 400, size, cx + 3, base + 3, shade, 1)
            + text(label, font, 400, size, cx, base, fill, 1, shade, 1.2))
    if "Q" in name:
        total = text_width(label, font, 400, size, 1)
        i = name.index("Q")
        qx = cx - total / 2 + text_width(label[:i], font, 400, size, 1) + (1 if i else 0)
        qw = text_width("O", font, 400, size)
        # The bolt starts inside the bottom of the O and ends in a point below
        # the line, to the right of the letter's center
        pts = [(0.42, -0.2), (0.8, -0.2), (0.66, 0.06), (0.88, 0.06), (0.52, 0.44), (0.6, 0.17), (0.38, 0.17)]
        poly = " ".join(f"{qx + qw * a:.1f},{base + size * b:.1f}" for a, b in pts)
        body = (f'<polygon points="{poly}" fill="{shade}" transform="translate(3,3)"/>' + body
                + f'<polygon points="{poly}" fill="{fill}" stroke="{shade}" stroke-width="1.4" stroke-linejoin="round"/>')
    return skewed(body, base)

# The tall tower behind the radio station, in a TOWER_W x TOWER_H box with its
# center at x=150 and its ground at y=TOWER_GROUND. The station covers its base.
TOWER_W, TOWER_H, TOWER_GROUND = 300, 600, 595

TOWER_LIGHT_Y = 29   # The y of the tower's light in its box
TOWER_BASE_W = 170   # The distance between the tower's legs at the ground

def tower_svg(p, light=True):
    return lattice_tower(150, TOWER_GROUND, 40, TOWER_BASE_W, 16, wall(RUST, p), p, 10, 3, light)

def radio_draw(s, x, p, season):
    """A radio station like a 1940s brick broadcast building: a rounded center
    with the call letters across the top and a wall of windows, a low wing with
    a door on each side, and antennas, with its ground at y=900. It stands on
    the hill beside the river; radio_scene() in scenery.py places it there, at
    a smaller size, with tower_svg() behind it."""
    A, B, W2, R, Wn = colors(p)
    brick = wall(s["color"], p)
    line = wall("#B8AC98", p)
    out = antenna(x + 46, 770, 46, line) + antenna(x + 434, 770, 52, line)
    # Wings, each with a recessed glass door and steps
    for wx in (x, x + 380):
        out += (f'<rect x="{wx}" y="770" width="100" height="130" fill="{brick}"/>'
                f'<rect x="{wx - 2}" y="766" width="104" height="7" fill="{line}"/>'
                + snow_flat(season, p, wx - 2, 766, 104) +
                f'<rect x="{wx + 22}" y="800" width="56" height="92" fill="{R}"/>'
                f'<rect x="{wx + 27}" y="806" width="21" height="86" fill="{Wn}"/><rect x="{wx + 52}" y="806" width="21" height="86" fill="{Wn}"/>'
                f'<rect x="{wx + 16}" y="892" width="68" height="8" fill="{p["curb"]}"/>')
    # The rounded center, shaded at both ends so it looks curved
    out += f'<rect x="{x + 90}" y="692" width="300" height="208" fill="{brick}"/>'
    for i, a in enumerate((0.16, 0.1, 0.05)):
        out += (f'<rect x="{x + 90 + i * 10}" y="692" width="10" height="208" fill="#000" fill-opacity="{a}"/>'
                f'<rect x="{x + 380 - i * 10}" y="692" width="10" height="208" fill="#000" fill-opacity="{a}"/>')
    out += (f'<rect x="{x + 86}" y="686" width="308" height="9" rx="4" fill="{line}"/>'
            + snow_flat(season, p, x + 86, 686, 308))
    # Brick lines
    out += f'<g stroke="{line}" stroke-width="1" stroke-opacity="0.45">'
    for y in range(704, 900, 9):
        out += f'<line x1="{x + 90}" y1="{y}" x2="{x + 390}" y2="{y}"/>'
        if y > 776:
            out += f'<line x1="{x}" y1="{y}" x2="{x + 22}" y2="{y}"/><line x1="{x + 78}" y1="{y}" x2="{x + 90}" y2="{y}"/>'
            out += f'<line x1="{x + 390}" y1="{y}" x2="{x + 402}" y2="{y}"/><line x1="{x + 458}" y1="{y}" x2="{x + 480}" y2="{y}"/>'
    out += '</g>'
    # The wall of windows
    out += f'<rect x="{x + 128}" y="798" width="224" height="72" fill="{R}"/>'
    for col in range(7):
        for row in range(3):
            out += f'<rect x="{x + 131 + col * 31.4:.1f}" y="{801 + row * 22.6:.1f}" width="28.6" height="20" fill="{Wn}"/>'
    out += f'<rect x="{x + 116}" y="870" width="248" height="30" fill="{wall("#CFC5B4", p)}"/>'
    # The sign: call letters, the power on each side, and a line below
    room = 220
    if s.get("power"):
        room = 170
        out += (text(s["power"], "oswald", 600, 13, x + 128, 757, R, 1)
                + text("WATTS", "oswald", 600, 13, x + 352, 757, R, 2))
    size = fit_size(s["name"], s["font"], 400, s.get("sign_size", 46), room, 1)
    out += call_letters(s, x + 240, 758, size, p)
    if s.get("small_line"):
        tsize = fit_size(s["small_line"], "kaushan", 400, 15, 200)
        out += text(s["small_line"], "kaushan", 400, tsize, x + 240, 793, R)
    return out + pumpkins(season, p, x + 104, 900)

# ---------- gazebo ----------
GAZEBO_SCALE = 0.8   # The gazebo is drawn smaller than its first design

def gazebo_width(s):
    return round((262 + (150 if s.get("name") else 0)) * GAZEBO_SCALE)

def gazebo_building(s, x, p, season):
    k = GAZEBO_SCALE
    return f'<g transform="translate({x},{900 - 900 * k:.1f}) scale({k})">' + gazebo_draw(s, 0, p, season) + '</g>'

def town_sign(s, x, p, season):
    """A sign in a white frame with lattice below it, like a town welcome sign."""
    white = wall(WHITE, p)
    board = s.get("sign_color", "#2F5F9E")
    out = (f'<rect x="{x + 6}" y="762" width="9" height="138" fill="{white}"/><rect x="{x + 125}" y="762" width="9" height="138" fill="{white}"/>'
           f'<circle cx="{x + 10.5}" cy="758" r="6" fill="{white}"/><circle cx="{x + 129.5}" cy="758" r="6" fill="{white}"/>'
           f'<rect x="{x + 2}" y="768" width="136" height="66" fill="{white}"/><rect x="{x + 7}" y="773" width="126" height="56" fill="{board}"/>'
           + snow_flat(season, p, x + 2, 768, 136))
    size = fit_size(s["name"], s["font"], s["weight"], 19, 114, 1)
    out += text(s["name"], s["font"], s["weight"], size, x + 70, 800, WHITE, 1)
    if s.get("small_line"):
        small = fit_size(s["small_line"], s["font"], 600, 10, 110, 1.5)
        out += (f'<line x1="{x + 20}" y1="807" x2="{x + 120}" y2="807" stroke="{WHITE}" stroke-width="0.8"/>'
                + text(s["small_line"], s["font"], 600, small, x + 70, 821, WHITE, 1.5))
    # Lattice under the sign
    out += f'<g stroke="{white}" stroke-width="2"><rect x="{x + 15}" y="840" width="110" height="46" fill="none"/>'
    for i in range(-4, 12):
        x0 = x + 15 + i * 12
        out += f'<line x1="{x0}" y1="886" x2="{x0 + 46}" y2="840"/><line x1="{x0}" y1="840" x2="{x0 + 46}" y2="886"/>'
    out += '</g>'
    return (f'<defs><clipPath id="lattice{x}"><rect x="{x + 15}" y="840" width="110" height="46"/></clipPath></defs>'
            + out.replace('<g stroke="', f'<g clip-path="url(#lattice{x})" stroke="', 1)
            + f'<rect x="{x + 15}" y="840" width="110" height="46" fill="none" stroke="{white}" stroke-width="2"/>'
            + pumpkins(season, p, x + 50) + sign_christmas(x, p))

def gazebo_draw(s, x, p, season):
    """An eight-sided gazebo on a brick base, with a shingled roof, a small
    cupola on top, white posts and railings, and front steps, drawn with its
    ground at y=900. It is decorated for each season. With a name, a town sign
    stands to its left. It is drawn full size here; gazebo_building() makes
    it smaller."""
    A, B, W2, R, Wn = colors(p)
    out = ""
    if s.get("name"):
        out += town_sign(s, x, p, season)
        x += 150
    white = wall(WHITE, p)
    roof = wall("#5E5850", p)
    brick = wall(s["color"], p)
    # The inside is open, so the scenery behind shows between the posts.
    # Back posts:
    for cx in (52, 210):
        out += f'<rect x="{x + cx - 3}" y="764" width="6" height="92" fill="{wall("#D9E2EA", p)}"/>'
    # Brick base and front steps
    out += (f'<rect x="{x + 10}" y="862" width="242" height="38" fill="{brick}"/>'
            f'<g stroke="{wall("#7E3F2F", p)}" stroke-width="1" stroke-opacity="0.6">'
            + "".join(f'<line x1="{x + 10}" y1="{y}" x2="{x + 252}" y2="{y}"/>' for y in (871, 880, 889)) + '</g>'
            f'<rect x="{x + 6}" y="856" width="250" height="8" fill="{white}"/>')
    for i, (w, y) in enumerate(((64, 862), (74, 874), (84, 886))):
        out += f'<rect x="{x + 131 - w / 2}" y="{y}" width="{w}" height="{900 - y}" fill="{W2}"/><rect x="{x + 131 - w / 2}" y="{y}" width="{w}" height="2" fill="{white}"/>'
    out += (f'<g stroke="{white}" stroke-width="3" stroke-linecap="round">'
            f'<line x1="{x + 97}" y1="832" x2="{x + 87}" y2="896"/><line x1="{x + 165}" y1="832" x2="{x + 175}" y2="896"/></g>')
    # Railings on each side of the steps
    for x0, x1 in ((x + 24, x + 97), (x + 165, x + 238)):
        out += f'<rect x="{x0}" y="828" width="{x1 - x0}" height="4" fill="{white}"/><rect x="{x0}" y="850" width="{x1 - x0}" height="3" fill="{white}"/>'
        out += "".join(f'<rect x="{bx}" y="832" width="2" height="18" fill="{white}"/>' for bx in range(x0 + 4, x1, 7))
    # Front posts
    posts = (22, 97, 165, 240)
    for cx in posts:
        out += f'<rect x="{x + cx - 4}" y="760" width="8" height="98" fill="{white}"/>'
    # Eave, roof, and cupola
    out += (f'<rect x="{x + 2}" y="748" width="258" height="14" fill="{white}"/>'
            + "".join(f'<path d="M{x + 6 + i * 25},762 Q{x + 18.5 + i * 25},770 {x + 31 + i * 25},762" fill="none" stroke="{white}" stroke-width="2"/>' for i in range(10)) +
            f'<polygon points="{x - 8},750 {x + 270},750 {x + 196},698 {x + 66},698" fill="{roof}"/>'
            f'<g stroke="#000" stroke-opacity="0.12" stroke-width="1.2">'
            + "".join(f'<line x1="{x - 8 + (750 - y) * 74 / 52:.1f}" y1="{y}" x2="{x + 270 - (750 - y) * 74 / 52:.1f}" y2="{y}"/>' for y in range(742, 700, -8)) + '</g>'
            f'<rect x="{x + 104}" y="672" width="54" height="28" fill="{white}"/>'
            + "".join(f'<rect x="{x + 110 + i * 15}" y="678" width="10" height="14" fill="{R}"/>' for i in range(3)) +
            f'<polygon points="{x + 96},674 {x + 166},674 {x + 150},658 {x + 112},658" fill="{roof}"/>'
            f'<rect x="{x + 112}" y="654" width="38" height="5" fill="{white}"/>'
            + snow_ridge(season, p, (x - 6, 747), (x + 66, 696), (x + 196, 696), (x + 268, 747))
            + snow_ridge(season, p, (x + 98, 671), (x + 112, 656), (x + 150, 656), (x + 164, 671)))
    # Decorations for each season. In December, the Christmas decorations
    # take the place of the others. At the end of fall (latefall) it has none.
    if is_christmas(p):
        out += gazebo_christmas(x, p, posts)
    elif season == "latefall":
        pass
    elif season == "fall":
        for a, b in zip(posts, posts[1:]):
            if a == 97:
                continue
            out += (f'<path d="M{x + a},768 Q{x + (a + b) / 2},790 {x + b},768" fill="none" stroke="#C8662E" stroke-width="5" stroke-dasharray="4 3"/>'
                    f'<path d="M{x + a},770 Q{x + (a + b) / 2},792 {x + b},770" fill="none" stroke="#B5523F" stroke-width="3" stroke-dasharray="3 5"/>')
        for cx in posts:
            out += f'<path d="M{x + cx},856 L{x + cx - 6},800 M{x + cx},856 L{x + cx + 6},804 M{x + cx},856 L{x + cx},796" stroke="#C9A55B" stroke-width="2.5"/>'
        out += (f'<rect x="{x + 18}" y="884" width="40" height="16" rx="3" fill="#D9B45B"/><rect x="{x + 204}" y="884" width="40" height="16" rx="3" fill="#D9B45B"/>'
                + pumpkins(season, p, x + 30, 884) + pumpkins(season, p, x + 186) + pumpkins(season, p, x + 222, 884))
    elif season == "winter":
        for cx in posts:
            out += (f'<circle cx="{x + cx}" cy="790" r="9" fill="none" stroke="#2F5D3A" stroke-width="5"/>'
                    f'<path d="M{x + cx - 4},799 L{x + cx},795 L{x + cx + 4},799" stroke="#C0392B" stroke-width="2.5" fill="none"/>')
    else:
        flowers = ["#F2B8C6", "#F6C46A", "#E8703F"] if season == "spring" else ["#E86A92", "#F8FAFC", "#B5523F"]
        for cx in (60, 131, 202):
            out += (f'<line x1="{x + cx}" y1="762" x2="{x + cx}" y2="774" stroke="{R}" stroke-width="1"/>'
                    f'<path d="M{x + cx - 8},774 Q{x + cx},786 {x + cx + 8},774 Z" fill="#6B4A3A"/>'
                    f'<circle cx="{x + cx}" cy="776" r="7" fill="#5E8B6B"/>'
                    + "".join(f'<circle cx="{x + cx + dx}" cy="{774 + dy}" r="2.4" fill="{c}"/>' for (dx, dy), c in zip(((-4, 0), (3, -2), (0, 4), (5, 3)), flowers * 2)))
    return out + gazebo_lights(x, p, posts)

def gazebo_christmas(x, p, posts):
    """Garland in swags along the eave with a bow at each front post, garland
    along the top of the railings, and a wreath on each front post."""
    out = ""
    for a, b in zip(posts, posts[1:]):
        out += garland(swags(x + a, x + b, 760, 9, 1), p)
    for x0, x1 in ((x + 24, x + 97), (x + 165, x + 238)):
        out += garland([(x0, 829), (x1, 829)], p, 6)
    for cx in posts:
        out += wreath(x + cx, 800, 9, p) + bow(x + cx, 760, p)
    return out

def sign_christmas(x, p):
    """Garland along the top of the town sign, with a bow in the middle."""
    if not is_christmas(p):
        return ""
    return garland(swags(x + 4, x + 136, 768, 5, 2), p, 6) + bow(x + 70, 772, p)

def gazebo_lights(x, p, posts):
    """Strings of bulbs hung between the posts under the roof, and a lantern
    hanging in the middle. They are lit at dusk and night."""
    lit = is_dark(p)
    wire = wall("#5B6770", p)
    bulb = "#F6E7B0" if lit else wall("#D9E2EA", p)
    out = ""
    for a, b in zip(posts, posts[1:]):
        x0, x1, sag = x + a + 4, x + b - 4, 20
        out += f'<path d="M{x0},766 Q{(x0 + x1) / 2},{766 + sag * 2} {x1},766" fill="none" stroke="{wire}" stroke-width="1"/>'
        for i in range(1, 8):
            t = i / 8
            bx = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * (x0 + x1) / 2 + t ** 2 * x1
            by = 766 + 2 * (1 - t) * t * sag * 2 + 2.5
            if lit:
                out += f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="5" fill="#F6E7B0" fill-opacity="0.3"/>'
            out += f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="2.2" fill="{bulb}"/>'
    # The lantern, on a chain from the middle of the ceiling
    cx = x + 131
    glass = "#F6C46A" if lit else p["window"]
    out += (f'<line x1="{cx}" y1="762" x2="{cx}" y2="778" stroke="{wire}" stroke-width="1.5"/>'
            + (f'<circle cx="{cx}" cy="788" r="16" fill="#F6E7B0" fill-opacity="0.25"/>' if lit else "") +
            f'<polygon points="{cx - 6},780 {cx + 6},780 {cx + 4},777 {cx - 4},777" fill="{p["roof"]}"/>'
            f'<rect x="{cx - 5}" y="780" width="10" height="14" fill="{glass}"/>'
            f'<rect x="{cx - 5}" y="780" width="10" height="14" fill="none" stroke="{p["roof"]}" stroke-width="1.5"/>'
            f'<line x1="{cx}" y1="780" x2="{cx}" y2="794" stroke="{p["roof"]}" stroke-width="1"/>'
            f'<rect x="{cx - 6}" y="794" width="12" height="3" fill="{p["roof"]}"/>')
    return out

# ---------- bike rack ----------
BIKE_COLORS = ["#C0392B", "#2E86C1", "#F2B33D", "#27AE60", "#8E44AD"]

BIKE_SCALE = 1.25   # Bikes on the sidewalk are 75 pixels long

def rack_width(s):
    return 176

def rack_draw(s, x, p, season):
    """A bike rack on the sidewalk. The rack stands in front of the street
    drawing, so this draws nothing; sidewalk_racks() draws it. The three bikes
    in it are not part of the town image (see rack_bikes())."""
    return ""

def rack_metal(x, p):
    metal = wall("#9CA6B1", p)
    return "".join(f'<path d="M{x + 22 + i * 48},924 L{x + 22 + i * 48},893 A14,14 0 0 1 {x + 50 + i * 48},893 L{x + 50 + i * 48},924" fill="none" stroke="{metal}" stroke-width="3.5"/>' for i in range(3))

# The three bikes in a bike rack are a separate image, so the screensaver can
# hide them while it rains or snows, and in winter. BIKE_BOX is the image: its left edge
# relative to the left edge of the rack, its top, its width, and its height.
BIKE_BOX = (-4, 860, 184, 70)

def rack_bikes(x, start=0):
    """The three bikes in the bike rack whose left edge is at x. start picks
    the first color in BIKE_COLORS."""
    return "".join(bicycle(x + i * 48, 926, BIKE_SCALE, BIKE_COLORS[(start + i) % len(BIKE_COLORS)], left=i % 2 == 1) for i in range(3))

def rack_spots(sections):
    """Every bike rack in the town, as (x of its left edge in townStrip
    coordinates, first color). Each rack starts three colors after the one
    before it."""
    out = []
    for i, section in enumerate(sections):
        for b, x in section:
            if b["type"] == "bike_rack":
                out.append((i * 1920 + x, len(out) * 3))
    return out

# Old-fashioned street lights at the front of the sidewalk, about 480 pixels
# apart (480 divides 1920, so the spacing stays about the same across section
# edges). The lamps are not part of the town images: they are separate
# posters that components/scene/sidewalk.brs adds to townStrip after the animals, so the
# animals walk behind them. lamp_spots() moves a lamp to the side when it
# would cover a house number.
LAMP_X = [240, 720, 1200, 1680]
LAMP_BOX = (-36, 772, 72, 168)   # The lamp image: left and top relative to the post, width, height
LAMP_CLEAR = 18                  # Smallest space between a lamp's center and a house number plaque
LAMP_MOVE = 200                  # Farthest a lamp moves from its place in LAMP_X
LANTERN_TOP, LANTERN_HALF = 782, 13   # The top of a lamp's lantern, and half its width

def house_plaque(s, x):
    """The left and right x of a house's number plaque, for a house whose left
    edge is at x (see house_draw())."""
    doorX = x + 8 + s["width"] // 2 - 20
    return doorX - 2, doorX + 42

def lamp_spots(section):
    """The x of each street lamp in one town section. A lamp that would cover a
    house number plaque moves left or right, by the smallest distance, until
    it is clear of every plaque."""
    blocked = [(l - LAMP_CLEAR, r + LAMP_CLEAR) for b, x in section if b["type"] == "house"
               for l, r in [house_plaque(b, x)]]
    out = []
    for home in LAMP_X:
        for d in range(0, LAMP_MOVE + 1, 2):
            spot = next((x for x in (home - d, home + d) if 40 <= x <= 1880
                         and not any(l < x < r for l, r in blocked)), None)
            if spot is not None:
                out.append(spot)
                break
        else:
            out.append(home)
    return out

def pet_windows(section, lamps):
    """The windows where the animals sit in bad weather and winter: a list for each house in
    one town section, with the top left corner of each of its windows. lamps
    is the x of each street lamp in the section. A window behind the lantern
    of a lamp is left out, so the lamp does not cover an animal."""
    w, h = HOUSE_WINDOW
    return [[(wx, wy) for wx, wy in house_windows(b, x)
             if wy + h <= LANTERN_TOP or all(abs(wx + w / 2 - l) > w / 2 + LANTERN_HALF for l in lamps)]
            for b, x in section if b["type"] == "house"]

def street_lamp(x, p, season):
    """A cast iron lamp post with a lantern on top, with x at the center of the
    post. The lantern is lit at dusk and night. In daylight it has a short
    shadow on the sidewalk."""
    iron = wall("#2F3A33", p)
    lit = is_dark(p)
    glass = "#F6E7B0" if lit else wall("#C9DAEA", p)
    out = ""
    if lit:
        out += (f'<circle cx="{x}" cy="806" r="34" fill="#F6E7B0" fill-opacity="0.16"/>'
                f'<circle cx="{x}" cy="806" r="18" fill="#F6E7B0" fill-opacity="0.28"/>'
                f'<ellipse cx="{x}" cy="932" rx="30" ry="5" fill="#F6E7B0" fill-opacity="0.22"/>')
    else:
        out += f'<ellipse cx="{x + 12}" cy="933" rx="20" ry="3" fill="#000000" fill-opacity="{shadow_opacity(p)}"/>'
    out += (f'<path d="M{x - 9},934 L{x - 6},918 L{x + 6},918 L{x + 9},934 Z" fill="{iron}"/>'
            f'<rect x="{x - 2.5}" y="824" width="5" height="96" fill="{iron}"/>'
            f'<rect x="{x - 5}" y="866" width="10" height="4" rx="1" fill="{iron}"/>'
            f'<path d="M{x - 7},824 L{x + 7},824 L{x + 4},818 L{x - 4},818 Z" fill="{iron}"/>'
            f'<path d="M{x - 8},818 L{x + 8},818 L{x + 10},796 L{x - 10},796 Z" fill="{glass}"/>'
            f'<path d="M{x - 8},818 L{x + 8},818 L{x + 10},796 L{x - 10},796 Z" fill="none" stroke="{iron}" stroke-width="2"/>'
            f'<line x1="{x}" y1="796" x2="{x}" y2="818" stroke="{iron}" stroke-width="1.2"/>'
            f'<path d="M{x - 13},797 L{x + 13},797 L{x + 5},788 L{x - 5},788 Z" fill="{iron}"/>'
            f'<circle cx="{x}" cy="785" r="3" fill="{iron}"/>')
    if season == "winter":
        out += f'<path d="M{x - 12},796 L{x + 12},796 L{x + 5},789 L{x - 5},789 Z" fill="{p["snow"]}"/>'
    if is_christmas(p):
        # A wreath on the post in December
        out += wreath(x, 848, 10, p)
    return out

def street_lamps(xs, p, season):
    """The lamps at each x in xs, for the previews."""
    return "".join(street_lamp(x, p, season) for x in xs)

# Building types with Christmas lights in December
LIT = {"house", "shop", "church", "school", "columned_hall", "gas_station", "drive_through", "theater"}

# Building types with walls down to the sidewalk, which get a shadow on it
SOLID = {"house", "shop", "church", "school", "columned_hall", "theater"}

def sidewalk_shadows(section, p):
    """A short shadow on the sidewalk in front of each building with walls,
    falling to the right, away from the sun. Drawn after the street."""
    return "".join(shadow([(x + 6, 900), (x + width(b) - 4, 900), (x + width(b) + 8, 909), (x + 18, 909)], p, 0.8)
                   for b, x in section if b["type"] in SOLID)

def sidewalk_racks(section, p):
    """The bike racks, drawn after the street, because they stand on the
    sidewalk. The bikes in them are separate images (see rack_bikes())."""
    return "".join(rack_metal(x, p) for b, x in section if b["type"] == "bike_rack")

TYPES = {
    "house": (house_width, house_draw),
    "shop": (shop_width, shop_draw),
    "church": (church_width, church_draw),
    "school": (school_width, school_draw),
    "columned_hall": (hall_width, hall_draw),
    "gas_station": (gas_width, gas_draw),
    "drive_through": (drive_width, drive_draw),
    "theater": (theater_width, theater_draw),
    "tree": (tree_width, tree_draw),
    "gazebo": (gazebo_width, gazebo_building),
    "bike_rack": (rack_width, rack_draw),
}

def width(spec):
    return TYPES[spec["type"]][0](spec)

def draw(spec, x, p, season):
    return TYPES[spec["type"]][1](spec, x, p, season)
