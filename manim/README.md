# Style Manim — Craft AI (style « Présentation Plateforme 2026 »)

Basé sur `Craft.AI _ Présentation Plateforme 2026.pptx` (mise en page, typos, composants) et sur
`CraftAI_BrandBook_update.pdf` (palette, logo). Fonctionne avec [manim-slides](https://manim-slides.eertmans.be) :
chaque appel (`cover`, `part`, `content`, …) = une slide.

Utilisation depuis une présentation (voir `../presentations/example_deck.py`) :

```python
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "manim"))
from craftai import *

class MaPresentation(CraftSlide):
    def construct(self):
        self.cover("Titre", meta="Sous-titre . date")
```

## Gabarits (méthodes de `CraftSlide`)
| Méthode | Slide |
|---|---|
| `cover(titre, client=, client_logo=, meta=, link=)` | Couverture : [logo client × Craft.AI], grand titre violet, ligne de contexte, lien projet |
| `part(n, titre, sous_titre)` | Séparateur « PARTIE 0X. » : pastille, flèche ↖, titre violet |
| `content(titre, *éléments, kicker=, absolute=)` | Slide de contenu : kicker, titre gras, logo en haut à droite |
| `case_study(...)` | Cas client : logo, citation + photo, Entreprise / Besoin / Solution, 3 chiffres |
| `closing(points=[...])` | Fin : panneau violet « Merci », messages avec flèches ↖ |
| `statement(texte)` | Affirmation sur aplat bright purple |

Composants : `tile` (bento, positionné en % de la slide), `feature_cards`, `layer_stack`, `wheel`, `pricing_table`,
`team_member`, `logo_row`, `table`, `bar_chart`, `pill`, `tag`, `badge`, `card`, `highlight`, `portrait`,
`CraftSlide.bullets / stat / quote`. Repère en % : `put(mob, x, y)`, `X(%)`, `Y(%)`, `pt(points)`.

Chaque slide accepte `notes="…"` (mode présentateur de manim-slides).

## Éléments à adapter (les passages surlignés en jaune du .pptx)
Le jaune de la maquette signalait ce qui change à chaque rendez-vous ; il ne fait pas partie de la charte et n'est
jamais utilisé. Ces éléments sont des **paramètres** de `cover` : `title`, `client` / `client_logo`, `meta`
(« CLIENT . Assistant IA . Rendez-vous #1 - date »), `link` (espace projet). Idem pour les fiches équipe
(`team_member`), à renseigner à la main.

## Charte
Bright purple `#4D4DF4` (accent, titres de couverture/séparateurs) · bleu nuit `#00093C` (titres, texte) ·
lavande/tuiles `#F3F3FF` · pile plateforme `#D5D5FF → #B2B2FF → #7979FD → #4D4DF4` · orange `#FFD078`
uniquement en petits détails. Fond clair `#FDFDFD`. Pied de page : « ©Craft AI - Confidentiel » à la verticale.

## Polices
Space Grotesk (titres) et Inter (textes), comme dans le .pptx. Si elles ne sont pas installées, repli automatique
sur Helvetica Neue :
```bash
brew install --cask font-space-grotesk font-inter
```
(forçage : `CRAFT_FONT_HEADING="…" CRAFT_FONT_BODY="…" manim …`)

## Logos
Fichiers officiels extraits du .pptx dans `assets/` : `logo_light.png`, `logo_dark.png`, `logo_vertical.png`,
`icon.png`, `arrow_nw.png`. Un SVG du même nom (`logo_light.svg`…) prend le relais s'il est déposé.

Les présentations qui utilisent ce style sont dans `../presentations/`.
