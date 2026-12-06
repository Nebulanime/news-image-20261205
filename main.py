#!/usr/bin/env python3
"""The World in One Day -- Saturday 5 December 2026 (entry v1).

A fresh front page drawn entirely with Pillow, built from scratch for
the news-image-20261205 bounty. Layout follows the winning front-page
pattern only (masthead, numbers strip, UTC timeline strip, 3 large +
10 small drawn scenes, map panel, brief panel, date-check strips,
status legend); every sentence, number placement and illustration is
written and drawn here, from the verified 5 Dec 2026 UTC story lists
in NEWS-20261205.md and REFRESH-20261205.md.

34 stories in all: 13 drawn scenes + 21 briefs. Every one occurred or
broke on 5 Dec 2026 UTC. Grey-zone items are labelled as such in the
scene text (the Reko Diq attack began on the night of 4-5 Dec; the
siege, rescue and final toll are Saturday's). Stories from other dates
are named in the date-check strips, not shown as news -- including
four items the current rank 1 shows as 5 Dec stories that are not
(Fujian tunnel fire 4 Dec, Vietnam FDI data 3 Dec, Argentina power
demand with no 5 Dec record, Duterte verdict date set 4 Dec).

Revision (6 Dec, Zeo's 5 points): F1 panel corrected -- Isack Hadjar
took the Abu Dhabi pole in 1:23.956 (Reuters, PlanetF1, FIA, F1.com);
the v1 "Verstappen pole / Norris leads by 12" was wrong (Antonelli is
the 2026 champion, Verstappen P4, Norris P7). Every CONFIRMED card now
lists 2+ outlets in its footer, or the badge was changed. The
cumulative "600,000+" was removed from the numbers strip and the panel
tag is now "MI6 ESTIMATE". Panels 1-3 carry a WHY IT MATTERS line;
numbers strip and timeline carry superscript scene numbers, briefs are
numbered 14-34, and the timeline is a graphical node line. Briefs cut
25 -> 21 (dropped the thin aggregator-sourced 3M and the three
LiveScore football lines); brief font is one uniform size for all rows.

Micro-polish (6 Dec, Zeo): timeline strip +6px tall (TL_H 42) with
smaller nodes (r=4) so no node touches the label or event text;
Panel 8 second source True Express -> Al Jazeera (verified: Al
Jazeera English reported day-one Doha Forum 5 Dec); Panel 13 second
source Flashscore -> Reuters (verified: Reuters, 5 Dec, "Marchand
smashes 400m medley world record, Douglass breaks 50m freestyle
record twice", 3:52.23).

Footer polish (6 Dec, Zeo): bottom panels PH 216 -> 238 so the
DATE CHECK / EXCLUDED strips drop 22 px; index ROW_PITCH 16 -> 18
and the map panel gets the extra room; footer text vertically
centred in the slimmer cream band; legend gains small colour squares
in the badge colours (GREEN/BLUE/BROWN) in front of CONFIRMED /
OFFICIAL / REPORTED. Panels 1-13 untouched.

Deterministic: no network, no clock, no unseeded random. Two runs are
byte-identical. Output: entry.png (1024x1024, <= 1 MiB).
"""
import glob
import os
import shutil
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))


def _out_dir():
    d = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("OUTPUT_DIR")
    if d:
        return d
    if os.path.isdir("/output"):
        return "/output"
    return "."


def _fallback():
    # Last resort when Pillow cannot be loaded even from the vendored wheel:
    # copy the pre-rendered entry image (identical bytes to entry.png).
    src = os.path.join(HERE, "vendor", "entry.png")
    dst = os.path.join(_out_dir(), "entry.png")
    if os.path.isfile(src):
        os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
        shutil.copyfile(src, dst)
        print("entry.png (fallback copy)", (1024, 1024))
        return True
    return False


try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
except ImportError:
    _ok = False
    for whl in sorted(glob.glob(os.path.join(HERE, "vendor", "pillow-*.whl"))):
        dest = os.path.join("/tmp", "pillow-vendor")
        try:
            if not os.path.isdir(os.path.join(dest, "PIL")):
                shutil.rmtree(dest, ignore_errors=True)
                with zipfile.ZipFile(whl) as z:
                    z.extractall(dest)
            sys.path.insert(0, dest)
            from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: F401
            _ok = True
            break
        except Exception:
            continue
    if not _ok:
        if _fallback():
            sys.exit(0)
        print("Pillow is required (pip install Pillow)", file=sys.stderr)
        sys.exit(1)


# ---------------------------------------------------------------- palette
CREAM = (247, 241, 220)
PAPER = (250, 245, 228)
INK = (17, 17, 17)
SOFT = (90, 90, 80)
RED = (163, 18, 27)
BRICK = (178, 58, 32)
NAVY = (28, 48, 88)
BLUE = (27, 79, 138)
TEAL = (14, 94, 94)
SKY = (196, 214, 230)
LAND = (217, 196, 154)
YELLOW = (242, 194, 0)
ORANGE = (240, 120, 20)
GREY = (120, 120, 118)
GREEN = (28, 110, 60)
BROWN = (122, 74, 20)
CLAIMC = (176, 132, 0)
GOLD = (232, 178, 44)

W, H = 1024, 1024
M = 10

# ---------------------------------------------------------------- fonts
_FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    os.path.join(HERE, "vendor", "fonts"),
    "/usr/share/fonts/truetype/liberation",
]


def _find_font(names):
    for d in _FONT_DIRS:
        for n in names:
            p = os.path.join(d, n)
            if os.path.isfile(p):
                return p
    return None


def font(kind, size):
    if kind == "serif":
        names = ["DejaVuSerif.ttf", "LiberationSerif-Regular.ttf"]
    elif kind == "serif_b":
        names = ["DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf"]
    elif kind == "sans_b":
        names = ["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"]
    else:
        names = ["DejaVuSans.ttf", "LiberationSans-Regular.ttf"]
    path = _find_font(names)
    if path:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            pass
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


