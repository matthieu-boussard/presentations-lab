"""« Watermarking des contenus générés par IA » — version Manim de la présentation (27 slides) avec le style Craft AI.

    manim -ql presentations/watermarking.py Watermarking          # aperçu (-qh pour la HD)
    manim-slides Watermarking                                     # présentation
    manim-slides convert Watermarking watermarking.html --offline

Les concepts techniques sont animés : cryptographie vs stéganographie, chaîne d'un tatouage, robustesse par type,
choix du prochain token, KGW (listes vertes/rouges + test z), pipeline vLLM, Gumbel-max (insertion puis détection
avec la loi Gamma).
"""
import math
import os
import random
import sys
import textwrap

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "manim"))  # style Craft AI
from craftai import *  # noqa: F401,F403
from craftai import _text

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS_WM = os.path.join(HERE, "assets", "watermarking")

GREEN = "#2F9E6B"
RED_T = "#E07A6E"
GREY_CARD = "#F1F1F5"
SERIF = "Georgia"

# zone utile sous le titre d'une slide `stage`
TOP, BOT, LFT, RGT = 2.25, -3.3, X(3.8), X(96.2)


# --------------------------------------------------------------------------------------------------------------
# petits composants
# --------------------------------------------------------------------------------------------------------------
def para(text, size=17, width=4.0, color=TEXT_SOFT, weight=NORMAL, ls=0.95):
    """Paragraphe Inter coupé pour tenir dans `width` unités."""
    n = max(8, int(width / (size * 0.0074)))
    m = body(textwrap.fill(text, n), size=size, color=color, weight=weight, line_spacing=ls)
    if m.width > width:
        m.scale_to_fit_width(width)
    return m


def head(text, size=22, color=TEXT, width=None, weight=BOLD):
    m = heading(text, size=size, color=color, weight=weight)
    if width and m.width > width:
        m.scale_to_fit_width(width)
    return m


def serif(text, size=16, color=TEXT_SOFT, italic=False):
    return _text(text, SERIF, size, color=color, slant=ITALIC if italic else NORMAL)


def panel(w, h, fill=TILE, stroke=None, radius=0.16):
    r = RoundedRectangle(width=w, height=h, corner_radius=radius, fill_color=fill, fill_opacity=1, stroke_width=0)
    if stroke:
        r.set_stroke(stroke, 2.2)
    return r


def ccard(w, h, title="", text="", kicker="", accent=False, tsize=22, size=16, extra=None, pad=0.32,
          fill=None, tcolor=None):
    """Carte : (kicker) titre + texte, alignés en haut à gauche."""
    box = panel(w, h, fill or (LAVANDE if accent else TILE), BRIGHT_PURPLE if accent else None)
    parts = []
    if kicker:
        parts.append(tag_soft(kicker, accent))
    if title:
        parts.append(head(title, tsize, tcolor or (KICKER if not accent else BRIGHT_PURPLE), width=w - 2 * pad))
    if text:
        parts.append(para(text, size, w - 2 * pad))
    if extra is not None:
        parts.append(extra)
    col = VGroup(*parts).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
    if col.height > h - 2 * pad:
        col.scale_to_fit_height(h - 2 * pad)
    col.move_to(box.get_corner(UL) + RIGHT * pad + DOWN * pad, aligned_edge=UL)
    return VGroup(box, col)


def tag_soft(text, accent=False, size=13):
    t = heading(text, size=size, color=BRIGHT_PURPLE if not accent else BLANC, weight=BOLD)
    b = RoundedRectangle(width=t.width + 0.36, height=t.height + 0.2, corner_radius=(t.height + 0.2) / 2,
                         fill_color=BRIGHT_PURPLE if accent else LAVANDE, fill_opacity=1, stroke_width=0)
    return VGroup(b, t.move_to(b))


def numbered(n, title, text, width=6.0, size=16):
    num = heading(str(n), size=40, color=BRIGHT_PURPLE)
    txt = VGroup(head(title, 20, TEXT), para(text, size, width - 0.9)).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
    return VGroup(num, txt).arrange(RIGHT, buff=0.35, aligned_edge=UP)


def bullets(items, width=5.6, size=16, color=TEXT_SOFT, dot=BRIGHT_PURPLE):
    rows = VGroup()
    for s in items:
        d = Dot(radius=0.05, color=dot)
        t = para(s, size, width - 0.35, color)
        d.next_to(t, LEFT, buff=0.18).align_to(t, UP).shift(DOWN * 0.09)
        rows.add(VGroup(d, t))
    return rows.arrange(DOWN, aligned_edge=LEFT, buff=0.18)


def flow_node(w, h, title, text="", accent=False, tsize=18, size=13):
    box = panel(w, h, LAVANDE if accent else TILE, BRIGHT_PURPLE if accent else None, radius=0.14)
    parts = [head(title, tsize, TEXT, width=w - 0.3)]
    if text:
        parts.append(para(text, size, w - 0.3, TEXT_SOFT))
    col = VGroup(*parts).arrange(DOWN, buff=0.1)
    if col.height > h - 0.2:
        col.scale_to_fit_height(h - 0.2)
    return VGroup(box, col.move_to(box))


def flow_row(nodes, gap=0.42):
    """Aligne des nœuds et ajoute des flèches entre eux. Renvoie (nœuds, flèches)."""
    g = VGroup(*nodes).arrange(RIGHT, buff=gap)
    arrows = VGroup(*[Arrow(a.get_right(), b.get_left(), buff=0.05, color=BRIGHT_PURPLE, stroke_width=3,
                            max_tip_length_to_length_ratio=0.35, tip_length=0.14)
                      for a, b in zip(nodes[:-1], nodes[1:])])
    return g, arrows


def source(text):
    return put(body(text, size=10.5, color=GREY_TEXT), 3.8, 94.0)


def key_icon(s=0.5, color=BRIGHT_PURPLE):
    """Clé (silhouette « skeleton key », assets/watermarking/key.svg)."""
    k = SVGMobject(os.path.join(ASSETS_WM, "key.svg"))
    k.set_fill(color, 1).set_stroke(width=0)
    return k.set_width(s * 1.9)


def lock_icon(s=0.8, color=TEXT):
    bodyr = RoundedRectangle(width=s * 0.8, height=s * 0.6, corner_radius=0.08, fill_color=color, fill_opacity=1,
                             stroke_width=0)
    shackle = Arc(radius=s * 0.24, start_angle=0, angle=PI, color=color, stroke_width=7)
    shackle.next_to(bodyr, UP, buff=-0.02)
    hole = Circle(radius=s * 0.07, fill_color=BLANC, fill_opacity=1, stroke_width=0).move_to(bodyr).shift(UP * 0.03)
    return VGroup(shackle, bodyr, hole)


def picture_icon(s=0.8, color=BRIGHT_PURPLE):
    frame = RoundedRectangle(width=s, height=s * 0.78, corner_radius=0.06, color=color, stroke_width=4)
    sun = Circle(radius=s * 0.08, fill_color=color, fill_opacity=1, stroke_width=0).move_to(
        frame.get_corner(UR) + LEFT * s * 0.25 + DOWN * s * 0.22)
    mount = Polygon(frame.get_corner(DL) + RIGHT * 0.06 + UP * 0.06, frame.get_corner(DL) + RIGHT * s * 0.35 + UP * s * 0.45,
                    frame.get_corner(DL) + RIGHT * s * 0.6 + UP * s * 0.2, frame.get_corner(DL) + RIGHT * s * 0.72 + UP * s * 0.32,
                    frame.get_corner(DR) + LEFT * 0.06 + UP * 0.06, fill_color=color, fill_opacity=1, stroke_width=0)
    return VGroup(frame, sun, mount)


def doc_icon(s=0.7, color=TEXT, fill=BLANC):
    page = RoundedRectangle(width=s * 0.75, height=s, corner_radius=0.05, fill_color=fill, fill_opacity=1,
                            stroke_color=color, stroke_width=2.5)
    lines = VGroup(*[Line(LEFT * s * 0.25, RIGHT * s * 0.25, color=RULE, stroke_width=3) for _ in range(4)]
                   ).arrange(DOWN, buff=s * 0.13).move_to(page)
    return VGroup(page, lines)


def magnifier(s=0.5, color=BRIGHT_PURPLE):
    c = Circle(radius=s * 0.3, color=color, stroke_width=4)
    h_ = Line(c.point_at_angle(-PI / 4), c.point_at_angle(-PI / 4) + (RIGHT + DOWN) * s * 0.28, color=color,
              stroke_width=5)
    return VGroup(c, h_)


def sliders(s=0.5, color=BRIGHT_PURPLE):
    g = VGroup()
    for i, k in enumerate((0.3, 0.7, 0.45)):
        y = (1 - i) * s * 0.3
        g.add(Line([-s * 0.4, y, 0], [s * 0.4, y, 0], color=color, stroke_width=3))
        g.add(Circle(radius=s * 0.08, fill_color=BLANC, fill_opacity=1, stroke_color=color, stroke_width=3
                     ).move_to([-s * 0.4 + 0.8 * s * k, y, 0]))
    return g


def tick(size=0.22, color=GREEN):
    return check(size, color, 5)


def cross_red(size=0.16):
    return cross(size, "#CC3B3B", 5)


def stagger(mobs, lag=0.15, shift=UP * 0.12, run_time=None):
    return LaggedStart(*[FadeIn(m, shift=shift) for m in mobs], lag_ratio=lag, run_time=run_time)


def live_text(fn, size=20, color=TEXT, font=None, pos=None, anchor=LEFT):
    """Texte qui se redessine à chaque image (compteurs sans LaTeX)."""
    def make():
        m = (heading if font == "h" else body)(fn(), size=size, color=color)
        return m.move_to(pos, aligned_edge=anchor) if pos is not None else m
    return always_redraw(make)


GREEN_BG = "#D7F0E3"
RED_BG = "#F9DCD7"


def box_text(text, size, width=None, fill=BLANC, stroke=None, h=None, font=None):
    """Texte dans une boîte arrondie (largeur fixe ou ajustée au texte)."""
    t = _text(text, font, size, color=TEXT, weight=BOLD) if font else body(text, size, TEXT)
    w = width or t.width + 0.26
    hh = h or t.height + 0.3
    if t.width > w - 0.12:
        t.scale_to_fit_width(w - 0.12)
    b = RoundedRectangle(width=w, height=hh, corner_radius=0.08, fill_color=fill, fill_opacity=1,
                         stroke_color=stroke or fill, stroke_width=1.5 if stroke else 0)
    return Tile(b, t.move_to(b))


class Tile(VGroup):
    """Boîte + texte ; `colorize` ne recolore que la boîte (animable via `tile.animate.colorize(...)`)."""

    def colorize(self, green):
        fill, st = (GREEN_BG, GREEN) if green else (RED_BG, RED_T)
        self[0].set_fill(fill, 1).set_stroke(st, 2)
        return self


def arrow_between(a, b, color=BRIGHT_PURPLE):
    return Arrow(a.get_right(), b.get_left(), buff=0.06, color=color, stroke_width=3, tip_length=0.14)


def paint(t, green, run_time=None):
    """Animation : colore une boîte-token en vert (liste verte) ou rouge."""
    b = t.animate(run_time=run_time) if run_time else t.animate
    return b.colorize(green)


def paint_now(t, green):
    return t.colorize(green)


def flow_words(mobs, width, gap=0.08, line=0.52):
    """Dispose des mots en lignes successives (comme un paragraphe) dans `width` unités."""
    x = y = 0.0
    for m in mobs:
        if x > 0 and x + m.width > width:
            x, y = 0.0, y - line
        m.move_to([x, y, 0], aligned_edge=LEFT)
        x += m.width + gap
    return VGroup(*mobs)


