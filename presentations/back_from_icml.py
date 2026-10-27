"""« Back from ICML 2026 » — présentation reconstruite UNIQUEMENT à partir de « 2026-10-26 Back from ICML.pdf »
avec le template Craft AI (craftai.py). Textes et chiffres repris tels quels.

    manim -ql presentations/back_from_icml.py BackFromICML          # aperçu (-qh pour la HD)
    manim-slides BackFromICML                         # présentation
    manim-slides convert BackFromICML back_from_icml.html --offline

Les positions sont données en pixels du PDF (1334 x 750) : P(x, y) → coordonnées de la scène.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "manim"))  # style Craft AI
from craftai import *  # noqa: F401,F403

U = 14.2222 / 1334                      # unités de scène par pixel du PDF


def P(x: float, y: float) -> np.ndarray:
    return np.array([-7.1111 + x * U, 4 - y * U, 0.0])


def at(m: Mobject, x: float, y: float, anchor=LEFT) -> Mobject:
    """Place `m` de sorte que son point `anchor` soit en (x, y) pixels."""
    return m.move_to(P(x, y), aligned_edge=anchor)


def px(v: float) -> float:
    return v * U


# styles de texte du PDF (tailles calibrées sur les largeurs du PDF)
def H(text, s, color=TEXT, **kw):
    return heading(text, size=s, color=color, **kw)


def B(text, s, color=GREY_NAVY, **kw):
    return body(text, size=s, color=color, **kw)


def fit_all(mobs, maxw):
    """Réduit TOUS les textes du même facteur (ancrés à gauche) pour que le plus large tienne dans `maxw` pixels."""
    mobs = list(mobs)
    f = min(1.0, px(maxw) / max(m.width for m in mobs))
    if f < 1.0:
        for m in mobs:
            m.scale(f, about_point=m.get_left())
    return mobs


def hline(x1, x2, y, color=RULE, w=1.2):
    return Line(P(x1, y), P(x2, y), color=color, stroke_width=w)


def card_box(x1, y1, x2, y2, fill=TILE, shadow=True, radius=0.13) -> VGroup:
    w, h = px(x2 - x1), px(y2 - y1)
    c = P((x1 + x2) / 2, (y1 + y2) / 2)
    g = VGroup()
    if shadow:
        g.add(RoundedRectangle(width=w, height=h, corner_radius=radius, fill_color="#000000", fill_opacity=0.05,
                               stroke_width=0).move_to(c + DOWN * 0.05))
    g.add(RoundedRectangle(width=w, height=h, corner_radius=radius, fill_color=fill, fill_opacity=1,
                           stroke_width=0).move_to(c))
    return g


def block_arrow(up: bool, color: str, h=0.26) -> Polygon:
    w = h * 0.62
    pts = [[0, h / 2, 0], [w / 2, 0, 0], [w * 0.2, 0, 0], [w * 0.2, -h / 2, 0], [-w * 0.2, -h / 2, 0],
           [-w * 0.2, 0, 0], [-w / 2, 0, 0]]
    m = Polygon(*pts, color=color, fill_color=color, fill_opacity=1, stroke_width=0)
    return m if up else m.rotate(PI)


def stagger(mobs, lag=0.12, shift=UP * 0.12, run_time=None):
    return LaggedStart(*[FadeIn(m, shift=shift) for m in mobs], lag_ratio=lag, run_time=run_time)


class BackFromICML(CraftSlide):
    deck_title = "Back from ICML 2026"
    show_page_numbers = False            # le PDF n'a pas de numérotation

    def title2(self, title: str, kicker: str):
        """Cadre de slide (kicker, titre, logo, pied) ; `\\n` dans le titre = retour à la ligne comme dans le PDF."""
        self.stage(title, kicker=kicker, title_size=pt(27))

    # ======================================================================================================
    def construct(self):
        self.s01_cover()
        self.s02_conference()
        self.s03_timeline()
        self.s04_submissions()
        self.s05_peer_review()
        self.s06_affiliation()
        self.s07_rankings()
        self.s08_sponsors()
        self.s09_bets()
        self.s10_trends()
        self.s11_awards()
        self.s12_workshops()
        self.s13_for_us()
        self.s14_thanks()
        self.s15_sources()

    # 1 ------------------------------------------------------------------------------------------------
    def s01_cover(self):
        meta = rich_line([("ICML 2026", "b"), (" . ", "n"), ("43rd edition", "b"), (" . Seoul . 6–11 July", "n")],
                         size=18, color=TEXT, dark=TEXT)
        meta.set_color(TEXT)
        self.cover("Back from ICML 2026", meta=meta, title_size=pt(52))

    # 2 ------------------------------------------------------------------------------------------------
    def s02_conference(self):
        self.title2("The field’s oldest flagship conference", "The conference")
        lead = VGroup(B("International Conference on Machine Learning.", 18.4, TEXT, weight=BOLD),
                      B("One of AI research’s “big three” with NeurIPS and", 18.4, TEXT),
                      B("ICLR", 18.4, TEXT))
        for i, m in enumerate(lead):
            at(m, 50, 183 + 31.5 * i)
        punch = VGroup(*[B(t, 18.4, BRIGHT_PURPLE, weight=BOLD) for t in (
            "Almost every AI tool you use on a daily basis have",
            "been initially conceptualized in one of those 3",
            "conferences")])
        for i, m in enumerate(punch):
            at(m, 50, 301 + 32 * i)
        cards = []
        data = [("MON 6 JULY", "Expo and tutorials", "Company talks and demos, 10 tutorials"),
                ("TUE 7 – THU 9", "Main conference", "6 keynotes, 168 oral talks, poster halls"),
                ("FRI 10 – SAT 11", "Workshops", "44 focused events, plus 4 affinity workshops")]
        for i, (k, t, d) in enumerate(data):
            y1 = 165 + 148 * i
            cards.append(VGroup(card_box(700, y1, 1285, y1 + 130),
                                at(H(k, 15, BRIGHT_PURPLE), 728, y1 + 31),
                                at(H(t, 20.5, TEXT), 728, y1 + 65),
                                at(B(d, 16.2), 728, y1 + 99)))
        self.play(FadeIn(lead, shift=UP * 0.12), run_time=0.7)
        self.play(FadeIn(punch, shift=UP * 0.12), run_time=0.7)
        self.play(stagger(cards, lag=0.35, shift=LEFT * 0.3, run_time=1.8))
        self.next_slide()

    # 3 ------------------------------------------------------------------------------------------------
    def s03_timeline(self):
        self.title2("Much of today’s AI stack was first a conference\npaper", "The conference")
        COL = {"NeurIPS": "#8080F0", "ICLR": TEXT, "ICML": BRIGHT_PURPLE}

        def marker(conf):
            c = COL[conf]
            if conf == "NeurIPS":
                return Circle(radius=px(8), fill_color=c, fill_opacity=1, stroke_width=0)
            if conf == "ICLR":
                return Square(px(14), fill_color=c, fill_opacity=1, stroke_width=0).rotate(PI / 4)
            return Square(px(15), fill_color=c, fill_opacity=1, stroke_width=0)

        legend = VGroup()
        for i, conf in enumerate(COL):
            x = [50, 180, 275][i]
            legend.add(at(marker(conf), x + 11, 203, ORIGIN), at(H(conf, 18.5, TEXT), x + 24, 203))
        self.play(FadeIn(legend), run_time=0.6)

        ay = 432
        axis_l = Line(P(88, ay), P(326, ay), color=TEXT, stroke_width=4)
        axis_r = Line(P(376, ay), P(1245, ay), color=TEXT, stroke_width=4)
        brk = at(H("//", 17, TEXT), 351, ay, ORIGIN)
        self.play(Create(axis_l, rate_func=linear, run_time=0.8), FadeIn(brk), run_time=0.8)
        self.play(Create(axis_r, rate_func=linear, run_time=2.6), run_time=2.6)

        # (x de la graduation, [(libellé, conférence)], année, côté, rangées au-dessus: du plus proche au plus loin)
        events = [
            (132, [("AdaBoost", "ICML")], "1996", "up"),
            (291, [("CRFs", "ICML")], "2001", "down"),
            (417, [("AlexNet", "NeurIPS")], "2012", "up"),
            (590, [("VAE", "ICLR"), ("GANs", "NeurIPS")], "2014", "up"),
            (676, [("Adam", "ICLR"), ("VGG", "ICLR"), ("Neural attention", "ICLR"), ("Batch Norm", "ICML"),
                   ("Early diffusion", "ICML")], "", "down"),
            (849, [("Transformer", "NeurIPS")], "2017", "up"),
            (1108, [("GPT-3", "NeurIPS"), ("DDPM", "NeurIPS")], "2020", "down"),
            (1195, [("CLIP", "ICML"), ("ViT", "ICLR")], "2021", "up"),
        ]
        groups = []
        for x, items, year, side in events:
            g = VGroup(Dot(P(x, ay), radius=px(5.5), color=TEXT))
            if year:
                ycen = 408 if side == "up" else 454
                ymark = H(year, 16, TEXT)
                cx = min(max(x, 89 + px(0) + 20), 1225)
                lab = at(ymark, cx, ycen, ORIGIN)
                if year == "1996":
                    lab.move_to(P(89, ycen), aligned_edge=LEFT)
                if year == "2021":
                    lab.move_to(P(1245, ycen), aligned_edge=RIGHT)
                g.add(lab)
            y0 = {"up": 380, "down": 483 if year else 456}[side]
            for r, (name, conf) in enumerate(items):
                yy = y0 - 33 * r if side == "up" else y0 + 32 * r
                mk = marker(conf)
                tx = H(name, 18.5, TEXT)
                blk = VGroup(mk, tx).arrange(RIGHT, buff=px(11))
                cx = min(max(x, 89 + blk.width / U / 2), 1245 - blk.width / U / 2)
                blk.move_to(P(cx, yy))
                g.add(blk)
            groups.append(g)
        self.play(LaggedStart(*[FadeIn(g, shift=UP * 0.1 if g is not None else ORIGIN) for g in groups],
                              lag_ratio=0.6, run_time=5.0))
        self.next_slide()

    # 4 ------------------------------------------------------------------------------------------------
    def s04_submissions(self):
        self.title2("A conference that doubled in one year", "The conference")
        cap = at(B("Main-track submissions per year", 15.5), 50, 172)
        vals = [1.7, 2.5, 3.4, 5.0, 5.5, 5.6, 6.5, 9.5, 12.1, 23.9]
        years = list(range(2017, 2027))
        base, k, bw, pitch = 541, 12.8, 58, 69.55
        axis = Line(P(50, base), P(734, base), color=TEXT, stroke_width=1.5)
        bars, labels, ylabs = [], [], []
        for i, (v, yr) in enumerate(zip(vals, years)):
            x0 = 50 + pitch * i
            h = v * k
            last = yr == 2026
            r = Rectangle(width=px(bw), height=px(h), fill_color=BRIGHT_PURPLE if last else "#C5C5FA",
                          fill_opacity=1, stroke_width=0)
            r.move_to(P(x0 + bw / 2, base - h / 2))
            bars.append(r)
            labels.append(at(H(f"{v}k", 16, BRIGHT_PURPLE if last else GREY_NAVY, weight=BOLD if last else NORMAL),
                             x0 + bw / 2, base - h - 17, ORIGIN))
            ylabs.append(at(H(str(yr), 15, BRIGHT_PURPLE if last else GREY_NAVY, weight=BOLD if last else NORMAL),
                            x0 + bw / 2, 565, ORIGIN))
        self.play(FadeIn(cap), Create(axis), FadeIn(VGroup(*ylabs)), run_time=0.9)
        self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.18, run_time=3.0),
                  LaggedStart(*[FadeIn(l, shift=UP * 0.1) for l in labels], lag_ratio=0.18, run_time=3.0))
        self.play(Indicate(bars[-1], color=BRIGHT_PURPLE, scale_factor=1.04), run_time=0.8)
        self.next_slide()

        stats = [
            (160, "24,661", TEXT, ["papers submitted, by 76,159 authors, read by 17,886", "reviewers"], 203),
            (305, "26.6%", TEXT, ["accepted: 6,552 papers, at the usual rate, so the", "program doubled too"], 350),
            (451, "20,456", BRIGHT_PURPLE, ["people in Seoul on day one, vs 8,000+ in 2025: the", "first sell-out ever"], 495),
        ]
        blocks = []
        for yr, big, col, lines, yb in stats:
            g = VGroup(hline(790, 1284, yr, color=TEXT, w=1.5), at(H(big, 37.8, col), 790, yb))
            for j, ln in enumerate(lines):
                g.add(at(B(ln, 16.5), 790, yb + 43 + 26.5 * j))
            blocks.append(g)
        self.play(stagger(blocks, lag=0.6, shift=LEFT * 0.25, run_time=2.4))
        self.next_slide()

    # 5 ------------------------------------------------------------------------------------------------
    def s05_peer_review(self):
        self.title2("Peer review is impacted by LLMs", "The conference")
        cols = [
            (50, "497", ["papers desk-rejected because their", "authors, as reviewers, fed papers to", "an LLM against the rules"]),
            (477, "1 in 2", ["surveyed reviewers used an LLM;", "22.5% of those under a no-LLM rule", "used one anyway"]),
            (903, "4,500", ["papers got AI feedback before the", "deadline; 31% of authors with", "experiments then ran new ones"]),
        ]
        groups = []
        for x, big, lines in cols:
            g = VGroup(at(H(big, 69, BRIGHT_PURPLE), x, 205))
            for j, ln in enumerate(lines):
                g.add(at(B(ln, 17.7), x, 273 + 29.5 * j))
            groups.append(g)
        self.play(stagger(groups, lag=0.7, shift=UP * 0.2, run_time=2.6))
        banner = VGroup(RoundedRectangle(width=px(1234), height=px(80), corner_radius=0.12, fill_color=BRIGHT_PURPLE,
                                         fill_opacity=1, stroke_width=0).move_to(P(667, 425)))
        msg = rich_line([("How they were caught:", "b"), (" Prompt injection inside the PDFs", "n")], size=18.6,
                        color=BLANC, dark=BLANC)
        msg.set_color(BLANC)
        banner.add(msg.move_to(P(84, 426), aligned_edge=LEFT))
        self.play(GrowFromEdge(banner[0], LEFT), run_time=0.8)
        self.play(FadeIn(banner[1], shift=RIGHT * 0.2), run_time=0.6)
        src = at(B("Sources: ICML blog (March 2026); Kim, Deng et al., ICML 2026 trial and survey, arXiv 2609.19420", 14.5),
                 50, 681)
        self.play(FadeIn(src), run_time=0.6)
        self.next_slide()

    # 6 ------------------------------------------------------------------------------------------------
    def s06_affiliation(self):
        self.title2("Mostly universities; companies co-sign a third", "The conference")
        cap = at(B("Share of ICML 2026 papers by author affiliation", 14.5), 50, 177)
        purple = RoundedRectangle(width=px(656), height=px(72), corner_radius=0.13, fill_color=BRIGHT_PURPLE,
                                  fill_opacity=1, stroke_width=0).move_to(P(50 + 328, 236))
        dark = RoundedRectangle(width=px(51), height=px(72), corner_radius=0.13, fill_color=TEXT, fill_opacity=1,
                                stroke_width=0).move_to(P(972 + 25.5, 236))
        lav = Rectangle(width=px(306), height=px(72), fill_color="#C5C5FA", fill_opacity=1,
                        stroke_width=0).move_to(P(686 + 153, 236))
        l1 = at(H("Academia only · 65.4%", 19.5, BLANC, weight=MEDIUM), 72, 236)
        l2 = at(H("Joint · 31.2%", 19.5, TEXT, weight=MEDIUM), 703, 236)
        l3 = at(H("3.2% industry only", 16.5, TEXT), 1040, 236)
        self.play(FadeIn(cap), run_time=0.5)
        self.play(GrowFromEdge(purple, LEFT), run_time=1.4)
        self.play(FadeIn(l1))
        self.play(FadeIn(dark), GrowFromEdge(lav, LEFT), run_time=1.0)
        self.play(FadeIn(l2), FadeIn(l3))

        def info(x1, x2, title, lines, fill, ink, ink2):
            ttl, txts = H(title, 21, ink), [B(t, 17.7, ink2) for t in lines]
            fit_all([ttl] + txts, x2 - x1 - 50)
            return VGroup(card_box(x1, 317, x2, 495, fill=fill, shadow=(fill == TILE)),
                          at(ttl, x1 + 28, 360), *[at(t, x1 + 28, 400 + 27.5 * j) for j, t in enumerate(txts)])

        cards = [
            info(50, 447, "China leads volume", ["2,446 papers with a first author in", "China, vs 1,675 in the US"],
                 TILE, TEXT, GREY_NAVY),
            info(469, 866, "The US leads distinction", ["172 of 536 spotlights have a US first", "author, vs 154 from China"],
                 BRIGHT_PURPLE, BLANC, BLANC),
            info(887, 1284, "Big labs publish big", ["Tsinghua alone is on 417 papers,", "Google / DeepMind on 277. Full",
                                                      "rankings next."], TILE, TEXT, GREY_NAVY),
        ]
        self.play(stagger(cards, lag=0.5, shift=UP * 0.2, run_time=2.2))
        self.next_slide()

    # 7 ------------------------------------------------------------------------------------------------
    def s07_rankings(self):
        self.title2("China leads on volume, the US on top-rated\npapers", "The conference")
        rows_y = [245 + 31.4 * i for i in range(11)]

        # colonne 1 : pays et régions
        countries = [("China", 46.3, 34.8), ("United States", 38.7, 45.8), ("Hong Kong", 9.4, 6.6),
                     ("United Kingdom", 8.1, 10.1), ("Singapore", 6.7, 6.1), ("Germany", 6.0, 8.2),
                     ("Canada", 5.3, 7.3), ("South Korea", 5.3, 6.1), ("Australia", 3.8, 2.3),
                     ("Switzerland", 3.0, 5.6), ("France", 3.0, 4.2)]
        col1 = VGroup(at(H("COUNTRIES AND REGIONS", 15, BRIGHT_PURPLE), 51, 209),
                      at(B("Papers", 16), 459, 209, RIGHT), at(B("Top*", 16), 548, 209, RIGHT),
                      hline(51, 548, 227))
        bars = []
        names = fit_all([H(c[0], 19, TEXT, weight=NORMAL) for c in countries], 168)
        for (name, share, top), y, nm in zip(countries, rows_y, names):
            us = name == "United States"
            col1.add(at(nm, 51, y))
            b = Rectangle(width=px(share * 3.18), height=px(18), fill_color=BRIGHT_PURPLE, fill_opacity=1, stroke_width=0)
            b.move_to(P(225 + share * 3.18 / 2, y))
            bars.append(b)
            col1.add(b, at(H(f"{share}%", 19, TEXT), 459, y, RIGHT),
                     at(H(f"{top}%", 19, BRIGHT_PURPLE if us else GREY_NAVY, weight=BOLD if us else NORMAL), 548, y, RIGHT))

        # colonne 2 : organisations
        orgs = [("Tsinghua", 417), ("Peking", 323), ("Zhejiang", 295), ("Shanghai Jiao Tong", 278),
                ("Google / DeepMind", 277), ("Chinese Acad. Sci.", 259), ("USTC", 217), ("NUS Singapore", 211),
                ("HKUST", 206), ("NTU Singapore", 203)]
        col2 = VGroup(at(H("ALL ORGANIZATIONS", 15, BRIGHT_PURPLE), 599, 209), hline(599, 925, 227))
        for i, ((name, n), y) in enumerate(zip(orgs, rows_y)):
            g = name.startswith("Google")
            col2.add(at(B(str(i + 1), 19, GREY_NAVY), 599, y),
                     at(H(name, 19, BRIGHT_PURPLE if g else TEXT, weight=BOLD if g else NORMAL), 635, y),
                     at(H(str(n), 19, TEXT), 925, y, RIGHT))
        col2.add(at(B("First US university: MIT, #11 (202)", 15.5), 599, 565))

        # colonne 3 : entreprises
        comps = [("1", "Google / DeepMind", 277), ("2", "Alibaba", 172), ("3", "Microsoft", 161), ("4", "ByteDance", 154),
                 ("5", "Meta", 138), ("6", "Huawei", 116), ("6", "Tencent", 116), ("8", "Amazon", 103),
                 ("9", "NVIDIA", 80), ("10", "IBM", 59)]
        col3 = VGroup(at(H("COMPANIES", 15, BRIGHT_PURPLE), 958, 209), hline(958, 1284, 227))
        for (rk, name, n), y in zip(comps, rows_y):
            col3.add(at(B(rk, 19), 958, y), at(H(name, 19, TEXT, weight=NORMAL), 995, y),
                     at(H(str(n), 19, TEXT), 1284, y, RIGHT))
        col3.add(at(B("Papers with at least one author there", 15.5), 958, 565))

        note = VGroup(*[at(B(t, 15.5), 50, 596 + 23 * j) for j, t in enumerate([
            "*Top = share of the 574 oral and spotlight papers. By affiliation",
            "country, not nationality; a paper counts once per country, so",
            "shares sum past 100%."])])
        self.play(FadeIn(VGroup(*[m for m in col1 if m not in bars]), run_time=1.0),
                  LaggedStart(*[GrowFromEdge(b, LEFT) for b in bars], lag_ratio=0.1, run_time=1.6))
        self.play(FadeIn(note), run_time=0.5)
        self.play(FadeIn(col2, shift=UP * 0.1), run_time=1.1)
        self.play(FadeIn(col3, shift=UP * 0.1), run_time=1.1)
        self.next_slide()

    # 8 ------------------------------------------------------------------------------------------------
    def s08_sponsors(self):
        self.title2("73 sponsors (trading aside)", "The companies")
        rows = [
            ("18", "Model builders", ["US 7 (Google, OpenAI, Meta, Microsoft, Amazon, Apple, IBM) · China 8 (Alibaba, ByteDance, Tencent,",
                                      "Huawei…) · Korea 2 · France 1 (Mistral)"]),
            ("15", "Post-training supply chain", ["Expert human data (Scale AI, Turing, Handshake, Toloka); graded RL environments for SWE, ML research,",
                                                  "GPU kernels (Preference Model, hillclimb); evals, curation"]),
            ("10", "Compute and inference", ["GPU neoclouds (Nebius, Together, Runpod, Modal), serving (Baseten, FriendliAI), an LLM-inference ASIC",
                                             "(HyperAccel), compression (Nota AI)"]),
            ("11", "Start-ups past the chatbot", ["Computer-use and research agents (Simular, Quadrillion), search for agents (Exa), world models and",
                                                  "dexterous robots (General Intuition, Humanis, RLWRLD), tabular FMs (Prior Labs), voice and video"]),
            ("5", "Safety and assurance", ["Interpretability as a product (Goodfire), frontier-risk evals (METR), non-agentic overseers (LawZero),",
                                           "runtime guardrails (Tynapse), talent (MATS)"]),
            ("8", "Enterprise adopters", ["Banks and payments (TD Layer 6, Capital One, Stripe, Adyen), commerce (Shopify), clinical notes",
                                          "(Abridge), industrial (Yokogawa), drug design (DESRES)"]),
            ("6", "Public and sovereign labs", ["KAIST, MBZUAI, BAAI, Shanghai AI Lab, Vector Institute, Smart Nation Singapore"]),
        ]
        ys = [178, 236, 294, 352, 410, 468, 520]
        seps = [150, 207, 265, 323, 381, 439, 497, 543]
        cats = fit_all([H(r[1], 19.5, TEXT) for r in rows], 312)
        descs = fit_all([B(ln, 15.2) for r in rows for ln in r[2]], 842)
        di = iter(descs)
        built = []
        for (n, cat, lines), yc, sy, cm in zip(rows, ys, seps, cats):
            g = VGroup(hline(50, 1284, sy), at(H(n, 29, BRIGHT_PURPLE), 50, yc), at(cm, 117, yc))
            for j in range(len(lines)):
                g.add(at(next(di), 439, yc + (j - (len(lines) - 1) / 2) * 22))
            built.append(g)
        built.append(VGroup(hline(50, 1284, seps[-1])))
        self.play(stagger(built, lag=0.35, shift=UP * 0.1, run_time=4.0))
        self.next_slide()

    # 9 ------------------------------------------------------------------------------------------------
    def s09_bets(self):
        self.title2("Their papers reveal each lab’s bets", "The companies")
        data = [("Alibaba + Ant", "203", "GUI agents 5.2× · RLVR 4.4× · reward hacking 3.7× · reward models 3.5×"),
                ("ByteDance", "154", "video generation 5.5× · tool use 4.0× · long context 3.7× · GRPO 3.3×"),
                ("Tencent", "114", "video generation 6.4× · RAG 3.3× · GRPO 3.1× · reasoning 2.7×"),
                ("Huawei", "116", "reasoning 3.1× · diffusion LMs 3.1× · GRPO 3.0× · continual learning 2.4×"),
                ("Google / DeepMind", "263", "self-improvement 3.2× · LLM-as-judge 2.5× · interpretability 2.2×"),
                ("Microsoft", "149", "KV cache 3.4× · coding agents 3.1× · RLVR 3.0× · agents 2.8×"),
                ("Meta", "137", "recommender systems 5.9× · world models 4.6× · scaling laws 4.2×"),
                ("NVIDIA", "78", "diffusion LMs 4.0× · video generation 3.9× · molecules 3.1× · robotics 2.4×"),
                ("Amazon", "102", "multi-agent systems 3.8× · tool use 3.0× · reasoning 2.6×")]
        BORDER = "#C9C9DA"
        head = VGroup(Rectangle(width=px(1234), height=px(40), fill_color=BRIGHT_PURPLE, fill_opacity=1,
                                stroke_width=0).move_to(P(667, 170)),
                      at(H("Company", 18, BLANC), 62, 170), at(H("Papers", 18, BLANC), 358, 170),
                      at(H("Signature topics (lift vs the whole conference)", 18, BLANC), 482, 170))
        rows = []
        for i, (c, n, t) in enumerate(data):
            y = 208 + 39.4 * i
            fill = Rectangle(width=px(1234), height=px(39.4), fill_color="#EEEFFF" if i % 2 == 0 else BLANC,
                             fill_opacity=1, stroke_color=BORDER, stroke_width=1).move_to(P(667, y))
            rows.append(VGroup(fill, at(B(c, 18.2, TEXT), 62, y), at(B(n, 18.2, TEXT), 358, y), at(B(t, 18.2, TEXT), 482, y)))
        vlines = VGroup(*[Line(P(x, 190), P(x, 543), color=BORDER, stroke_width=1) for x in (347, 470)])
        pattern = rich_line([("Pattern:", "b"), (" Chinese giants over-index on GRPO-style RL; US labs on agents, evals, world models.", "n")],
                            size=18.2, color=TEXT, dark=TEXT)
        pattern.move_to(P(50, 586), aligned_edge=LEFT)
        self.play(FadeIn(head), run_time=0.6)
        self.play(stagger(rows, lag=0.3, shift=UP * 0.08, run_time=3.0), FadeIn(vlines, run_time=3.0))
        self.play(FadeIn(pattern, shift=UP * 0.1), run_time=0.7)
        self.next_slide()

    # 10 -----------------------------------------------------------------------------------------------
    def s10_trends(self):
        self.title2("What rose and what fell, by share of papers", "Trends at concept level")
        rising = [("RLVR or GRPO", "0.03%", "3.6%", "new"), ("Tool use, function calling", "0.3%", "1.6%", "6.0"),
                  ("Diffusion language models", "0.5%", "1.9%", "3.6"), ("LLM agents", "1.8%", "5.5%", "3.0"),
                  ("Computer-use agents", "0.2%", "0.6%", "2.7"), ("Reward hacking", "0.3%", "0.8%", "2.6"),
                  ("Reasoning models, CoT", "1.6%", "4.1%", "2.6"), ("Hallucination", "1.1%", "2.4%", "2.2"),
                  ("KV-cache compression", "0.5%", "1.2%", "2.2"), ("Mixture of experts", "1.3%", "2.3%", "1.9")]
        falling = [("Bandits", "2.3%", "1.1%", "0.49"), ("Differential privacy", "1.6%", "0.8%", "0.50"),
                   ("Recommender systems", "1.7%", "0.9%", "0.52"), ("Synthetic data", "3.2%", "1.7%", "0.54"),
                   ("Graph neural networks", "3.7%", "2.0%", "0.55"), ("Online learning, regret", "3.7%", "2.1%", "0.57"),
                   ("Learning-theory bounds", "3.1%", "1.9%", "0.60"), ("RLHF, DPO", "3.1%", "2.0%", "0.64"),
                   ("Adversarial robustness", "2.2%", "1.4%", "0.66"), ("In-context learning", "1.7%", "1.2%", "0.71")]
        BORDER = "#C9C9DA"

        def table_block(x0, title, up, col, data):
            w = 591
            xr = [x0 + 343, x0 + 425, x0 + 508, x0 + 590]       # bords droits des colonnes de chiffres
            head_lbl = VGroup(block_arrow(up, col).move_to(P(x0 + 8, 160)),
                              at(H(title, 16, col), x0 + 24, 160))
            hd = VGroup(Rectangle(width=px(w), height=px(39.4), fill_color="#E9E9EE", fill_opacity=1, stroke_color=BORDER,
                                  stroke_width=1).move_to(P(x0 + w / 2, 198.5)),
                        at(H("Concept", 17.5, TEXT), x0 + 12, 198),
                        at(H("2025", 17.5, TEXT), xr[0] + 72, 198, RIGHT), at(H("2026", 17.5, TEXT), xr[1] + 72, 198, RIGHT),
                        at(H("×", 17.5, TEXT), xr[2] + 72, 198, RIGHT))
            rows = []
            for i, (c, a, b, m) in enumerate(data):
                y = 237.5 + 39.4 * i
                fill = Rectangle(width=px(w), height=px(39.4), fill_color="#EEEFFF" if i % 2 == 0 else BLANC,
                                 fill_opacity=1, stroke_color=BORDER, stroke_width=1).move_to(P(x0 + w / 2, y))
                rows.append(VGroup(fill, at(B(c, 17.5, TEXT), x0 + 12, y), at(B(a, 17.5, TEXT), xr[0] + 72, y, RIGHT),
                                   at(B(b, 17.5, TEXT), xr[1] + 72, y, RIGHT), at(B(m, 17.5, TEXT), xr[2] + 72, y, RIGHT)))
            vl = VGroup(*[Line(P(x0 + dx, 179), P(x0 + dx, 612), color=BORDER, stroke_width=1) for dx in (343, 425.5, 508.5)])
            return VGroup(head_lbl), hd, rows, vl

        lh, lhd, lrows, lvl = table_block(50, "RISING", True, BRIGHT_PURPLE, rising)
        rh, rhd, rrows, rvl = table_block(692, "FALLING", False, TEXT, falling)
        foot = at(fit_all([B("Share of accepted papers whose title or abstract matches the concept; × computed on unrounded shares; my analysis", 15.2)], 1234)[0],
                  50, 681)
        self.play(FadeIn(lh), FadeIn(lhd), run_time=0.6)
        self.play(stagger(lrows, lag=0.25, shift=UP * 0.06, run_time=2.2), FadeIn(lvl, run_time=2.2))
        self.play(FadeIn(rh), FadeIn(rhd), run_time=0.6)
        self.play(stagger(rrows, lag=0.25, shift=UP * 0.06, run_time=2.2), FadeIn(rvl, run_time=2.2))
        self.play(FadeIn(foot), run_time=0.5)
        self.next_slide()

    # 11 -----------------------------------------------------------------------------------------------
    def s11_awards(self):
        self.title2("ICML 2026 awards", "The research")
        rows = [
            ("OUTSTANDING PAPER", "The Flexibility Trap",
             ["Arbitrary-order decoding lets diffusion LLMs skip high-entropy “forking” tokens, collapsing diversity;",
              "JustGRPO trains on left-to-right rollouts."]),
            ("OUTSTANDING PAPER", "High-accuracy diffusion sampling",
             ["First-order rejection sampling reaches ε error in polylog(1/ε) score evaluations instead of poly(1/ε):",
              "exponentially fewer steps."]),
            ("HONORABLE MENTION", "How much can LMs memorize?",
             ["Separates unintended memorization from generalization via Kolmogorov complexity: GPT-style models",
              "store about 3.6 bits per parameter."]),
            ("HONORABLE MENTION", "The Obfuscation Atlas",
             ["RLVR against linear deception probes can yield obfuscated activations or policies; high KL plus strong",
              "probe penalties keeps models honest."]),
            ("HONORABLE MENTION", "Motion attribution for video",
             ["Scalable per-clip attribution of motion quality; fine-tuning on high-influence clips improves motion with",
              "as little as 10% of the data."]),
            ("POSITION PAPER", "Alignment as a censor’s toolkit",
             ["Alignment and steering methods are dual-use: the same tools that suppress harm can enforce",
              "censorship for any authority."]),
        ]
        seps = [150, 218, 288, 357, 426, 496, 565]
        kicks = fit_all([H(r[0], 15.5, BRIGHT_PURPLE) for r in rows], 400)
        names = fit_all([H(r[1], 19.5, TEXT) for r in rows], 400)
        descs = iter(fit_all([B(ln, 16.2) for r in rows for ln in r[2]], 815))
        built = []
        for i, ((kick, name, lines), kk, nm) in enumerate(zip(rows, kicks, names)):
            top = seps[i]
            g = VGroup(hline(50, 1284, top), at(kk, 50, top + 19), at(nm, 50, top + 47))
            for j in range(len(lines)):
                g.add(at(next(descs), 467, top + 23 + 22 * j))
            built.append(g)
        built.append(VGroup(hline(50, 1284, seps[-1])))
        self.play(stagger(built, lag=0.5, shift=UP * 0.1, run_time=4.0))
        self.next_slide()

    # 12 -----------------------------------------------------------------------------------------------
    def s12_workshops(self):
        self.title2("Agents everywhere, trust as the largest cluster", "The workshops")
        sub = at(fit_all([B("247 proposals (about 150 in 2025), 60+ with “agentic AI” in the title; 43 workshops listed, grouped by theme (my grouping)",
                            16.2)], 1234)[0], 50, 149)
        rows = [("Trust, safety, governance", 9, ["Mechanistic interpretability, memorization, pluralistic alignment, technical AI",
                                                  "governance, culture × AI"]),
                ("Foundations and theory", 8, ["Learning dynamics and scaling, foundations of generative models, low-rank",
                                               "structure, weight symmetries, game theory"]),
                ("Agents", 6, ["Failure modes, agents in the wild (security), uncertainty in agentic systems, coding",
                               "agents, planning"]),
                ("AI for science and math", 6, ["AI scientists, self-evolving math agents, life sciences, biology, physics"]),
                ("Applications, modalities", 5, ["Long-horizon video, audio, law, next-generation wireless, human–AI co-creativity"]),
                ("Structured data, forecasting", 4, ["Graph foundation models, foundation models for tabular data, health records,",
                                                      "forecasting"]),
                ("Efficiency, adaptation", 3, ["Resource-adaptive inference, continual adaptation at scale, efficient multimodal QA"]),
                ("RL, decision-making", 2, ["RL from world feedback, offline-to-online decision-making"])]
        ycs = [204, 260, 315, 362, 401, 448, 495, 534]
        seps = [177, 232, 288, 342, 382, 420, 476, 514, 554]
        names = fit_all([H(r[0], 19.5, BRIGHT_PURPLE if r[0] == "Agents" else TEXT) for r in rows], 285)
        dl = iter(fit_all([B(ln, 15.2) for r in rows for ln in r[2]], 655))
        frame, bars, nums, descs = [], [], [], []
        for (name, n, lines), yc, nm in zip(rows, ycs, names):
            hot = name == "Agents"
            frame.append(at(nm, 50, yc))
            b = Rectangle(width=px(n * 26.3), height=px(20), fill_color=BRIGHT_PURPLE if hot else "#C5C5FA",
                          fill_opacity=1, stroke_width=0).move_to(P(345 + n * 26.3 / 2, yc))
            bars.append(b)
            nums.append(at(H(str(n), 19.5, BRIGHT_PURPLE if hot else TEXT), 345 + n * 26.3 + 9, yc))
            g = VGroup()
            for j in range(len(lines)):
                g.add(at(next(dl), 626, yc + (j - (len(lines) - 1) / 2) * 22))
            descs.append(g)
        rules = VGroup(*[hline(50, 1284, y) for y in seps])
        src = at(B("Source: ICML blog, “Announcing the ICML 2026 Workshops and Affinity Workshops” (April 2026)", 15.2), 50, 681)
        self.play(FadeIn(sub), FadeIn(rules), FadeIn(VGroup(*frame)), run_time=0.9)
        self.play(LaggedStart(*[GrowFromEdge(b, LEFT) for b in bars], lag_ratio=0.15, run_time=2.4),
                  LaggedStart(*[FadeIn(n_) for n_ in nums], lag_ratio=0.15, run_time=2.4))
        self.play(FadeIn(VGroup(*descs), run_time=0.9), FadeIn(src))
        self.play(Indicate(bars[2], color=BRIGHT_PURPLE, scale_factor=1.05), run_time=0.9)
        self.next_slide()

    # 13 -----------------------------------------------------------------------------------------------
    def s13_for_us(self):
        self.title2("Being at ICML is interesting for us", "For us")
        rows = [("1", ["Knowing the ecosystem."]),
                ("2", ["The most influential, industry-shaping papers are published here before they are applied in industry: it is a",
                       "good scientific watch."]),
                ("3", ["Presenting our work and discussing it with experts."]),
                ("4", ["Industry and the best academics are here, people we would never meet at “regular” events. Being here also",
                       "means we can contribute to the discussion on shaping the future of AI."]),
                ("5", ["Getting inspired for new research ideas and collaborations."])]
        ycs = [194, 273, 352, 432, 511]
        seps = [160, 227, 318, 385, 477, 544]
        built = []
        tl = iter(fit_all([B(ln, 19.2, TEXT) for _, ls in rows for ln in ls], 1167))
        for i, ((n, lines), yc) in enumerate(zip(rows, ycs)):
            g = VGroup(hline(50, 1284, seps[i]), at(H(n, 34, BRIGHT_PURPLE), 50, yc))
            for j in range(len(lines)):
                g.add(at(next(tl), 117, yc + (j - (len(lines) - 1) / 2) * 31))
            built.append(g)
        built.append(VGroup(hline(50, 1284, seps[-1])))
        self.play(stagger(built, lag=0.8, shift=RIGHT * 0.2, run_time=4.2))
        self.next_slide()

    # 14 -----------------------------------------------------------------------------------------------
    def s14_thanks(self):
        self._begin()
        lg = logo(width=px(380)).move_to(P(667, 316))
        t = H("Thank you. Questions?", 35, BRIGHT_PURPLE).move_to(P(667, 453))
        self._end([lg, t] + self._footer(), "", 0.8)

    # 15 -----------------------------------------------------------------------------------------------
    def s15_sources(self):
        self.title2("Where the numbers come from", "Sources")
        S = 16.2

        def para(x, y, *lines):
            g = VGroup()
            for j, segs in enumerate(lines):
                g.add(rich_line(segs, size=S).move_to(P(x, y + 24.5 * j), aligned_edge=LEFT))
            return g

        def fit_column(col, maxw):
            f = min(1.0, px(maxw) / max(l.width for para_ in col for l in para_))
            if f < 1.0:
                for para_ in col:
                    for l in para_:
                        l.scale(f, about_point=l.get_left())
            return col

        left = VGroup(
            para(50, 172, [("Official.", "b"), (" ICML 2026 fact sheet", "u"), (" · ", "n"), ("ICML blog", "u"), (": awards, workshops, tutorials,", "n")],
                 [("paper assistant, communications", "n")]),
            para(50, 231, [("ICML 2026 exhibitor list", "u"), (" · ", "n"), ("Expo program", "u"), (" · ", "n"), ("sponsor packages", "u")]),
            para(50, 267, [("ICML 2026 position papers", "u"), (" · ICML on X (@icmlconf), welcome-remarks", "n")], [("statistics", "n")]),
            para(50, 326, [("Kim, Deng et al., “Use and Effects of LLMs in Peer Review”", "u"), (", arXiv", "n")], [("2609.19420", "n")]),
            para(50, 386, [("Earlier submission counts: ", "n"), ("myhuiban", "u"), (" and Wikipedia", "n")]),
        )
        right = VGroup(
            para(692, 172, [("Analyses and recaps.", "b"), (" MTRI, “Who really wrote ICML 2026?”", "u"), (" · ", "n"), ("IMC", "u")],
                 [("Trading, “Reflections on ICML 2026”", "u")]),
            para(692, 231, [("Google at ICML 2026", "u"), (" · ", "n"), ("Semihub ICML 2026 guide", "u"), (" (Korean papers)", "n")]),
            para(692, 267, [("BigGo Finance on Chinese firms at ICML 2026", "u"), (" (press report)", "n")]),
            para(692, 302, [("Paper data.", "b"), (" Paper Copilot paper lists", "u"), (" (ICML 2025–2026: titles, abstracts,", "n")],
                 [("primary areas) · ", "n"), ("ICML 2026 explorer", "u"), (" (official author affiliations)", "n")]),
            para(692, 361, [("Industry surveys.", "b"), (" Dynatrace, Pulse of Agentic AI 2026", "u"), (" · LangChain, State", "n")],
                 [("of Agent Engineering, ", "n"), ("as summarized here", "u")]),
        )
        fit_column(left, 585)
        fit_column(right, 585)
        self.play(stagger(list(left), lag=0.4, shift=UP * 0.08, run_time=2.2))
        self.play(stagger(list(right), lag=0.4, shift=UP * 0.08, run_time=2.2))
        self.next_slide()