# ---------------------------------------------------------------- text tools
def wrap(d, text, fnt, width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_font(d, kind, text, width, start, minimum=8):
    size = start
    while size > minimum:
        f = font(kind, size)
        if d.textlength(text, font=f) <= width:
            return f
        size -= 1
    return font(kind, minimum)


def para_lines(d, x, y, width, text, fnt, fill, leading=1.28, max_lines=None):
    lines = wrap(d, text, fnt, width)
    if max_lines is not None:
        lines = lines[:max_lines]
    lh = int(fnt.size * leading) if hasattr(fnt, "size") else 20
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def badge(d, x, y, text, fill, size=11, fg=(255, 255, 255), pad_y=3):
    f = font("sans_b", size)
    tw = d.textlength(text, font=f)
    pad_x = 6
    d.rectangle((x, y, x + tw + pad_x * 2, y + f.size + pad_y * 2), fill=fill)
    d.text((x + pad_x, y + pad_y), text, font=f, fill=fg)
    return x + tw + pad_x * 2


def badge_w(d, text, size=11):
    f = font("sans_b", size)
    return d.textlength(text, font=f) + 12


_SUP_MAP = str.maketrans("0123456789", "\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079")


def sup_str(n):
    """Scene number as Unicode superscript digits, e.g. 12 -> '¹²'."""
    return str(n).translate(_SUP_MAP)


def draw_sup(d, x, y, n, size=10, fill=(255, 255, 255)):
    """Draw a superscript scene number at (x, y); returns its width."""
    f = font("sans_b", size)
    t = sup_str(n)
    d.text((x, y), t, font=f, fill=fill)
    return d.textlength(t, font=f)


def why_lines(d, x, y, width, text, prefix="WHY IT MATTERS: "):
    """One WHY IT MATTERS line under a big-card body. Prefix in bold red,
    rest in regular sans; wraps to at most 2 lines. Returns the y below."""
    f_pre = font("sans_b", 9)
    f_txt = font("sans", 9)
    pre_w = d.textlength(prefix, font=f_pre)
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        lim = width - pre_w if not lines else width
        if d.textlength(trial, font=f_txt) <= lim or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    lines = lines[:2]
    yy = y
    for i, ln in enumerate(lines):
        if i == 0:
            d.text((x, yy), prefix, font=f_pre, fill=RED)
            d.text((x + pre_w, yy), ln, font=f_txt, fill=INK)
        else:
            d.text((x, yy), ln, font=f_txt, fill=INK)
        yy += 11
    return yy


def hline(d, x0, x1, y, fill=INK, width=2):
    d.rectangle((x0, y, x1, y + width - 1), fill=fill)


STATUS_FILL = {"CONFIRMED": GREEN, "OFFICIAL": BLUE, "REPORTED": BROWN,
               "CLAIM": CLAIMC}


def status_badge(d, x_right, y, status, size=10, pad_y=3):
    w = badge_w(d, status, size)
    badge(d, x_right - w, y, status, STATUS_FILL[status], size,
          pad_y=pad_y)
    return w


# ---------------------------------------------------------------- canvas
img = Image.new("RGB", (W, H), CREAM)
d = ImageDraw.Draw(img)
d.rectangle((M - 2, 6, W - M + 2, H - 6), outline=INK, width=1)


def _fx(x, w, f):
    return x + w * f


def _fy(y, h, f):
    return y + h * f


_cur_tile = None


def vgrad(drw, box, top, bottom):
    """Vertical gradient sky inside box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = (int(v) for v in box)
    hh = max(y1 - y0, 1)
    for i in range(hh):
        t = i / max(hh - 1, 1)
        col = tuple(int(top[c] + (bottom[c] - top[c]) * t) for c in range(3))
        drw.line([(x0, y0 + i), (x1, y0 + i)], fill=col)


def soft_blobs(shapes, blur=4):
    """Blurred translucent blobs on the current tile (shadows, smoke)."""
    global _cur_tile
    if _cur_tile is None:
        return
    layer = Image.new("RGBA", _cur_tile.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    for kind, box, fill, alpha in shapes:
        if kind == "ellipse":
            ld.ellipse(box, fill=fill + (alpha,))
        else:
            ld.rectangle(box, fill=fill + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    rgba = _cur_tile.convert("RGBA")
    rgba.alpha_composite(layer)
    _cur_tile.paste(rgba.convert("RGB"), (0, 0))


def flame(drw, cx, base_y, w, h):
    """3-layer flame: outer glow, pointed mid tongue, pale core."""
    drw.ellipse((cx - w * 0.55, base_y - h * 0.25, cx + w * 0.55,
                 base_y + h * 0.15), fill=(230, 90, 20))
    drw.polygon([(cx - w * 0.32, base_y + h * 0.05),
                 (cx - w * 0.28, base_y - h * 0.45),
                 (cx - w * 0.08, base_y - h * 0.75),
                 (cx + w * 0.02, base_y - h * 0.95),
                 (cx + w * 0.18, base_y - h * 0.60),
                 (cx + w * 0.32, base_y - h * 0.25),
                 (cx + w * 0.30, base_y + h * 0.05)], fill=(245, 160, 30))
    drw.polygon([(cx - w * 0.16, base_y + h * 0.05),
                 (cx - w * 0.14, base_y - h * 0.30),
                 (cx, base_y - h * 0.55),
                 (cx + w * 0.14, base_y - h * 0.25),
                 (cx + w * 0.15, base_y + h * 0.05)], fill=(250, 220, 90))


def smoke_pair(drw, cx, top_y, w, h):
    """2-tone smoke column (blurred by caller via soft_blobs)."""
    drw.ellipse((cx - w * 0.28, top_y, cx + w * 0.28, top_y + h * 0.55),
                fill=(105, 105, 108))
    drw.ellipse((cx - w * 0.18, top_y + h * 0.25, cx + w * 0.38,
                 top_y + h * 0.80), fill=(150, 150, 152))


def ripples(drw, x, y, w, rows=3, gap=8):
    for i in range(rows):
        yy = y + i * gap
        for xx in range(int(x), int(x + w - 14), 26):
            drw.line([(xx, yy), (xx + 14, yy)], fill=(255, 255, 255), width=1)

# ---------------------------------------------------------------- illustrations
# Every scene: gradient sky + far layer + shaded main subject +
# foreground detail, one light source, a ground plane. All drawn fresh.

def art_reko(x, y, w, h):
    # desert dusk, far mesa ridge, mine camp blocks, headframe, smoke
    vgrad(d, (x, y, x + w, y + h), (238, 170, 110), (250, 220, 170))
    d.ellipse((_fx(x, w, 0.80), _fy(y, h, 0.08), _fx(x, w, 0.93),
               _fy(y, h, 0.28)), fill=(250, 220, 120))
    d.polygon([(_fx(x, w, 0.0), _fy(y, h, 0.74)), (_fx(x, w, 0.28),
               _fy(y, h, 0.48)), (_fx(x, w, 0.58), _fy(y, h, 0.74))],
              fill=(170, 130, 90))
    d.polygon([(_fx(x, w, 0.48), _fy(y, h, 0.74)), (_fx(x, w, 0.76),
               _fy(y, h, 0.52)), (_fx(x, w, 1.0), _fy(y, h, 0.74))],
              fill=(140, 105, 70))
    d.rectangle((x, y + h * 0.74, x + w, y + h), fill=(196, 158, 104))
    # camp buildings, lit front / shaded side
    d.rectangle((_fx(x, w, 0.06), _fy(y, h, 0.44), _fx(x, w, 0.34),
                 _fy(y, h, 0.74)), fill=(240, 230, 205), outline=INK, width=1)
    d.rectangle((_fx(x, w, 0.24), _fy(y, h, 0.44), _fx(x, w, 0.34),
                 _fy(y, h, 0.74)), fill=(210, 196, 168))
    for i in range(3):
        wx = _fx(x, w, 0.09 + i * 0.07)
        d.rectangle((wx, _fy(y, h, 0.50), wx + w * 0.045, _fy(y, h, 0.60)),
                    fill=(90, 130, 180))
    d.rectangle((_fx(x, w, 0.40), _fy(y, h, 0.54), _fx(x, w, 0.62),
                 _fy(y, h, 0.74)), fill=(226, 214, 184), outline=INK, width=1)
    d.rectangle((_fx(x, w, 0.52), _fy(y, h, 0.54), _fx(x, w, 0.62),
                 _fy(y, h, 0.74)), fill=(196, 182, 150))
    # mine headframe tower
    hx = _fx(x, w, 0.74)
    d.polygon([(hx - w * 0.05, _fy(y, h, 0.74)), (hx - w * 0.015,
               _fy(y, h, 0.18)), (hx + w * 0.015, _fy(y, h, 0.18)),
               (hx + w * 0.05, _fy(y, h, 0.74))], fill=(120, 90, 60))
    d.rectangle((hx - w * 0.03, _fy(y, h, 0.14), hx + w * 0.03,
                 _fy(y, h, 0.20)), fill=(90, 65, 40))
    d.line((hx - w * 0.05, _fy(y, h, 0.40), hx + w * 0.05, _fy(y, h, 0.40)),
           fill=(90, 65, 40), width=2)
    # smoke + small fire at the gate
    sx = _fx(x, w, 0.20)
    smoke_pair(d, sx, _fy(y, h, 0.06), w * 0.18, h * 0.26)
    soft_blobs([("ellipse", (sx - w * 0.10, _fy(y, h, 0.06),
                             sx + w * 0.12, _fy(y, h, 0.30)),
                 (105, 105, 108), 70)], blur=4)
    flame(d, _fx(x, w, 0.14), _fy(y, h, 0.46), w * 0.09, h * 0.28)
    # evacuated figures walking right, long shadows
    for i, fx in enumerate((0.44, 0.58, 0.70)):
        px = _fx(x, w, fx)
        py = _fy(y, h, 0.84)
        s = h * 0.14
        d.ellipse((px - s * 0.9, py + s * 0.22, px + s * 0.9, py + s * 0.30),
                  fill=(120, 88, 55))
        d.ellipse((px - s * 0.22, py - s * 1.15, px + s * 0.22, py - s * 0.72),
                  fill=INK)
        d.polygon([(px - s * 0.16, py - s * 0.72), (px + s * 0.16, py - s * 0.72),
                   (px + s * 0.10, py - s * 0.10), (px - s * 0.10, py - s * 0.10)],
                  fill=INK)
        d.line((px, py - s * 0.10, px - s * 0.22, py + s * 0.28), fill=INK,
               width=2)
        d.line((px, py - s * 0.10, px + s * 0.25, py + s * 0.26), fill=INK,
               width=2)


def art_kyiv(x, y, w, h):
    # cold dusk, low sun, dark skyline, dam wall over the river, smoke
    vgrad(d, (x, y, x + w, y + h), (58, 72, 110), (232, 178, 128))
    d.ellipse((_fx(x, w, 0.10), _fy(y, h, 0.06), _fx(x, w, 0.24),
               _fy(y, h, 0.28)), fill=(250, 214, 130))
    for fx0, fw, fh in ((0.02, 0.11, 0.40), (0.15, 0.08, 0.52),
                        (0.25, 0.12, 0.36), (0.39, 0.09, 0.48),
                        (0.50, 0.11, 0.38), (0.63, 0.08, 0.56),
                        (0.73, 0.10, 0.42), (0.85, 0.12, 0.50)):
        d.rectangle((_fx(x, w, fx0), _fy(y, h, 0.72 - fh),
                     _fx(x, w, fx0 + fw), _fy(y, h, 0.72)),
                    fill=(56, 56, 76))
        for wy in (0.72 - fh + 0.06, 0.72 - fh + 0.16, 0.72 - fh + 0.26):
            if wy < 0.70:
                d.rectangle((_fx(x, w, fx0 + 0.02), _fy(y, h, wy),
                             _fx(x, w, fx0 + fw - 0.02), _fy(y, h, wy + 0.03)),
                            fill=(250, 210, 110))
    # river + dam wall across the bottom
    vgrad(d, (x, _fy(y, h, 0.72), x + w, y + h), (110, 140, 170),
          (70, 100, 130))
    d.rectangle((_fx(x, w, 0.30), _fy(y, h, 0.60), _fx(x, w, 0.70),
                 _fy(y, h, 0.78)), fill=(150, 145, 135), outline=INK, width=1)
    d.rectangle((_fx(x, w, 0.52), _fy(y, h, 0.60), _fx(x, w, 0.70),
                 _fy(y, h, 0.78)), fill=(120, 115, 108))
    for i in range(3):
        gx = _fx(x, w, 0.35 + i * 0.11)
        d.rectangle((gx, _fy(y, h, 0.66), gx + w * 0.05, _fy(y, h, 0.72)),
                    fill=(90, 110, 130))
    ripples(d, x + w * 0.04, _fy(y, h, 0.84), w * 0.24, rows=2, gap=8)
    ripples(d, x + w * 0.74, _fy(y, h, 0.86), w * 0.22, rows=2, gap=8)
    sx = _fx(x, w, 0.50)
    smoke_pair(d, sx, _fy(y, h, 0.10), w * 0.20, h * 0.28)
    soft_blobs([("ellipse", (sx - w * 0.11, _fy(y, h, 0.10),
                             sx + w * 0.13, _fy(y, h, 0.34)),
                 (105, 105, 108), 70)], blur=4)
    flame(d, _fx(x, w, 0.44), _fy(y, h, 0.60), w * 0.11, h * 0.34)


def art_hasan(x, y, w, h):
    # pale morning, flagpole with US flag, barracks, low sun, ground band
    vgrad(d, (x, y, x + w, y + h), (210, 222, 236), (244, 236, 214))
    d.ellipse((_fx(x, w, 0.78), _fy(y, h, 0.06), _fx(x, w, 0.92),
               _fy(y, h, 0.26)), fill=(250, 214, 130))
    d.rectangle((x, y + h * 0.74, x + w, y + h), fill=(178, 168, 142))
    soft_blobs([("ellipse", (_fx(x, w, 0.10), _fy(y, h, 0.72),
                             _fx(x, w, 0.90), _fy(y, h, 0.78)),
                 (0, 0, 0), 70)], blur=4)
    # barracks block, lit front / shaded side
    d.rectangle((_fx(x, w, 0.42), _fy(y, h, 0.42), _fx(x, w, 0.94),
                 _fy(y, h, 0.74)), fill=(232, 222, 200), outline=INK, width=1)
    d.rectangle((_fx(x, w, 0.76), _fy(y, h, 0.42), _fx(x, w, 0.94),
                 _fy(y, h, 0.74)), fill=(200, 188, 164))
    d.polygon([(_fx(x, w, 0.40), _fy(y, h, 0.42)), (_fx(x, w, 0.68),
               _fy(y, h, 0.30)), (_fx(x, w, 0.96), _fy(y, h, 0.42))],
              fill=(120, 60, 50))
    for i in range(4):
        wx = _fx(x, w, 0.46 + i * 0.11)
        d.rectangle((wx, _fy(y, h, 0.50), wx + w * 0.06, _fy(y, h, 0.62)),
                    fill=(90, 130, 180))
    # flagpole + US flag (canton + stripes, simplified)
    fx = _fx(x, w, 0.12)
    d.rectangle((fx, _fy(y, h, 0.10), fx + 3, _fy(y, h, 0.74)), fill=INK)
    d.ellipse((fx - 2, _fy(y, h, 0.07), fx + 5, _fy(y, h, 0.11)), fill=GOLD)
    fl = _fy(y, h, 0.12)
    for i in range(7):
        col = (220, 60, 50) if i % 2 == 0 else (250, 250, 248)
        d.rectangle((fx + 3, fl + i * h * 0.028, fx + 3 + w * 0.22,
                     fl + (i + 1) * h * 0.028), fill=col)
    d.rectangle((fx + 3, fl, fx + 3 + w * 0.09, fl + h * 0.11),
                fill=(40, 60, 120))
    for r in range(2):
        for c in range(3):
            d.ellipse((fx + 6 + c * w * 0.025, fl + 3 + r * h * 0.045,
                       fx + 9 + c * w * 0.025, fl + 6 + r * h * 0.045),
                      fill=(255, 255, 255))
    # three still figures at attention, silhouettes
    for i, fx2 in enumerate((0.20, 0.28, 0.36)):
        px = _fx(x, w, fx2)
        py = _fy(y, h, 0.86)
        s = h * 0.13
        d.ellipse((px - s * 0.9, py + s * 0.22, px + s * 0.9, py + s * 0.30),
                  fill=(120, 100, 80))
        d.ellipse((px - s * 0.22, py - s * 1.15, px + s * 0.22, py - s * 0.72),
                  fill=(40, 50, 60))
        d.polygon([(px - s * 0.16, py - s * 0.72), (px + s * 0.16, py - s * 0.72),
                   (px + s * 0.10, py - s * 0.10), (px - s * 0.10, py - s * 0.10)],
                  fill=(40, 50, 60))


def art_farasan(x, y, w, h):
    # pale sky, sea band, concrete pier, missile streak, distant ship
    vgrad(d, (x, y, x + w, y + h), (204, 218, 232), (242, 232, 208))
    vgrad(d, (x, _fy(y, h, 0.56), x + w, y + h), (122, 152, 180),
          (72, 102, 132))
    # distant ship on the horizon
    d.rectangle((_fx(x, w, 0.66), _fy(y, h, 0.46), _fx(x, w, 0.94),
                 _fy(y, h, 0.56)), fill=(118, 128, 138))
    d.rectangle((_fx(x, w, 0.72), _fy(y, h, 0.40), _fx(x, w, 0.78),
                 _fy(y, h, 0.46)), fill=(118, 128, 138))
    # concrete pier deck + pillars
    d.rectangle((_fx(x, w, 0.04), _fy(y, h, 0.52), _fx(x, w, 0.52),
                 _fy(y, h, 0.60)), fill=(200, 195, 185), outline=INK, width=1)
    d.rectangle((_fx(x, w, 0.04), _fy(y, h, 0.52), _fx(x, w, 0.52),
                 _fy(y, h, 0.55)), fill=(225, 220, 210))
    for i in range(3):
        px = _fx(x, w, 0.10 + i * 0.17)
        d.rectangle((px, _fy(y, h, 0.60), px + w * 0.03, _fy(y, h, 0.78)),
                    fill=(150, 145, 135))
    # impact fire on the pier + smoke
    flame(d, _fx(x, w, 0.28), _fy(y, h, 0.54), w * 0.12, h * 0.36)
    sx = _fx(x, w, 0.28)
    smoke_pair(d, sx, _fy(y, h, 0.06), w * 0.18, h * 0.26)
    soft_blobs([("ellipse", (sx - w * 0.10, _fy(y, h, 0.06),
                             sx + w * 0.12, _fy(y, h, 0.30)),
                 (105, 105, 108), 70)], blur=4)
    # interceptor missile streaking up, right side
    mx0, my0 = _fx(x, w, 0.86), _fy(y, h, 0.66)
    mx1, my1 = _fx(x, w, 0.70), _fy(y, h, 0.12)
    d.line((mx0, my0, mx1, my1), fill=(255, 255, 255), width=2)
    d.line((mx0 - 3, my0 + 4, mx1 - 3, my1 + 4), fill=(200, 200, 200), width=1)
    d.polygon([(mx1, my1 - 6), (mx1 - 4, my1 + 4), (mx1 + 4, my1 + 4)],
              fill=(220, 60, 40))
    d.ellipse((mx1 - 6, my1 - 10, mx1 + 6, my1 + 2), fill=(250, 220, 90))
    ripples(d, x + w * 0.06, _fy(y, h, 0.82), w * 0.88, rows=3, gap=9)


def art_mi6(x, y, w, h):
    # deep blue hall, far Doha skyline, podium, speaker silhouette, flags
    vgrad(d, (x, y, x + w, y + h), (30, 50, 92), (70, 96, 140))
    d.rectangle((x, y + h * 0.76, x + w, y + h), fill=(24, 36, 64))
    # far skyline with lit windows
    for fx0, fw, fh in ((0.04, 0.09, 0.30), (0.15, 0.07, 0.40),
                        (0.24, 0.10, 0.26), (0.68, 0.08, 0.36),
                        (0.78, 0.10, 0.30), (0.90, 0.07, 0.42)):
        d.rectangle((_fx(x, w, fx0), _fy(y, h, 0.76 - fh),
                     _fx(x, w, fx0 + fw), _fy(y, h, 0.76)),
                    fill=(52, 66, 96))
        for wy in (0.76 - fh + 0.08, 0.76 - fh + 0.18):
            if wy < 0.74:
                d.rectangle((_fx(x, w, fx0 + 0.015), _fy(y, h, wy),
                             _fx(x, w, fx0 + fw - 0.015), _fy(y, h, wy + 0.03)),
                            fill=(250, 210, 110))
    # podium, shaded side
    px0 = _fx(x, w, 0.36)
    d.rectangle((px0, _fy(y, h, 0.46), px0 + w * 0.28, _fy(y, h, 0.76)),
                fill=(120, 90, 60), outline=INK, width=1)
    d.rectangle((px0 + w * 0.19, _fy(y, h, 0.46), px0 + w * 0.28,
                 _fy(y, h, 0.76)), fill=(90, 66, 44))
    d.rectangle((px0 - w * 0.02, _fy(y, h, 0.42), px0 + w * 0.30,
                 _fy(y, h, 0.47)), fill=(150, 116, 76), outline=INK, width=1)
    # speaker silhouette behind the podium
    cx = _fx(x, w, 0.50)
    d.ellipse((cx - w * 0.045, _fy(y, h, 0.20), cx + w * 0.045,
               _fy(y, h, 0.34)), fill=INK)
    d.polygon([(cx - w * 0.09, _fy(y, h, 0.44)), (cx - w * 0.07,
               _fy(y, h, 0.32)), (cx + w * 0.07, _fy(y, h, 0.32)),
               (cx + w * 0.09, _fy(y, h, 0.44))], fill=INK)
    # microphone on a thin stand
    d.line((cx + w * 0.10, _fy(y, h, 0.42), cx + w * 0.13, _fy(y, h, 0.30)),
           fill=INK, width=2)
    d.ellipse((cx + w * 0.115, _fy(y, h, 0.26), cx + w * 0.155,
               _fy(y, h, 0.32)), fill=INK)
    # two small flags flanking
    for fx, col in ((0.06, (140, 40, 60)), (0.90, (40, 90, 140))):
        px = _fx(x, w, fx)
        d.rectangle((px, _fy(y, h, 0.30), px + 2, _fy(y, h, 0.76)), fill=INK)
        d.polygon([(px + 2, _fy(y, h, 0.30)), (px + w * 0.08, _fy(y, h, 0.35)),
                   (px + 2, _fy(y, h, 0.40))], fill=col)


def art_fujairah(x, y, w, h):
    # pale sky, sea band, distant tanker, main tanker burning, ripples
    vgrad(d, (x, y, x + w, y + h), (200, 216, 232), (240, 230, 206))
    vgrad(d, (x, _fy(y, h, 0.58), x + w, y + h), (122, 152, 180),
          (72, 102, 132))
    d.rectangle((_fx(x, w, 0.68), _fy(y, h, 0.48), _fx(x, w, 0.96),
                 _fy(y, h, 0.58)), fill=(118, 128, 138))
    d.rectangle((_fx(x, w, 0.74), _fy(y, h, 0.42), _fx(x, w, 0.80),
                 _fy(y, h, 0.48)), fill=(118, 128, 138))
    d.polygon([(_fx(x, w, 0.04), _fy(y, h, 0.60)),
               (_fx(x, w, 0.60), _fy(y, h, 0.60)),
               (_fx(x, w, 0.56), _fy(y, h, 0.76)),
               (_fx(x, w, 0.08), _fy(y, h, 0.76))], fill=(140, 40, 30))
    d.polygon([(_fx(x, w, 0.56), _fy(y, h, 0.60)),
               (_fx(x, w, 0.60), _fy(y, h, 0.60)),
               (_fx(x, w, 0.56), _fy(y, h, 0.76))], fill=(100, 28, 22))
    for i, col in enumerate(((40, 110, 150), (230, 120, 40), (200, 200, 200),
                            (230, 120, 40))):
        cx0 = _fx(x, w, 0.10 + i * 0.10)
        d.rectangle((cx0, _fy(y, h, 0.44), cx0 + w * 0.085, _fy(y, h, 0.60)),
                    fill=col, outline=INK, width=1)
    d.rectangle((_fx(x, w, 0.52), _fy(y, h, 0.42), _fx(x, w, 0.58),
                 _fy(y, h, 0.60)), fill=(250, 250, 248), outline=INK, width=1)
    sx = _fx(x, w, 0.30)
    smoke_pair(d, sx, _fy(y, h, 0.08), w * 0.20, h * 0.30)
    soft_blobs([("ellipse", (sx - w * 0.11, _fy(y, h, 0.08),
                             sx + w * 0.13, _fy(y, h, 0.34)),
                 (105, 105, 108), 70)], blur=4)
    flame(d, _fx(x, w, 0.24), _fy(y, h, 0.60), w * 0.11, h * 0.36)
    ripples(d, x + w * 0.06, _fy(y, h, 0.82), w * 0.88, rows=3, gap=9)


def art_bitcoin(x, y, w, h):
    # dark sky, gold coin with shaded side, red down-trend, small bars
    vgrad(d, (x, y, x + w, y + h), (24, 30, 52), (60, 60, 90))
    base = _fy(y, h, 0.84)
    for i, v in enumerate((0.30, 0.42, 0.36, 0.50, 0.28, 0.16)):
        bx = x + w * (0.58 + i * 0.068)
        d.rectangle((bx, base - h * v * 0.45, bx + w * 0.045, base),
                    fill=(150, 120, 60))
    d.line([(x, base), (x + w, base)], fill=(200, 200, 200), width=1)
    cx, cy = _fx(x, w, 0.30), _fy(y, h, 0.44)
    cr = min(w, h) * 0.30
    d.ellipse((cx - cr, cy - cr, cx + cr, cy + cr), fill=GOLD,
              outline=(160, 110, 20), width=2)
    d.pieslice((cx - cr, cy - cr, cx + cr, cy + cr), -90, 90,
               fill=(200, 148, 30))
    f_b = font("sans_b", int(cr * 0.95))
    d.text((cx - cr * 0.42, cy - cr * 0.48), "B", font=f_b,
           fill=(255, 255, 255))
    d.line((cx - cr * 0.10, cy - cr * 0.48, cx - cr * 0.10, cy + cr * 0.48),
           fill=(255, 255, 255), width=2)
    d.line((cx + cr * 0.12, cy - cr * 0.48, cx + cr * 0.12, cy + cr * 0.48),
           fill=(255, 255, 255), width=2)
    pts = [(_fx(x, w, 0.52), _fy(y, h, 0.18)), (_fx(x, w, 0.68), _fy(y, h, 0.34)),
           (_fx(x, w, 0.82), _fy(y, h, 0.30)), (_fx(x, w, 0.96), _fy(y, h, 0.52))]
    d.line(pts, fill=RED, width=3)
    d.polygon([(pts[-1][0] - 8, pts[-1][1] - 2), (pts[-1][0] - 8, pts[-1][1] + 8),
               (pts[-1][0] + 2, pts[-1][1] + 2)], fill=RED)

def art_doha(x, y, w, h):
    # warm cream sky, Doha skyline far, long conference table, flags
    vgrad(d, (x, y, x + w, y + h), (242, 232, 205), (228, 214, 180))
    d.rectangle((x, y + h * 0.72, x + w, y + h), fill=(200, 184, 148))
    for fx0, fw, fh in ((0.05, 0.08, 0.34), (0.15, 0.06, 0.44),
                        (0.23, 0.09, 0.30), (0.72, 0.08, 0.40),
                        (0.82, 0.09, 0.32), (0.93, 0.05, 0.38)):
        d.rectangle((_fx(x, w, fx0), _fy(y, h, 0.72 - fh),
                     _fx(x, w, fx0 + fw), _fy(y, h, 0.72)),
                    fill=(150, 140, 120))
    # long table with cloth, lit top / shaded front
    d.polygon([(_fx(x, w, 0.10), _fy(y, h, 0.62)), (_fx(x, w, 0.90),
               _fy(y, h, 0.62)), (_fx(x, w, 0.96), _fy(y, h, 0.72)),
               (_fx(x, w, 0.04), _fy(y, h, 0.72))], fill=(250, 248, 240),
              outline=INK)
    d.polygon([(_fx(x, w, 0.10), _fy(y, h, 0.62)), (_fx(x, w, 0.90),
               _fy(y, h, 0.62)), (_fx(x, w, 0.96), _fy(y, h, 0.72)),
               (_fx(x, w, 0.50), _fy(y, h, 0.72))], fill=(222, 214, 196))
    # microphones along the table
    for i in range(5):
        mx = _fx(x, w, 0.16 + i * 0.17)
        d.line((mx, _fy(y, h, 0.62), mx + w * 0.02, _fy(y, h, 0.52)),
               fill=INK, width=2)
        d.ellipse((mx + w * 0.008, _fy(y, h, 0.48), mx + w * 0.032,
                   _fy(y, h, 0.53)), fill=INK)
    # seated delegates as dark silhouettes behind the table
    for i, fx in enumerate((0.22, 0.42, 0.62, 0.80)):
        px = _fx(x, w, fx)
        d.ellipse((px - w * 0.035, _fy(y, h, 0.34), px + w * 0.035,
                   _fy(y, h, 0.44)), fill=(50, 50, 55))
        d.polygon([(px - w * 0.06, _fy(y, h, 0.62)), (px - w * 0.05,
                   _fy(y, h, 0.44)), (px + w * 0.05, _fy(y, h, 0.44)),
                   (px + w * 0.06, _fy(y, h, 0.62))], fill=(50, 50, 55))
    # small flags on the table
    for fx, col in ((0.12, (140, 40, 60)), (0.88, (40, 90, 140))):
        px = _fx(x, w, fx)
        d.rectangle((px, _fy(y, h, 0.52), px + 2, _fy(y, h, 0.62)), fill=INK)
        d.polygon([(px + 2, _fy(y, h, 0.52)), (px + w * 0.06, _fy(y, h, 0.55)),
                   (px + 2, _fy(y, h, 0.58))], fill=col)


def art_hezbollah(x, y, w, h):
    # orange dusk, city blocks, crowd silhouettes, raised banners, smoke
    vgrad(d, (x, y, x + w, y + h), (238, 150, 90), (250, 214, 150))
    d.ellipse((_fx(x, w, 0.74), _fy(y, h, 0.08), _fx(x, w, 0.88),
               _fy(y, h, 0.30)), fill=(250, 220, 120))
    for fx0, fw, fh in ((0.04, 0.10, 0.30), (0.16, 0.08, 0.40),
                        (0.26, 0.11, 0.26), (0.70, 0.09, 0.36),
                        (0.81, 0.10, 0.30), (0.92, 0.06, 0.42)):
        d.rectangle((_fx(x, w, fx0), _fy(y, h, 0.70 - fh),
                     _fx(x, w, fx0 + fw), _fy(y, h, 0.70)),
                    fill=(90, 70, 60))
    d.rectangle((x, y + h * 0.70, x + w, y + h), fill=(196, 158, 104))
    # smoke drifting over the rooftops
    sx = _fx(x, w, 0.20)
    smoke_pair(d, sx, _fy(y, h, 0.18), w * 0.16, h * 0.22)
    soft_blobs([("ellipse", (sx - w * 0.08, _fy(y, h, 0.18),
                             sx + w * 0.10, _fy(y, h, 0.38)),
                 (105, 105, 108), 70)], blur=4)
    # crowd: heads + shoulders, two raised banners
    for i, fx in enumerate((0.10, 0.24, 0.38, 0.52, 0.66, 0.80, 0.92)):
        px = _fx(x, w, fx)
        py = _fy(y, h, 0.88)
        s = h * 0.11
        d.ellipse((px - s * 0.9, py + s * 0.22, px + s * 0.9, py + s * 0.30),
                  fill=(120, 88, 55))
        d.ellipse((px - s * 0.26, py - s * 1.10, px + s * 0.26, py - s * 0.60),
                  fill=INK)
        d.polygon([(px - s * 0.42, py - s * 0.60), (px + s * 0.42, py - s * 0.60),
                   (px + s * 0.30, py - s * 0.05), (px - s * 0.30, py - s * 0.05)],
                  fill=INK)
    for fx, col in ((0.30, (40, 110, 60)), (0.72, (220, 200, 40))):
        px = _fx(x, w, fx)
        d.rectangle((px, _fy(y, h, 0.34), px + 2, _fy(y, h, 0.78)), fill=INK)
        d.rectangle((px + 2, _fy(y, h, 0.34), px + w * 0.12, _fy(y, h, 0.46)),
                    fill=col, outline=INK, width=1)


def art_gambia(x, y, w, h):
    # bright morning sky, flag, ballot drum with marbles, queue figures
    vgrad(d, (x, y, x + w, y + h), (190, 214, 238), (244, 236, 210))
    d.ellipse((_fx(x, w, 0.80), _fy(y, h, 0.06), _fx(x, w, 0.93),
               _fy(y, h, 0.26)), fill=(250, 214, 130))
    d.rectangle((x, y + h * 0.72, x + w, y + h), fill=(196, 186, 158))
    soft_blobs([("ellipse", (_fx(x, w, 0.10), _fy(y, h, 0.70),
                             _fx(x, w, 0.90), _fy(y, h, 0.76)),
                 (0, 0, 0), 70)], blur=4)
    # Gambian flag on a pole
    fx = _fx(x, w, 0.86)
    d.rectangle((fx, _fy(y, h, 0.12), fx + 2, _fy(y, h, 0.72)), fill=INK)
    d.rectangle((fx + 2, _fy(y, h, 0.12), fx + w * 0.12, _fy(y, h, 0.20)),
                fill=(220, 40, 40))
    d.rectangle((fx + 2, _fy(y, h, 0.20), fx + w * 0.12, _fy(y, h, 0.24)),
                fill=(250, 250, 248))
    d.rectangle((fx + 2, _fy(y, h, 0.24), fx + w * 0.12, _fy(y, h, 0.32)),
                fill=(40, 90, 180))
    d.rectangle((fx + 2, _fy(y, h, 0.32), fx + w * 0.12, _fy(y, h, 0.36)),
                fill=(250, 250, 248))
    d.rectangle((fx + 2, _fy(y, h, 0.36), fx + w * 0.12, _fy(y, h, 0.44)),
                fill=(40, 130, 70))
    # ballot drum: cylinder with tube on top, shaded side
    dx0 = _fx(x, w, 0.30)
    d.rectangle((dx0, _fy(y, h, 0.34), dx0 + w * 0.06, _fy(y, h, 0.44)),
                fill=(120, 120, 122))
    d.ellipse((dx0 - w * 0.13, _fy(y, h, 0.42), dx0 + w * 0.19,
               _fy(y, h, 0.50)), fill=(200, 60, 50), outline=INK, width=1)
    d.rectangle((dx0 - w * 0.13, _fy(y, h, 0.46), dx0 + w * 0.19,
                 _fy(y, h, 0.72)), fill=(220, 60, 50), outline=INK, width=1)
    d.rectangle((dx0 + w * 0.06, _fy(y, h, 0.46), dx0 + w * 0.19,
                 _fy(y, h, 0.72)), fill=(170, 40, 35))
    d.ellipse((dx0 - w * 0.13, _fy(y, h, 0.68), dx0 + w * 0.19,
               _fy(y, h, 0.76)), fill=(170, 40, 35), outline=INK, width=1)
    # marbles dropping into the tube
    for i, (mx, my, col) in enumerate(((0.33, 0.26, (40, 90, 180)),
                                       (0.30, 0.18, (220, 200, 40)),
                                       (0.36, 0.12, (40, 130, 70)))):
        px, py = _fx(x, w, mx), _fy(y, h, my)
        d.ellipse((px - 4, py - 4, px + 4, py + 4), fill=col, outline=INK,
                  width=1)
    # two voters queuing, silhouettes with bundles
    for i, fx2 in enumerate((0.62, 0.76)):
        px = _fx(x, w, fx2)
        py = _fy(y, h, 0.86)
        s = h * 0.14
        d.ellipse((px - s * 0.9, py + s * 0.22, px + s * 0.9, py + s * 0.30),
                  fill=(120, 88, 55))
        d.ellipse((px - s * 0.22, py - s * 1.15, px + s * 0.22, py - s * 0.72),
                  fill=INK)
        d.polygon([(px - s * 0.16, py - s * 0.72), (px + s * 0.16, py - s * 0.72),
                   (px + s * 0.10, py - s * 0.10), (px - s * 0.10, py - s * 0.10)],
                  fill=INK)
        d.line((px, py - s * 0.10, px - s * 0.22, py + s * 0.28), fill=INK,
               width=2)
        d.line((px, py - s * 0.10, px + s * 0.25, py + s * 0.26), fill=INK,
               width=2)
        if i == 0:
            d.rectangle((px - s * 0.28, py - s * 1.42, px + s * 0.28,
                         py - s * 1.18), fill=(90, 60, 30))


def art_f1(x, y, w, h):
    # pale sky, grandstand far, red race car, chequered flag, track band
    vgrad(d, (x, y, x + w, y + h), (206, 220, 234), (242, 234, 214))
    d.rectangle((x, y + h * 0.74, x + w, y + h), fill=(90, 90, 92))
    # grandstand with crowd dots
    d.rectangle((_fx(x, w, 0.04), _fy(y, h, 0.34), _fx(x, w, 0.96),
                 _fy(y, h, 0.52)), fill=(150, 150, 152), outline=INK, width=1)
    for i in range(9):
        cx = _fx(x, w, 0.08 + i * 0.10)
        d.ellipse((cx - 2, _fy(y, h, 0.40), cx + 2, _fy(y, h, 0.45)),
                  fill=(40, 60, 120) if i % 2 else (220, 60, 50))
    d.rectangle((_fx(x, w, 0.04), _fy(y, h, 0.52), _fx(x, w, 0.96),
                 _fy(y, h, 0.56)), fill=(120, 120, 122))
    soft_blobs([("ellipse", (_fx(x, w, 0.08), _fy(y, h, 0.66),
                             _fx(x, w, 0.92), _fy(y, h, 0.72)),
                 (0, 0, 0), 70)], blur=4)
    # race car: low body, cockpit, rear wing, wheels (Red Bull navy)
    cx0, cy0 = _fx(x, w, 0.10), _fy(y, h, 0.60)
    d.polygon([(cx0, cy0 + h * 0.10), (cx0 + w * 0.10, cy0 + h * 0.02),
               (cx0 + w * 0.55, cy0), (cx0 + w * 0.72, cy0 + h * 0.06),
               (cx0 + w * 0.72, cy0 + h * 0.12), (cx0, cy0 + h * 0.12)],
              fill=(28, 40, 92), outline=INK, width=1)
    d.polygon([(cx0 + w * 0.55, cy0), (cx0 + w * 0.72, cy0 + h * 0.06),
               (cx0 + w * 0.72, cy0 + h * 0.12), (cx0 + w * 0.55, cy0 + h * 0.12)],
              fill=(18, 26, 60))
    d.ellipse((cx0 + w * 0.28, cy0 - h * 0.06, cx0 + w * 0.42, cy0 + h * 0.03),
              fill=(30, 30, 35))
    d.rectangle((cx0 + w * 0.68, cy0 - h * 0.08, cx0 + w * 0.74,
                 cy0 + h * 0.02), fill=(30, 30, 35))
    for wx in (0.18, 0.62):
        px = cx0 + w * wx
        d.ellipse((px - w * 0.045, cy0 + h * 0.08, px + w * 0.045,
                   cy0 + h * 0.20), fill=INK)
        d.ellipse((px - w * 0.02, cy0 + h * 0.105, px + w * 0.02,
                   cy0 + h * 0.175), fill=(200, 200, 200))
    d.line((x, _fy(y, h, 0.72), x + w, _fy(y, h, 0.72)), fill=(255, 255, 255),
           width=2)
    # chequered flag, right side
    fx = _fx(x, w, 0.88)
    d.rectangle((fx, _fy(y, h, 0.30), fx + 2, _fy(y, h, 0.74)), fill=INK)
    for r in range(3):
        for c in range(4):
            col = INK if (r + c) % 2 == 0 else (250, 250, 248)
            d.rectangle((fx + 2 + c * w * 0.025, _fy(y, h, 0.30 + r * 0.07),
                         fx + 2 + (c + 1) * w * 0.025,
                         _fy(y, h, 0.30 + (r + 1) * 0.07)), fill=col)


def art_douglass(x, y, w, h):
    # bright pool, lane lines, swimmer mid-stroke, splashes, flags
    vgrad(d, (x, y, x + w, y + h), (120, 180, 220), (200, 225, 240))
    d.rectangle((x, y + h * 0.70, x + w, y + h), fill=(40, 90, 140))
    # lane ropes across the pool
    for i in range(4):
        yy = _fy(y, h, 0.18 + i * 0.16)
        for xx in range(int(x), int(x + w), 18):
            col = (255, 255, 255) if (xx // 18) % 2 == 0 else (220, 60, 50)
            d.ellipse((xx, yy - 2, xx + 8, yy + 2), fill=col)
    # swimmer: cap, arm arc, body line, splash
    cx, cy = _fx(x, w, 0.42), _fy(y, h, 0.52)
    d.ellipse((cx - w * 0.30, cy - h * 0.06, cx + w * 0.30, cy + h * 0.06),
              fill=(250, 220, 200))
    d.ellipse((cx + w * 0.24, cy - h * 0.10, cx + w * 0.36, cy + h * 0.04),
              fill=(220, 60, 50))
    d.ellipse((cx - w * 0.34, cy - h * 0.04, cx - w * 0.26, cy + h * 0.04),
              fill=(250, 220, 200))
    d.arc((cx - w * 0.10, cy - h * 0.34, cx + w * 0.14, cy + h * 0.10), 300, 60,
          fill=(250, 220, 200), width=5)
    for i, (sx, sy) in enumerate(((0.14, 0.44), (0.70, 0.40), (0.86, 0.58))):
        px, py = _fx(x, w, sx), _fy(y, h, sy)
        d.ellipse((px - 3, py - 3, px + 3, py + 3), fill=(255, 255, 255))
        d.ellipse((px - 6, py + 2, px - 2, py + 6), fill=(220, 235, 245))
    # starting blocks at the far end
    for i in range(3):
        bx = _fx(x, w, 0.06 + i * 0.08)
        d.rectangle((bx, _fy(y, h, 0.06), bx + w * 0.06, _fy(y, h, 0.14)),
                    fill=(200, 200, 200), outline=INK, width=1)


def art_marchand(x, y, w, h):
    # dusk pool under floodlights, lane lines, swimmer, stopwatch
    vgrad(d, (x, y, x + w, y + h), (40, 60, 110), (120, 150, 190))
    d.ellipse((_fx(x, w, 0.08), _fy(y, h, 0.04), _fx(x, w, 0.18),
               _fy(y, h, 0.20)), fill=(250, 230, 160))
    d.rectangle((x, y + h * 0.70, x + w, y + h), fill=(24, 48, 84))
    for i in range(4):
        yy = _fy(y, h, 0.24 + i * 0.14)
        for xx in range(int(x), int(x + w), 18):
            col = (255, 255, 255) if (xx // 18) % 2 == 0 else (40, 130, 200)
            d.ellipse((xx, yy - 2, xx + 8, yy + 2), fill=col)
    # floodlight glare top-right
    soft_blobs([("ellipse", (_fx(x, w, 0.78), _fy(y, h, 0.02),
                             _fx(x, w, 0.98), _fy(y, h, 0.22)),
                 (250, 230, 160), 60)], blur=6)
    # swimmer: cap, body, arm arc, splash
    cx, cy = _fx(x, w, 0.50), _fy(y, h, 0.56)
    d.ellipse((cx - w * 0.30, cy - h * 0.06, cx + w * 0.30, cy + h * 0.06),
              fill=(240, 200, 170))
    d.ellipse((cx - w * 0.36, cy - h * 0.10, cx - w * 0.24, cy + h * 0.04),
              fill=(40, 90, 180))
    d.ellipse((cx + w * 0.26, cy - h * 0.04, cx + w * 0.34, cy + h * 0.04),
              fill=(240, 200, 170))
    d.arc((cx - w * 0.14, cy - h * 0.34, cx + w * 0.10, cy + h * 0.10), 300, 60,
          fill=(240, 200, 170), width=5)
    for i, (sx, sy) in enumerate(((0.20, 0.48), (0.78, 0.44), (0.90, 0.62))):
        px, py = _fx(x, w, sx), _fy(y, h, sy)
        d.ellipse((px - 3, py - 3, px + 3, py + 3), fill=(255, 255, 255))
    # stopwatch bottom-right
    wx, wy = _fx(x, w, 0.88), _fy(y, h, 0.84)
    cr = min(w, h) * 0.09
    d.ellipse((wx - cr, wy - cr, wx + cr, wy + cr), fill=(250, 250, 248),
              outline=INK, width=1)
    d.line((wx, wy, wx, wy - cr * 0.6), fill=INK, width=1)
    d.line((wx, wy, wx + cr * 0.4, wy - cr * 0.2), fill=INK, width=1)


# ---------------------------------------------------------------- card data
# (number, label, badge, title, body, why-or-None, source, status, art)
SCENES = [
    (1, "PAKISTAN \u00b7 SIEGE", "SIEGE ENDS",
     "Reko Diq siege ends: 8 killed, 1,000+ rescued",
     "Army commandos end the siege: 8 killed, all 7 gunmen dead, "
     "1,000+ workers evacuated.",
     "Canadian-run mine; 3 of the 8 dead were foreign workers.",
     "ISPR \u00b7 The News", "OFFICIAL", art_reko),
    (2, "UKRAINE \u00b7 WAR", "4 KILLED",
     "Russia hits Kyiv and Kaniv dam; 4 killed",
     "25 cruise missiles and 123 drones fired overnight; ballistic "
     "missiles hit Kyiv and Kaniv.",
     "The Kaniv dam is the town's only road across the Dnipro.",
     "Reuters \u00b7 AsiaOne", "CONFIRMED", art_kyiv),
    (3, "US \u00b7 JUSTICE", "1ST SINCE 1961",
     "Hasan executed by firing squad at Fort Hood",
     "Hasan, 56, pronounced dead at 19:17 UTC \u2014 first US military "
     "execution since 1961, first by firing squad since 1945.",
     "Ends 17 years of appeals after the 2009 attack that killed 13.",
     "US Army", "OFFICIAL", art_hasan),
    (4, "RED SEA \u00b7 WAR", "PORT HIT",
     "Houthis hit Farasan port pier",
     "Houthis hit the Farasan pier; the coalition downs a Riyadh-bound "
     "missile, then bombs Sanaa.",
     None,
     "Saudi coalition \u00b7 Xinhua", "REPORTED", art_farasan),
    (5, "UK \u00b7 INTELLIGENCE", "MI6 ESTIMATE",
     "MI6 chief: 600,000+ Russian troops killed",
     "Metreweli warns AI could speed chemical and biological weapons; "
     "Russia has 1.6m casualties.",
     None,
     "GOV.UK \u00b7 Reuters", "CONFIRMED", art_mi6),
    (6, "GULF \u00b7 SHIPPING", "33 SAFE",
     "Tanker hit off Fujairah; 33 sailors safe",
     "A projectile hits Indian tanker MT Desh Viraat off Fujairah; "
     "fire out, all 33 crew unhurt.",
     None,
     "UKMTO \u00b7 Reuters", "CONFIRMED", art_fujairah),
    (7, "CRYPTO \u00b7 MARKETS", "$41,400",
     "Bitcoin crashes below $43,000",
     "Bitcoin falls 13.8% to $41,400, its lowest since January 2024; "
     "$4bn of leveraged bets wiped out.",
     None,
     "Reuters", "REPORTED", art_bitcoin),
    (8, "QATAR \u00b7 DIPLOMACY", "DOHA FORUM",
     "Doha Forum: frustration over US-Iran war",
     "Leaders vent frustration at no exit from the US-Iran war; the "
     "UN chief condemns Israel over Gaza.",
     None,
     "AP \u00b7 Al Jazeera", "CONFIRMED", art_doha),
    (9, "LEBANON \u00b7 POLITICS", "PROTESTS",
     "Hezbollah launches Beirut protests",
     "Qassem launches protests to defend Hezbollah's \u201cexistence\u201d; "
     "supporters block Beirut roads.",
     None,
     "Devdiscourse", "REPORTED", art_hezbollah),
    (10, "GAMBIA \u00b7 ELECTION", "VOTE DAY",
     "Gambians vote: Barrow seeks third term",
     "1.1m voters cast marbles as Barrow seeks a third term; polls "
     "close at 17:00 GMT.",
     None,
     "Reuters \u00b7 IEC", "OFFICIAL", art_gambia),
    (11, "F1 \u00b7 SPORT", "POLE 1:23.956",
     "Hadjar takes maiden F1 pole",
     "Hadjar storms to a first pole in 1:23.956, beating Antonelli "
     "by 0.117s; Verstappen only fourth.",
     None,
     "Reuters \u00b7 PlanetF1", "CONFIRMED", art_f1),
    (12, "SWIMMING \u00b7 WORLD RECORD", "WR 22.65",
     "Douglass breaks 50m freestyle record twice",
     "Douglass clocks 22.69 in the heats, then 22.65 in the semi; a "
     "third world record follows in the relay.",
     None,
     "Swimming World \u00b7 NBC Sports", "CONFIRMED", art_douglass),
    (13, "SWIMMING \u00b7 WORLD RECORD", "WR 3:52.23",
     "Marchand smashes 400m medley record",
     "Marchand wins the 400m medley in 3:52.23, two seconds inside "
     "the old record \u2014 his fourth of the meet.",
     None,
     "Swimming World \u00b7 Reuters", "CONFIRMED", art_marchand),
]


def num_circle(x, y, n, r=11):
    d.ellipse((x - r, y - r, x + r, y + r), fill=INK)
    f = font("sans_b", r + 4)
    t = str(n)
    tw = d.textlength(t, font=f)
    d.text((x - tw / 2, y - r + 2), t, font=f, fill=(255, 255, 255))


def card_footer(x, y, width, source, status, src_size=9, st_size=9,
                badge_dy=-4, badge_pad_y=3, badge_dx=0):
    stw = badge_w(d, status, st_size)
    f_src = fit_font(d, "sans", source, width - stw - 8 + badge_dx,
                     src_size, minimum=7)
    d.text((x, y + 1), source, font=f_src, fill=SOFT)
    # Badge offset/padding per card size. BIG cards keep the -4px raise
    # (bottom clears the border with a thin cream gap, verified 6 Dec).
    # SMALL cards use dy=0 + slimmer padding (12px tall box): the -4px
    # raise pushed the badge top into the last body line on 8 of 10
    # small cards, so the small badge sits lower, aligned with the
    # source text, with a 1px cream gap above the card bottom border.
    # SMALL cards also shift the badge +5px right (badge_dx=5): the old
    # right edge sat 7px inside the card border / 5px inside the
    # illustration edge, so REPORTED/OFFICIAL (narrower boxes) looked
    # less flush-right than CONFIRMED. Now the badge right edge sits
    # exactly on the illustration's right edge (2px cream to the card
    # border), and the source text gains the freed 5px of breathing
    # room before the badge.
    status_badge(d, x + width + badge_dx, y + badge_dy, status, st_size,
                 pad_y=badge_pad_y)


def render_art(art, w, h):
    """Draw one illustration onto its own tile so nothing can bleed out."""
    global d, _cur_tile
    tmp = Image.new("RGB", (w, h), CREAM)
    saved = d
    d = ImageDraw.Draw(tmp)
    _cur_tile = tmp
    try:
        art(0, 0, w, h)
    finally:
        d = saved
        _cur_tile = None
    return tmp


def big_card(x, y, w, h, scene):
    n, label, badge_txt, title, body, why, source, status, art = scene
    d.rectangle((x, y, x + w, y + h), outline=INK, width=1)
    ill_h = 56
    img.paste(render_art(art, w - 2, ill_h), (x + 1, y + 1))
    d.rectangle((x + 1, y + 1, x + w - 2, y + 1 + ill_h), outline=INK, width=1)
    num_circle(x + 16, y + 16, n, 11)
    bw = badge_w(d, badge_txt, 11)
    badge(d, x + w - 6 - bw, y + 8, badge_txt, RED, 11)
    ly = y + ill_h + 6
    f_lab = font("sans_b", 11)
    d.text((x + 8, ly), label, font=f_lab, fill=RED)
    f_t = font("serif_b", 17)
    ty = ly + 14
    for ln in wrap(d, title, f_t, w - 16)[:2]:
        d.text((x + 8, ty), ln, font=f_t, fill=INK)
        ty += 19
    f_b = font("sans", 10)
    by = ty + 2
    max_body = 2 if why else 3
    end_y = para_lines(d, x + 8, by, w - 16, body, f_b, INK, leading=1.22,
                       max_lines=max_body)
    if why:
        end_y = why_lines(d, x + 8, end_y + 3, w - 16, why)
    card_footer(x + 8, y + h - 14, w - 16, source, status, src_size=10,
                st_size=9)


def small_card(x, y, w, h, scene):
    n, label, badge_txt, title, body, why, source, status, art = scene
    d.rectangle((x, y, x + w, y + h), outline=INK, width=1)
    ill_h = 44
    img.paste(render_art(art, w - 2, ill_h), (x + 1, y + 1))
    d.rectangle((x + 1, y + 1, x + w - 2, y + 1 + ill_h), outline=INK, width=1)
    num_circle(x + 13, y + 13, n, 9)
    bw = badge_w(d, badge_txt, 9)
    badge(d, x + w - 5 - bw, y + 6, badge_txt, RED, 9)
    ly = y + ill_h + 5
    f_lab = font("sans_b", 10)
    d.text((x + 7, ly), label, font=f_lab, fill=RED)
    f_t = font("serif_b", 13)
    ty = ly + 13
    for ln in wrap(d, title, f_t, w - 14)[:2]:
        d.text((x + 7, ty), ln, font=f_t, fill=INK)
        ty += 16
    f_b = font("sans", 10)
    para_lines(d, x + 7, ty + 2, w - 14, body, f_b, INK, leading=1.15,
               max_lines=3)
    card_footer(x + 7, y + h - 13, w - 14, source, status, src_size=9,
                st_size=8, badge_dy=0, badge_pad_y=2, badge_dx=5)

# ---------------------------------------------------------------- masthead
d.rectangle((M, 8, W - M, 88), fill=NAVY)
f_kick = font("sans_b", 13)
d.text((M + 8, 14), "THE WORLD IN ONE DAY", font=f_kick, fill=YELLOW)
meta = ("34 SOURCED STORIES  \u00b7  13 DRAWN SCENES  \u00b7  21 IN BRIEF"
        "  \u00b7  ALL TIMES UTC")
f_meta = fit_font(d, "sans_b", meta, 560, 12)
tw = d.textlength(meta, font=f_meta)
d.text((W - M - 8 - tw, 15), meta, font=f_meta, fill=(255, 255, 255))
f_title = fit_font(d, "serif_b", "Saturday 5 December 2026", W - 2 * M - 16, 42)
tw = d.textlength("Saturday 5 December 2026", font=f_title)
d.text(((W - tw) / 2, 26), "Saturday 5 December 2026", font=f_title,
       fill=(255, 255, 255))
sub = ("Reko Diq siege ends  \u00b7  Kyiv and Kaniv hit  \u00b7  Hasan "
       "executed  \u00b7  Bitcoin crashes  \u00b7  Gambia votes")
f_sub = fit_font(d, "sans", sub, W - 2 * M - 16, 13)
tw = d.textlength(sub, font=f_sub)
d.text(((W - tw) / 2, 74), sub, font=f_sub, fill=(230, 230, 225))
d.rectangle((M, 90, W - M, 92), fill=RED)

# ---------------------------------------------------------------- numbers strip
NY = 95
f_num_lab = font("sans_b", 12)
d.text((M + 2, NY + 1), "SATURDAY", font=f_num_lab, fill=RED)
d.text((M + 2, NY + 16), "IN NUMBERS", font=f_num_lab, fill=RED)
NUMBERS = [
    ("148", "drones + missiles at Ukraine", 2),
    ("1,000+", "rescued from Reko Diq mine", 1),
    ("$41,400", "Bitcoin's low on Saturday", 7),
    ("33", "sailors safe off Fujairah", 6),
    ("22.65", "Douglass world-record 50m free", 12),
    ("1.1m", "Gambians registered to vote", 10),
]
NX0, NX1 = M + 96, W - M
CW = (NX1 - NX0) // 6
for i, (num, cap, scene_no) in enumerate(NUMBERS):
    cx = NX0 + i * CW
    if i:
        d.line((cx - 6, NY + 2, cx - 6, NY + 44), fill=(200, 190, 170), width=1)
    f_num = fit_font(d, "serif_b", num, CW - 26, 25)
    d.text((cx, NY), num, font=f_num, fill=INK)
    draw_sup(d, cx + d.textlength(num, font=f_num) + 2, NY + 1, scene_no,
             size=11, fill=RED)
    f_cap = font("sans", 10)
    para_lines(d, cx, NY + 26, CW - 8, cap, f_cap, SOFT, leading=1.15,
               max_lines=2)
hline(d, M, W - M, 143, INK, 1)

# ---------------------------------------------------------------- timeline strip (UTC)
# Graphical timeline: a line with nodes, 6 main events, each labelled
# with its scene number as a superscript so the page reads as one system.
TY = 146
TL_H = 42
d.rectangle((M, TY, W - M, TY + TL_H), fill=TEAL)
f_tl_lab = font("sans_b", 11)
d.text((M + 8, TY + 3), "TIMELINE UTC", font=f_tl_lab, fill=YELLOW)
TIMELINE = [
    ("02:54", "Douglass WR", 12),
    ("04:56", "Tanker hit", 6),
    ("11:30", "Qassem speech", 9),
    ("13:05", "Bitcoin low", 7),
    ("19:17", "Hasan executed", 3),
    ("21:00", "NROL-132 launch", 30),
]
LINE_Y = TY + 22
d.line((M + 8, LINE_Y, W - M - 8, LINE_Y), fill=(255, 255, 255), width=1)
NX_T0, NX_T1 = M + 30, W - M - 30
f_tl = font("sans_b", 9)
for j, (tm, label, scene_no) in enumerate(TIMELINE):
    nx = NX_T0 + j * (NX_T1 - NX_T0) // (len(TIMELINE) - 1)
    d.ellipse((nx - 4, LINE_Y - 4, nx + 4, LINE_Y + 4), fill=YELLOW,
              outline=(255, 255, 255), width=1)
    txt = tm + " " + label
    tw = d.textlength(txt, font=f_tl) + d.textlength(sup_str(scene_no),
                                                    font=font("sans_b", 8))
    lx = min(max(nx - tw / 2, M + 8), W - M - 8 - tw)
    d.text((lx, TY + 30), txt, font=f_tl, fill=(255, 255, 255))
    draw_sup(d, lx + d.textlength(txt, font=f_tl), TY + 28, scene_no,
             size=8, fill=YELLOW)

# ---------------------------------------------------------------- card grid
BY, BH = 192, 186
BW = (W - 2 * M - 16) // 3
for i in range(3):
    big_card(M + i * (BW + 8), BY, BW, BH, SCENES[i])

SY, SH = 382, 144
SW = (W - 2 * M - 32) // 5
for row in range(2):
    for col in range(5):
        small_card(M + col * (SW + 8), SY + row * (SH + 4), SW, SH,
                   SCENES[3 + row * 5 + col])

# ---------------------------------------------------------------- bottom panels
PY, PH = 678, 238  # was 216; +22 px so the date-check strips drop
# 22 px and the index + map panels get roomier spacing (cards above
# PY are untouched)
MAP_W = 300
BRIEF_X = M + MAP_W + 8
BRIEF_W = W - M - BRIEF_X


def panel_header(x, y, w, left, right):
    d.rectangle((x, y, x + w, y + 24), fill=NAVY)
    f_l = fit_font(d, "sans_b", left, w * 0.62, 12)
    d.text((x + 8, y + 5), left, font=f_l, fill=(255, 255, 255))
    f_r = fit_font(d, "sans_b", right, w * 0.36, 11)
    tw = d.textlength(right, font=f_r)
    d.text((x + w - 8 - tw, y + 6), right, font=f_r, fill=YELLOW)


# ---- map panel (ocean gradient, no grid, organic coastlines)
d.rectangle((M, PY, M + MAP_W, PY + PH), outline=INK, width=1)
panel_header(M, PY, MAP_W, "WHERE IT HAPPENED", "PINS 1\u201313")
mx0, my0 = M + 1, PY + 25
mx1, my1 = M + MAP_W - 1, PY + PH - 26
vgrad(d, (mx0, my0, mx1, my1), (196, 214, 230), (168, 194, 216))
MAP_PW = mx1 - mx0
MAP_PH = MAP_PW * 150.0 / 360.0
MAP_Y0 = my0 + (my1 - my0 - MAP_PH) / 2.0


def ll(lon, lat):
    return (mx0 + (lon + 180.0) / 360.0 * MAP_PW,
            MAP_Y0 + (90.0 - lat) / 150.0 * MAP_PH)


CONTINENTS = [
    # North America
    [(-168, 66), (-158, 71), (-140, 70), (-125, 71), (-110, 73), (-95, 80),
     (-85, 69), (-76, 71), (-65, 60), (-55, 47), (-60, 44), (-70, 42),
     (-75, 35), (-80, 26), (-84, 30), (-90, 21), (-95, 16), (-97, 16),
     (-105, 20), (-112, 24), (-117, 32), (-125, 40), (-124, 49), (-135, 58),
     (-152, 58), (-162, 58), (-168, 66)],
    # Greenland
    [(-58, 64), (-48, 60), (-40, 66), (-45, 72), (-55, 76), (-62, 75),
     (-62, 70), (-58, 64)],
    # South America
    [(-80, 9), (-72, 8), (-62, 8), (-52, 5), (-44, 2), (-35, -6), (-35, -15),
     (-40, -23), (-48, -28), (-52, -33), (-58, -38), (-65, -45), (-70, -52),
     (-73, -50), (-73, -37), (-73, -25), (-77, -12), (-80, -4), (-80, 9)],
    # Eurasia (one loop, no internal seam)
    [(-10, 36), (-9, 43), (-2, 49), (2, 51), (8, 57), (12, 55), (18, 56),
     (21, 58), (24, 60), (28, 65), (32, 70), (40, 67), (48, 68), (58, 69),
     (68, 73), (78, 72), (90, 75), (105, 77), (120, 76), (135, 72),
     (150, 70), (158, 66), (168, 66), (170, 60), (162, 58), (158, 53),
     (150, 50), (142, 45), (138, 38), (132, 35), (129, 33), (126, 32),
     (122, 31), (120, 25), (116, 23), (110, 20), (108, 16), (105, 10),
     (103, 8), (100, 7), (98, 10), (95, 15), (92, 16), (90, 22), (88, 21),
     (86, 20), (83, 18), (80, 15), (77, 8), (76, 10), (74, 14), (72, 20),
     (70, 22), (67, 25), (64, 25), (61, 25), (58, 26), (56, 27), (53, 28),
     (51, 29), (49, 30), (48, 29), (47, 30), (44, 32), (42, 36), (39, 36),
     (36, 36), (33, 36), (30, 36), (32, 31), (30, 31), (25, 32), (20, 32),
     (15, 33), (11, 34), (10, 37), (5, 37), (0, 36), (-6, 35), (-10, 36)],
    # Africa
    [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-15, 11),
     (-11, 8), (-8, 5), (-4, 5), (2, 6), (6, 4), (9, 4), (9, -1), (12, -5),
     (13, -10), (12, -17), (14, -22), (16, -28), (19, -34), (25, -34),
     (28, -32), (32, -28), (35, -22), (38, -18), (40, -12), (42, -5),
     (45, 0), (48, 5), (51, 10), (48, 11), (44, 12), (41, 14), (39, 18),
     (37, 22), (35, 28), (32, 31), (28, 32), (22, 33), (15, 33), (10, 37),
     (5, 37), (0, 36), (-6, 35)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33), (129, -32),
     (132, -32), (136, -35), (138, -35), (140, -38), (145, -38), (147, -39),
     (150, -37), (153, -32), (153, -27), (151, -24), (149, -20), (146, -19),
     (143, -17), (142, -14), (142, -11), (137, -12), (135, -12), (132, -11),
     (130, -13), (126, -14), (124, -15), (122, -17), (120, -20), (117, -20),
     (114, -22), (113, -22)],
    # Japan
    [(130, 31), (132, 33), (134, 34), (136, 35), (138, 35), (140, 36),
     (140, 39), (141, 41), (142, 43), (144, 44), (143, 42), (141, 40),
     (139, 38), (137, 37), (135, 35), (133, 34), (131, 33), (130, 31)],
    # Indonesia (thin island chain)
    [(95, 5), (97, 5), (100, 0), (102, -2), (104, -4), (106, -6), (110, -7),
     (114, -8), (118, -9), (122, -9), (126, -9), (130, -8), (134, -8),
     (138, -8), (140, -8), (141, -6), (140, -3), (138, 0), (135, 0),
     (132, -1), (130, 0), (128, 1), (126, 1), (124, 1), (122, 1), (120, 1),
     (118, 0), (116, -1), (114, -2), (112, 0), (110, 2), (108, 4), (106, 5),
     (104, 5), (102, 4), (100, 3), (98, 4), (96, 5), (95, 5)],
    # New Zealand
    [(167, -45), (170, -43), (173, -41), (175, -38), (177, -38), (174, -41),
     (172, -43), (169, -46), (167, -45)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-1, 51),
     (-3, 50), (-5, 50)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (49, -20), (47, -25), (45, -25),
     (44, -20), (44, -16)],
]
for poly in CONTINENTS:
    d.polygon([ll(lon, lat) for lon, lat in poly], fill=LAND)
ey = ll(0, 0)[1]
for gx in range(int(mx0), int(mx1), 8):
    d.line((gx, ey, gx + 4, ey), fill=(150, 170, 190), width=1)
PINS = {
    1: (61.5, 29.2), 2: (30.5, 50.5), 3: (-97.8, 31.1), 4: (42.1, 16.7),
    5: (-0.1, 51.5), 6: (56.3, 25.1), 7: (-74.0, 40.7), 8: (51.5, 25.3),
    9: (35.5, 33.9), 10: (-16.6, 13.5), 11: (54.4, 24.5),
    12: (116.4, 39.9), 13: (116.4, 39.9),
}
PIN_SHIFT = {1: (12, -12), 3: (0, -10), 4: (-16, 12), 6: (16, -2),
             7: (0, -10), 8: (-16, -12), 11: (2, 14), 12: (-14, -10),
             13: (14, 10)}
for n, (lon, lat) in PINS.items():
    tx, ty = ll(lon, lat)
    dx, dy = PIN_SHIFT.get(n, (0, 0))
    cx, cy = tx + dx, ty + dy
    if (dx, dy) != (0, 0):
        d.line((cx, cy, tx, ty), fill=(120, 60, 60), width=1)
        d.ellipse((tx - 2, ty - 2, tx + 2, ty + 2), fill=(120, 60, 60))
    d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=RED,
              outline=(255, 255, 255), width=1)
    f_p = font("sans_b", 8)
    t = str(n)
    tw = d.textlength(t, font=f_p)
    d.text((cx - tw / 2, cy - 5), t, font=f_p, fill=(255, 255, 255))
f_cap = font("sans", 9)
para_lines(d, M + 8, PY + PH - 24, MAP_W - 16,
           "Pins match scenes 1\u201313. Pins 4, 6, 8, 11 cluster in the "
           "Gulf; pins 12\u201313 both Beijing.", f_cap, SOFT, leading=1.2,
           max_lines=2)

# ---- brief panel
d.rectangle((BRIEF_X, PY, BRIEF_X + BRIEF_W, PY + PH), outline=INK, width=1)
panel_header(BRIEF_X, PY, BRIEF_W, "ALSO ON SATURDAY 5 DECEMBER",
             "21 MORE STORIES \u00b7 ALL SOURCED")
# (number, topic, text, source) -- numbers 14-34 continue the card grid
# so the whole page reads as one system. 21 briefs: 13 scenes + 21 = 34.
BRIEFS = [
    (14, "ZAPORIZHZHIA", "Local ceasefire begins; repairs start",
     "ROSATOM"),
    (15, "CHANNEL 4", "Board shake-up amid documentary row", "REUTERS"),
    (16, "INDIA-US", "Sitharaman: trade talks have resumed", "CNN-NEWS18"),
    (17, "ARAMCO", "Saudi cuts Asia oil prices for a third month", "BLOOMBERG"),
    (18, "NAURU", "HIV tests ordered for arrivals from Fiji", "AFP"),
    (19, "TEXAS", "Tornado hits Nacogdoches; homes damaged", "FOX WEATHER"),
    (20, "CHELSEA", "Thrash Liverpool 3-0 at Stamford Bridge", "THE TIMES"),
    (21, "SWIMMING", "Walsh keeps fly crown; Forrester wins",
     "SWIMMING WORLD"),
    (22, "AWARDS", "Asia Artist Awards: Longshot, Ourbirthday win",
     "STARNEWS"),
    (23, "MARS", "Hidden glaciers found in craters; cliffs 200m high",
     "PHYS.ORG"),
    (24, "MICROBES", "Engineered microbes turn crop waste into chemicals",
     "PHYS.ORG"),
    (25, "EYES", "Study finds new target to slow diabetic eye disease",
     "NATURE"),
    (26, "GAZA", "Floods swamp 12 camps; meningitis cases quadruple",
     "AL JAZEERA"),
    (27, "VERMONT", "Wider opioid therapy tied to ~310 lives saved",
     "MEDICALXPRESS"),
    (28, "QUAKE", "M6.1 quake hits southern East Pacific Rise", "THE WATCHERS"),
    (29, "HUANG", "Said \u201cdon't recall\u201d 260 times in House testimony",
     "AP"),
    (30, "SPACE", "SpaceX launches NROL-132 at 21:00 UTC",
     "SPACEFLIGHT NOW"),
    (31, "NBA CUP", "Hawks, Spurs reach semis; Wembanyama 40 pts", "USA TODAY"),
    (32, "BIG 12", "Utah 34-33 Texas Tech, walk-off TD wins final Big 12",
     "YARDBARKER"),
    (33, "ASHES", "Head 170, Australia 349; England 207/6, day 4", "CRICBUZZ"),
    (34, "KOREA RAIN", "Rare winter downpour; 120mm+ in places", "KMA"),
]
COLW = (BRIEF_W - 16 - 12) // 2
ROW_PITCH = 18  # was 16; loosened with the +22 px panel height


def _brief_row_width(size):
    """Widest row total at the given font size (number + topic + text)."""
    worst = 0
    for n, topic, text, src in BRIEFS:
        f_t = font("sans_b", size)
        f_x = font("sans", size)
        f_s = font("sans_b", size)
        total = (d.textlength(str(n) + " ", font=f_t)
                 + d.textlength(topic + " ", font=f_t)
                 + d.textlength(text, font=f_x)
                 + d.textlength("  " + src, font=f_s))
        worst = max(worst, total)
    return worst


# One uniform size for every row (9 if it all fits, else 8, else 7).
BRIEF_SIZE = 9
while BRIEF_SIZE > 7 and _brief_row_width(BRIEF_SIZE) > COLW:
    BRIEF_SIZE -= 1
for idx, (n, topic, text, src) in enumerate(BRIEFS):
    col = idx // 11
    row = idx % 11
    bx = BRIEF_X + 8 + col * (COLW + 12)
    by = PY + 28 + row * ROW_PITCH
    if row:
        d.line((bx, by - 4, bx + COLW, by - 4), fill=(220, 210, 190), width=1)
    size = BRIEF_SIZE
    f_t = font("sans_b", size)
    f_x = font("sans", size)
    f_s = font("sans_b", size)
    d.text((bx, by), str(n) + " ", font=f_t, fill=RED)
    tx = bx + d.textlength(str(n) + " ", font=f_t)
    d.text((tx, by), topic + " ", font=f_t, fill=RED)
    tx += d.textlength(topic + " ", font=f_t)
    d.text((tx, by), text, font=f_x, fill=INK)
    sw = d.textlength(src, font=f_s)
    d.text((bx + COLW - sw, by), src, font=f_s, fill=SOFT)

# ---------------------------------------------------------------- date-check strips
DY = PY + PH + 6
d.rectangle((M, DY, W - M, DY + 36), fill=(200, 90, 10))
lab = "DATE CHECK \u2014 NOT 5 DEC, SO LEFT OUT:"
f_lab = font("sans_b", 11)
d.text((M + 8, DY + 3), lab, font=f_lab, fill=(255, 255, 255))
ex1 = ("4 Dec: Fujian tunnel fire kills 26 \u00b7 F-16 lost off Hormuz \u00b7 "
       "Bolton jailed \u00b7 Yoon term cut to 23 yrs \u00b7 Waltz named \u00b7 "
       "Duterte verdict date set")
f_ex = fit_font(d, "sans", ex1, W - 2 * M - 16, 10)
d.text((M + 8, DY + 18), ex1, font=f_ex, fill=(255, 255, 255))
RY = DY + 38
d.rectangle((M, RY, W - M, RY + 18), fill=RED)
ex2 = ("EXCLUDED \u2014 3 Dec: Vietnam FDI data \u00b7 Sarov blast \u00b7 "
       "2 Dec: Gaia DR4 \u00b7 Spotify Wrapped \u00b7 1 Dec: \u201cslopaganda\u201d "
       "\u00b7 Ashes result (day 5, 6 Dec)")
f_ex2 = fit_font(d, "sans", ex2, W - 2 * M - 16, 10)
d.text((M + 8, RY + 3), ex2, font=f_ex2, fill=(255, 255, 255))

# ---------------------------------------------------------------- footer
# Cream band below the EXCLUDED strip; both lines are vertically
# centred in it (the band is slimmer now that the strips moved down).
BAND_TOP = RY + 18
BAND_BOT = H
foot_l = ("All 34 stories occurred or broke on Saturday 5 December 2026 "
          "(UTC). Illustrations are drawn editorial artwork, not photos.")
foot_r = ("CONFIRMED 2+ outlets \u00b7 OFFICIAL agency/data \u00b7 REPORTED "
          "single outlet")
f_fl = fit_font(d, "sans", foot_l, 540, 10)
f_fr = fit_font(d, "sans_b", foot_r, 440, 9)


def _vtext_y(text, font):
    """Top y that centres `text` vertically in the footer band."""
    bb = d.textbbox((0, 0), text, font=font)
    th = bb[3] - bb[1]
    return BAND_TOP + (BAND_BOT - BAND_TOP - th) // 2 - bb[1]


# left line, vertically centred
d.text((M + 2, _vtext_y(foot_l, f_fl)), foot_l, font=f_fl, fill=SOFT)

# right legend: small colour squares in the badge colours in front of
# each status word, so the legend reads visually with the card badges
LEG = [("CONFIRMED", GREEN, " 2+ outlets"),
       ("OFFICIAL", BLUE, " agency/data"),
       ("REPORTED", BROWN, " single outlet")]
SEP = " \u00b7 "
SQ, GAP = 9, 4
leg_w = 0
for _i, (word, _c, tail) in enumerate(LEG):
    leg_w += SQ + GAP + d.textlength(word + tail, font=f_fr)
    if _i:
        leg_w += d.textlength(SEP, font=f_fr)
_ty = _vtext_y(foot_r, f_fr)
_bb = d.textbbox((0, 0), foot_r, font=f_fr)
_th = _bb[3] - _bb[1]
_sq_y = _ty + _bb[1] + (_th - SQ) // 2
_x = W - M - 2 - leg_w
for _i, (word, col, tail) in enumerate(LEG):
    if _i:
        d.text((_x, _ty), SEP, font=f_fr, fill=SOFT)
        _x += d.textlength(SEP, font=f_fr)
    d.rectangle((_x, _sq_y, _x + SQ, _sq_y + SQ), fill=col)
    _x += SQ + GAP
    d.text((_x, _ty), word + tail, font=f_fr, fill=SOFT)
    _x += d.textlength(word + tail, font=f_fr)

# ---------------------------------------------------------------- save
out = _out_dir()
os.makedirs(out, exist_ok=True)
path = os.path.join(out, "entry.png")
img.save(path, "PNG", optimize=True)
print("entry.png saved", img.size, os.path.getsize(path), "bytes")
