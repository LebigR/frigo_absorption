"""
Couleurs et polices de Streamlit (boutons, champs, onglets, tableaux), en clair et en sombre.
Le site suit le réglage du navigateur de chaque visiteur.

D'habitude, ces réglages sont dans le dossier caché .streamlit. Ils sont ici pour que le site
garde ses couleurs même si ce dossier n'est pas envoyé sur GitHub. Les couleurs des cartes,
des dessins et du mode malvoyant sont dans style.css et malvoyant.css.
"""
import streamlit as st
from streamlit import config

COMMUN = {
    "base": None,                                   # suit le navigateur
    "headingFont": "Bricolage Grotesque, sans-serif",
    "baseFontSize": 16,
    "baseRadius": "0.55rem",
    "headingFontSizes": ["1.85rem", "1.5rem", "1.25rem", "1.1rem", "1.05rem", "1rem"],
    "headingFontWeights": [800, 700, 700, 700, 700, 700],
    "metricValueFontSize": "1.7rem",
    "paddingTop": "1rem",
    "paddingBottom": "3rem",
}
CLAIR = {
    "primaryColor": "#1560bd",
    "backgroundColor": "#f3f7fa",
    "secondaryBackgroundColor": "#ffffff",
    "textColor": "#12263f",
    "borderColor": "#c3d0dc",
    "dataframeHeaderBackgroundColor": "#e9f0f6",
    "dataframeHeaderTextColor": "#12263f",
}
SOMBRE = {
    "primaryColor": "#6aaaf2",
    "backgroundColor": "#0f1a26",
    "secondaryBackgroundColor": "#1d2e40",
    "textColor": "#e9f0f7",
    "borderColor": "#34485d",
    "dataframeHeaderBackgroundColor": "#1d2e40",
    "dataframeHeaderTextColor": "#e9f0f7",
}
REGLAGES = {
    # rien de commun aux deux thèmes pour les couleurs, même si un ancien .streamlit existe
    **{f"theme.{nom}": None for nom in (*CLAIR, "font", "fontFaces")},
    "theme.sidebar.backgroundColor": None, "theme.sidebar.secondaryBackgroundColor": None,
    **{f"theme.{nom}": valeur for nom, valeur in COMMUN.items()},
    **{f"theme.light.{nom}": valeur for nom, valeur in CLAIR.items()},
    **{f"theme.dark.{nom}": valeur for nom, valeur in SOMBRE.items()},
    # barre latérale du mode expert : même fond que les cartes
    "theme.light.sidebar.backgroundColor": "#ffffff",
    "theme.light.sidebar.secondaryBackgroundColor": "#f3f7fa",
    "theme.dark.sidebar.backgroundColor": "#182838",
    "theme.dark.sidebar.secondaryBackgroundColor": "#0f1a26",
    # pas de menu technique (en anglais) ni de statistiques de visite
    "client.toolbarMode": "minimal",
    "browser.gatherUsageStats": False,
}


def appliquer():
    """Installe ces réglages à la première visite après un démarrage du serveur, puis
    relance la page pour que le navigateur les reçoive."""
    try:
        if config.get_option("theme.dark.primaryColor") == SOMBRE["primaryColor"]:
            return
        for nom, valeur in REGLAGES.items():
            config.set_option(nom, valeur)
    except Exception:           # Streamlit trop ancien : on garde ses couleurs par défaut
        return
    st.rerun()
