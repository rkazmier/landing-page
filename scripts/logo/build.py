"""
Generator plików logo Steel Valley — znak „wieniec z bruzd i dno pocisku”
(kierunek „Gunmetal & Brass”, wspólny z events.steel-valley.pl).

Znak: sześć skręconych mosiężnych elementów (bruzdy gwintu) i w środku dno pocisku
z sześcioma płytkimi wyciskami bruzd na obwodzie. Wyciski mają długość złotych
elementów i są przesunięte wzdłuż ich skrętu. Kropka w środku: czerwona na jasnym
dnie (wersja na ciemne tło), biała na ciemnym dnie (wersja na jasne tło).

Wynik:
  src/assets/logo/*.svg       — wektorowe źródła do strony i innych materiałów
  public/favicon.svg          — favicon (znak na grafitowym kafelku)
  public/favicon.ico          — fallback 16/32/48 px
  public/apple-touch-icon.png — 180 px

Uruchomienie (z katalogu repozytorium):
  pip install fonttools brotli
  python3 scripts/logo/build.py
Wymaga: rsvg-convert i ImageMagick (convert) do plików PNG/ICO.
Napisy w logo poziomym są zamieniane na krzywe z fontów Archivo Expanded i JetBrains Mono
(public/fonts/), więc pliki SVG nie zależą od zainstalowanych fontów.
"""
import math
import pathlib
import subprocess
import tempfile

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = pathlib.Path(__file__).resolve().parents[2]
ASSETS = ROOT / "src/assets/logo"
PUBLIC = ROOT / "public"

# ---- Kolory (tokens.css) ----
BRASS = "#C9A15A"        # --color-highlight
BRASS_TEXT = "#8A6420"   # --color-brass-text
RED = "#E0482E"          # --color-signal
INK = "#0E1114"          # --color-dark
DISC_LIGHT = "#D9DEE3"   # dno pocisku na ciemne tło
DISC_DARK = "#2C343D"    # dno pocisku na jasne tło
LIGHT_TEXT = "#E9ECEF"
DARK_TEXT = "#12161A"

# ---- Geometria znaku (układ 120 × 120, środek 60,60) ----
N = 6                    # liczba elementów wieńca i wycisków
STEP = 360 / N
SPAN = 40                # kąt złotego elementu (2/3 kroku)
TWIST = 22               # skręt elementu między r=38 a r=57
R_IN, R_OUT = 38, 57     # wieniec
R_DISC = 26              # dno pocisku
DOT = 5                  # kropka w środku
OFFSET = TWIST * (R_DISC - R_IN) / (R_OUT - R_IN)  # wyciski „po linii skrętu”


def pt(r, a):
    a = math.radians(a)
    return 60 + r * math.cos(a), 60 + r * math.sin(a)


def f(p):
    return f"{p[0]:.2f} {p[1]:.2f}"


def ring_path():
    out = ""
    for k in range(N):
        a = k * STEP - 90
        ps = [pt(R_IN, a), pt(R_IN, a + SPAN), pt(R_OUT, a + SPAN + TWIST), pt(R_OUT, a + TWIST)]
        out += "M" + " L".join(f(p) for p in ps) + "Z"
    return out


def disc_path(depth):
    t = TWIST * depth / (R_OUT - R_IN)
    n0s = [k * STEP - 90 + OFFSET for k in range(N)]
    r, ri = R_DISC, R_DISC - depth
    d = "M" + f(pt(r, n0s[0]))
    for k in range(N):
        n0 = n0s[k]
        n1 = n0 + SPAN
        nx = n0s[(k + 1) % N] + (360 if k == N - 1 else 0)
        d += (f" L{f(pt(ri, n0 - t))} A{ri} {ri} 0 0 1 {f(pt(ri, n1 - t))}"
              f" L{f(pt(r, n1))} A{r} {r} 0 0 1 {f(pt(r, nx))}")
    return d + "Z"


def mark_body(disc, dot, depth=3.5, dot_r=DOT, ring=BRASS):
    return (f'<path fill="{ring}" d="{ring_path()}"/>'
            f'<path fill="{disc}" d="{disc_path(depth)}"/>'
            f'<circle cx="60" cy="60" r="{dot_r}" fill="{dot}"/>')


ON_DARK = dict(disc=DISC_LIGHT, dot=RED)
ON_LIGHT = dict(disc=DISC_DARK, dot="#FFFFFF")


def svg(viewbox, body, title, w=None, h=None):
    size = f' width="{w}" height="{h}"' if w else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{viewbox}"{size} role="img">'
            f"<title>{title}</title>{body}</svg>\n")