# --------------------------------------------------------------------------------------------------------------
class Watermarking(CraftSlide):
    deck_title = "Watermarking"

    def construct(self):
        self.s01_cover()
        self.s03_sand()
        self.s04_musset()
        self.s05_stegano()
        self.s05b_dots()
        self.s06_tatouage()
        self.s07_compare()
        self.s08_chaine()
        self.s09_prix()
        self.s12_types()
        self.t_pourquoi()
        self.s10_aiact()
        self.s11_pasdetect()
        self.s13_donnees()
        self.t_llm()
        self.s14_llm()
        self.s15a_kgw_listes()
        self.s15b_kgw_generation()
        self.s15c_kgw_detection()
        self.s16_criteres()
        self.s18_vllm_schema()
        self.s18b_vllm_detection()
        self.s20_gumbel_detection()
        self.s21_deployeur()
        self.s22_limites()
        self.s23_retenir()
        self.s23b_questions_salle()
        self.s24_synthid()
        self.s25_questions()

    # ---- 1 ------------------------------------------------------------------------------------------------
    def s01_cover(self):
        self.cover("Watermarking des contenus\ngénérés par IA", title_size=pt(38), center_lines=True,
                   meta=heading("07 décembre 2026", size=pt(11), color=TEXT_SOFT, weight=MEDIUM),
                   notes="Objectif : comprendre ce qu'est un tatouage numérique, pourquoi l'AI Act l'impose, comment "
                         "on tatoue concrètement un LLM, et où ce tatouage se fait en production.")

    # ---- 2 ------------------------------------------------------------------------------------------------
    # ---- 3 ------------------------------------------------------------------------------------------------
    def s03_sand(self):
        self.stage("George Sand à Alfred de Musset", kicker="Introduction · Une lettre célèbre")
        lines = ["Je suis très émue de vous dire que j'ai", "bien compris l'autre jour que vous avez",
                 "toujours une envie folle de me faire", "danser. Je garde le souvenir de votre",
                 "baiser et je voudrais bien que ce soit", "une preuve que je puisse être aimée",
                 "par vous. Je suis prête à montrer mon", "affection toute désintéressée et sans cal-",
                 "cul, et si vous voulez me voir ainsi", "vous dévoiler, sans artifice, mon âme",
                 "toute nue, daignez me faire visite,", "nous causerons et en amis franchement",
                 "je vous prouverai que je suis la femme", "sincère, capable de vous offrir l'affection",
                 "la plus profonde, comme la plus étroite", "amitié, en un mot : la meilleure épouse",
                 "dont vous puissiez rêver. Puisque votre", "âme est libre, pensez que l'abandon où je",
                 "vis est bien long, bien dur et souvent bien", "insupportable. Mon chagrin est trop",
                 "gros. Accourez bien vite et venez me le", "faire oublier. À vous je veux me sou-",
                 "mettre entièrement."]
        col1 = VGroup(*[serif(t, 15) for t in lines[:12]]).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        col2 = VGroup(*[serif(t, 15) for t in lines[12:]], serif("Votre poupée", 15, GREY_NAVY, italic=True)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        col2[-1].shift(DOWN * 0.1)
        letter = VGroup(col1, col2).arrange(RIGHT, buff=0.55, aligned_edge=UP)
        if letter.height > 4.9:
            letter.scale_to_fit_height(4.9)
        if letter.width > 9.4:
            letter.scale_to_fit_width(9.4)
        sheet = panel(letter.width + 0.7, letter.height + 0.6, BLANC, RULE)
        letter.move_to(sheet)
        page = VGroup(sheet, letter).move_to([LFT, (TOP + BOT) / 2, 0], aligned_edge=LEFT)
        side = ccard(13.14 - page.width - 0.4, 1.9, text="Lue d'un trait : une déclaration d'affection, sage et "
                     "pudique.", kicker="Paris, 1833", size=16)
        side.next_to(page, RIGHT, buff=0.4).align_to(page, UP)
        self.play(FadeIn(sheet), LaggedStart(*[FadeIn(l, shift=RIGHT * 0.05) for l in [*col1, *col2]],
                                             lag_ratio=0.06, run_time=2.4))
        self.play(FadeIn(side, shift=LEFT * 0.2))
        self.next_slide(notes="Lettre célèbre attribuée à George Sand, adressée à Musset en 1833. Laisser lire "
                              "quelques secondes : c'est une lettre d'amour très convenable. Puis demander s'il y a un "
                              "autre message : il faut lire une ligne sur deux. Préciser que l'authenticité est très "
                              "douteuse (sans doute un pastiche de la fin du XIXe siècle).")

    # ---- 4 ------------------------------------------------------------------------------------------------
    def s04_musset(self):
        self.stage("Musset répond, Sand conclut", kicker="Introduction · La réponse")
        verses = ["Quand je mets à vos pieds un éternel hommage,", "Voulez-vous qu'un instant je change de visage ?",
                  "Vous avez capturé les sentiments d'un cœur", "Que pour vous adorer forma le Créateur.",
                  "Je vous chéris, amour, et ma plume en délire", "Couche sur le papier ce que je n'ose dire.",
                  "Avec soin, de mes vers lisez les premiers mots,", "Vous saurez quel remède apporter à mes maux."]
        poem = VGroup(*[serif(v, 19) for v in verses]).arrange(DOWN, aligned_edge=LEFT, buff=0.16)
        left = ccard(7.1, 5.0, kicker="Alfred de Musset", extra=poem)
        reply = VGroup(serif("Cette insigne faveur que votre cœur réclame", 19),
                       serif("Nuit à ma renommée et répugne à mon âme.", 19)).arrange(DOWN, aligned_edge=LEFT, buff=0.16)
        right = ccard(5.65, 2.0, kicker="George Sand", extra=reply)
        left.move_to([LFT, TOP - 0.1, 0], aligned_edge=UL)
        right.next_to(left, RIGHT, buff=0.4).align_to(left, UP)
        self.play(FadeIn(left[0]), FadeIn(left[1][0]))
        self.play(LaggedStart(*[FadeIn(v, shift=RIGHT * 0.05) for v in poem], lag_ratio=0.15, run_time=2.0))
        self.play(FadeIn(right, shift=LEFT * 0.2))
        self.next_slide(notes="La réponse attribuée à Musset, puis celle de Sand. Laisser lire, puis demander où est "
                              "le message caché. Indice : Musset donne la règle, « lisez les premiers mots ». Les "
                              "premiers mots donnent sa question ; ceux de Sand donnent « Cette nuit ». Attribution "
                              "apocryphe.")

    # ---- 5 ------------------------------------------------------------------------------------------------
    def s05_stegano(self):
        self.stage("Cacher le message, ou le rendre illisible", kicker="Introduction · Stéganographie")
        msg = head("Cette nuit", 30, BRIGHT_PURPLE).move_to([0, 1.55, 0])
        self.play(Write(msg), run_time=1.0)
        self.next_slide()

        xl, xr = -3.4, 3.4
        divider = DashedLine([0, 1.0, 0], [0, -2.9, 0], color=RULE, dash_length=0.12)
        vs = VGroup(Circle(radius=0.32, color=BRIGHT_PURPLE, stroke_width=3, fill_color=BLANC, fill_opacity=1),
                    head("vs", 18, TEXT)).move_to([0, -0.9, 0])
        lt = VGroup(lock_icon(0.75), VGroup(head("Cryptographie", 26, TEXT),
                                            body("du grec kryptos, « caché »", 14, GREY_NAVY)
                                            ).arrange(DOWN, aligned_edge=LEFT, buff=0.06)).arrange(RIGHT, buff=0.3)
        rt = VGroup(picture_icon(0.8), VGroup(head("Stéganographie", 26, KICKER),
                                              body("du grec steganos, « couvert »", 14, GREY_NAVY)
                                              ).arrange(DOWN, aligned_edge=LEFT, buff=0.06)).arrange(RIGHT, buff=0.3)
        lt.move_to([xl, 0.6, 0])
        rt.move_to([xr, 0.6, 0])
        # 1) cryptographie : le message est chiffré — visible mais illisible
        m_l = msg.copy()
        cipher = VGroup(panel(4.6, 0.75, LAVANDE), _text("Xk7#q9!pL2&vR4%Tz", "Courier New", 24, color=TEXT,
                                                        weight=BOLD)).move_to([xl, -0.55, 0])
        cipher[1].move_to(cipher[0])
        ql = VGroup(para("Le message est illisible sans la clé, mais tout le monde voit qu'il y a un secret.", 16,
                         4.8), tag_soft("Question de l'attaquant : « que dit-il ? »")).arrange(DOWN, aligned_edge=LEFT,
                                                                                             buff=0.25)
        ql.move_to([xl, -1.95, 0])
        self.play(FadeIn(lt, shift=RIGHT * 0.2))
        self.play(m_l.animate.scale(0.7).move_to(cipher), FadeIn(cipher[0]), run_time=0.9)
        self.bring_to_front(m_l)
        self.play(Transform(m_l, cipher[1]), run_time=0.9)
        self.play(FadeIn(ql, shift=UP * 0.12))
        self.next_slide(notes="Cryptographie : le message est rendu illisible, mais tout le monde voit qu'il existe. "
                              "Pause, puis passer à la stéganographie.")

        # 2) stéganographie : le message disparaît dans une lettre anodine
        m_r = msg.copy()
        cover = VGroup(panel(4.9, 0.75, BLANC, RULE), serif("« Cette insigne faveur que votre cœur réclame… »", 16)
                       ).move_to([xr, -0.55, 0])
        cover[1].move_to(cover[0])
        qr = VGroup(para("Le message est invisible dans un support anodin : personne ne soupçonne qu'il existe.", 16,
                         4.8), tag_soft("Question de l'attaquant : « y a-t-il un message ? »", True)
                    ).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        qr.move_to([xr, -1.95, 0])
        self.play(Create(divider), FadeIn(vs), FadeIn(rt, shift=LEFT * 0.2))
        self.play(m_r.animate.scale(0.7).move_to(cover), FadeIn(cover[0]), run_time=0.9)
        self.bring_to_front(m_r)
        self.play(m_r.animate.scale(0.15).set_opacity(0), FadeIn(cover[1]), run_time=1.0)
        self.play(FadeOut(msg), FadeIn(qr, shift=UP * 0.12))
        self.next_slide(notes="On nomme le procédé : la stéganographie, « l'écriture couverte ». La cryptographie "
                              "rend le message illisible, mais son existence est visible ; la stéganographie cache "
                              "l'existence même du message. Une lettre chiffrée attire l'attention, la lettre de Sand "
                              "non. Le tatouage numérique est un cousin de la stéganographie.")

    # ---- points jaunes des imprimantes -------------------------------------------------------------------
    def s05b_dots(self):
        self.stage("Les points jaunes des imprimantes", kicker="Introduction · Un exemple concret")
        self.add(source("EFF, « DocuColor Tracking Dot Decoding Guide » (2005) ; Errata Security, analyse du "
                        "document publié par The Intercept (2017)"))
        YEL, NIGHT = "#F7D44C", "#1B1F3B"
        # -- une page imprimée, en apparence anodine
        pc = np.array([LFT + 1.55, -0.45, 0])
        page = panel(2.9, 3.8, BLANC, RULE, radius=0.05).move_to(pc)
        lines = VGroup(Line(LEFT * 0.9, RIGHT * 0.5, color=TEXT, stroke_width=5).move_to(pc + UP * 1.5 + LEFT * 0.3))
        for i, w in enumerate((2.2, 2.3, 2.0, 2.3, 1.6, 2.3, 2.2, 1.9, 2.3, 1.2)):
            ln = Line(LEFT * w / 2, RIGHT * w / 2, color=RULE, stroke_width=4)
            lines.add(ln.move_to(pc + UP * (1.1 - i * 0.29) + LEFT * (2.3 - w) / 2))
        faint = VGroup(*[Dot(pc + np.array([-1.3 + c * 0.2 + (r % 2) * 0.1, 1.75 - r * 0.25, 0]), radius=0.008,
                             color=YEL, fill_opacity=0.55) for r in range(15) for c in range(13)])
        cap = para("Une page sortie d'une imprimante laser couleur. À l'œil nu : rien.", 14, 3.0, GREY_NAVY)
        cap.next_to(page, DOWN, buff=0.18)
        self.play(FadeIn(page), LaggedStart(*[Create(l) for l in lines], lag_ratio=0.08), run_time=1.0)
        self.add(faint)
        self.play(FadeIn(cap))
        self.next_slide()

        # -- à la loupe et sous lumière bleue : une grille de 15 × 8 points
        spot = Square(0.42, color=BRIGHT_PURPLE, stroke_width=2.5).move_to(pc + np.array([0.75, -1.35, 0]))
        mag = magnifier(1.1).move_to(pc + np.array([1.6, 0.6, 0]))
        zx0, zx1, zy0, zy1 = LFT + 3.7, RGT, 2.05, -0.85
        zoom = panel(zx1 - zx0, zy0 - zy1, NIGHT, radius=0.12).move_to([(zx0 + zx1) / 2, (zy0 + zy1) / 2, 0])
        l1 = Line(spot.get_corner(UR), zoom.get_corner(UL), color=BRIGHT_PURPLE, stroke_width=1.2)
        l2 = Line(spot.get_corner(DR), zoom.get_corner(DL), color=BRIGHT_PURPLE, stroke_width=1.2)
        ztitle = body("À la loupe, sous lumière bleue", 13, BLANC).move_to(zoom.get_corner(UL) + RIGHT * 0.25 +
                                                                          DOWN * 0.25, aligned_edge=UL)
        # codage Xerox DocuColor : 15 colonnes × 8 lignes ; ligne 1 et colonne 1 = parité ; 7 bits par colonne
        vals = {2: 20, 5: 6, 6: 9, 7: 5, 8: 17, 11: 29, 12: 53, 13: 52, 14: 18}
        bits = [[0] * 15 for _ in range(8)]
        for c, v in vals.items():
            for r in range(7):
                bits[r + 1][c - 1] = (v >> (6 - r)) & 1
        for c in range(1, 15):
            bits[0][c] = 1 - sum(bits[r][c] for r in range(1, 8)) % 2
        for r in range(8):
            bits[r][0] = 1 - sum(bits[r][1:]) % 2
        dx, dy = 0.5, 0.235
        gx0 = (zx0 + zx1) / 2 - 7 * dx
        gy0 = zy0 - 0.74

        def gp(r, c):
            return np.array([gx0 + c * dx, gy0 - r * dy, 0])

        grid = VGroup(*[Dot(gp(r, c), radius=0.012, color=GREY_TEXT, fill_opacity=0.5) for r in range(8)
                        for c in range(15)])
        dots = VGroup(*[Dot(gp(r, c), radius=0.065, color=YEL) for r in range(8) for c in range(15) if bits[r][c]])
        self.play(Create(spot), FadeIn(mag, shift=LEFT * 0.2), run_time=0.6)
        self.play(mag.animate.move_to(spot.get_center() + np.array([0.12, -0.12, 0])), run_time=0.6)
        self.play(Create(l1), Create(l2), FadeIn(zoom), run_time=0.6)
        self.play(FadeIn(ztitle), FadeIn(grid), LaggedStart(*[GrowFromCenter(d) for d in dots], lag_ratio=0.02),
                  run_time=1.4)
        legend = body("Grille de 15 × 8 points de 0,1 mm, répétée sur toute la page", 12, LAVANDE)
        legend.move_to([(zx0 + zx1) / 2, zy1 + 0.22, 0])
        self.play(FadeIn(legend))
        self.next_slide()

        # -- décodage : chaque colonne est un nombre écrit en binaire
        groups = [((2, 2), "minute", "20"), ((5, 5), "heure", "06"), ((6, 6), "jour", "09"), ((7, 7), "mois", "05"),
                  ((8, 8), "année", "17"), ((11, 14), "n° de série", "29 53 52 18")]
        hl, labs = VGroup(), VGroup()
        for (c0, c1), name, v in groups:
            x0, x1 = gp(0, c0 - 1)[0] - 0.2, gp(0, c1 - 1)[0] + 0.2
            hl.add(RoundedRectangle(width=x1 - x0, height=8 * dy + 0.1, corner_radius=0.08, stroke_color=BRIGHT_PURPLE,
                                    stroke_width=2.5, fill_opacity=0).move_to([(x0 + x1) / 2, gy0 - 3.5 * dy, 0]))
            lab = VGroup(head(v, 14, BRIGHT_PURPLE), body(name, 10, GREY_NAVY)).arrange(DOWN, buff=0.04)
            labs.add(lab.move_to([(x0 + x1) / 2, zy1 - 0.42, 0]))
        par = body("1re ligne et 1re colonne : bits de parité", 12, LAVANDE)
        par.move_to(zoom.get_corner(UR) + LEFT * 0.25 + DOWN * 0.25, aligned_edge=UR)
        self.play(LaggedStart(*[AnimationGroup(Create(h), FadeIn(l, shift=UP * 0.08)) for h, l in zip(hl, labs)],
                              lag_ratio=0.3), run_time=1.8)
        self.play(FadeIn(par))
        res = rich_line([("→ imprimé le ", "n"), ("9 mai 2017 à 6 h 20", "b"), (" sur l'imprimante ", "n"),
                         ("n° 29535218", "b")], 17, TEXT, BRIGHT_PURPLE)
        res.move_to([(zx0 + zx1) / 2, -1.78, 0])
        self.play(FadeIn(res, shift=UP * 0.08))
        self.next_slide()

        # -- un cas réel
        card = ccard(zx1 - zx0, 1.2, "Affaire Reality Winner (2017)",
                     "The Intercept publie le scan d'un rapport de la NSA. Les points jaunes, restés sur l'image, "
                     "donnent la date, l'heure et le numéro de série de l'imprimante.", accent=True, tsize=16, size=14,
                     pad=0.2)
        card.move_to([(zx0 + zx1) / 2, -2.72, 0])
        self.play(FadeIn(card, shift=UP * 0.1))
        self.next_slide(notes="Depuis les années 1990, beaucoup d'imprimantes laser couleur ajoutent à chaque page "
                              "une grille de points jaunes presque invisibles. L'EFF l'a décodée en 2005 sur les "
                              "Xerox DocuColor : chaque colonne code en binaire une partie de la date, de l'heure et du "
                              "numéro de série. En 2017, ces points étaient visibles sur le scan d'un document de la NSA "
                              "publié par The Intercept. C'est un tatouage au sens strict : invisible, il résiste à la "
                              "photocopie et au scan, et il identifie la source.")

    # ---- 6 ------------------------------------------------------------------------------------------------
    def s06_tatouage(self):
        self.stage("Et le tatouage ? aka watermark", kicker="Introduction · Watermarking")
        img = ImageMobject(os.path.join(ASSETS_WM, "tatouage.png")).set_height(5.1)
        img.move_to([LFT, (TOP + BOT) / 2, 0], aligned_edge=LEFT)
        x0 = img.get_right()[0] + 0.6
        wcol = RGT - x0
        lead = VGroup(
            heading("Le même geste que la stéganographie, avec un autre but :", 20, TEXT, weight=MEDIUM),
            heading("la marque cachée sert à identifier le contenu qui la porte.", 20, BRIGHT_PURPLE, weight=MEDIUM),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        if lead.width > wcol:
            lead.scale_to_fit_width(wcol)
        pts = VGroup(
            numbered(1, "Dans le contenu lui-même", "Pas à côté, pas dans les métadonnées : la marque voyage avec "
                     "chaque copie.", wcol),
            numbered(2, "Imperceptible", "L'image, le son ou le texte restent utilisables tels quels.", wcol),
            numbered(3, "Retrouvable avec une clé", "Seul son détenteur peut la détecter, même après des "
                     "modifications.", wcol),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.38)
        colr = VGroup(lead, pts).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        colr.move_to([x0, (TOP + BOT) / 2, 0], aligned_edge=LEFT)
        self.play(FadeIn(img, shift=RIGHT * 0.2), run_time=0.7)
        self.play(FadeIn(lead, shift=UP * 0.1))
        self.play(stagger(list(pts), lag=0.3, run_time=1.5))
        self.next_slide(notes="Clin d'œil sur la photo : ce n'est évidemment pas ce tatouage-là. Le tatouage "
                              "numérique reprend le geste de la stéganographie mais en inverse le but : le message "
                              "sert à identifier le support (origine, auteur, généré par une IA). Le mot vient du "
                              "filigrane du papier (Fabriano, XIIIe siècle).")

    # ---- 7 ------------------------------------------------------------------------------------------------
    def s07_compare(self):
        self.stage("Du secret à la preuve", kicker="Principe",
                   headline="Trois façons de protéger une information : la cacher, la marquer, ou la rendre illisible.")
        cols = ["", "Stéganographie", "Tatouage", "Chiffrement"]
        rows = [("Objectif", "Communication secrète", "Prouver l'origine ou la propriété", "Rendre le message illisible"),
                ("Ce qui compte", "Indétectabilité", "Robustesse", "Confidentialité (la clé)"),
                ("L'adversaire veut", "Repérer qu'un message existe", "Effacer ou forger la marque",
                 "Lire le message sans la clé"),
                ("Le message se voit ?", "Non, il est caché", "Non, il est imperceptible", "Oui, mais illisible")]
        widths = [2.9, 3.4, 3.4, 3.4]
        xs = [LFT + sum(widths[:i]) for i in range(4)]
        rh = 0.86
        y0 = 1.25
        hl = panel(widths[2] - 0.08, rh * (len(rows) + 1) + 0.15, LAVANDE).move_to(
            [xs[2] + widths[2] / 2, y0 - rh * len(rows) / 2, 0])
        header = VGroup(*[head(c, 19, BRIGHT_PURPLE if j == 2 else TEXT).move_to([xs[j] + 0.2, y0 + 0.0, 0],
                                                                                 aligned_edge=LEFT)
                          for j, c in enumerate(cols) if c])
        rule0 = Line([LFT, y0 - rh / 2, 0], [RGT, y0 - rh / 2, 0], color=BRIGHT_PURPLE, stroke_width=2)
        self.play(FadeIn(hl), FadeIn(header), Create(rule0))
        for i, r in enumerate(rows):
            y = y0 - rh * (i + 1)
            cells = VGroup()
            for j, c in enumerate(r):
                m = (head(c, 17, TEXT) if j == 0 else para(c, 16, widths[j] - 0.4,
                                                            KICKER if j == 2 else TEXT_SOFT))
                cells.add(m.move_to([xs[j] + 0.2, y, 0], aligned_edge=LEFT))
            line = Line([LFT, y - rh / 2, 0], [RGT, y - rh / 2, 0], color=RULE, stroke_width=1)
            self.play(FadeIn(cells, shift=UP * 0.08), Create(line), run_time=0.45)
        self.next_slide(notes="Point clé : le tatouage n'est pas secret, il est vérifiable. On sait qu'il est là, on "
                              "veut qu'il résiste. Le chiffrement ne cache rien : tout le monde voit le message, "
                              "personne ne peut le lire sans la clé.")

    # ---- 8 ------------------------------------------------------------------------------------------------
    def s08_chaine(self):
        self.stage("La chaîne d'un tatouage numérique", kicker="Principe")
        specs = [("Contenu original", "image, son, texte, code…", False),
                 ("Insertion", "signal imperceptible + clé K", True),
                 ("Contenu tatoué", "diffusé, copié, partagé", False),
                 ("Le monde réel", "compression, recadrage, paraphrase", False),
                 ("Détection", "avec la clé K : tatoué ?", True)]
        nodes = [flow_node(2.25, 1.45, t, d, a) for t, d, a in specs]
        row, arrows = flow_row(nodes, gap=0.47)
        row.move_to([0, 1.05, 0])
        arrows = VGroup(*[Arrow(a.get_right(), b.get_left(), buff=0.05, color=BRIGHT_PURPLE, stroke_width=3,
                                tip_length=0.14) for a, b in zip(nodes[:-1], nodes[1:])])
        self.play(LaggedStart(*[FadeIn(n, shift=UP * 0.1) for n in nodes], lag_ratio=0.15),
                  LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.15), run_time=1.6)
        self.next_slide()

        # un document parcourt la chaîne
        yd = -0.55
        doc = doc_icon(0.75).move_to([nodes[0].get_center()[0], yd, 0])
        self.play(FadeIn(doc, shift=UP * 0.2))
        k1 = key_icon(0.5).next_to(nodes[1], DOWN, buff=0.15).shift(UP * 0.05)
        k1.move_to([nodes[1].get_center()[0] - 0.7, yd + 0.55, 0])
        self.play(doc.animate.move_to([nodes[1].get_center()[0], yd, 0]), FadeIn(k1, shift=DOWN * 0.1))
        # la marque : des points violets à peine visibles
        rnd = random.Random(3)
        dots = VGroup(*[Dot(radius=0.02, color=BRIGHT_PURPLE).move_to(
            doc[0].get_center() + np.array([rnd.uniform(-0.22, 0.22), rnd.uniform(-0.33, 0.33), 0]))
            for _ in range(26)])
        self.play(LaggedStart(*[FadeIn(d, scale=2) for d in dots], lag_ratio=0.03), run_time=0.8)
        marked = VGroup(doc, dots)
        self.play(marked.animate.move_to([nodes[2].get_center()[0], yd, 0]))
        copies = VGroup(*[marked.copy().scale(0.55).set_opacity(0.6) for _ in range(2)])
        copies[0].move_to([nodes[2].get_center()[0] - 0.55, yd - 0.75, 0])
        copies[1].move_to([nodes[2].get_center()[0] + 0.55, yd - 0.75, 0])
        self.play(FadeIn(copies, shift=DOWN * 0.15), run_time=0.5)
        self.play(FadeOut(copies), marked.animate.move_to([nodes[3].get_center()[0], yd, 0]))
        # transformations : rotation, recadrage, bruit
        noise = VGroup(*[Dot(radius=0.025, color=GREY_TEXT).move_to(
            marked.get_center() + np.array([rnd.uniform(-0.35, 0.35), rnd.uniform(-0.45, 0.45), 0]))
            for _ in range(30)])
        self.play(Rotate(marked, angle=0.18), marked.animate.scale(0.85), FadeIn(noise), run_time=0.8)
        self.play(Wiggle(VGroup(marked, noise), scale_value=1.05), run_time=0.6)
        k2 = key_icon(0.5).move_to([nodes[4].get_center()[0] - 0.75, yd + 0.55, 0])
        self.play(VGroup(marked, noise).animate.move_to([nodes[4].get_center()[0], yd, 0]),
                  FadeIn(k2, shift=DOWN * 0.1))
        lens = magnifier(0.7).move_to(marked.get_center() + RIGHT * 0.15 + UP * 0.1)
        self.play(FadeIn(lens, scale=0.8))
        self.play(dots.animate.set_color(BRIGHT_PURPLE).scale(1.0), *[d.animate.scale(2.2) for d in dots],
                  run_time=0.6)
        verdict = tag_soft("Tatoué", True, 16).next_to(VGroup(marked, lens), DOWN, buff=0.25)
        self.play(FadeIn(verdict, shift=UP * 0.1))
        self.next_slide()

        cards = VGroup(
            ccard(4.2, 1.45, "Une clé secrète", "Sans elle, impossible de lire la marque… ni de la contrefaire.",
                  tsize=19, size=15),
            ccard(4.2, 1.45, "Zéro-bit ou multi-bit", "Répondre « tatoué ou non ? », ou transporter un identifiant.",
                  tsize=19, size=15),
            ccard(4.2, 1.45, "Une décision statistique", "On conclut avec une probabilité de tatouage.",
                  tsize=19, size=15),
        ).arrange(RIGHT, buff=0.27).move_to([0, -1.6, 0])
        self.play(FadeOut(VGroup(marked, noise, lens, k1, k2, verdict)), stagger(list(cards), lag=0.2))
        self.next_slide(notes="Le schéma vaut pour tous les médias. La difficulté est au milieu : entre l'insertion "
                              "et la détection, le contenu subit des transformations. La détection est un test "
                              "statistique avec un risque d'erreur choisi.")

    # ---- 9 ------------------------------------------------------------------------------------------------
    def s09_prix(self):
        self.stage("Aucun tatouage n'est indélébile", kicker="Principe · Robustesse")
        l1 = head("Un tatouage pourra toujours être supprimé.", 40, TEXT)
        l2a = head("La question est :", 40, TEXT)
        l2b = head("à quel prix ?", 40, BRIGHT_PURPLE)
        l2 = VGroup(l2a, l2b).arrange(RIGHT, buff=0.25)
        # illustration : l'Ecce Homo de Borja, « restauré » en 2012 — l'original est effacé, l'œuvre aussi
        st = VGroup(l1, l2).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        if st.width > 12.8:
            st.scale_to_fit_width(12.8)
        st.move_to([LFT, TOP - 0.15, 0], aligned_edge=UL)
        img = ImageMobject(os.path.join(ASSETS_WM, "ecce_homo.png")).set_height(3.45)
        img.next_to(st, DOWN, buff=0.35).set_x(0)
        cap = body("Ecce Homo de Borja, avant et après « restauration » (2012)", 13, GREY_TEXT)
        cap.next_to(img, DOWN, buff=0.1)
        self.play(Write(l1), run_time=1.2)
        self.play(FadeIn(l2a), run_time=0.4)
        self.play(FadeIn(l2b, scale=1.15), Create(Line(l2b.get_corner(DL) + DOWN * 0.08, l2b.get_corner(DR) +
                                                        DOWN * 0.08, color=ORANGE, stroke_width=6)), run_time=0.7)
        self.play(FadeIn(img, shift=LEFT * 0.2), FadeIn(cap), run_time=0.8)
        self.next_slide(notes="L'Ecce Homo de Borja : on a bien « effacé » l'original… mais l'œuvre avec. C'est "
                              "exactement le prix d'une suppression brutale. "
                              "Il n'existe pas de tatouage impossible à retirer. Un bon tatouage rend l'attaque "
                              "coûteuse : dégrader le contenu, dépenser du calcul, ou connaître la clé. L'objectif est "
                              "de rendre la suppression plus chère que le bénéfice qu'on en tire.")

    # ---- transitions --------------------------------------------------------------------------------------
    def t_pourquoi(self):
        self.statement("Pourquoi maintenant ?",
                       notes="Transition : ce qui rend le tatouage obligatoire, l'AI Act.")

    def t_llm(self):
        self.statement("Tatouer des LLMs",
                       notes="Transition : on passe au cas du texte généré par les modèles de langage.")

    # ---- 10 -----------------------------------------------------------------------------------------------
    def s10_aiact(self):
        self.stage("Article 50 de l'AI Act", kicker="Cadre réglementaire")
        c1 = ccard(6.35, 3.85, "Informer les personnes", "« Les fournisseurs veillent à ce que les systèmes d'IA "
                   "destinés à interagir directement avec des personnes physiques soient conçus et développés de "
                   "manière que les personnes physiques concernées soient informées qu'elles interagissent avec un "
                   "système d'IA […] »", kicker="§1 · Déployeurs", size=15)
        c2 = ccard(6.35, 3.85, "Marquer les sorties", "« Les fournisseurs de systèmes d'IA, y compris de systèmes "
                   "d'IA à usage général, qui génèrent des contenus de synthèse de type audio, image, vidéo ou texte, "
                   "veillent à ce que les sorties des systèmes d'IA soient marquées dans un format lisible par "
                   "machine et identifiables comme ayant été générées ou manipulées par une IA. […] »",
                   kicker="§2 · Fournisseurs", accent=True, size=15)
        VGroup(c1, c2).arrange(RIGHT, buff=0.42).move_to([0, 0.2, 0])
        date = VGroup(head("2 décembre 2026", 32, BRIGHT_PURPLE), body("Entrée en application des obligations", 15,
                                                                         GREY_NAVY)).arrange(DOWN, aligned_edge=LEFT,
                                                                                             buff=0.06)
        date.move_to([LFT, -2.65, 0], aligned_edge=LEFT)
        src = source("Source : Règlement (UE) 2024/1689, art. 50 et 99")
        self.play(FadeIn(c1, shift=UP * 0.15))
        self.play(FadeIn(c2, shift=UP * 0.15))
        self.play(Indicate(c2[0], color=BRIGHT_PURPLE, scale_factor=1.02))
        self.play(FadeIn(date, shift=UP * 0.1), FadeIn(src))
        self.next_slide(notes="Le §2 vise les fournisseurs : obligation de moyens, « dans la mesure du techniquement "
                              "possible ». Le code de bonnes pratiques pousse une approche multicouche : métadonnées "
                              "signées, tatouage imperceptible, empreinte ou journalisation.")

    # ---- 11 -----------------------------------------------------------------------------------------------
    def s11_pasdetect(self):
        self.stage("Marquer n'est pas deviner", kicker="Cadre réglementaire")
        b1 = bullets(["Classifieur entraîné à distinguer textes humains et textes IA",
                      "Aucune coopération du générateur : il « devine » à partir du style", "Pas de garanties",
                      "Course perpétuelle face aux nouveaux modèles"], 5.6, color=GREY_NAVY, dot=GREY_TEXT)
        b2 = bullets(["Signal inséré par le fournisseur au moment où le contenu est produit",
                      "Vérifiable avec une clé secrète, sans accès aux poids du modèle", "Garanties mesurables"], 5.6)
        c1 = ccard(6.35, 4.6, "Détecteurs a posteriori", kicker="Pangram", extra=b1, fill=GREY_CARD, tcolor=GREY_NAVY)
        c2 = ccard(6.35, 4.6, "Tatouage à la génération", kicker="Ce que demande l'AI Act", extra=b2, accent=True)
        VGroup(c1, c2).arrange(RIGHT, buff=0.42).move_to([0, -0.45, 0])
        self.play(FadeIn(c1, shift=RIGHT * 0.2))
        self.play(FadeIn(c2, shift=LEFT * 0.2))
        self.next_slide(notes="Les détecteurs comme Pangram estiment une probabilité qu'un texte soit généré. Utiles, "
                              "mais ce n'est pas le marquage demandé par l'article 50, qui repose sur une coopération "
                              "du fournisseur au moment de la génération.")

    # ---- 12 -----------------------------------------------------------------------------------------------
    def s12_types(self):
        self.stage("Robuste, semi-fragile ou fragile", kicker="Types de tatouage")
        kinds = [("Robuste", "Provenance", True), ("Semi-fragile", "Authenticité", False),
                 ("Fragile", "Intégrité", False)]
        x_lab, cw = LFT, 2.95
        xs = [LFT + 3.95 + i * (cw + 0.12) for i in range(3)]
        heads = VGroup()
        for (name, purpose, acc), x in zip(kinds, xs):
            b = panel(cw, 1.05, LAVANDE if acc else TILE, BRIGHT_PURPLE if acc else None)
            t = VGroup(head(name, 22, BRIGHT_PURPLE if acc else KICKER), body(purpose, 14, GREY_NAVY)
                       ).arrange(DOWN, buff=0.06).move_to(b)
            heads.add(VGroup(b, t).move_to([x + cw / 2, 1.75, 0]))
        self.play(stagger(list(heads), lag=0.15))
        q = head("La marque survit-elle à… ?", 18, GREY_NAVY).move_to([x_lab, 1.75, 0], aligned_edge=LEFT)
        self.play(FadeIn(q))
        tests = [("une compression JPEG", [True, True, False]), ("un recadrage", [True, True, False]),
                 ("un visage remplacé", [True, False, False]), ("un seul bit modifié", [True, True, False])]
        for i, (lab, res) in enumerate(tests):
            y = 0.75 - i * 0.78
            l = body(lab, 18, TEXT).move_to([x_lab, y, 0], aligned_edge=LEFT)
            line = Line([LFT, y - 0.39, 0], [RGT, y - 0.39, 0], color=RULE, stroke_width=1)
            marks = VGroup(*[(tick(0.24) if ok else cross_red(0.17)).move_to([x + cw / 2, y, 0])
                             for ok, x in zip(res, xs)])
            self.play(FadeIn(l, shift=RIGHT * 0.1), Create(line), run_time=0.35)
            self.play(LaggedStart(*[GrowFromCenter(m) for m in marks], lag_ratio=0.2), run_time=0.6)
        self.next_slide()
        uses = VGroup(*[para(t, 14, cw - 0.2, GREY_NAVY).move_to([x + cw / 2, -2.55, 0]) for t, x in zip(
            ["Prouver l'origine : IA, auteur, ayant droit.",
             "Détecter une manipulation.",
             "Prouver qu'un contenu est intact."], xs)])
        note = para("Pour l'AI Act, on cherche des tatouages robustes : la marque doit survivre à la diffusion.", 16,
                    3.7, BRIGHT_PURPLE, MEDIUM).move_to([x_lab, -2.55, 0], aligned_edge=LEFT)
        self.play(stagger(list(uses) + [note], lag=0.15))
        self.next_slide(notes="Le fragile est conçu pour casser : il sert de scellé et localise l'altération. Le "
                              "robuste doit survivre aux transformations, y compris à une manipulation du sens : il ne "
                              "sert donc pas à détecter une falsification. Le semi-fragile est le compromis : il "
                              "tolère les traitements anodins et casse si le sens change.")

    # ---- 13 -----------------------------------------------------------------------------------------------
    def s13_donnees(self):
        self.stage("Tout ce qui se génère peut se tatouer", kicker="Périmètre")
        data = [("Image", "Perturbation invisible dans les fréquences ou dans l'espace latent du générateur.",
                 "SynthID Image, Stable Signature, Tree-Ring"),
                ("Audio", "Signal sous le seuil d'audition, réparti dans le spectre.", "AudioSeal, SynthID Audio"),
                ("Vidéo", "Tatouage image par image, cohérent dans le temps, qui survit au ré-encodage.",
                 "Video Seal, SynthID (Veo)"),
                ("Texte", "Aucun pixel à modifier : on biaise le choix des tokens pendant la génération.",
                 "KGW, SynthID Text, Gumbel-max"),
                ("Code", "Peu d'entropie : on ne tatoue que les tokens incertains.", "SWEET"),
                ("Données & modèles", "Valeurs peu significatives, structure d'un graphe, poids d'un réseau.",
                 "Jeux de données, GNN, empreintes de modèles")]
        cards = VGroup(*[ccard(4.2, 2.45, t, d, accent=(t == "Texte"), size=15,
                               extra=para(e, 13, 3.5, GREY_TEXT)) for t, d, e in data])
        cards.arrange_in_grid(rows=2, cols=3, buff=(0.27, 0.3)).move_to([0, (TOP + BOT) / 2 - 0.05, 0])
        self.play(stagger(list(cards), lag=0.12, run_time=1.8))
        self.next_slide(notes="Le principe s'applique dès qu'il y a de la redondance ou de la liberté dans le signal. "
                              "Le texte est plus difficile car il est discret. Le code est le cas extrême.")

    # ---- 14 -----------------------------------------------------------------------------------------------
    def s14_llm(self):
        self.stage("Agir sur le choix du prochain token", kicker="Tatouer un LLM")
        ctx = VGroup(panel(2.7, 1.6, TILE, radius=0.14), VGroup(head("Contexte", 18), body("« Le chat dort sur le… »",
                                                                                          13, TEXT_SOFT)
                                                                 ).arrange(DOWN, buff=0.1))
        ctx[1].move_to(ctx[0])
        mdl = flow_node(2.4, 1.6, "Modèle", "un score (logit) par token du vocabulaire")
        probs_box = panel(3.6, 1.9, TILE, radius=0.14)
        pick = flow_node(2.4, 1.6, "Tirage", "le tatouage agit ici", True)
        row = VGroup(ctx, mdl, probs_box, pick).arrange(RIGHT, buff=0.45).move_to([0, 1.0, 0])
        arrows = VGroup(*[Arrow(a.get_right(), b.get_left(), buff=0.05, color=BRIGHT_PURPLE, stroke_width=3,
                                tip_length=0.14) for a, b in zip(row[:-1], row[1:])])
        self.play(FadeIn(ctx, shift=RIGHT * 0.1))
        self.play(GrowArrow(arrows[0]), FadeIn(mdl))
        self.play(GrowArrow(arrows[1]), FadeIn(probs_box))
        toks = [("tapis", 0.57), ("chaise", 0.25), ("table", 0.18)]
        bars = VGroup()
        for i, (t, p) in enumerate(toks):
            y = probs_box.get_top()[1] - 0.45 - i * 0.5
            lab = body(t, 15, TEXT).move_to([probs_box.get_left()[0] + 0.25, y, 0], aligned_edge=LEFT)
            bar = Rectangle(width=2.0 * p, height=0.26, fill_color=BRIGHT_PURPLE, fill_opacity=1, stroke_width=0)
            bar.move_to([probs_box.get_left()[0] + 1.25, y, 0], aligned_edge=LEFT)
            val = body(f"{round(p * 100)} %", 14, GREY_NAVY).next_to(bar, RIGHT, buff=0.1)
            bars.add(VGroup(lab, bar, val))
        self.play(LaggedStart(*[AnimationGroup(FadeIn(b[0]), GrowFromEdge(b[1], LEFT), FadeIn(b[2]))
                                for b in bars], lag_ratio=0.25), run_time=1.3)
        self.play(GrowArrow(arrows[2]), FadeIn(pick))
        self.next_slide()

        # deux façons de tirer
        yl = -1.6
        left = ccard(6.35, 2.55, "Sans tatouage", "Un tirage aléatoire neuf à chaque token, aussitôt oublié.",
                     fill=GREY_CARD, tcolor=GREY_NAVY)
        right = ccard(6.35, 2.55, "Avec tatouage", "Un tirage pseudo-aléatoire, recalculable avec la clé et les "
                      "tokens précédents. Sur des centaines de tokens, le biais devient mesurable.", accent=True)
        VGroup(left, right).arrange(RIGHT, buff=0.42).move_to([0, yl, 0])
        self.play(FadeIn(left, shift=UP * 0.1))
        # tirages successifs aléatoires (sans tatouage)
        dice = VGroup(*[body(s, 17, GREY_NAVY) for s in ("chaise", "tapis", "table", "tapis")])
        for d in dice:
            d.move_to(left[0].get_bottom() + UP * 0.45)
        cur = dice[0]
        self.play(FadeIn(cur), run_time=0.25)
        for d in dice[1:]:
            self.play(Transform(cur, d), run_time=0.25)
        self.play(FadeIn(right, shift=UP * 0.1))
        k = key_icon(0.45).move_to(right[0].get_corner(DL) + RIGHT * 0.6 + UP * 0.38)
        res = body("→ toujours « tapis » pour cette clé et ce contexte", 15, BRIGHT_PURPLE).next_to(k, RIGHT, buff=0.3)
        self.play(FadeIn(k, shift=RIGHT * 0.1), FadeIn(res))
        self.play(Indicate(bars[0][1], color=BRIGHT_PURPLE))
        self.next_slide()
        note = para("L'entropie est la ressource : plus il existe de suites plausibles, plus on peut marquer sans "
                    "dégrader le texte.", 15, 12.5, GREY_NAVY).move_to([0, -3.2, 0])
        self.play(FadeIn(note))
        self.next_slide(notes="On exploite le seul degré de liberté disponible, le tirage du prochain token. On oriente "
                              "le choix de façon reproductible avec une clé. Le contenu reste naturel mais porte une "
                              "signature statistique.")

    # ---- 15 : KGW en trois slides ---------------------------------------------------------------------------
    KGW_SRC = "Kirchenbauer et al., « A Watermark for Large Language Models », ICML 2023"

    def s15a_kgw_listes(self):
        self.stage("KGW 1/3 : construire les listes vertes et rouges", kicker="Tatouer un LLM · KGW")
        self.add(source(self.KGW_SRC))

        # -- la graine : token précédent + clé secrète -> hachage -> graine
        y = 1.6
        prev = box_text("« chat »", 18, 1.55, BLANC, RULE)
        prev_lab = body("token précédent", 12, GREY_TEXT)
        plus = body("+", 24, TEXT)
        k = key_icon(0.55)
        k_lab = body("clé secrète K", 12, GREY_TEXT)
        hsh = box_text("hachage", 17, 1.6, TILE)
        seed = box_text("graine = 4817", 17, 2.1, LAVANDE, BRIGHT_PURPLE)
        mix = box_text("mélange du vocabulaire", 17, 3.1, TILE)
        row = VGroup(prev, plus, k, hsh, seed, mix).arrange(RIGHT, buff=0.42).move_to([0, y, 0])
        plus.shift(LEFT * 0.12)
        k.shift(LEFT * 0.2)
        prev_lab.next_to(prev, DOWN, buff=0.08)
        k_lab.next_to(k, DOWN, buff=0.12)
        a1 = arrow_between(k, hsh)
        a2 = arrow_between(hsh, seed)
        a3 = arrow_between(seed, mix)
        self.play(FadeIn(prev, shift=RIGHT * 0.1), FadeIn(prev_lab))
        self.play(FadeIn(plus), FadeIn(k, shift=DOWN * 0.1), FadeIn(k_lab))
        self.play(GrowArrow(a1), FadeIn(hsh))
        self.play(Indicate(hsh[0], color=BRIGHT_PURPLE, scale_factor=1.05), run_time=0.5)
        self.play(GrowArrow(a2), FadeIn(seed, scale=0.9))
        self.play(GrowArrow(a3), FadeIn(mix))
        self.next_slide()

        # -- le vocabulaire est mélangé avec la graine ; les γ = 25 % premiers sont verts
        words = ["tapis", "lit", "sol", "canapé", "toit", "banc", "coussin", "fauteuil", "muret", "rebord",
                 "plaid", "parquet"]
        n = len(words)
        tw, gap, vy = 1.0, 0.08, 0.05
        slots = [LFT + 0.06 + i * (tw + gap) + tw / 2 for i in range(n)]
        tiles = VGroup(*[box_text(w, 14, tw, BLANC, RULE, h=0.5) for w in words])
        for t, x in zip(tiles, slots):
            t.move_to([x, vy, 0])
        vlab = body("vocabulaire (12 tokens pour l'exemple ; ~100 000 en vrai)", 13, GREY_TEXT)
        vlab.next_to(tiles, DOWN, buff=0.15).align_to(tiles, LEFT)
        self.play(LaggedStart(*[FadeIn(t, shift=UP * 0.1) for t in tiles], lag_ratio=0.05), FadeIn(vlab))

        def partition(seed_value):
            order = list(range(n))
            random.Random(seed_value).shuffle(order)       # order[slot] = indice du token
            return order

        order = partition(4817)
        self.play(*[tiles[idx].animate.move_to([slots[s], vy, 0]) for s, idx in enumerate(order)],
                  run_time=1.3, path_arc=0.6)
        n_green = n // 4
        b_g = Brace(VGroup(*[tiles[order[s]] for s in range(n_green)]), UP, buff=0.08, color=GREEN)
        b_r = Brace(VGroup(*[tiles[order[s]] for s in range(n_green, n)]), UP, buff=0.08, color=RED_T)
        t_g = body("γ = 25 % → liste verte", 14, GREEN, weight=BOLD).next_to(b_g, UP, buff=0.06)
        t_r = body("75 % → liste rouge", 14, RED_T, weight=BOLD).next_to(b_r, UP, buff=0.06)
        self.play(GrowFromCenter(b_g), FadeIn(t_g), GrowFromCenter(b_r), FadeIn(t_r))
        self.play(*[paint(tiles[order[s]], s < n_green) for s in range(n)], run_time=0.8)
        self.next_slide()

        # -- on remet le vocabulaire dans l'ordre : les verts sont dispersés au hasard
        self.play(FadeOut(VGroup(b_g, b_r, t_g, t_r)),
                  *[t.animate.move_to([x, vy, 0]) for t, x in zip(tiles, slots)], run_time=1.2, path_arc=-0.6)
        cap = para("Résultat : une partition aléatoire du vocabulaire, valable pour cette position uniquement.", 16,
                   12.5, TEXT, MEDIUM).move_to([LFT, -0.9, 0], aligned_edge=LEFT)
        self.play(FadeIn(cap, shift=UP * 0.08))
        self.next_slide()

        # -- position suivante : nouveau token précédent -> nouvelle graine -> nouvelles listes
        prev2 = box_text("« dort »", 18, 1.55, BLANC, RULE).move_to(prev)
        seed2 = box_text("graine = 9032", 17, 2.1, LAVANDE, BRIGHT_PURPLE).move_to(seed)
        self.play(Transform(prev, prev2), run_time=0.6)
        self.play(Indicate(hsh[0], color=BRIGHT_PURPLE, scale_factor=1.05), Transform(seed, seed2), run_time=0.7)
        order2 = partition(9032)
        greens2 = {order2[s] for s in range(n_green)}
        self.play(*[paint(t, i in greens2) for i, t in enumerate(tiles)], run_time=0.9)
        cap2 = para("Token suivant : la graine change, donc les listes changent. Elles dépendent uniquement de la clé "
                    "et du token précédent.", 16, 12.5, TEXT, MEDIUM).move_to(cap, aligned_edge=LEFT)
        self.play(Transform(cap, cap2))
        self.next_slide()

        cards = VGroup(
            ccard(4.2, 1.75, "Recalculable", "Qui a la clé et le texte retrouve exactement les mêmes listes.",
                  tsize=19, size=15),
            ccard(4.2, 1.75, "Secret", "Sans la clé, les listes sont imprévisibles : impossible de les viser.",
                  tsize=19, size=15),
            ccard(4.2, 1.75, "Neutre pour un humain", "Un texte écrit sans la clé contient ≈ 25 % de verts, "
                  "par pur hasard.", tsize=19, size=15),
        ).arrange(RIGHT, buff=0.27).move_to([0, -2.35, 0])
        self.play(stagger(list(cards), lag=0.2))
        self.next_slide(notes="À chaque position, on hache le token précédent avec la clé secrète : on obtient une "
                              "graine. Cette graine mélange le vocabulaire ; les γ = 25 % premiers tokens forment la "
                              "liste verte, le reste la liste rouge. Au token suivant, le token précédent change, donc "
                              "la graine et les listes changent. Point clé : n'importe qui ayant la clé peut "
                              "recalculer les listes à partir du texte seul, sans le modèle. Et un humain, qui ignore "
                              "la clé, tombe sur un token vert une fois sur quatre.")

    def s15b_kgw_generation(self):
        self.stage("KGW 2/3 : biaiser la génération", kicker="Tatouer un LLM · KGW")
        self.add(source(self.KGW_SRC))
        ctx = VGroup(body("Contexte :", 18, GREY_NAVY), body("« Le chat dort sur le … »", 20, TEXT, weight=MEDIUM)
                     ).arrange(RIGHT, buff=0.2).move_to([LFT, 1.95, 0], aligned_edge=LEFT)
        legend = VGroup(Square(0.22, fill_color=GREEN, fill_opacity=1, stroke_width=0), body("vert", 14, TEXT),
                        Square(0.22, fill_color=RED_T, fill_opacity=1, stroke_width=0), body("rouge", 14, TEXT),
                        body("(listes calculées pour cette position)", 13, GREY_TEXT)).arrange(RIGHT, buff=0.12)
        legend.move_to([RGT, 1.95, 0], aligned_edge=RIGHT)
        self.play(FadeIn(ctx), FadeIn(legend))

        toks = [("tapis", 3.0, False, 44, 16), ("lit", 2.2, True, 20, 53), ("sol", 2.0, False, 16, 6),
                ("canapé", 1.5, False, 10, 4), ("coussin", 1.2, True, 7, 20), ("banc", 0.6, False, 4, 1)]
        # -- logits (gauche)
        yb, sc, bw, bg = -0.65, 0.36, 0.62, 0.36
        x0 = LFT + 0.35
        axis = Line([x0 - 0.15, yb, 0], [x0 + 6 * (bw + bg), yb, 0], color=TEXT, stroke_width=1.5)
        ltitle = head("Scores du modèle (logits)", 17, KICKER).move_to([LFT, 1.35, 0], aligned_edge=LEFT)
        bars, names = VGroup(), VGroup()
        for i, (t, lg, g, _, _) in enumerate(toks):
            b = Rectangle(width=bw, height=lg * sc, fill_color=GREEN if g else RED_T, fill_opacity=1, stroke_width=0)
            b.move_to([x0 + i * (bw + bg) + bw / 2, yb, 0], aligned_edge=DOWN)
            bars.add(b)
            names.add(body(t, 14, TEXT).next_to(b, DOWN, buff=0.1).set_y(yb - 0.22))
        self.play(FadeIn(ltitle), Create(axis), LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.1),
                  FadeIn(names), run_time=1.2)

        # -- probabilités sans tatouage (droite)
        px = 0.55
        ptitle = head("Probabilité du prochain token", 17, KICKER).move_to([px, 1.35, 0], aligned_edge=LEFT)
        h1 = body("sans tatouage", 13, GREY_NAVY).move_to([px + 1.45, 0.95, 0], aligned_edge=LEFT)
        h2 = body("avec tatouage", 13, BRIGHT_PURPLE, weight=BOLD).move_to([px + 3.75, 0.95, 0], aligned_edge=LEFT)
        rows_y = [0.55 - i * 0.34 for i in range(len(toks))]
        rnames = VGroup(*[body(t, 14, GREEN if g else RED_T, weight=BOLD).move_to([px, y, 0], aligned_edge=LEFT)
                          for (t, _, g, _, _), y in zip(toks, rows_y)])

        def pbar(v, x, y, color):
            r = Rectangle(width=max(v / 100 * 3.0, 0.02), height=0.22, fill_color=color, fill_opacity=1,
                          stroke_width=0).move_to([x, y, 0], aligned_edge=LEFT)
            return VGroup(r, body(f"{v} %", 13, TEXT).next_to(r, RIGHT, buff=0.08))

        before = VGroup(*[pbar(p0, px + 1.45, y, "#B9B9C6") for (_, _, _, p0, _), y in zip(toks, rows_y)])
        self.play(FadeIn(ptitle), FadeIn(h1), FadeIn(rnames),
                  LaggedStart(*[GrowFromEdge(b, LEFT) for b in before], lag_ratio=0.1), run_time=1.0)
        sum1 = body("tokens verts : 27 %", 15, GREY_NAVY).move_to([px + 1.45, rows_y[-1] - 0.45, 0], aligned_edge=LEFT)
        self.play(FadeIn(sum1))
        self.next_slide()

        # -- le biais : + δ sur les logits verts
        boosts = VGroup()
        for b, (_, _, g, _, _) in zip(bars, toks):
            if g:
                r = Rectangle(width=bw, height=2.0 * sc, fill_color=GREEN, fill_opacity=0.45, stroke_color=GREEN,
                              stroke_width=1.5).next_to(b, UP, buff=0)
                boosts.add(VGroup(r, body("+δ", 15, GREEN, weight=BOLD).next_to(r, UP, buff=0.04)))
        rule = body("δ = 2 ajouté aux logits des tokens verts", 14, GREEN, weight=BOLD).move_to([LFT, yb - 0.6, 0],
                                                                                         aligned_edge=LEFT)
        self.play(FadeIn(rule), LaggedStart(*[AnimationGroup(GrowFromEdge(bo[0], DOWN), FadeIn(bo[1]))
                                            for bo in boosts], lag_ratio=0.3), run_time=1.0)
        after = VGroup(*[pbar(p1, px + 3.75, y, GREEN if g else RED_T) for (_, _, g, _, p1), y in zip(toks, rows_y)])
        self.play(FadeIn(h2), LaggedStart(*[GrowFromEdge(a, LEFT) for a in after], lag_ratio=0.1), run_time=1.1)
        sum2 = body("tokens verts : 73 %", 15, BRIGHT_PURPLE, weight=BOLD).move_to([px + 3.75, rows_y[-1] - 0.45, 0],
                                                                                   aligned_edge=LEFT)
        self.play(TransformFromCopy(sum1, sum2))
        self.next_slide()

        # -- tirage au sort avec les nouvelles probabilités (roue « dépliée »)
        ry = -2.3
        total_w = RGT - LFT
        segs, x = VGroup(), LFT
        for t, _, g, _, p1 in toks:
            w = total_w * p1 / 100
            seg = Rectangle(width=w, height=0.5, fill_color=GREEN if g else RED_T, fill_opacity=0.85,
                            stroke_color=BLANC, stroke_width=2).move_to([x, ry, 0], aligned_edge=LEFT)
            grp = VGroup(seg)
            if w > 0.9:
                grp.add(body(t, 14, BLANC, weight=BOLD).move_to(seg))
            segs.add(grp)
            x += w
        rl = body("Tirage au sort : chaque token occupe une part égale à sa probabilité", 14, GREY_NAVY)
        rl.next_to(segs, DOWN, buff=0.12).align_to(segs, LEFT)
        self.play(LaggedStart(*[FadeIn(s) for s in segs], lag_ratio=0.1), FadeIn(rl), run_time=0.8)
        target = segs[1][0].get_center()[0] + 0.6
        ptr = Triangle(fill_color=TEXT, fill_opacity=1, stroke_width=0).scale(0.13).rotate(PI)
        ptr.move_to([LFT, ry + 0.42, 0])
        self.play(FadeIn(ptr))
        self.play(ptr.animate.move_to([RGT, ry + 0.42, 0]), run_time=0.8, rate_func=linear)
        self.play(ptr.animate.move_to([target, ry + 0.42, 0]), run_time=1.3, rate_func=rate_functions.ease_out_cubic)
        pick = box_text("→ « lit »", 17, 1.5, LAVANDE, GREEN).next_to(rl, RIGHT, buff=0.3)
        self.play(Indicate(segs[1], color=GREEN, scale_factor=1.05), FadeIn(pick, shift=LEFT * 0.1))
        self.next_slide()

        # -- et ainsi de suite, token par token
        self.play(FadeOut(VGroup(segs, rl, ptr, pick)), run_time=0.4)
        gen = [("lit", 1), (",", 1), ("roulé", 1), ("en", 0), ("boule", 1), (",", 1), ("près", 1), ("du", 0),
               ("radiateur", 1), ("qui", 1), ("ronronne", 1), ("doucement", 0), (".", 1)]
        lead = body("Le chat dort sur le", 15, GREY_NAVY)
        tiles = [box_text(w, 15, None, BLANC, RULE, h=0.44) for w, _ in gen]
        line = flow_words([lead] + tiles, 12.9, gap=0.08).move_to([LFT, -2.1, 0], aligned_edge=LEFT)
        cnt = ValueTracker(0)
        ctr = live_text(lambda: f"tokens générés verts : {int(cnt.get_value())} / {len(gen)}   "
                                f"(sans tatouage : ≈ {round(len(gen) / 4)})", 16, TEXT,
                        pos=line.get_corner(DL) + DOWN * 0.32)
        self.play(FadeIn(lead))
        self.add(ctr)
        c = 0
        for t, (_, g) in zip(tiles, gen):
            c += g
            paint_now(t, bool(g))
            self.play(FadeIn(t, shift=UP * 0.08), cnt.animate.set_value(c), run_time=0.25)
        note = body("Chaque token a sa propre liste. Le biais est doux : un token rouge très probable (« en », "
                    "« du ») peut encore sortir.", 14, GREY_NAVY)
        if note.width > 12.9:
            note.scale_to_fit_width(12.9)
        note.move_to([LFT, -3.2, 0], aligned_edge=LEFT)
        self.play(FadeIn(note))
        self.next_slide(notes="Le modèle calcule ses scores comme d'habitude. KGW ajoute un bonus δ = 2 aux logits des "
                              "tokens verts, puis on échantillonne normalement. Ici, « tapis » était favori à 44 % ; "
                              "après le bonus, « lit », vert, passe à 53 % et les verts représentent 73 % de la masse. "
                              "On répète à chaque token avec une nouvelle liste. Résultat : un texte naturel, mais "
                              "avec beaucoup plus de verts que le hasard. Le bonus modifie la distribution du modèle : "
                              "c'est la limite de KGW (distorsion).")
        self.remove(ctr)

    def s15c_kgw_detection(self):
        self.stage("KGW 3/3 : vérifier qu'un texte est tatoué", kicker="Tatouer un LLM · KGW")
        self.add(source(self.KGW_SRC))
        wm = [("Le", 0), ("chat", 1), ("dort", 1), ("paisiblement", 1), ("sur", 0), ("le", 1), ("coussin", 1),
              ("moelleux", 1), ("près", 0), ("de", 1), ("la", 1), ("fenêtre", 1), (",", 0), ("baigné", 1),
              ("par", 1), ("un", 0), ("doux", 1), ("soleil", 1), ("d'hiver", 0), (".", 1)]
        hu = [("Mon", 0), ("chat", 1), ("passe", 0), ("ses", 0), ("journées", 0), ("à", 1), ("dormir", 0), ("sur", 0),
              ("le", 0), ("canapé", 1), (",", 0), ("surtout", 0), ("quand", 1), ("il", 0), ("fait", 0), ("froid", 0),
              ("dehors", 1), ("le", 0), ("matin", 0), (".", 0)]
        pw, ph, top = 6.36, 2.8, 2.1
        panels = []
        for k_, (title, words, acc) in enumerate((("Texte généré avec la clé", wm, True),
                                                  ("Texte écrit par un humain", hu, False))):
            x0 = LFT if k_ == 0 else RGT - pw
            box = panel(pw, ph, LAVANDE if acc else TILE, BRIGHT_PURPLE if acc else None)
            box.move_to([x0, top, 0], aligned_edge=UL)
            tg = tag_soft(title, acc, 14).move_to(box.get_corner(UL) + RIGHT * 0.3 + DOWN * 0.3, aligned_edge=UL)
            tiles = [box_text(w, 14, None, BLANC, RULE, h=0.38) for w, _ in words]
            fl = flow_words(tiles, pw - 0.6, gap=0.07, line=0.46)
            fl.move_to(tg.get_corner(DL) + DOWN * 0.25, aligned_edge=UL)
            panels.append((box, tg, fl, words))
        for box, tg, fl, _ in panels:
            self.play(FadeIn(box), FadeIn(tg), LaggedStart(*[FadeIn(t) for t in fl], lag_ratio=0.03), run_time=0.9)
        q = body("Question : lequel porte le tatouage ? À l'œil nu, impossible de le dire.", 15, GREY_NAVY)
        q.move_to([0, top - ph - 0.3, 0])
        self.play(FadeIn(q))
        self.next_slide()

        # -- le détecteur recalcule la liste de chaque position (clé + token précédent) et colore
        self.play(FadeOut(q), run_time=0.3)
        counters = []
        anims = []
        for k_, (box, tg, fl, words) in enumerate(panels):
            cnt = ValueTracker(0)
            col = BRIGHT_PURPLE if k_ == 0 else TEXT
            ctr = live_text(lambda c=cnt, n_=len(words): f"verts : {int(c.get_value())} / {n_}   (hasard : 5)", 16,
                            col, pos=box.get_corner(DL) + RIGHT * 0.3 + UP * 0.32)
            self.add(ctr)
            counters.append((cnt, ctr))
            scan = key_icon(0.4).move_to(fl[0].get_top() + UP * 0.22)
            self.add(scan)
            n_g = sum(g for _, g in words)
            seq = []
            for t, (_, g) in zip(fl, words):
                seq.append(Succession(scan.animate(run_time=0.06).next_to(t, UP, buff=0.04),
                                      paint(t, bool(g), run_time=0.12)))
            anims.append(Succession(*seq))
            anims.append(cnt.animate(run_time=0.18 * len(words), rate_func=linear).set_value(n_g))
            counters[-1] = (cnt, ctr, scan)
        self.play(*anims, run_time=3.6)
        self.play(*[FadeOut(c[2]) for c in counters], run_time=0.3)
        r1 = rich_line([("14 verts / 20, ", "n"), ("presque trois fois le hasard", "b"), (" : tatoué", "n")], 16,
                       BRIGHT_PURPLE, BRIGHT_PURPLE)
        r2 = rich_line([("5 verts / 20, ", "n"), ("exactement le hasard", "b"), (" : rien d'anormal", "n")], 16,
                       GREY_NAVY, TEXT)
        r1.move_to([LFT + 0.05, top - ph - 0.32, 0], aligned_edge=LEFT)
        r2.move_to([RGT - pw + 0.05, top - ph - 0.32, 0], aligned_edge=LEFT)
        self.play(FadeIn(r1, shift=UP * 0.08), FadeIn(r2, shift=UP * 0.08))
        self.next_slide()

        # -- ce qui renforce ou affaiblit la preuve
        c1 = ccard(RGT - LFT, 1.2, "Plus le texte est long, plus la preuve est forte",
                   "Sur quelques centaines de tokens, l'écart avec le hasard devient impossible à attribuer à la "
                   "chance.", accent=True, tsize=18, size=15)
        c1.move_to([(LFT + RGT) / 2, -2.2, 0])
        self.play(FadeIn(c1, shift=UP * 0.1))
        self.next_slide(notes="Le détecteur n'a besoin que de la clé et du tokenizer. Pour chaque token, il recalcule "
                              "la liste verte à partir du token précédent, et regarde si le token y est. Sur le texte "
                              "tatoué : 14 verts sur 20 alors que le hasard en donne 5. Sur le texte humain : 5 sur 20, "
                              "exactement le hasard. En coulisse, un test statistique mesure cet écart : ici, environ 2 "
                              "chances sur un million que ce soit le hasard. Plus le texte est long, plus la preuve est "
                              "forte.")
        for c in counters:
            self.remove(c[1])

    # ---- 16 -----------------------------------------------------------------------------------------------
    def s16_criteres(self):
        self.stage("Ce qu'on attend d'un bon tatouage de texte", kicker="Tatouer un LLM · Cahier des charges")
        crit = [("Sans distorsion", "La distribution des sorties ne change pas : aucun mot, style ou solution n'est "
                 "favorisé."),
                ("Robuste", "Le signal survit aux coupes, aux retouches, aux mélanges et à la reformulation."),
                ("Rapide", "Latence et mémoire quasi nulles, à la génération comme à la détection."),
                ("Détection autonome", "Détecter avec le texte seul : sans le modèle, la date ni le contexte.")]
        cards = VGroup()
        for i, (t, d) in enumerate(crit, 1):
            cards.add(ccard(3.55, 2.45, t, d, kicker=f"{i:02d}", size=15))
        cards.arrange_in_grid(rows=2, cols=2, buff=(0.27, 0.3)).move_to([LFT, (TOP + BOT) / 2 - 0.05, 0],
                                                                        aligned_edge=LEFT)
        self.play(stagger(list(cards), lag=0.18, run_time=1.6))
        self.next_slide()
        px0 = cards.get_right()[0] + 0.4
        pw = RGT - px0
        pbox = panel(pw, cards.height, LAVANDE, BRIGHT_PURPLE).move_to([px0, cards.get_center()[1], 0],
                                                                       aligned_edge=LEFT)
        ptitle = head("Des critères qui tirent en sens contraire", 20, BRIGHT_PURPLE, width=pw - 0.6)
        ptitle.move_to(pbox.get_corner(UL) + RIGHT * 0.3 + DOWN * 0.4, aligned_edge=LEFT)
        self.play(FadeIn(pbox), FadeIn(ptitle))
        approaches = [("Métadonnées", "retirées en un clic"), ("Listes vert/rouge", "distorsion"),
                      ("Substitution Unicode", "facile à effacer"), ("Analyse stylistique", "peu fiable"),
                      ("Tournament sampling", "coûteux en inférence")]
        rows = VGroup()
        for i, (a, why) in enumerate(approaches):
            y = ptitle.get_bottom()[1] - 0.55 - i * 0.6
            c = cross_red(0.13).move_to([px0 + 0.45, y, 0])
            ta = head(a, 16, TEXT).move_to([px0 + 0.75, y, 0], aligned_edge=LEFT)
            tw = body(why, 15, GREY_NAVY).move_to([px0 + 3.35, y, 0], aligned_edge=LEFT)
            if tw.get_right()[0] > RGT - 0.2:
                tw.scale_to_fit_width(RGT - 0.2 - tw.get_left()[0]).move_to([px0 + 3.35, y, 0], aligned_edge=LEFT)
            rows.add(VGroup(c, ta, tw))
        for r in rows:
            self.play(FadeIn(r[1]), FadeIn(r[2]), GrowFromCenter(r[0]), run_time=0.4)
        piste = VGroup(head("La piste retenue :", 18, TEXT),
                       head("exploiter l'aléa naturel de la génération.", 18, BRIGHT_PURPLE, weight=MEDIUM)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
        if piste.width > pw - 0.6:
            piste.scale_to_fit_width(pw - 0.6)
        piste.move_to(pbox.get_corner(DL) + RIGHT * 0.3 + UP * 0.35, aligned_edge=DL)
        self.play(FadeIn(piste, shift=UP * 0.1))
        self.next_slide(notes="Les quatre critères mis en avant par l'équipe vLLM (blog du 24 septembre 2026). Ils "
                              "s'opposent : un signal fort déforme davantage les sorties. D'où la piste de vLLM : "
                              "utiliser l'aléa de l'échantillonnage lui-même.")

    # ---- 18 -----------------------------------------------------------------------------------------------
    def s18_vllm_schema(self):
        self.stage("Où s'insère le tatouage dans vLLM", kicker="En pratique")
        self.add(source("Source : blog vLLM, 24 sept. 2026"))
        g_specs = [("Requête", "prompt de l'utilisateur", False), ("Modèle", "poids inchangés", False),
                   ("Logits", "score de chaque token", False),
                   ("Sampler vLLM", "Gumbel-max : bruit = PRF(clé, 4 derniers tokens, token)", True),
                   ("Texte tatoué", "lisible, naturel", False)]
        widths = [2.0, 2.0, 2.0, 3.6, 2.0]
        gnodes = [flow_node(w, 1.35, t, d, a, 17, 13) for (t, d, a), w in zip(g_specs, widths)]
        grow_, garr = flow_row(gnodes, gap=0.4)
        grow_.move_to([0, 0.95, 0])
        garr = VGroup(*[Arrow(a.get_right(), b.get_left(), buff=0.04, color=BRIGHT_PURPLE, stroke_width=3,
                              tip_length=0.13) for a, b in zip(gnodes[:-1], gnodes[1:])])
        glab = tag_soft("Génération · serveur vLLM", True, 13).move_to([LFT, TOP - 0.1, 0], aligned_edge=UL)
        self.play(FadeIn(glab))

        # -- 1) propagation dans le réseau : le contexte traverse les couches jusqu'aux logits
        cy = -0.75
        prompt = VGroup(panel(2.2, 1.1, TILE), VGroup(head("Contexte", 16), para("« Le chat dort sur le… »", 13, 1.9)
                                                      ).arrange(DOWN, buff=0.08))
        prompt[1].move_to(prompt[0])
        prompt.move_to([LFT + 1.1, cy, 0])
        lx, counts, sp = [-3.85, -2.7, -1.55, -0.4], [4, 5, 5, 5], 0.55
        layers = []
        for x, n in zip(lx, counts):
            layers.append(VGroup(*[Circle(radius=0.14, stroke_color=GREY_TEXT, stroke_width=2, fill_color=BLANC,
                                          fill_opacity=1).move_to([x, cy + (n - 1) / 2 * sp - i * sp, 0])
                                   for i in range(n)]))
        edges = [VGroup(*[Line(u.get_center(), v.get_center(), color=RULE, stroke_width=1.2) for u in A for v in B])
                 for A, B in zip(layers[:-1], layers[1:])]
        net_lab = VGroup(head("Modèle", 17), body("poids inchangés", 12, TEXT_SOFT)).arrange(DOWN, buff=0.04)
        net_lab.move_to([(lx[0] + lx[-1]) / 2, cy + 2 * sp + 0.6, 0])
        out_lab = body("dernière couche", 11, GREY_NAVY).next_to(layers[-1], DOWN, buff=0.15)
        self.play(FadeIn(prompt, shift=RIGHT * 0.1), FadeIn(net_lab),
                  *[Create(e) for e in edges], *[FadeIn(L) for L in layers], run_time=1.0)
        self.bring_to_front(*layers)
        pulses = VGroup(*[Dot(prompt.get_right(), radius=0.06, color=BRIGHT_PURPLE) for _ in layers[0]])
        self.play(*[pd.animate.move_to(n.get_center()) for pd, n in zip(pulses, layers[0])],
                  *[n.animate.set_fill(LAVANDE).set_stroke(BRIGHT_PURPLE) for n in layers[0]], run_time=0.5)
        self.remove(*pulses)
        for k_, E in enumerate(edges):
            self.play(LaggedStart(*[ShowPassingFlash(e.copy().set_stroke(BRIGHT_PURPLE, 2.5), time_width=0.7)
                                    for e in E], lag_ratio=0.01),
                      *[n.animate.set_fill(LAVANDE).set_stroke(BRIGHT_PURPLE) for n in layers[k_ + 1]], run_time=0.55)
        # logits : un score par token du vocabulaire, en sortie de la dernière couche
        toks = ["tapis", "lit", "sol", "canapé", "coussin"]
        logit = [4.0, 3.4, 2.6, 2.2, 1.5]
        noise = [0.3, 1.6, 0.5, 0.9, 0.2]
        bx0, u = 1.3, 0.4
        tl, bars = VGroup(), VGroup()
        for n, t, v in zip(layers[-1], toks, logit):
            y = n.get_center()[1]
            tl.add(body(t, 14, TEXT).move_to([bx0 - 0.15, y, 0], aligned_edge=RIGHT))
            bars.add(Rectangle(width=v * u, height=0.32, fill_color=LAVANDE, fill_opacity=1,
                               stroke_color=BRIGHT_PURPLE, stroke_width=1.2).move_to([bx0, y, 0], aligned_edge=LEFT))
        links = VGroup(*[Line(n.get_right(), t.get_left() + LEFT * 0.08, color=RULE, stroke_width=1.2)
                         for n, t in zip(layers[-1], tl)])
        lg_lab = VGroup(head("Logits", 17), body("un score par token", 12, TEXT_SOFT)).arrange(DOWN, buff=0.04)
        lg_lab.move_to([bx0 + 0.6, net_lab.get_center()[1], 0])
        self.play(FadeIn(out_lab), Create(links), FadeIn(tl), FadeIn(lg_lab),
                  LaggedStart(*[GrowFromEdge(b_, LEFT) for b_ in bars], lag_ratio=0.12), run_time=1.0)
        self.next_slide()

        # -- 2) Gumbel-max : le sampler ajoute à chaque logit un bruit rejouable avec la clé
        kk = key_icon(0.42)
        nz_lab = VGroup(kk, VGroup(head("+ bruit de Gumbel", 15, BRIGHT_PURPLE),
                                   body("= PRF(clé, 4 derniers tokens, token)", 12, GREY_NAVY)
                                   ).arrange(DOWN, aligned_edge=LEFT, buff=0.04)).arrange(RIGHT, buff=0.15)
        nz_lab.move_to([bx0 + 1.2, cy - 2 * sp - 0.62, 0])
        segs = VGroup(*[Rectangle(width=g * u, height=0.32, fill_color=BRIGHT_PURPLE, fill_opacity=1, stroke_width=0
                                  ).move_to(b_.get_right(), aligned_edge=LEFT) for b_, g in zip(bars, noise)])
        self.play(FadeIn(nz_lab, shift=UP * 0.1))
        self.play(LaggedStart(*[GrowFromEdge(sg, LEFT) for sg in segs], lag_ratio=0.12), run_time=1.0)
        self.next_slide()

        # -- 3) argmax : le token au plus grand score est choisi
        win = int(np.argmax([a_ + b_ for a_, b_ in zip(logit, noise)]))
        box = SurroundingRectangle(VGroup(tl[win], bars[win], segs[win]), color=BRIGHT_PURPLE, buff=0.08,
                                   corner_radius=0.08, stroke_width=2.5)
        am = body("argmax", 13, BRIGHT_PURPLE, weight=BOLD).next_to(box, RIGHT, buff=0.12)
        self.play(Create(box), FadeIn(am), tl[win].animate.set_color(BRIGHT_PURPLE))
        outb = VGroup(panel(1.95, 1.1, LAVANDE, BRIGHT_PURPLE), VGroup(head("Texte tatoué", 16),
                      body("« … sur le lit »", 13, BRIGHT_PURPLE)).arrange(DOWN, buff=0.1))
        outb[1].move_to(outb[0])
        outb.move_to([RGT - 0.98, cy, 0])
        flying = tl[win].copy()
        self.play(FadeIn(outb[0]), FadeIn(outb[1][0]))
        self.play(flying.animate.move_to(outb[1][1]).set_opacity(0), FadeIn(outb[1][1]), run_time=0.7)
        self.remove(flying)
        recap = body("Le bruit est pseudo-aléatoire : avec la clé, on peut le recalculer et retrouver ce choix.",
                     14, GREY_NAVY).move_to([0, BOT + 0.25, 0])
        self.play(FadeIn(recap))
        self.next_slide()

        # -- vue d'ensemble : la chaîne de génération, puis la détection
        gen = VGroup(prompt, *layers, *edges, net_lab, out_lab, links, tl, bars, lg_lab, nz_lab, segs, box, am, outb,
                     recap)
        self.play(FadeOut(gen), run_time=0.4)
        grow_.move_to([0, 0.95, 0])
        self.play(LaggedStart(*[FadeIn(n, shift=UP * 0.1) for n in gnodes], lag_ratio=0.12),
                  LaggedStart(*[GrowArrow(a) for a in garr], lag_ratio=0.12), run_time=1.0)

        d_specs = [("Texte suspect", "", False), ("Tokenizer", "texte → tokens", False),
                   ("Scores recalculés", "avec la clé, contexte par contexte", False),
                   ("p-value", "somme ~ loi Gamma", True)]
        dw = [2.4, 2.4, 3.6, 2.4]
        dnodes = [flow_node(w, 1.15, t, d, a, 17, 13) for (t, d, a), w in zip(d_specs, dw)]
        drow, _ = flow_row(dnodes, gap=0.45)
        drow.move_to([0, -1.75, 0]).align_to(grow_, LEFT)
        darr = VGroup(*[Arrow(a.get_right(), b.get_left(), buff=0.04, color=GREY_TEXT, stroke_width=3,
                              tip_length=0.13) for a, b in zip(dnodes[:-1], dnodes[1:])])
        dlab = tag_soft("Détection · hors ligne, sans le modèle", False, 13).next_to(drow, UP, buff=0.2
                                                                                      ).align_to(drow, LEFT)
        k2 = key_icon(0.42).next_to(dnodes[2], UP, buff=0.12).shift(RIGHT * 1.1)
        self.play(FadeIn(dlab), LaggedStart(*[FadeIn(n, shift=UP * 0.1) for n in dnodes], lag_ratio=0.15),
                  LaggedStart(*[GrowArrow(a) for a in darr], lag_ratio=0.15), run_time=1.4)
        self.play(FadeIn(k2, shift=DOWN * 0.1))
        impl = para("Implémentation : GPUWatermarkSampler dans le Model Runner v2, noyau GPU fusionné "
                    "(PRF + Gumbel + argmax), masque par requête pour tatouer ou non.", 14, 12.8, GREY_NAVY)
        impl.move_to([0, -3.05, 0])
        self.play(FadeIn(impl))
        self.next_slide(notes="Ajouter un bruit de Gumbel aux logits puis prendre l'argmax revient exactement à "
                              "échantillonner selon le modèle. vLLM rend ce bruit reproductible avec une fonction "
                              "pseudo-aléatoire indexée par la clé, le contexte et le token. Détection : clé + "
                              "tokenizer. Avec le décodage spéculatif, vLLM utilise deux clés.")

    # ---- détection d'un texte tatoué par Gumbel-max, animée -------------------------------------------------
    def s18b_vllm_detection(self):
        self.stage("Retrouver la signature dans un texte", kicker="En pratique · Détection Gumbel-max")
        self.add(source("Source : blog vLLM, 24 sept. 2026"))
        lab = tag_soft("Détection · hors ligne, sans le modèle", False, 13).move_to([LFT, TOP - 0.1, 0],
                                                                                     aligned_edge=UL)
        self.play(FadeIn(lab))
        rows = [("Texte A", ["Le", "chat", "dort", "sur", "le", "lit", "près", "de", "la", "fenêtre"],
                 [0.97, 0.88, 0.99, 0.93, 0.71, 0.96, 0.90, 0.98, 0.85, 0.95], 1.35, BRIGHT_PURPLE),
                ("Texte B", ["Mon", "chat", "passe", "ses", "journées", "à", "dormir", "sur", "le", "canapé"],
                 [0.31, 0.77, 0.12, 0.55, 0.90, 0.42, 0.08, 0.63, 0.27, 0.49], -0.85, GREY_TEXT)]
        hb = 0.75                                      # hauteur d'une barre r = 1
        # boîte PRF : la seule chose dont le détecteur a besoin, avec la clé
        prf = VGroup(panel(2.5, 1.25, LAVANDE, BRIGHT_PURPLE), VGroup(head("Bruit recalculé", 16),
                     body("PRF(clé, 4 derniers\ntokens, token)", 12, GREY_NAVY)).arrange(DOWN, buff=0.08))
        prf[1].move_to(prf[0])
        prf.move_to([RGT - 1.25, 0.95, 0])
        kk = key_icon(0.45).next_to(prf, UP, buff=0.15)
        self.play(FadeIn(prf, shift=LEFT * 0.1), FadeIn(kk, shift=DOWN * 0.1))

        built = []
        for ri, (name, words, rs, ty, col) in enumerate(rows):
            tg = tag_soft(name, ri == 0, 13).move_to([LFT, ty, 0], aligned_edge=LEFT)
            tiles = VGroup(*[box_text(w, 13, None, BLANC, RULE, h=0.38) for w in words]).arrange(RIGHT, buff=0.08)
            tiles.move_to([LFT + 1.35, ty, 0], aligned_edge=LEFT)
            base_y = ty - 1.1
            base = Line([tiles.get_left()[0], base_y, 0], [tiles.get_right()[0], base_y, 0], color=RULE,
                        stroke_width=1.5)
            one = DashedLine([tiles.get_left()[0], base_y + hb, 0], [tiles.get_right()[0], base_y + hb, 0],
                             color=RULE, dash_length=0.06, stroke_width=1)
            rl = body("r = 1", 11, GREY_TEXT).next_to(one, LEFT, buff=0.12)
            self.play(FadeIn(tg), LaggedStart(*[FadeIn(t) for t in tiles], lag_ratio=0.04), Create(base),
                      Create(one), FadeIn(rl), run_time=0.8)
            bars = VGroup()
            win = None
            for i, (t, r) in enumerate(zip(tiles, rs)):
                bar = Rectangle(width=t.width * 0.55, height=max(r * hb, 0.02), fill_color=col, fill_opacity=1,
                                stroke_width=0).move_to([t.get_center()[0], base_y, 0], aligned_edge=DOWN)
                bars.add(bar)
                ctx = VGroup(*tiles[max(0, i - 4):i]) if i else VGroup(t)
                new_win = SurroundingRectangle(ctx, color=BRIGHT_PURPLE, buff=0.05, corner_radius=0.06,
                                               stroke_width=2)
                cur = SurroundingRectangle(t, color=col, buff=0.03, corner_radius=0.06, stroke_width=3)
                slow = ri == 0 and i in (4, 5)
                rt = 0.5 if slow else 0.14
                if win is None:
                    win = new_win
                    self.play(Create(win), Create(cur), run_time=0.3)
                else:
                    self.play(Transform(win, new_win), FadeIn(cur), run_time=rt)
                if slow:
                    pulse = Dot(win.get_top(), radius=0.07, color=BRIGHT_PURPLE)
                    self.play(pulse.animate.move_to(prf.get_left()), run_time=0.5)
                    self.play(Indicate(prf[0], color=BRIGHT_PURPLE, scale_factor=1.04), FadeOut(pulse), run_time=0.4)
                    rv = body(f"r = {r:.2f}".replace(".", ","), 12, col, weight=BOLD).next_to(prf, DOWN, buff=0.1)
                    self.play(FadeIn(rv), run_time=0.25)
                    self.play(rv.animate.move_to(bar.get_top() + UP * 0.15).scale(0.85), GrowFromEdge(bar, DOWN),
                              run_time=0.5)
                    self.play(FadeOut(rv), run_time=0.2)
                else:
                    self.play(GrowFromEdge(bar, DOWN), run_time=rt)
                self.remove(cur)
            self.play(FadeOut(win), run_time=0.2)
            built.append((tiles, bars, rs, col, base_y))
            if ri == 0:
                exp = body("Le token écrit est celui qui avait reçu le plus gros bruit : son r recalculé est "
                           "proche de 1.", 14, BRIGHT_PURPLE, weight=MEDIUM).move_to([LFT, -0.1, 0], aligned_edge=LEFT)
                self.play(FadeIn(exp))
                self.next_slide()
                self.play(FadeOut(exp), run_time=0.3)
        exp2 = body("Sans la clé, rien ne lie le texte au bruit : les r tombent au hasard entre 0 et 1.", 14,
                    GREY_NAVY).move_to([LFT, -2.6, 0], aligned_edge=LEFT)
        self.play(FadeIn(exp2))
        self.next_slide()

        # -- le score : chaque r proche de 1 rapporte beaucoup de points ; on additionne
        self.play(FadeOut(prf), FadeOut(kk), FadeOut(exp2), run_time=0.4)
        gb, gu = -2.75, 0.14                           # base des jauges, hauteur par point
        gx = [RGT - 1.85, RGT - 0.6]
        thr_v, rnd_v = 26, 10
        gauges, counters = VGroup(), []
        for (tiles, bars, rs, col, _), x, name in zip(built, gx, ("A", "B")):
            frame = Rectangle(width=0.7, height=30 * gu, stroke_color=RULE, stroke_width=1.5, fill_opacity=0
                              ).move_to([x, gb, 0], aligned_edge=DOWN)
            nm = head(name, 15, col if col != GREY_TEXT else GREY_NAVY).next_to(frame, DOWN, buff=0.08)
            gauges.add(VGroup(frame, nm))
        thr = DashedLine([gx[0] - 0.55, gb + thr_v * gu, 0], [gx[1] + 0.55, gb + thr_v * gu, 0], color=BRIGHT_PURPLE,
                         dash_length=0.08, stroke_width=2.5)
        thr_l = body("seuil", 12, BRIGHT_PURPLE, weight=BOLD).next_to(thr, LEFT, buff=0.1)
        rnd = DashedLine([gx[0] - 0.55, gb + rnd_v * gu, 0], [gx[1] + 0.55, gb + rnd_v * gu, 0], color=GREY_TEXT,
                         dash_length=0.06, stroke_width=1.5)
        rnd_l = body("hasard", 12, GREY_TEXT).next_to(rnd, LEFT, buff=0.1)
        self.play(FadeIn(gauges), Create(thr), FadeIn(thr_l), Create(rnd), FadeIn(rnd_l))
        for (tiles, bars, rs, col, _), x in zip(built, gx):
            y = gb
            segs = []
            for bar, r in zip(bars, rs):
                h = -math.log(1 - r) * gu
                seg = Rectangle(width=0.62, height=h, fill_color=col, fill_opacity=1, stroke_color=BLANC,
                                stroke_width=1.5).move_to([x, y, 0], aligned_edge=DOWN)
                segs.append(seg)
                y += h
            self.play(LaggedStart(*[ReplacementTransform(bar.copy(), sg) for bar, sg in zip(bars, segs)],
                                  lag_ratio=0.15), run_time=1.6)
            counters.append(sum(-math.log(1 - r) for r in rs))
        verdicts = VGroup(
            rich_line([("A : score ", "n"), (f"{counters[0]:.1f}".replace(".", ","), "b"),
                       (" au-dessus du seuil → tatoué", "n")], 16, BRIGHT_PURPLE, BRIGHT_PURPLE),
            rich_line([("B : score ", "n"), (f"{counters[1]:.1f}".replace(".", ","), "b"),
                       (" comme le hasard → rien d'anormal", "n")], 16, GREY_NAVY, TEXT)
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to([LFT, -2.65, 0], aligned_edge=LEFT)
        self.play(FadeIn(verdicts, shift=UP * 0.08))
        self.next_slide(notes="Le détecteur n'a besoin que de la clé et du tokenizer. Pour chaque token, il "
                              "recalcule le bruit que le sampler avait tiré, à partir de la clé et des 4 tokens "
                              "précédents. Sur un texte tatoué, le token écrit est celui qui avait le plus gros "
                              "bruit : r est proche de 1. Sur un texte humain, r est quelconque. Chaque r proche de 1 "
                              "rapporte beaucoup de points ; on additionne et on compare à un seuil.")

    # ---- 20 -----------------------------------------------------------------------------------------------
    def s20_gumbel_detection(self):
        self.stage("Retrouver la signature avec la seule clé", kicker="Gumbel-max trick · 2/2 Détection")
        steps = VGroup(
            numbered(1, "Retokeniser le texte", "Seuls la clé et le tokenizer sont nécessaires.", 6.2, 15),
            numbered(2, "Recalculer r pour chaque token", "Même graine : clé + 4 tokens précédents.", 6.2, 15),
            numbered(3, "Additionner les preuves", "S = Σ −ln(1 − r) : un r proche de 1 pèse lourd.", 6.2, 15),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.38).move_to([LFT, 0.55, 0], aligned_edge=LEFT)
        self.play(FadeIn(steps[0], shift=UP * 0.1))

        # bande de tokens avec leur r (texte tatoué : r élevés)
        ox = 0.9
        words = ["j'ai", "vu", "un", "oiseau", "bleu", "qui", "chantait", "fort"]
        rs = [0.97, 0.88, 0.99, 0.93, 0.71, 0.96, 0.84, 0.98]
        strip = VGroup()
        for w, r in zip(words, rs):
            box = panel(0.66, 2.0, TILE, radius=0.08)
            bar = Rectangle(width=0.42, height=1.45 * r, fill_color=BRIGHT_PURPLE, fill_opacity=1, stroke_width=0)
            bar.move_to(box.get_bottom() + UP * 0.1, aligned_edge=DOWN)
            lab = body(w, 13, TEXT).move_to(box.get_top() + DOWN * 0.2)
            if lab.width > 0.62:
                lab.scale_to_fit_width(0.62)
            strip.add(VGroup(box, bar, lab))
        strip.arrange(RIGHT, buff=0.05).move_to([ox, 1.1, 0], aligned_edge=LEFT)
        self.play(LaggedStart(*[FadeIn(VGroup(s[0], s[2])) for s in strip], lag_ratio=0.05), run_time=0.8)
        self.next_slide()

        self.play(FadeIn(steps[1], shift=UP * 0.1))
        self.play(LaggedStart(*[GrowFromEdge(s[1], DOWN) for s in strip], lag_ratio=0.08), run_time=1.2)
        rlab = body("hauteur = r : presque tous proches de 1", 14, GREY_NAVY).next_to(strip, DOWN, buff=0.12
                                                                                       ).align_to(strip, LEFT)
        self.play(FadeIn(rlab))
        self.next_slide()

        # score qui s'accumule puis densité Gamma(200, 1)
        self.play(FadeIn(steps[2], shift=UP * 0.1))
        S = ValueTracker(0)
        target = sum(-math.log(1 - r) for r in rs)
        spos = rlab.get_corner(DL) + DOWN * 0.42
        stext = live_text(lambda: f"S = {S.get_value():.1f}".replace(".", ",") +
                          f" sur {len(words)} tokens  (≈ {len(words)} sans tatouage)", 17, TEXT, pos=spos)
        self.add(stext)
        self.play(S.animate.set_value(target), LaggedStart(*[Indicate(s[1], color=BRIGHT_PURPLE, scale_factor=1.15)
                                                             for s in strip], lag_ratio=0.08), run_time=1.6)
        self.next_slide()

        # courbe : loi de S sur un texte non tatoué de 200 tokens
        px0, py0, pw, ph = 0.9, -2.45, 5.6, 3.5
        xmin, xmax = 150.0, 340.0

        def to_scene(x, y):
            return np.array([px0 + (x - xmin) / (xmax - xmin) * pw, py0 + y / 0.03 * ph, 0])

        def pdf(x, k=200):
            return math.exp((k - 1) * math.log(x) - x - math.lgamma(k))

        xs = np.linspace(xmin, xmax, 160)
        curve = VMobject(color=TEXT, stroke_width=3).set_points_smoothly([to_scene(x, pdf(x)) for x in xs])
        axis = Line(to_scene(xmin, 0), to_scene(xmax, 0), color=TEXT, stroke_width=1.5)
        cap = body("loi de S pour un texte humain de 200 tokens : Gamma(200, 1)", 13, GREY_NAVY)
        cap.move_to(to_scene(xmin, 0.03) + UP * 0.25, aligned_edge=LEFT)
        thr = 274.56
        reg_pts = [to_scene(thr, 0)] + [to_scene(x, pdf(x)) for x in np.linspace(thr, xmax, 40)] + [to_scene(xmax, 0)]
        region = Polygon(*reg_pts, fill_color=BRIGHT_PURPLE, fill_opacity=0.25, stroke_width=0)
        thr_line = DashedLine(to_scene(thr, 0), to_scene(thr, 0.022), color=BRIGHT_PURPLE, dash_length=0.08)
        thr_lab = body("seuil p < 10⁻⁶", 13, BRIGHT_PURPLE).next_to(thr_line, UP, buff=0.05)
        self.play(FadeOut(stext), FadeOut(rlab), FadeOut(strip), run_time=0.4)
        self.play(Create(axis), FadeIn(cap), Create(curve), run_time=1.2)
        self.play(Create(thr_line), FadeIn(region), FadeIn(thr_lab))
        marks = [(205, "humain", "p = 0,35", GREY_NAVY), (260, "retouché", "p = 5·10⁻⁵", KICKER),
                 (320, "tatoué", "p = 2·10⁻¹³", BRIGHT_PURPLE)]
        for x, who, pv, col in marks:
            d = Dot(to_scene(x, 0), radius=0.08, color=col)
            lab = VGroup(body(who, 13, col, weight=BOLD), body(pv, 12, col)).arrange(DOWN, buff=0.03)
            lab.next_to(d, DOWN, buff=0.1)
            self.play(GrowFromCenter(d), FadeIn(lab, shift=UP * 0.05), run_time=0.5)
        nt = para("Texte non tatoué : chaque terme vaut 1 en moyenne, S suit une loi Gamma(n, 1). On en déduit une "
                  "p-value exacte, avec un seuil fixé à l'avance.", 14, 5.4, GREY_NAVY)
        nt.move_to([LFT, -2.75, 0], aligned_edge=LEFT)
        self.play(FadeIn(nt))
        self.next_slide(notes="La détection ne demande que la clé et le tokenizer. On recalcule pour chaque token le r "
                              "qu'il avait reçu, et on additionne −ln(1 − r). Sur un texte humain, chaque terme suit "
                              "une loi exponentielle de moyenne 1 et la somme une loi Gamma(n, 1). Sur un texte "
                              "tatoué, les r sont proches de 1 et le score s'envole. Les scores sont illustratifs ; "
                              "les p-values correspondent bien à Gamma(200, 1). Nuances : fenêtres répétées ignorées, "
                              "peu de signal sur les textes courts ou peu aléatoires.")

    # ---- 21 -----------------------------------------------------------------------------------------------
    def s21_deployeur(self):
        self.stage("Ce que ça change pour un déployeur", kicker="En pratique")
        items = [(key_icon(0.6), "La clé est l'actif", "Qui détient la clé peut détecter… et forger. Elle se gère "
                  "comme un secret : coffre, rotation, une clé par service ou par client."),
                 (sliders(0.7), "Un réglage du service", "Le même modèle open-weights peut être servi tatoué ou non : "
                  "la conformité dépend de l'hébergement, pas du fichier de poids."),
                 (magnifier(0.7), "Une vérification ouverte", "Clé + tokenizer suffisent : un tiers de confiance peut "
                  "vérifier sans le modèle. Plusieurs clés testées imposent des seuils plus stricts.")]
        cards = VGroup(*[ccard(4.2, 3.6, t, d, extra=None) for _, t, d in items]).arrange(RIGHT, buff=0.27)
        cards.move_to([0, 0.3, 0])
        icons = VGroup()
        for c, (ic, _, _) in zip(cards, items):
            c[1].shift(DOWN * 0.8)
            icons.add(ic.move_to(c[0].get_corner(UL) + RIGHT * 0.7 + DOWN * 0.6))
        self.play(LaggedStart(*[AnimationGroup(FadeIn(c, shift=UP * 0.1), FadeIn(i, scale=0.8))
                                for c, i in zip(cards, icons)], lag_ratio=0.25), run_time=1.6)
        banner = ccard(13.14, 1.0, extra=rich_line([("Compatible avec l'indépendance technologique : ", "b"),
                                                    ("on garde le choix du LLM et de l'hébergeur, le marquage suit le "
                                                     "moteur de service.", "n")], 16, TEXT_SOFT, TEXT), accent=True,
                       pad=0.3)
        if banner[1].width > 12.5:
            banner[1].scale_to_fit_width(12.5)
        banner[1].move_to(banner[0])
        banner.move_to([0, -2.45, 0])
        self.play(FadeIn(banner, shift=UP * 0.1))
        self.next_slide(notes="La question « ce modèle est-il conforme ? » devient « ce service est-il conforme ? ». "
                              "Pour une plateforme qui sert plusieurs LLM open source chez plusieurs hébergeurs, le "
                              "tatouage se configure au niveau de la couche d'inférence, uniformément.")

    # ---- 22 -----------------------------------------------------------------------------------------------
    def s22_limites(self):
        self.stage("Ce que le tatouage ne résout pas", kicker="Limites")
        cols = ["Situation", "Effet", "Parade"]
        rows = [("Paraphrase par un autre LLM, traduction", "Signal fortement affaibli",
                 "Textes longs, détection par fenêtres"),
                ("Textes courts ou contraints (code, réponses factuelles)", "Trop peu d'entropie pour marquer",
                 "Compléter par métadonnées et journalisation"),
                ("Fuite ou vol de la clé", "Effacement ou contrefaçon de la marque", "Clés en coffre, rotation, "
                 "cloisonnement"),
                ("Modèle open-weights servi sans tatouage", "Aucun marquage", "Exigence contractuelle chez l'hébergeur"),
                ("Multiplicité des clés et détecteurs", "Puissance de détection en baisse",
                 "Standards et registres interopérables")]
        widths = [5.0, 3.9, 4.24]
        xs = [LFT + sum(widths[:i]) for i in range(3)]
        y0, rh = 1.8, 0.88
        header = VGroup(*[label(c, 14, GREY_TEXT).move_to([x + 0.15, y0, 0], aligned_edge=LEFT)
                          for c, x in zip(cols, xs)])
        self.play(FadeIn(header), Create(Line([LFT, y0 - 0.3, 0], [RGT, y0 - 0.3, 0], color=BRIGHT_PURPLE,
                                              stroke_width=2)))
        for i, r in enumerate(rows):
            y = y0 - 0.3 - rh * (i + 0.5)
            cells = VGroup(*[(para(c, 16, w - 0.3, TEXT, BOLD) if j == 0 else para(c, 15, w - 0.3, TEXT_SOFT)
                              ).move_to([x + 0.15, y, 0], aligned_edge=LEFT)
                             for j, (c, x, w) in enumerate(zip(r, xs, widths))])
            line = Line([LFT, y - rh / 2, 0], [RGT, y - rh / 2, 0], color=RULE, stroke_width=1)
            self.play(FadeIn(cells, shift=UP * 0.08), Create(line), run_time=0.45)
        self.next_slide(notes="Le tatouage n'est pas une solution miracle, d'où l'approche multicouche du code de "
                              "bonnes pratiques. Plus on teste de clés, plus il faut un seuil strict, et plus la "
                              "détection perd en puissance.")

    # ---- 23 -----------------------------------------------------------------------------------------------
    def s23_retenir(self):
        self.stage("À retenir", kicker="Conclusion")
        pts = ["Depuis le 2 août 2026, l'article 50 impose un marquage lisible par machine : c'est au fournisseur de "
               "marquer.",
               "Un tatouage n'est pas un détecteur de style : il se vérifie avec une clé et une p-value.",
               "Pour le texte, on biaise l'échantillonnage (KGW, SynthID, Gumbel) : efficace sur les textes longs, "
               "fragile face à la paraphrase.",
               "En production, c'est le moteur d'inférence (vLLM) qui tatoue, à combiner avec métadonnées signées et "
               "journalisation."]
        cards = VGroup()
        for i, p_ in enumerate(pts, 1):
            box = panel(6.35, 2.3, LAVANDE if i == 4 else TILE, BRIGHT_PURPLE if i == 4 else None)
            row = VGroup(heading(f"{i:02d}", 44, BRIGHT_PURPLE), para(p_, 18, 4.7, TEXT)).arrange(RIGHT, buff=0.35,
                                                                                                 aligned_edge=UP)
            row.move_to(box).align_to(box, LEFT).shift(RIGHT * 0.35)
            cards.add(VGroup(box, row))
        cards.arrange_in_grid(rows=2, cols=2, buff=(0.42, 0.3)).move_to([0, (TOP + BOT) / 2 - 0.05, 0])
        self.play(stagger(list(cards), lag=0.25, run_time=1.8))
        self.next_slide(notes="Quatre messages à garder. Le dernier est le plus opérationnel : le tatouage est une "
                              "fonctionnalité de la couche de service, qu'on active et qu'on pilote comme le reste de "
                              "l'infrastructure d'inférence.")

    # ---- après la conclusion : les questions qu'on va forcément poser ---------------------------------------
    def s23b_questions_salle(self):
        self.stage("J'ai bien écouté, du coup…", kicker="Conclusion · Et vous ?")
        qs = ["Mais… et s'il n'y a pas d'aléatoire ?\nGenre, j'ai une température à 0 ?",
              "Mais avec le speculative decoding,\ncomment je fais ?"]
        bubbles = []
        for i, q in enumerate(qs):
            txt = heading(q, size=24, color=TEXT if i == 0 else BRIGHT_PURPLE, line_spacing=1.0)
            box = panel(txt.width + 0.9, txt.height + 0.7, TILE if i == 0 else LAVANDE,
                        None if i == 0 else BRIGHT_PURPLE, radius=0.3)
            txt.move_to(box)
            avatar = VGroup(Circle(radius=0.32, fill_color=BLANC, fill_opacity=1,
                                   stroke_color=GREY_TEXT if i == 0 else BRIGHT_PURPLE, stroke_width=2.5),
                            head("?", 24, GREY_NAVY if i == 0 else BRIGHT_PURPLE))
            g = VGroup(box, txt)
            if i == 0:
                g.move_to([LFT + 1.0, 0.85, 0], aligned_edge=LEFT)
                c = box.get_corner(DL)
                pts = [c + RIGHT * 0.45 + UP * 0.05, c + RIGHT * 1.05 + UP * 0.05, c + RIGHT * 0.2 + DOWN * 0.4]
                avatar.move_to(c + LEFT * 0.3 + DOWN * 0.5)
            else:
                g.move_to([RGT - 1.0, -1.4, 0], aligned_edge=RIGHT)
                c = box.get_corner(DR)
                pts = [c + LEFT * 0.45 + UP * 0.05, c + LEFT * 1.05 + UP * 0.05, c + LEFT * 0.2 + DOWN * 0.4]
                avatar.move_to(c + RIGHT * 0.3 + DOWN * 0.5)
            tail = Polygon(*pts, fill_color=TILE if i == 0 else LAVANDE, fill_opacity=1,
                           stroke_color=BRIGHT_PURPLE, stroke_width=0 if i == 0 else 2.2)
            bubbles.append(VGroup(tail, box, txt, avatar))
        for i, b in enumerate(bubbles):
            self.play(FadeIn(b[3], scale=0.8), run_time=0.3)
            self.play(FadeIn(VGroup(b[0], b[1]), shift=UP * 0.1, scale=0.96), run_time=0.4)
            self.play(Write(b[2]), run_time=0.9)
            self.wait(0.2)
            self.next_slide(notes="" if i == 0 else
                            "Deux questions qui reviennent à chaque fois. Température 0 : décodage glouton, il n'y a "
                            "plus d'aléa à remplacer, donc rien à tatouer sans modifier les réponses. Décodage "
                            "spéculatif : le brouillon et la vérification doivent rester cohérents ; vLLM utilise une "
                            "clé pour chacun.")

    # ---- 24 -----------------------------------------------------------------------------------------------
    def s24_synthid(self):
        self.stage("SynthID, la famille de Google DeepMind", kicker="Tatouer un LLM · SynthID")
        self.add(source("Sources : Google AI for Developers, Hugging Face"))
        pills = VGroup(*[tag_soft(t, t.startswith("Texte"), 16) for t in
                         ("Image · Imagen", "Audio · Lyria", "Vidéo · Veo", "Texte · Gemini")]).arrange(RIGHT, buff=0.3)
        pills.move_to([LFT, 1.85, 0], aligned_edge=LEFT)
        self.play(stagger(list(pills), lag=0.15))
        b1 = bullets(["Algorithme : tournament sampling (Dathathri et al., Nature, oct. 2024)",
                      "S'insère comme logits processor, après top-k et top-p",
                      "Open source, intégré à Hugging Face Transformers (v4.46, oct. 2024)",
                      "Détecteur bayésien à trois états : tatoué, non tatoué, incertain"], 5.7, 15)
        b2 = bullets(["Texte entièrement réécrit ou traduit : confiance fortement réduite",
                      "Réponses factuelles, peu de liberté de choix : signal faible",
                      "Ne reconnaît que ses propres clés : pas de détecteur universel"], 5.7, 15)
        c1 = ccard(6.35, 3.9, "SynthID Text", extra=b1, accent=True)
        c2 = ccard(6.35, 3.9, "Limites annoncées par Google", extra=b2)
        VGroup(c1, c2).arrange(RIGHT, buff=0.42).move_to([0, -0.85, 0])
        self.play(FadeIn(c1, shift=UP * 0.1))
        self.play(FadeIn(c2, shift=UP * 0.1))
        self.next_slide(notes="SynthID est une marque ombrelle : une technique par média, déployée sur les modèles "
                              "Google. La version texte a été publiée dans Nature et rendue open source. Google est "
                              "transparent sur les limites : traduction et réécriture complète affaiblissent "
                              "fortement le signal.")

    # ---- 25 -----------------------------------------------------------------------------------------------
    def s25_questions(self):
        self.closing(title="Merci pour votre attention", subtitle="Avez-vous des questions ?",
                     notes="Questions et discussion.")
