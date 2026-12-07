"""Template Manim (+ manim-slides) Craft AI — style « Présentation Plateforme 2026 ».

Sources : CraftAI_BrandBook_update.pdf (palette, logo) et « Craft.AI _ Présentation Plateforme 2026.pptx »
(mise en page, typos Space Grotesk / Inter, composants).

Principes de la maquette
  - fond clair, texte bleu nuit, bright purple en accent ; l'orange n'apparaît qu'en petits détails ;
  - en-tête : kicker en petites capitales (« PRÉSENTATION ») + titre Space Grotesk gras + logo en haut à droite ;
  - pied : « ©Craft AI - Confidentiel » à la verticale sur le bord gauche, numéro de page en bas à droite ;
  - séparateurs « PARTIE 0X. » : pastille, flèche ↖, grand titre violet.
Tout ce qui est propre à un client / un rendez-vous (logo, nom, date, lien…) est un PARAMÈTRE de `cover`.

    class MaPresentation(CraftSlide):
        deck_title = "Présentation"
        def construct(self):
            self.cover("L'excellence dans\\nl'IA de Confiance", client="ACME", meta="ACME . Assistant IA . RDV #1")
            self.part(1, "Tour de table", "Qui êtes-vous ?")
            self.content("Titre", self.bullets(["Point 1", "Point 2"]), kicker="Description")
"""
from __future__ import annotations

import hashlib
import os
import textwrap

import manimpango
from manim import *  # noqa: F401,F403
from manim_slides import Slide
from PIL import Image, ImageDraw

# --------------------------------------------------------------------------
# Palette (brand book p.16 + thème du deck Plateforme)
# --------------------------------------------------------------------------
BRIGHT_PURPLE = "#4D4DF4"   # couleur primaire
BLACK_PURPLE = "#11101D"
MIDNIGHT_BLUE = "#000E5C"
LAVANDE = "#F0F2FF"
WHITE_SMOKE = "#F8F8FA"
BLANC = "#FFFFFF"
ORANGE = "#FFD078"          # complémentaire — petits détails uniquement
ORANGE_MID = "#EDB483"
ORANGE_LIGHT = "#FFD0A3"

TEXT = "#00093C"            # titres et texte courant
TEXT_SOFT = "#001848"       # paragraphes
KICKER = "#303397"          # sur-titre
TILE = "#F3F3FF"            # tuiles claires (bento)
CUBE_SIDE = "#D3D3FF"
LAVENDER_ON_DARK = "#BCBAFF"
GREY_TEXT = "#8A8A96"
GREY_NAVY = "#4B5070"        # texte secondaire (descriptions)
RULE = "#D9D9E4"            # filets fins
RED = "#CC0000"             # « non inclus » (tableau de prix)
STACK = ["#D5D5FF", "#B2B2FF", "#7979FD", "#4D4DF4"]   # dégradé de la pile « plateforme »
BG = "#FDFDFD"

# --------------------------------------------------------------------------
# Typographies : Space Grotesk (titres) + Inter (textes) — polices du deck Plateforme.
# Absentes ⇒ repli sur Helvetica Neue / Arial. Installation : `brew install --cask font-space-grotesk font-inter`
# --------------------------------------------------------------------------
_INSTALLED = set(manimpango.list_fonts())


def _pick(*candidates: str) -> str:
    for name in candidates:
        if name in _INSTALLED:
            return name
    return "sans-serif"


FONT_HEADING = os.environ.get("CRAFT_FONT_HEADING") or _pick("Space Grotesk", "GT America Extended",
                                                             "Helvetica Neue", "Arial")
FONT_BODY = os.environ.get("CRAFT_FONT_BODY") or _pick("Inter", "TT Commons", "Helvetica Neue", "Arial")
FONT_NUMBER = FONT_HEADING

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "media", "craft_cache")

# --------------------------------------------------------------------------
# Repère « slide » : positions en % de la largeur/hauteur, comme dans le .pptx (origine en haut à gauche)
# --------------------------------------------------------------------------
SW, SH = 14.2222, 8.0


def X(p: float) -> float:
    return -SW / 2 + p / 100 * SW


def Y(p: float) -> float:
    return SH / 2 - p / 100 * SH


def pt(p: float) -> float:
    """Corps de police équivalent à `p` points sur une slide PowerPoint 16:9 de 10 pouces."""
    return p * 1.27


def put(m: Mobject, x: float, y: float, anchor=UL) -> Mobject:
    """Place `m` par son coin (haut-gauche par défaut) à (x %, y %) de la slide."""
    return m.move_to([X(x), Y(y), 0], aligned_edge=anchor)


# --------------------------------------------------------------------------
# Texte
# --------------------------------------------------------------------------
_CRISP = 4  # rendu Pango x4 puis réduction : évite les espaces/kernings écrasés aux petites tailles


def _text(text, font, size, **kw) -> Text:
    # Pango coupe les lignes trop larges : on réduit le facteur de netteté pour les gros corps et les longues lignes
    longest = max(len(line) for line in text.split("\n")) or 1
    k = max(1, min(_CRISP, int(160 / size), int(2600 / (longest * size * 0.6))))
    return Text(text, font=font, font_size=size * k, **kw).scale(1 / k)


