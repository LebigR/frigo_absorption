"""
Fenêtre « ℹ️ En savoir plus » : la part de l'IA et la part des étudiants.
"""
import streamlit as st

import intro
from affichage import typo

PART_IA = """
### 🤖 La part de l'IA

**Un modèle plus poussé.** Elle nous a permis d'aller plus loin que le calcul à la main :
plusieurs boissons à la fois, canette ou bouteille, recherche du capteur, du volume et du
diamètre optimaux.

**Un site accessible.** Elle a transformé notre tableau de calcul en site web. Tout le monde
peut lancer la simulation, même sans connaître les équations.

**Des équations affinées.** Elle a relu les équations que nous avions posées, les a
corrigées et les a peaufinées.
"""

PART_ETUDIANTS = """
### 🎓 Notre part

**Le modèle.** Nous avons choisi le système à étudier, les phénomènes à garder et ceux à
négliger.

**Les limites de l'étude.** Nous étudions les échanges thermiques, du soleil à la boisson.
L'intérieur du frigo à gaz n'est pas modélisé : il est résumé par son rendement (COP).

**Les hypothèses.** Boisson à température uniforme, rayonnement négligé, écoulement
laminaire… Celles que le simulateur a ajoutées ensuite sont signalées par un ➕ dans l'écran
**📐 Voir les hypothèses**.
"""

NON_SPECIALISTE = """
### Et quelqu'un qui n'a pas étudié la thermique ?

Avec une IA, il pourrait obtenir un simulateur qui ressemble au nôtre. La différence est
ailleurs.

- **Passer au réel.** Nous pouvons construire le système, faire les mesures et comprendre
  pourquoi elles s'écartent du calcul : porte ouverte, eau des tubes qui se réchauffe,
  rayonnement négligé, contact avec une clayette…
- **Simplifier sans se tromper.** Comme nous connaissons le sujet, nous savons limiter le
  modèle : il reste proche de la réalité et demande moins de ressources à l'IA. Par exemple,
  un nombre de Biot inférieur à 0,1 justifie de prendre une seule température dans toute la
  boisson. Une équation suffit alors, là où il faudrait sinon une simulation par éléments
  finis.
"""

POUR_NOUS = """
**Pour nous, l'IA est un technicien intelligent.**

Nous restons les chefs du projet : nous fixons ce qu'il y a à faire, elle nous aide à le
réaliser.
"""

POUR_LUI = """
**Pour un non-spécialiste, l'IA est le chef du projet.**

C'est elle qui décide de tout ce qu'il y a à faire. La personne n'est plus qu'un manager.
"""


@st.dialog("ℹ️ En savoir plus : la part de l'IA dans ce projet", width="large")
def dialog():
    st.markdown(typo(f"Projet réalisé par {intro.AUTEURS}, étudiants en GM4 à l'INSA "
                "Strasbourg (2026-2027)."))
    st.markdown(typo("Ce simulateur a été construit avec l'aide d'une intelligence "
                "artificielle. Voici qui a fait quoi."))
    a, b = st.columns(2, gap="large")
    a.markdown(typo(PART_IA))
    b.markdown(typo(PART_ETUDIANTS))
    st.divider()
    st.markdown(typo(NON_SPECIALISTE))
    a, b = st.columns(2, gap="medium")
    a.success(typo(POUR_NOUS))
    b.warning(typo(POUR_LUI))
