"""
Écran « Modélisation système » : le système complet en 3D (maquette_3d.html) ou en
schéma 2D (intro.schema_svg), avec un sélecteur pour passer de l'un à l'autre.

Affiché après la présentation, et réaffichable avec le bouton « 🧊 Modélisation système ».
"""
from pathlib import Path

import streamlit as st

import intro

MAQUETTE = Path(__file__).with_name("maquette_3d.html")
HAUTEUR = 660
VUE_3D, VUE_2D = "🧊 Maquette 3D", "📐 Schéma 2D"


def _garder_vue():
    """Un nouveau clic sur le choix actif ne doit pas tout désélectionner."""
    ss = st.session_state
    if ss.vue_systeme is None:
        ss.vue_systeme = ss.vue_active
    ss.vue_active = ss.vue_systeme


def _maquette():
    if hasattr(st, "iframe"):
        st.iframe(MAQUETTE, height=HAUTEUR)
    else:                                   # anciennes versions de Streamlit
        import streamlit.components.v1 as components
        components.html(MAQUETTE.read_text(encoding="utf-8"), height=HAUTEUR)


def afficher():
    ss = st.session_state
    direct = ss.get("modele_direct", False)     # ouvert depuis le simulateur
    ss.setdefault("vue_active", VUE_3D)
    ss["vue_systeme"] = ss.get("vue_systeme") or ss.vue_active

    st.markdown("<style>iframe{border-radius:14px}"
                "@media(max-width:640px){iframe{height:72vh!important}}</style>",
                unsafe_allow_html=True)
    haut = st.columns([4, 1])
    haut[0].caption("MODÉLISATION SYSTÈME · du soleil à la boisson fraîche")
    with haut[1]:
        intro.bouton_sortie("Passer ⏭", "modele_skip_top")

    titre, choix = st.columns([3, 1.4], vertical_alignment="center")
    titre.header("🧊 Le système complet")
    choix.segmented_control("Affichage", [VUE_3D, VUE_2D], key="vue_systeme",
                            on_change=_garder_vue, label_visibility="collapsed")

    if ss.vue_active == VUE_3D:
        _maquette()
        st.caption("Le frigo de 95 L, son isolant, le pas des tubes et les canettes sont à "
                   "l'échelle. Le four et le frigo à gaz sont schématiques.")
    else:
        intro.afficher_schema()
        st.caption("Schéma de principe : le frigo à gaz, le circuit d'eau et "
                   "l'enceinte. Chaque organe est expliqué dans la 📖 Présentation.")

    if direct:
        return
    st.info("Les **hypothèses de modélisation** que nous avons faites sont accessibles à tout "
            "moment dans le simulateur, avec le bouton **📐 Voir les hypothèses**.")
    b = st.columns([1, 1.6, 2.4, 1.4])
    b[0].button("◀ Précédent", on_click=intro.retour_presentation, width="stretch")
    with b[1]:                              # dernier écran de l'introduction
        intro.bouton_sortie("Passer ⏭", "modele_fin", derniere=not ss.get("retour_app"))
