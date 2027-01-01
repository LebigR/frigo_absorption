"""
Onglet « Comprendre » : ce qu'il faut retenir, les pages qui expliquent le projet et les
mots à connaître. Le même dans les deux modes.
"""
import streamlit as st

import intro
import reglages
import savoir_plus
from affichage import typo

LEXIQUE = [
    ("Absorption", "l'eau absorbe l'ammoniac, comme une éponge. C'est ce qui remplace le "
                   "moteur électrique d'un frigo classique."),
    ("Capteur (ou four solaire)", "une surface qui concentre les rayons du soleil pour "
                                  "chauffer un liquide."),
    ("Watt (W)", "l'unité de puissance. Une ampoule LED consomme environ 10 W."),
    ("COP", "le froid produit pour la chaleur reçue. Avec un COP de 1, 100 W de chaleur "
            "donnent 100 W de froid."),
    ("Rendement du capteur", "la part du soleil qui devient de la chaleur utile. C'est environ "
                             "la moitié par beau temps et un cinquième sous les nuages."),
    ("Enceinte", "l'intérieur du frigo, là où l'on pose les boissons."),
    ("T_tube", "la température de l'eau froide qui circule dans les tubes, contre les parois "
               "du frigo."),
    ("Convection naturelle", "l'air se déplace tout seul, car l'air froid est plus lourd que "
                             "l'air chaud. Ce mouvement est lent : c'est lui qui fixe le temps "
                             "de refroidissement."),
]


def _ligne(cle, titre, texte, bouton, action=None):
    """Une page à ouvrir : son nom, ce qu'on y trouve, et le bouton."""
    with st.container(key=f"ligne_{cle}"):
        gauche, droite = st.columns([5, 2], vertical_alignment="center")
        with gauche:
            st.subheader(titre, anchor=False)
            st.markdown(typo(texte))
        return droite.button(bouton, on_click=action, width="stretch", key=f"ouvrir_{cle}")


def onglet(r):
    st.header("Ce qu'il faut retenir", anchor=False)
    st.markdown(typo("""
- **Oui, le soleil suffit à refroidir des boissons.** Il faut quelques heures par beau temps.
- **C'est l'air du frigo qui limite.** Quand il y a assez de soleil, un capteur plus grand ne
  fait plus gagner de temps.
- **Les nuages ralentissent tout.** Sous un ciel couvert, le même capteur est trop juste. S'il
  fait 30 °C dehors, les boissons n'arrivent même plus à 6 °C.
"""))
    st.space("small")
    st.header("Pour aller plus loin", anchor=False)
    _ligne("presentation", "La présentation",
           "Comment un frigo peut marcher avec le soleil, en dix étapes courtes.",
           "📖 Voir la présentation", intro.ouvrir_presentation)
    _ligne("modele", "Le système en 3D",
           "Une maquette à faire tourner, et le même système en schéma 2D.",
           "🧊 Voir le système", intro.ouvrir_modele)
    _ligne("hypotheses", "Les hypothèses",
           "Tout ce que nous avons supposé pour pouvoir écrire les équations.",
           "📐 Voir les hypothèses", intro.ouvrir_hypotheses)
    if _ligne("ia", "La part de l'IA",
              "Ce que l'intelligence artificielle a fait dans ce projet, et ce que nous avons "
              "fait.", "ℹ️ En savoir plus"):
        savoir_plus.dialog()
    if not st.session_state.expert:
        _ligne("equations", "Les équations et les calculs",
               "Le mode expert montre les équations, les coefficients, les vérifications et "
               "tous les réglages.", "🔬 Passer en mode expert",
               lambda: reglages.ouvrir_mode(True))
    st.space("small")
    st.header("Les mots à connaître", anchor=False)
    st.markdown(typo("\n".join(f"- **{mot}** : {sens}" for mot, sens in LEXIQUE)))
