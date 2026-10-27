"""Exemple de présentation — rendu :

    manim -ql presentations/example_deck.py ExampleDeck      # aperçu rapide
    manim -qh presentations/example_deck.py ExampleDeck      # haute qualité
    manim-slides ExampleDeck                   # lecture interactive
    manim-slides convert ExampleDeck deck.html # export HTML autonome
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "manim"))  # style Craft AI
from craftai import *  # noqa: F401,F403


class ExampleDeck(CraftSlide):
    deck_title = "Exemple de présentation"

    def construct(self):
        self.cover("Titre de la\nprésentation", "Sous-titre ou nom de l'événement", "Octobre 2026")

        self.section(1, "Identité")

        self.content(
            "Nos valeurs",
            self.bullets(["Éthique & responsable", "Explicable", "Pionnier", "Pédagogie"]),
        )

        stats = VGroup(
            self.stat("1 million", "de modèles IA", "en production, parfaitement scalables"),
            self.stat("+30", "experts & data scientists", "accompagnement 360° de votre projet"),
            self.stat("15", "semaines", "de délai garanti pour un produit clé en main"),
        ).arrange(RIGHT, aligned_edge=UP, buff=1.2)
        self.content("Craft en quelques chiffres", stats)

        self.content(
            "Citation client",
            self.quote("Le plus remarquable est que l'assistant réduit la consommation de nos clients de 5 %",
                       "Prénom Nom", "CDO @ Entreprise"),
        )

        self.content(
            "Composants",
            VGroup(pill("Parlez à un expert"), pill("Découvrir", "soft"), pill("Contact", "outline")
                   ).arrange(RIGHT, buff=0.5),
            VGroup(tag("Banque & Assurance"), tag("Retail"), tag("Éducation")).arrange(RIGHT, buff=0.3),
        )

        self.statement("Une technologie d'IA unique pour répondre à des enjeux concrets.", "Technologie")

        self.cover("Merci", "contact@craft.ai")