def heading(text, size=40, color=TEXT, weight=BOLD, **kw) -> Text:
    """Typo de titrage (Space Grotesk) — gras par défaut."""
    return _text(text, FONT_HEADING, size, weight=weight, color=color, **kw)


def body(text, size=24, color=TEXT, weight=NORMAL, **kw) -> Text:
    """Typo de paragraphe (Inter)."""
    return _text(text, FONT_BODY, size, weight=weight, color=color, **kw)


def label(text, size=12, color=KICKER) -> Text:
    """Sur-titre en petites capitales (« PRÉSENTATION »)."""
    return _text(text.upper(), FONT_HEADING, size, weight=BOLD, color=color)


# --------------------------------------------------------------------------
# Logo & icônes — fichiers officiels de assets/ (svg prioritaire, sinon png)
# --------------------------------------------------------------------------


def _asset(name: str) -> str | None:
    for ext in ("svg", "png"):
        p = os.path.join(ASSETS, f"{name}.{ext}")
        if os.path.exists(p):
            return p
    return None


def _load(path: str, height: float | None = None, width: float | None = None) -> Mobject:
    m = SVGMobject(path) if path.endswith(".svg") else ImageMobject(path)
    if width is not None:
        m.set_width(width)
    elif height is not None:
        m.set_height(height)
    return m


def cube_icon(height=1.0) -> Mobject:
    """Pictogramme Craft AI seul."""
    p = _asset("icon")
    return _load(p, height=height) if p else VGroup()


def logo(dark=False, height=None, width=None, vertical=False) -> Mobject:
    """Logotype Craft.AI. `dark=True` pour fond sombre / violet (blanc + .AI lavande)."""
    name = "logo_vertical" if vertical else ("logo_dark" if dark else "logo_light")
    p = _asset(name)
    if p is None:
        raise FileNotFoundError(f"assets/{name}.png|svg manquant")
    if height is None and width is None:
        height = 0.5
    return _load(p, height=height, width=width)


def nw_arrow(size=0.5, color=BRIGHT_PURPLE, stroke=4) -> VGroup:
    """Flèche ↖ de la marque (séparateurs de partie, puces)."""
    h = size / 2
    a = size * 0.62
    shaft = Line([h, -h, 0], [-h, h, 0], color=color, stroke_width=stroke)
    arms = VGroup(Line([-h, h, 0], [-h + a, h, 0], color=color, stroke_width=stroke),
                  Line([-h, h, 0], [-h, h - a, 0], color=color, stroke_width=stroke))
    return VGroup(shaft, arms)


def check(size=0.2, color=TEXT, stroke=3) -> VMobject:
    m = VMobject(color=color, stroke_width=stroke)
    m.set_points_as_corners([[-0.5, 0.0, 0], [-0.15, -0.38, 0], [0.55, 0.45, 0]])
    return m.scale(size)


def cross(size=0.2, color=RED, stroke=3) -> VGroup:
    return VGroup(Line([-0.45, -0.45, 0], [0.45, 0.45, 0], color=color, stroke_width=stroke),
                  Line([-0.45, 0.45, 0], [0.45, -0.45, 0], color=color, stroke_width=stroke)).scale(size)


def portrait(path: str, diameter=1.0) -> Mobject:
    """Photo recadrée en disque."""
    os.makedirs(CACHE, exist_ok=True)
    key = hashlib.md5(f"v2{path}{os.path.getmtime(path)}".encode()).hexdigest()[:10]
    out = os.path.join(CACHE, f"portrait_{key}.png")
    if not os.path.exists(out):
        im = Image.open(path).convert("RGBA")
        box = im.getchannel("A").getbbox()            # photo déjà détourée : on retire les marges transparentes
        if box:
            im = im.crop(box)
        s = min(im.size)
        l, t = (im.width - s) // 2, (im.height - s) // 2
        im = im.crop((l, t, l + s, t + s)).resize((512, 512))
        flat = Image.new("RGBA", (512, 512), TILE)
        flat.alpha_composite(im)
        mask = Image.new("L", (512, 512), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, 511, 511), fill=255)
        flat.putalpha(mask)
        flat.save(out)
    return ImageMobject(out).set_height(diameter)


# --------------------------------------------------------------------------
# Composants
# --------------------------------------------------------------------------


def pill(text, kind="primary", size=18) -> VGroup:
    """Bouton : primary (aplat bright purple), soft (lavande), outline (midnight)."""
    styles = {
        "primary": dict(fill=BRIGHT_PURPLE, txt=BLANC, stroke=None),
        "soft": dict(fill=LAVANDE, txt=BRIGHT_PURPLE, stroke=None),
        "outline": dict(fill=None, txt=MIDNIGHT_BLUE, stroke=MIDNIGHT_BLUE),
    }[kind]
    t = body(text + "  →", size=size, color=styles["txt"], weight=MEDIUM)
    box = RoundedRectangle(width=t.width + 0.7, height=t.height + 0.5, corner_radius=(t.height + 0.5) / 2)
    if styles["fill"]:
        box.set_fill(styles["fill"], 1).set_stroke(width=0)
    else:
        box.set_fill(opacity=0).set_stroke(styles["stroke"], 1.5)
    t.move_to(box)
    return VGroup(box, t)