# ---- Napisy jako krzywe ----
def text_path(font_file, text, size, tracking_em, x, baseline):
    """Zwraca (d, szerokość) napisu złożonego z konturów glifów."""
    font = TTFont(font_file)
    cmap = font.getBestCmap()
    gs = font.getGlyphSet()
    scale = size / font["head"].unitsPerEm
    pen = SVGPathPen(gs)
    cursor = 0.0
    for ch in text:
        name = cmap[ord(ch)]
        tp = TransformPen(pen, (scale, 0, 0, -scale, x + cursor, baseline))
        gs[name].draw(tp)
        cursor += font["hmtx"][name][0] * scale + tracking_em * size
    return pen.getCommands(), cursor - tracking_em * size


def cap_height(font_file, size):
    font = TTFont(font_file)
    gs = font.getGlyphSet()
    bp = BoundsPen(gs)
    gs[font.getBestCmap()[ord("H")]].draw(bp)
    return bp.bounds[3] * size / font["head"].unitsPerEm


def lockup(colors, text, label, title):
    display = PUBLIC / "fonts/archivo-expanded-700.woff2"
    mono = PUBLIC / "fonts/jetbrains-mono-500.woff2"
    x0 = 120 + 22
    size1, size2 = 40, 13
    ch1, ch2 = cap_height(display, size1), cap_height(mono, size2)
    gap = 13
    top = (120 - (ch1 + gap + ch2)) / 2
    d1, w1 = text_path(display, "Steel Valley", size1, -0.02, x0, top + ch1)
    d2, w2 = text_path(mono, "LONG RANGE", size2, 0.16, x0, top + ch1 + gap + ch2)
    width = x0 + max(w1, w2) + 4
    body = (mark_body(**colors)
            + f'<path fill="{text}" d="{d1}"/>'
            + f'<path fill="{label}" d="{d2}"/>')
    return svg(f"0 0 {width:.0f} 120", body, title)


def tile(size_vb=120, scale=0.84):
    # znak na grafitowym kafelku; głębsze wyciski i większa kropka do małych rozmiarów
    return (f'<rect width="{size_vb}" height="{size_vb}" rx="{26 * size_vb / 120:.0f}" fill="{INK}"/>'
            f'<g transform="translate({size_vb / 2} {size_vb / 2}) scale({scale * size_vb / 120}) translate(-60 -60)">'
            f'{mark_body(depth=6, dot_r=8, **ON_DARK)}</g>')


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print("zapisano", path.relative_to(ROOT))


def main():
    vb = "0 0 120 120"
    write(ASSETS / "steel-valley-znak.svg",
          svg(vb, mark_body(**ON_DARK), "Steel Valley — znak (na ciemne tło)"))
    write(ASSETS / "steel-valley-znak-jasne-tlo.svg",
          svg(vb, mark_body(**ON_LIGHT), "Steel Valley — znak (na jasne tło)"))
    mono = ('<defs><mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="120" height="120">'
            '<rect width="120" height="120" fill="#fff"/>'
            f'<circle cx="60" cy="60" r="{DOT}" fill="#000"/></mask></defs>'
            f'<g fill="#000" mask="url(#m)"><path d="{ring_path()}"/><path d="{disc_path(3.5)}"/></g>')
    write(ASSETS / "steel-valley-znak-mono.svg", svg(vb, mono, "Steel Valley — znak jednokolorowy"))
    write(ASSETS / "steel-valley-logo-poziome-ciemne-tlo.svg",
          lockup(ON_DARK, LIGHT_TEXT, BRASS, "Steel Valley Long Range"))
    write(ASSETS / "steel-valley-logo-poziome-jasne-tlo.svg",
          lockup(ON_LIGHT, DARK_TEXT, BRASS_TEXT, "Steel Valley Long Range"))
    fav = svg(vb, tile(), "Steel Valley")
    write(ASSETS / "favicon.svg", fav)
    write(PUBLIC / "favicon.svg", fav)

    # ---- Rastry ----
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        (tmp / "fav.svg").write_text(fav)
        pngs = []
        for s in (16, 32, 48):
            p = tmp / f"f{s}.png"
            subprocess.run(["rsvg-convert", "-w", str(s), "-h", str(s), "-o", p, tmp / "fav.svg"], check=True)
            pngs.append(str(p))
        subprocess.run(["convert", *pngs, PUBLIC / "favicon.ico"], check=True)
        print("zapisano public/favicon.ico")
        # apple-touch-icon: pełny kwadrat (iOS sam zaokrągla rogi)
        touch = svg("0 0 180 180",
                    f'<rect width="180" height="180" fill="{INK}"/>'
                    f'<g transform="translate(90 90) scale(1.2) translate(-60 -60)">{mark_body(**ON_DARK)}</g>',
                    "Steel Valley")
        (tmp / "touch.svg").write_text(touch)
        subprocess.run(["rsvg-convert", "-w", "180", "-h", "180", "-o", PUBLIC / "apple-touch-icon.png", tmp / "touch.svg"], check=True)
        print("zapisano public/apple-touch-icon.png")


if __name__ == "__main__":
    main()
