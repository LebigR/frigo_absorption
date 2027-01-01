"""
Le système complet en 3D (maquette_3d.html) ou en schéma 2D (intro.schema_svg), avec un
sélecteur pour passer de l'un à l'autre.

contenu() est montré à la fin de l'introduction ; afficher() est l'écran ouvert depuis
l'onglet « Comprendre » du simulateur.
"""
from pathlib import Path

import streamlit as st

import intro
from affichage import typo

MAQUETTE = Path(__file__).with_name("maquette_3d.html")
# Textes de la maquette en mode malvoyant
GRANDS_TEXTES = """<style>
body .nom{font-size:21px;padding:5px 14px}
body .nom:not([aria-pressed=true]){color:#000}
body #haut .groupe button{font-size:21px;min-height:54px;color:#000;background:#fff;border:2px solid #000}
body #haut .groupe button[aria-pressed=true]{background:#0b3f87;color:#fff;box-shadow:none}
body #info{width:min(560px,calc(100vw - 32px));border:2px solid #000}
body #info h2{font-size:27px}
body #info p{font-size:22px;color:#000}
body #cle{font-size:20px;background:#fff;border:2px solid #000}
@media(max-width:760px){
body .nom{font-size:17px}body #info h2{font-size:22px}body #info p{font-size:18px}}
</style></head>"""
HAUTEUR = 640
VUE_3D, VUE_2D = "🧊 Maquette 3D", "📐 Schéma 2D"


def contenu():
    st.html("<style>iframe{border-radius:14px}"
            "@media(max-width:640px){iframe{height:72vh!important}}</style>")
    st.session_state["vue_systeme"] = st.session_state.get("vue_systeme", VUE_3D)
    vue = st.segmented_control("Affichage", [VUE_3D, VUE_2D], key="vue_systeme",
                               required=True, label_visibility="collapsed")
    if vue == VUE_3D:
        grand = st.session_state.malvoyant
        page = MAQUETTE.read_text(encoding="utf-8")
        st.iframe(page.replace("</head>", GRANDS_TEXTES, 1) if grand else page,
                  height=HAUTEUR + 160 if grand else HAUTEUR,
                  alt="Maquette 3D interactive du système : four solaire, frigo à gaz, circuit "
                      "d'eau et frigo avec les canettes. Le schéma 2D montre la même chose.")
        st.caption(typo("Le frigo de 95 L, son isolant, le pas des tubes et les canettes sont à "
                   "l'échelle. Le four et le frigo à gaz sont schématiques."))
    else:
        intro.afficher_schema()
        st.caption(typo("Schéma de principe : le frigo à gaz, le circuit d'eau et "
                   "l'enceinte. Chaque organe est expliqué dans la 📖 Présentation."))


def afficher():
    titre, haut = st.columns(2, vertical_alignment="center")
    titre.title("🧊 Le système complet", anchor=False)
    with haut:
        intro.outils()
    contenu()
