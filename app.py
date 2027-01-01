"""
Simulateur — Frigo à absorption (frigo à gaz) couplé à un four solaire.

app.py          assemble la page : écrans, en-tête, mode simple ou expert, onglets
reglages.py     valeurs par défaut, changement de mode, calcul complet
mode_simple.py  l'essentiel, pour tout le monde        mode_expert.py  tous les détails
comprendre.py   pages d'explication                    affichage.py    nombres et dessins
style.css       couleurs et mise en forme              malvoyant.css   mode malvoyant
theme.py        thèmes clair et sombre de Streamlit
model.py        calculs de l'Excel                     soleil.py       soleil, capteur, COP

Lancer en local :  python -m streamlit run app.py
"""
from pathlib import Path

import streamlit as st

import comprendre
import hypotheses
import intro
import mode_expert
import mode_simple
import modelisation
import reglages
import theme
from affichage import barre_outils, html, interrupteur_malvoyant, typo

ICI = Path(__file__).parent
st.set_page_config(page_title="Simulateur frigo à absorption", page_icon="🍺", layout="wide")
theme.appliquer()
# La page est en français : les lecteurs d'écran la lisent avec le bon accent
st.html('<script>document.documentElement.lang = "fr";</script>', unsafe_allow_javascript=True)

reglages.initialiser()
ss = st.session_state
st.html(ICI / "police_titres.css")
st.html(ICI / "style.css")
if ss.malvoyant:
    st.html(ICI / "police_malvoyant.css")
    st.html(ICI / "malvoyant.css")

# --------------------------------------------------------------------------- #
#  Écrans hors simulateur : introduction, système en 3D, hypothèses            #
# --------------------------------------------------------------------------- #
ECRANS = {"intro": intro.afficher, "modele": modelisation.afficher, "hyp": hypotheses.afficher}
ecran = intro.ecran_courant()
if ecran in ECRANS:
    ECRANS[ecran]()
    st.stop()

# --------------------------------------------------------------------------- #
#  Simulateur                                                                  #
# --------------------------------------------------------------------------- #
r = reglages.calculer()
module = mode_expert if ss.expert else mode_simple

st.title(f"{r.B['emoji']} Simulateur — Frigo à absorption + four solaire", anchor=False)
question, modes = st.columns([6, 4], vertical_alignment="center")
with question:
    html(typo('<p class="sous-titre">Combien de temps faut-il pour refroidir une boisson, '
              'seulement avec le soleil ?</p>'))
with modes, barre_outils():
    interrupteur_malvoyant()
    st.toggle("Mode expert", key="expert", on_change=reglages.changer_mode,
              help="Affiche tous les réglages, les équations, les coefficients et les "
                   "vérifications. Les calculs sont les mêmes dans les deux modes.")

if ss.expert:
    mode_expert.barre_laterale()
    html(typo('<p class="seulement-mobile">Les réglages sont dans le panneau de gauche : '
              'ouvre-le avec le bouton » en haut de l\'écran.</p>'))

CONTENU = {reglages.BOISSON: module.onglet_boisson,
           reglages.SOLEIL: mode_expert.onglet_soleil,
           reglages.FRIGO: mode_expert.onglet_frigo,
           reglages.OPTIMISATION: module.onglet_optimisation,
           reglages.CONSTANTES: mode_expert.onglet_constantes,
           reglages.COMPRENDRE: comprendre.onglet}
noms = reglages.ONGLETS[ss.expert]
for nom, onglet in zip(noms, st.tabs(noms, key="onglet", on_change="rerun")):
    if onglet.open:                     # seul l'onglet ouvert est calculé
        with onglet:
            CONTENU[nom](r)

if not ss.expert and ss.onglet != reglages.COMPRENDRE:
    st.space("small")
    gauche, droite = st.columns([5, 2], vertical_alignment="center")
    gauche.markdown(typo("Tu veux voir les équations, les coefficients et tous les réglages ? "
                         "Ils sont dans le mode expert."))
    droite.button("Passer en mode expert", on_click=reglages.ouvrir_mode, args=(True,),
                  width="stretch", icon=":material/science:")
html(f'<p class="pied">{intro.PROJET}<br>Réalisé par {intro.AUTEURS.replace("**", "")}.</p>')