def tag(text, size=14) -> VGroup:
    """Étiquette contour arrondi (« Banque & Assurance »)."""
    t = body(text, size=size, color=BRIGHT_PURPLE)
    box = RoundedRectangle(width=t.width + 0.5, height=t.height + 0.3, corner_radius=(t.height + 0.3) / 2,
                           stroke_color=BRIGHT_PURPLE, stroke_width=1.2, fill_opacity=0)
    return VGroup(box, t.move_to(box))


def badge(text="PARTIE 01.", size=pt(9)) -> VGroup:
    """Pastille pleine bright purple, texte blanc gras (« PARTIE 01. »)."""
    t = heading(text.upper(), size=size, color=BLANC)
    box = RoundedRectangle(width=t.width + 0.34, height=t.height + 0.26, corner_radius=0.06,
                           fill_color=BRIGHT_PURPLE, fill_opacity=1, stroke_width=0)
    return VGroup(box, t.move_to(box))


def highlight(mob, color=ORANGE, thickness=4) -> VGroup:
    """Soulignement orange sous un mot (détail « complémentaire »)."""
    line = Line(mob.get_corner(DL) + DOWN * 0.04, mob.get_corner(DR) + DOWN * 0.04,
                color=color, stroke_width=thickness)
    return VGroup(mob, line)


def card(content: Mobject, fill=BLANC, width=None, height=None, pad=0.5, radius=0.15) -> VGroup:
    """Carte à fond plein, coins arrondis, ombre légère."""
    w = width or content.width + 2 * pad
    h = height or content.height + 2 * pad
    shadow = RoundedRectangle(width=w, height=h, corner_radius=radius, fill_color="#000000",
                              fill_opacity=0.06, stroke_width=0).shift(DOWN * 0.06)
    box = RoundedRectangle(width=w, height=h, corner_radius=radius, fill_color=fill, fill_opacity=1,
                           stroke_color=LAVANDE if fill == BLANC else fill, stroke_width=1)
    content.move_to(box)
    return VGroup(shadow, box, content)


def tile(x, y, w, h, value: str = "", text: str = "", accent=False, value_size=pt(18), text_size=13,
         wrap: int | None = None, items: list[tuple[str, str]] | None = None, value_color: str | None = None) -> VGroup:
    """Tuile « bento » positionnée en % de la slide : grand chiffre + légende, centrés.
    `accent=True` : aplat bright purple, texte blanc (la tuile « message »)."""
    bw, bh = w / 100 * SW, h / 100 * SH
    box = RoundedRectangle(width=bw, height=bh, corner_radius=0.16, fill_color=BRIGHT_PURPLE if accent else TILE,
                           fill_opacity=1, stroke_width=0)
    put(box, x, y)
    ink, ink2 = (BLANC, BLANC) if accent else (value_color or BRIGHT_PURPLE, MIDNIGHT_BLUE)
    parts = []
    wrap = wrap or max(10, int((bw - 0.5) / (text_size * 0.0072)))
    for v_, t_ in (items or [(value, text)]):
        if v_:
            parts.append(heading(v_, size=value_size, color=ink))
        if t_:
            parts.append(body(textwrap.fill(t_, wrap), size=text_size, color=ink2, line_spacing=0.95))
    col = VGroup(*parts).arrange(DOWN, buff=0.14)
    if col.width > bw - 0.3:
        col.scale_to_fit_width(bw - 0.3)
    if col.height > bh - 0.2:
        col.scale_to_fit_height(bh - 0.2)
    col.move_to(box)
    return VGroup(box, col)


def feature_cards(items: list[tuple[str, str]], width=13.1, gap=0.3, numbered=True, min_height=2.6) -> VGroup:
    """Rangée de cartes lavande : numéro, titre (Space Grotesk) et description (Inter)."""
    n = len(items)
    cw = (width - gap * (n - 1)) / n
    avail = cw - 0.9
    wrap_t, wrap_d = int(avail / 0.17), int(avail / 0.108)
    cols = []
    for i, (title, sub) in enumerate(items, 1):
        parts = []
        if numbered:
            parts.append(heading(f"{i:02d}", size=pt(11), color=BRIGHT_PURPLE))
            parts.append(Line(ORIGIN, RIGHT * 0.5, color=ORANGE, stroke_width=4))
        parts.append(heading(textwrap.fill(title, wrap_t), size=22, color=TEXT, line_spacing=0.9))
        if sub:
            parts.append(body(textwrap.fill(sub, wrap_d), size=18, color=TEXT_SOFT, line_spacing=0.95))
        cols.append(VGroup(*parts).arrange(DOWN, aligned_edge=LEFT, buff=0.22))
    h = max(min_height, max(c.height for c in cols) + 0.9)
    boxes = VGroup(*[RoundedRectangle(width=cw, height=h, corner_radius=0.16, fill_color=TILE,
                                      fill_opacity=1, stroke_width=0) for _ in items]).arrange(RIGHT, buff=gap)
    out = VGroup()
    for box, col in zip(boxes, cols):
        col.move_to(box.get_corner(UL) + DOWN * 0.45 + RIGHT * 0.45, aligned_edge=UL)
        out.add(VGroup(box, col))
    return out


