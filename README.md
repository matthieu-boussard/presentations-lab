# presentations-lab

Présentations Craft AI écrites en code avec [Manim](https://www.manim.community) et
[manim-slides](https://manim-slides.eertmans.be) : chaque présentation est un fichier Python, rendu en vidéo
animée puis jouée slide par slide (ou exportée en HTML).

```
manim/           Style Manim de Craft AI : craftai.py (palette, typos, logo, gabarits de slides, composants) + assets/ (logos)
presentations/   Code des présentations : un fichier .py par présentation, + leurs visuels (presentations/assets/)
renders/         Rendus publiés (vidéo HD + export HTML), suivis avec Git LFS : un sous-dossier par présentation
```

## Prérequis

- Python 3.10+ avec `manim` (testé en 0.21) et `manim-slides` (testé en 5.7) ; `Pillow` est installé avec manim
- `ffmpeg` dans le PATH
- Pas besoin de LaTeX : tout le texte est rendu par Pango
- Polices (facultatif) : le style utilise Space Grotesk (titres) et Inter (textes) et retombe sur Helvetica Neue si elles
  sont absentes ; pour le rendu exact : `brew install --cask font-space-grotesk font-inter`

```bash
pip install manim manim-slides
```

## Générer les slides

Toutes les commandes se lancent **depuis la racine du dépôt**. La syntaxe est
`manim <qualité> presentations/<fichier>.py <NomDeLaClasse>` ; le nom de la classe figure dans le tableau ci-dessous.

| Étape | Commande (exemple avec « Back from ICML ») |
|---|---|
| Aperçu rapide (480p) | `manim -ql presentations/back_from_icml.py BackFromICML` |
| Rendu HD (1080p) | `manim -qh presentations/back_from_icml.py BackFromICML` |
| Jouer la présentation | `manim-slides BackFromICML` |
| Exporter en HTML autonome | `manim-slides convert BackFromICML back_from_icml.html --offline` |

À savoir :

- Il faut **rendre avant** de jouer ou d'exporter : `manim-slides` lit les slides produites par `manim`.
- Dans la présentation, avancer avec la flèche droite ; certaines slides ont plusieurs étapes d'animation (un clic par étape).
- La vidéo complète est dans `media/videos/<fichier>/<qualité>/<NomDeLaClasse>.mp4` (par ex.
  `media/videos/back_from_icml/1080p60/BackFromICML.mp4`).
- L'export HTML crée aussi un dossier `<nom>_assets/` : le garder à côté du fichier `.html`.
- Les rendus de travail (`media/`, `slides/`, `*.html`, `*_assets/`) sont générés à la racine et ignorés par git.

## Rendus publiés (Git LFS)

Les rendus à conserver sont copiés dans `renders/<présentation>/` et suivis avec [Git LFS](https://git-lfs.com)
(`.gitattributes` : `renders/** filter=lfs`). Après un clone : `git lfs install` puis `git lfs pull`.

```bash
mkdir -p renders/back_from_icml
manim -qh presentations/back_from_icml.py BackFromICML
cp media/videos/back_from_icml/1080p60/BackFromICML.mp4 renders/back_from_icml/
manim-slides convert BackFromICML renders/back_from_icml/back_from_icml.html --offline
```

| Présentation | Contenu de `renders/…/` |
|---|---|
| Watermarking | `Watermarking.mp4` (1080p60, ≈ 200 s, vidéo continue) ; `watermarking.html` + `watermarking_assets/` (présentation autonome, 56 étapes) |
| Back from ICML | `BackFromICML.mp4` (1080p60, ≈ 82 s, vidéo continue) ; `back_from_icml.html` + `back_from_icml_assets/` (présentation autonome, à ouvrir dans un navigateur) |

## Présentations

| Fichier | Classe | Slides | Contenu |
|---|---|---|---|
| [`presentations/back_from_icml.py`](presentations/back_from_icml.py) | `BackFromICML` | 15 | « Back from ICML 2026 » : la conférence, les chiffres, les entreprises, les tendances de recherche, les prix, les ateliers, ce que cela nous apporte. Reconstruite à partir du PDF `2026-10-26 Back from ICML.pdf` |
| [`presentations/watermarking.py`](presentations/watermarking.py) | `Watermarking` | 29 | « Watermarking des contenus générés par IA » : stéganographie (lettres Sand/Musset), cryptographie vs stéganographie, points jaunes des imprimantes, chaîne d'un tatouage, AI Act art. 50, types de tatouage, KGW en 3 slides (listes vertes/rouges, génération biaisée, détection et test z), critères, vLLM, Gumbel-max (insertion et détection), limites, SynthID. Animations des concepts techniques |
| [`presentations/example_deck.py`](presentations/example_deck.py) | `ExampleDeck` | 8 | Petit exemple générique pour démarrer (couverture, séparateur, contenu, citation, boutons, affirmation) |

## Créer une présentation

1. Copier `presentations/example_deck.py` vers `presentations/ma_presentation.py` et renommer la classe.
2. Remplir `construct()` avec les gabarits du style (`cover`, `part`, `content`, `case_study`, `closing`, …) et
   `notes="…"` pour les notes orateur.
3. Ajouter une ligne au tableau ci-dessus, puis rendre avec la commande de la section précédente.

Chaque fichier ajoute `../manim` au chemin Python puis fait `from craftai import *`. La liste des gabarits, composants,
couleurs et logos est dans [manim/README.md](manim/README.md).