def layer_stack(layers: list[tuple[str, str]], width=10.0, bar_h=0.95, gap=0.16) -> VGroup:
    """Pile « plateforme » : barres empilées du plus clair au plus saturé (titre + sous-titre)."""
    n = len(layers)
    cols = STACK[len(STACK) - n:] if n <= len(STACK) else STACK + [STACK[-1]] * (n - len(STACK))
    out = VGroup()
    for col, (title, sub) in zip(cols, layers):
        dark = col in ("#7979FD", "#4D4DF4")
        bar = RoundedRectangle(width=width, height=bar_h, corner_radius=0.1, fill_color=col, fill_opacity=1,
                               stroke_width=0)
        t = heading(title, size=pt(14), color=BLANC if dark else TEXT, weight=MEDIUM)
        s = body(sub, size=13, color=BLANC if dark else TEXT_SOFT)
        VGroup(t, s).arrange(DOWN, buff=0.1).move_to(bar)
        out.add(VGroup(bar, t, s))
    return out.arrange(DOWN, buff=gap)


def wheel(labels: list[str], radius=1.9, center: Mobject | None = None) -> Group:
    """Roue : anneau bright purple, pastilles blanches et libellés autour (« Pourquoi Craft ? »)."""
    n = len(labels)
    ring = Annulus(inner_radius=radius * 0.5, outer_radius=radius, fill_color=BRIGHT_PURPLE, fill_opacity=1,
                   stroke_width=0)
    hole = Circle(radius=radius * 0.5, fill_color=BLANC, fill_opacity=1, stroke_width=0)
    g = Group(ring, hole)
    if center is not None:
        g.add(center.move_to(hole))
    ang0 = 90 - 180 / n if n % 2 == 0 else 90
    for i, lab in enumerate(labels):
        a = np.deg2rad(ang0 - i * 360 / n)
        u = np.array([np.cos(a), np.sin(a), 0])
        g.add(Circle(radius=0.11, fill_color=BLANC, fill_opacity=1, stroke_width=0).move_to(u * radius * 0.75))
        t = heading(lab, size=pt(13), color=KICKER)
        edge = LEFT if u[0] > 0.2 else (RIGHT if u[0] < -0.2 else ORIGIN)
        t.move_to(u * (radius + 0.45), aligned_edge=edge)
        g.add(t)
    return g


def pricing_table(plans: list[tuple[str, str]], rows: list[tuple[str, list]], width=11.0, row_h=0.52) -> VGroup:
    """Tableau de prix : en-têtes de plans (du clair au bright purple) puis lignes de fonctionnalités.
    Valeur : True → ✓, False → ✗ rouge, ou texte."""
    label_w = width * 0.32
    col_w = (width - label_w) / len(plans)
    tints = [CUBE_SIDE, "#9D9DFB", BRIGHT_PURPLE]
    tints = tints[len(tints) - len(plans):] if len(plans) <= len(tints) else tints + [BRIGHT_PURPLE] * (len(plans) - 3)
    g = VGroup()
    for j, ((name, price), tint) in enumerate(zip(plans, tints)):
        cx = label_w + col_w * (j + 0.5)
        box = RoundedRectangle(width=col_w - 0.3, height=0.95, corner_radius=0.1, fill_color=tint, fill_opacity=1,
                               stroke_width=0).move_to([cx, 0, 0])
        ink = BLANC if tint == BRIGHT_PURPLE else TEXT
        txt = VGroup(body(name, size=14, color=ink), heading(price, size=pt(14), color=ink, weight=MEDIUM)
                     ).arrange(DOWN, buff=0.06).move_to(box)
        g.add(VGroup(box, txt))
    y = -0.95 / 2 - 0.35
    for lab, vals in rows:
        y -= row_h / 2
        g.add(body(lab, size=15, color=TEXT).move_to([label_w - 0.2, y, 0], aligned_edge=RIGHT))
        for j, v in enumerate(vals):
            cx = label_w + col_w * (j + 0.5)
            if v is True:
                m = check(0.2)
            elif v is False:
                m = cross(0.14)
            else:
                m = heading(str(v), size=15, color=TEXT, weight=MEDIUM)
            g.add(m.move_to([cx, y, 0]))
        y -= row_h / 2
    return g


def team_member(name: str, role: str, bio: str, photo: str | None = None, wrap=44, size=13) -> Group:
    """Fiche équipe : photo ronde, « Nom - Rôle » en semi-gras, biographie."""
    head = VGroup(heading(name, size=pt(10), color=TEXT_SOFT, weight=MEDIUM),
                  heading(f"- {role}", size=pt(10), color=TEXT_SOFT, weight=NORMAL)).arrange(RIGHT, buff=0.12)
    txt = VGroup(head, body(textwrap.fill(bio, wrap), size=size, color=TEXT_SOFT, line_spacing=0.95)
                 ).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
    if photo:
        return Group(portrait(photo, 1.05), txt).arrange(RIGHT, buff=0.35, aligned_edge=UP)
    return Group(txt)


def rich_line(segments: list[tuple[str, str]], size=16, color=GREY_NAVY, dark=TEXT) -> VGroup:
    """Ligne composée de segments : style « n » normal, « b » gras, « u » souligné (liens)."""
    sp = body("a a", size=size).width - 2 * body("a", size=size).width   # largeur d'une espace
    parts, x = VGroup(), 0.0
    for txt, st in segments:
        lead, trail = txt.startswith(" "), txt.endswith(" ")
        core = txt.strip()
        if not core:
            x += sp
            continue
        m = body(core, size=size, color=dark if st == "b" else color, weight=BOLD if st == "b" else NORMAL)
        x += sp if lead else 0.0
        m.move_to([x, 0, 0], aligned_edge=LEFT)
        parts.add(m)
        if st == "u":
            parts.add(Line(m.get_corner(DL) + DOWN * 0.05, m.get_corner(DR) + DOWN * 0.05, color=color, stroke_width=1.2))
        x += m.width + (sp if trail else 0.0)
    return parts


def logo_row(paths: list[str], height=0.45, gap=0.6) -> Group:
    """Rangée de logos (références, partenaires)."""
    return Group(*[ImageMobject(p).set_height(height) for p in paths]).arrange(RIGHT, buff=gap)


def table(header: list[str], rows: list[list[str]], col_widths: list[float], row_h=0.7) -> VGroup:
    """Tableau sobre : en-tête en petites capitales, filets fins, première colonne en gras."""
    total_w = sum(col_widths)
    out = VGroup()
    y = 0.0

    def add_row(cells, head=False):
        nonlocal y
        x = 0.0
        for j, (txt, w) in enumerate(zip(cells, col_widths)):
            if head:
                m = label(txt, size=13, color=GREY_TEXT)
            elif j == 0:
                m = heading(txt, size=22, color=TEXT)
            else:
                m = body(txt, size=22, color=TEXT_SOFT)
            m.move_to([x + 0.2, y - row_h / 2, 0], aligned_edge=LEFT)
            out.add(m)
            x += w
        out.add(Line([0, y - row_h, 0], [total_w, y - row_h, 0], color=BRIGHT_PURPLE if head else "#DCDCE6",
                     stroke_width=2 if head else 1))
        y -= row_h

    add_row(header, head=True)
    for r in rows:
        add_row(r)
    return out


def bar_chart(categories: list[str], series: list[tuple[str, list[float], str]], vmax: float, ticks: list[float],
              fmt=lambda v: f"{v:g}", tick_fmt=None, width=11.0, height=3.6, label_w=3.2) -> VGroup:
    """Barres horizontales groupées (série 0 = bright purple, série 1 = teinte plus claire)."""
    plot_w = width - label_w
    row_h = height / len(categories)
    bh = row_h * 0.3
    g = VGroup()
    x0, ytop = label_w, 0.0
    for tck in ticks:
        x = x0 + plot_w * tck / vmax
        g.add(Line([x, ytop + 0.1, 0], [x, -height, 0], color="#E4E4EE", stroke_width=1))
        g.add(body((tick_fmt or fmt)(tck), size=14, color=GREY_TEXT).move_to([x, -height - 0.3, 0]))
    for i, cat in enumerate(categories):
        yc = ytop - (i + 0.5) * row_h
        g.add(body(cat, size=20, color=TEXT).move_to([x0 - 0.25, yc, 0], aligned_edge=RIGHT))
        k = len(series)
        for j, (_, vals, col) in enumerate(series):
            y = yc + (k / 2 - j - 0.5) * bh
            w = max(plot_w * vals[i] / vmax, 0.01)
            g.add(Rectangle(width=w, height=bh, fill_color=col, fill_opacity=1, stroke_width=0)
                  .move_to([x0 + w / 2, y, 0]))
            g.add(body(fmt(vals[i]), size=16, color=MIDNIGHT_BLUE, weight=MEDIUM)
                  .move_to([x0 + w + 0.12, y, 0], aligned_edge=LEFT))
    lx = x0
    for name, _, col in series:
        sq = Square(0.2, fill_color=col, fill_opacity=1, stroke_width=0).move_to([lx + 0.1, 0.55, 0])
        g.add(sq, body(name, size=16, color=GREY_TEXT).next_to(sq, RIGHT, buff=0.12))
        lx += 1.4
    return g


class LineChart:
    """Courbes animables. `origin` = coin bas-gauche de la zone de tracé (coordonnées de la scène).

        ch = LineChart(["2016", ..., "2026"], vmax=70, ticks=[0, 10, ..., 70], origin=(-5.9, -3.0), width=8, height=4)
        line = ch.line(values, color); dots = ch.dots(values, color)
        self.play(FadeIn(ch.grid)); self.play(Create(line), ...)
    """

    def __init__(self, x_labels: list[str], vmax: float, ticks: list[float], origin=(-5.9, -3.0),
                 width=8.0, height=4.0, tick_fmt=lambda v: f"{v:g}%"):
        self.o = np.array([origin[0], origin[1], 0.0])
        self.w, self.h, self.vmax, self.n = width, height, vmax, len(x_labels)
        self.grid = VGroup()
        for t in ticks:
            y = self.o[1] + height * t / vmax
            self.grid.add(Line([self.o[0], y, 0], [self.o[0] + width, y, 0],
                               color=TEXT if t == 0 else "#E4E4EE", stroke_width=1.5 if t == 0 else 1))
            self.grid.add(body(tick_fmt(t), size=13, color=GREY_TEXT).move_to([self.o[0] - 0.2, y, 0],
                                                                              aligned_edge=RIGHT))
        for i, lab in enumerate(x_labels):
            self.grid.add(body(lab, size=13, color=GREY_TEXT).move_to([self.pt(i, 0)[0], self.o[1] - 0.3, 0]))

    def pt(self, i: float, v: float) -> np.ndarray:
        return self.o + np.array([self.w * i / (self.n - 1), self.h * v / self.vmax, 0.0])

    def line(self, values: list[float], color: str, stroke=5) -> VMobject:
        m = VMobject(color=color, stroke_width=stroke)
        m.set_points_as_corners([self.pt(i, v) for i, v in enumerate(values)])
        return m

    def dots(self, values: list[float], color: str, radius=0.06) -> VGroup:
        return VGroup(*[Dot(self.pt(i, v), radius=radius, color=color) for i, v in enumerate(values)])


# --------------------------------------------------------------------------
# Base de présentation
# --------------------------------------------------------------------------


class CraftSlide(Slide):
    """Classe de base : hérite-la et appelle cover / part / content / closing / case_study."""

    deck_title = "Présentation"
    show_page_numbers = True

    LEFT = X(3.8)
    RIGHT = X(96.2)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._page = 0

    # ---- primitives --------------------------------------------------------
    def _begin(self, bg: str = BG):
        self._page += 1
        self.camera.background_color = ManimColor(bg)

    def _end(self, items: list[Mobject], notes: str = "", run_time: float = 0.6):
        """Fondu enchaîné vers `items`, puis fin de slide (les notes vont dans le mode présentateur)."""
        if self.mobjects:
            self.play(FadeOut(*self.mobjects, run_time=0.35))
        self.play(FadeIn(Group(*items), shift=UP * 0.15, run_time=run_time))
        self.next_slide(notes=notes)

    def _footer(self, dark=False) -> list[Mobject]:
        """Mention de confidentialité verticale (bord gauche) et numéro de page."""
        ink = "#B9B9C6" if dark else TEXT
        conf = body("©Craft AI - Confidentiel", size=pt(6.5), color=ink).rotate(PI / 2)
        conf.move_to([X(1.9), Y(86.6), 0])
        if not self.show_page_numbers:
            return [conf]
        num = body(str(self._page), size=pt(7), color=GREY_TEXT if not dark else "#B9B9C6")
        return [conf, num.move_to([X(95.2), Y(94.5), 0])]

    def _chrome(self, kicker: str = "", dark=False, kicker_color=KICKER) -> list[Mobject]:
        """Kicker, logo en haut à droite, puis pied de page."""
        items: list[Mobject] = []
        if kicker:
            items.append(put(label(kicker, size=pt(8), color=kicker_color), 3.8, 6.7))
        items.append(put(logo(dark=dark, width=X(96.3) - X(85.8)), 85.8, 6.7))
        return items + self._footer(dark)

    # ---- types de slides ---------------------------------------------------
    def cover(self, title: str, subtitle: str = "", date: str = "", tagline: bool = False, notes: str = "",
              client: str | None = None, client_logo: str | None = None, meta: "str | Mobject | None" = None,
              link: str | None = None, title_size: float = pt(45), center_lines: bool = False):
        """Couverture : [logo client × logo Craft.AI] en haut, grand titre violet centré, ligne de contexte.

        `client`/`client_logo`, `meta`, `link` sont les éléments à adapter (surlignés en jaune dans le .pptx)."""
        self._begin()
        meta = meta if meta is not None else " . ".join(x for x in (subtitle, date) if x)
        items: list[Mobject] = []
        craft = logo(width=X(90.6) - X(59.6))
        if client or client_logo:
            put(craft, 59.6, 12.8)
            cy = craft.get_center()[1]
            cl = (ImageMobject(client_logo).set_height(1.15) if client_logo
                  else heading(client, size=pt(45), color=TEXT))
            items += [cl.move_to([X(25.5), cy, 0]),
                      heading("x", size=pt(45), color=BRIGHT_PURPLE).move_to([X(50), cy, 0]), craft]
        else:
            craft.set_width(SW * 0.25)
            items.append(craft.move_to([0, Y(32), 0]))
        if center_lines and "\n" in title:                    # chaque ligne centrée
            t = VGroup(*[heading(l, size=title_size, color=BRIGHT_PURPLE) for l in title.split("\n")])
            t.arrange(DOWN, buff=0.12)
        else:
            t = heading(title, size=title_size, color=BRIGHT_PURPLE, line_spacing=0.8)
        if t.width > 12.6:
            t.scale_to_fit_width(12.6)
        items.append(t.move_to([0, Y(53 if not (client or client_logo) else 49), 0]))
        if isinstance(meta, Mobject):
            items.append(meta.move_to([0, Y(71), 0]))
        elif meta:
            items.append(heading(meta, size=pt(11), color=TEXT_SOFT, weight=MEDIUM).move_to([0, Y(66.5), 0]))
        if link:
            items.append(put(heading(link, size=pt(12), color=TEXT), 3.8, 91.9))
        self._end(items + self._footer(), notes, 0.8)

    def part(self, number: int | str | None, title: str, subtitle: str = "", notes: str = ""):
        """Séparateur de partie : pastille « PARTIE 0X. », flèche ↖, grand titre violet, descriptif."""
        self._begin()
        items: list[Mobject] = [put(logo(width=X(90.3) - X(70.4)), 70.4, 14.5)]
        if number is not None:
            n = f"{number:02d}" if isinstance(number, int) else str(number)
            items.append(put(badge(f"PARTIE {n}."), 12.1, 17.9))
        items.append(nw_arrow(0.55).move_to([X(12.4) + 0.28, Y(26.6) - 0.28, 0]))
        items.append(put(heading(title, size=pt(41), color=BRIGHT_PURPLE, line_spacing=0.8), 12.0, 38.0))
        if subtitle:
            items.append(put(body(subtitle, size=pt(13), color=TEXT, line_spacing=1.1), 12.0, 71.2))
        self._end(items + self._footer(), notes, 0.8)

    def section(self, number: int | str | None, title: str, notes: str = "", subtitle: str = ""):
        """Alias de `part` (compatibilité)."""
        self.part(number, title, subtitle, notes)

    def content(self, title: str, *body_items: Mobject, kicker: str | None = None, number: int | str | None = None,
                section: str = "", notes: str = "", align: str = "left", title_color: str = TEXT, absolute: bool = False,
                title_size: float = pt(30)):
        """Slide de contenu : kicker, titre gras, logo en haut à droite, contenu libre dans la zone utile."""
        self._begin()
        k = kicker if kicker is not None else (section or self.deck_title)
        items: list[Mobject] = self._chrome(k)
        t = heading(title, size=title_size, color=title_color, line_spacing=0.8)
        if t.width > 11.4:
            t.scale_to_fit_width(11.4)
        items.append(put(t, 3.8, 11.8))
        stack = Group(*body_items)
        if absolute:                                          # éléments déjà placés avec `put` / `tile` (en %)
            items.append(stack)
            self._end(items, notes)
            return
        top = Y(11.8) - t.height - 0.3                       # sous le titre
        bottom = Y(90)
        if len(body_items) > 1:
            stack.arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        max_w, max_h = self.RIGHT - self.LEFT, top - bottom
        if stack.width > max_w:
            stack.scale_to_fit_width(max_w)
        if stack.height > max_h:
            stack.scale_to_fit_height(max_h)
        stack.move_to([0, (top + bottom) / 2, 0])
        if align == "left":
            stack.align_to([self.LEFT, 0, 0], LEFT)
        items.append(stack)
        self._end(items, notes)

    def stage(self, title: str, kicker: str | None = None, headline: str | None = None, title_color: str = TEXT,
              title_size: float = pt(30)):
        """Début d'une slide ANIMÉE : fait apparaître le cadre (kicker, titre, logo, pied) et une phrase d'accroche
        violette ; le deck anime ensuite le contenu avec `self.play(...)` et termine par `self.next_slide(notes=...)`
        (autant de `next_slide` que d'étapes de construction)."""
        self._begin()
        items: list[Mobject] = self._chrome(kicker if kicker is not None else self.deck_title)
        t = heading(title, size=title_size, color=title_color, line_spacing=0.8)
        items.append(put(t, 3.8, 11.8))
        if headline:
            items.append(put(heading(headline, size=pt(15), color=BRIGHT_PURPLE, weight=MEDIUM), 3.8, 11.8 + 7.8))
        if self.mobjects:
            self.play(FadeOut(*self.mobjects, run_time=0.35))
        self.play(FadeIn(Group(*items), shift=UP * 0.15, run_time=0.6))

    def statement(self, text: str, tag_text: str = "", notes: str = ""):
        """Slide d'affirmation : aplat bright purple plein cadre, message blanc en gras."""
        self._begin(BRIGHT_PURPLE)
        t = heading(text, size=pt(34), color=BLANC, line_spacing=1.1)
        if t.width > 11.5:
            t.scale_to_fit_width(11.5)
        items: list[Mobject] = [t.move_to(ORIGIN)]
        if tag_text:
            items.append(body(tag_text.upper(), size=16, color=BLANC).next_to(t, UP, buff=0.5))
        self._end(items + self._chrome(dark=True), notes)

    def closing(self, title: str = "Merci pour votre attention", subtitle: str = "Avez-vous des questions ?",
                points: list[str] | None = None, notes: str = ""):
        """Dernière slide : panneau bright purple (logo, remerciements) et liste de messages à droite."""
        self._begin(BLANC)
        panel = Rectangle(width=SW * 0.46, height=SH, fill_color=BRIGHT_PURPLE, fill_opacity=1, stroke_width=0)
        panel.move_to([X(0) + panel.width / 2, 0, 0])
        cx = panel.get_center()[0]
        items: list[Mobject] = [panel, logo(dark=True, width=SW * 0.30).move_to([cx, Y(26), 0]),
                                heading(title, size=pt(15), color=BLANC).move_to([cx, Y(52), 0]),
                                body(subtitle, size=pt(13), color=BLANC).move_to([cx, Y(60), 0])]
        if points:
            rows = VGroup()
            for p_ in points:
                tx = body(textwrap.fill(p_, 46), size=pt(11), color=BRIGHT_PURPLE, line_spacing=1.0)
                rows.add(VGroup(nw_arrow(0.26, stroke=3), tx).arrange(RIGHT, buff=0.3, aligned_edge=UP))
            rows.arrange(DOWN, aligned_edge=LEFT, buff=0.5)
            if rows.height > 6.4:
                rows.scale_to_fit_height(6.4)
            items.append(rows.move_to([X(52) + rows.width / 2, 0, 0]))
        items.append(logo(width=X(94.4) - X(84.5)).move_to([X(89.5), Y(94.2), 0]))
        self._end(items, notes, 0.8)

    def case_study(self, title: str, company: str, need: str, solution: str, kpis: list[tuple[str, str]],
                   client_logo: str | None = None, quote: tuple[str, str, str] | None = None,
                   photo: str | None = None, kicker: str = "CAS CLIENT", notes: str = ""):
        """Cas client : titre, logo client, citation (+ photo), colonnes Entreprise / Besoin / Solution, 3 chiffres."""
        self._begin()
        items: list[Mobject] = self._chrome(kicker, kicker_color=BRIGHT_PURPLE)
        items.append(put(heading(title, size=pt(30), line_spacing=0.8), 3.8, 11.8))
        if client_logo:
            lg = ImageMobject(client_logo)
            if lg.height / lg.width > 0.45:
                lg.set_height(1.9)
            else:
                lg.set_width(3.6)
            items.append(lg.move_to([X(21), Y(41), 0]))
        if quote:
            q, who, role = quote
            items.append(put(body(textwrap.fill(q, 64), size=pt(14), color=KICKER, line_spacing=0.95), 36, 28.5))
            sig = heading(f"{who.upper()}, {role}", size=pt(9), color=KICKER)
            if photo:
                items.append(put(portrait(photo, 0.85), 35.6, 42.5))
                items.append(put(sig, 43, 46.5))
            else:
                items.append(put(sig, 36, 49.5))
        items.append(Line([X(6.3), Y(55.9), 0], [X(94.6), Y(55.9), 0], color=TEXT, stroke_width=1))
        items.append(Line([X(6.3), Y(90.3), 0], [X(94.6), Y(90.3), 0], color=TEXT, stroke_width=1))
        for xs, head_, txt in ((7.3, "Entreprise", company), (37.7, "Besoin", need), (68.5, "Solution", solution)):
            items.append(put(heading(head_, size=pt(11), color=TEXT), xs, 58.5))
            items.append(put(body(textwrap.fill(txt, 52), size=11.5, color=TEXT_SOFT, line_spacing=1.0), xs, 63.8))
        for xs in (34.5, 65.5):
            items.append(Line([X(xs), Y(59), 0], [X(xs), Y(87.2), 0], color=TEXT, stroke_width=1))
        for xs, (v, lab) in zip((7.3, 37.7, 68.5), kpis):
            k = VGroup(heading(v, size=pt(13), color=BRIGHT_PURPLE), body(lab, size=12, color=BRIGHT_PURPLE)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.04)
            items.append(put(k, xs, 82.0))
        self._end(items, notes)

    # ---- constructeurs de contenu -------------------------------------------
    @staticmethod
    def bullets(items: list[str], size=26, dot=BRIGHT_PURPLE) -> VGroup:
        rows = VGroup()
        for s in items:
            d = Dot(radius=0.07, color=dot)
            t = body(s, size=size)
            rows.add(VGroup(d, t).arrange(RIGHT, buff=0.3))
        return rows.arrange(DOWN, aligned_edge=LEFT, buff=0.35)

    @staticmethod
    def stat(value: str, title: str, text: str = "") -> VGroup:
        """Chiffre clé en Space Grotesk + intitulé + description."""
        v = heading(value, size=72, color=BRIGHT_PURPLE)
        t = heading(title, size=24, color=TEXT)
        g = VGroup(v, t)
        if text:
            g.add(body(text, size=16, color=GREY_TEXT))
        return g.arrange(DOWN, aligned_edge=LEFT, buff=0.15)

    @staticmethod
    def quote(text: str, author: str = "", role: str = "") -> VGroup:
        """Citation : filet lavande, texte violet, auteur en gras."""
        q = body("« " + textwrap.fill(text, 46) + " »", size=28, color=KICKER, line_spacing=0.9)
        rule = Line(q.get_left(), q.get_right(), color=CUBE_SIDE, stroke_width=2)
        g = VGroup(rule, q).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        if author:
            g.add(heading(author.upper(), size=pt(10), color=KICKER))
        if role:
            g.add(body(role, size=14, color=GREY_TEXT))
        return g.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
