"""
Réglages du simulateur : valeurs par défaut, choix de la boisson, mode simple ou expert,
mode malvoyant, et calcul complet à partir des réglages. Aucune mise en page dans ce fichier.

Chaque réglage est gardé dans st.session_state sous une clé (N, soleil, V…). Le mode
simple et le mode expert lisent et modifient les mêmes clés : les résultats sont donc
identiques d'un mode à l'autre.
"""
from dataclasses import asdict, fields
from types import SimpleNamespace

import numpy as np
import streamlit as st

import boissons
import model as m
import soleil

# --------------------------------------------------------------------------- #
#  Onglets de chaque mode (mêmes noms dans les deux : on garde l'onglet ouvert) #
# --------------------------------------------------------------------------- #
BOISSON = "🍺 Ma boisson"
SOLEIL = "☀️ Soleil"
FRIGO = "❄️ Frigo"
OPTIMISATION = "🎯 Optimisation"
CONSTANTES = "📚 Constantes"
COMPRENDRE = "📖 Comprendre"
ONGLETS = {
    False: (BOISSON, OPTIMISATION, COMPRENDRE),                             # simple
    True: (BOISSON, SOLEIL, FRIGO, OPTIMISATION, CONSTANTES, COMPRENDRE),   # expert
}

# --------------------------------------------------------------------------- #
#  Valeurs par défaut                                                          #
# --------------------------------------------------------------------------- #
ENTREES = {
    "contenant": "alu",
    "soleil": soleil.DEFAUT, "S_capt": soleil.SURFACE_DEFAUT, "T_amb": 20.0,
    "V": 95.0, "T_c": 4.0, "D_tube": 10.0,
    "N": 6, "V1": 33.0, "T0": 13.0, "Tf": 6.0,
    # onglet Optimisation (o_t_vise sert aussi en mode simple)
    "o_N": 6, "o_soleil": soleil.DEFAUT, "o_T_ext": 20.0, "o_t_vise": 5.0, "o_Tf": 6.0,
}
CONTRAINTES = {"k_V_max": 634.0, "k_phi_max": 50.0, "k_dT_eau_max": 1.0,
               "k_dP_max": 10000.0, "k_Re_max": 2300.0}
DEFAUTS = {**ENTREES, **CONTRAINTES,
           **{f"c_{k}": float(v) for k, v in m.constantes_par_defaut().items()},
           **{f"cs_{k}": float(v) for k, v in
              asdict(soleil.ConstantesSolaires()).items()},
           "boisson": boissons.DEFAUT}


def initialiser():
    ss = st.session_state
    for k, v in DEFAUTS.items():
        # réaffectation : garde les réglages quand on change d'écran ou de mode
        ss[k] = ss.get(k, v)
    ss["expert"] = ss.get("expert", st.query_params.get("mode") == "expert")
    ss["malvoyant"] = ss.get("malvoyant", st.query_params.get("affichage") == "malvoyant")
    if ss.get("onglet") in ONGLETS[ss.expert]:
        ss["onglet"] = ss["onglet"]


def reinitialiser():
    for k, v in DEFAUTS.items():
        st.session_state[k] = v


def choisir_boisson():
    """Place les propriétés de la boisson choisie dans les constantes du modèle."""
    ss = st.session_state
    for k, v in boissons.constantes(ss.boisson).items():
        ss[f"c_{k}"] = v


# --------------------------------------------------------------------------- #
#  Mode simple ou expert                                                       #
# --------------------------------------------------------------------------- #
def changer_mode():
    """Appelé par l'interrupteur « Mode expert ». Le mode est aussi noté dans l'adresse
    (?mode=expert) : on peut partager un lien qui s'ouvre directement en mode expert."""
    ss = st.session_state
    if ss.expert:
        st.query_params["mode"] = "expert"
        # l'onglet Optimisation du mode expert a ses propres entrées : on part des mêmes choix
        ss.update(o_N=ss.N, o_soleil=ss.soleil, o_T_ext=ss.T_amb, o_Tf=ss.Tf)
    elif "mode" in st.query_params:
        del st.query_params["mode"]
    if ss.get("onglet") in ONGLETS[ss.expert]:
        ss["onglet"] = ss["onglet"]               # on reste sur le même onglet


def ouvrir_mode(expert: bool):
    st.session_state["expert"] = expert
    changer_mode()


def ouvrir_onglet(nom: str):
    st.session_state["onglet"] = nom


def changer_affichage():
    """Appelé par l'interrupteur « Mode malvoyant ». Noté dans l'adresse lui aussi
    (?affichage=malvoyant) : il reste actif si on recharge la page."""
    if st.session_state.malvoyant:
        st.query_params["affichage"] = "malvoyant"
    elif "affichage" in st.query_params:
        del st.query_params["affichage"]


# --------------------------------------------------------------------------- #
#  Calculs                                                                     #
# --------------------------------------------------------------------------- #
def contraintes() -> m.ContraintesOptim:
    ss = st.session_state
    return m.ContraintesOptim(V_max=ss.k_V_max, phi_max=ss.k_phi_max / 100,
                              dT_eau_max=ss.k_dT_eau_max, dP_max=ss.k_dP_max,
                              Re_max=ss.k_Re_max)


def calcul_complet(cle, C, CS):
    """Soleil → capteur → froid disponible → T_tube → temps, pour un ensoleillement."""
    ss = st.session_state
    cap = soleil.calcul_capteur(soleil.irradiance(cle, CS), ss.S_capt, ss.T_amb, CS)
    tub = soleil.temperature_tube(cap["Q_froid"], ss.V, ss.N, ss.V1, ss.T0, ss.Tf,
                                  ss.T_amb, ss.T_c, ss.D_tube, C.s_tubes, C, CS)
    ref = soleil.refroidissement(cap["Q_froid"], tub, ss.N, ss.T0, ss.Tf, ss.T_amb)
    return cap, tub, ref


def calculer() -> SimpleNamespace:
    """Tous les résultats correspondant aux réglages actuels."""
    ss = st.session_state
    C = m.Constantes(**{f.name: ss[f"c_{f.name}"] for f in fields(m.Constantes)})
    CS = soleil.ConstantesSolaires(
        **{f.name: ss[f"cs_{f.name}"] for f in fields(soleil.ConstantesSolaires)})
    capteur, tube, refroid = calcul_complet(ss.soleil, C, CS)
    frigo = m.calcul_frigo(tube["T_tube"], ss.V, ss.T_amb, ss.T_c, ss.D_tube, C.s_tubes, C)
    biere = m.calcul_biere(ss.N, ss.V1, ss.T0, ss.Tf, ss.V, frigo, C)

    # Ce que donnerait le même frigo avec assez de soleil du début à la fin
    f_plein = m.calcul_frigo(CS.T_tube_min, ss.V, ss.T_amb, ss.T_c, ss.D_tube, C.s_tubes, C)
    b_plein = m.calcul_biere(ss.N, ss.V1, ss.T0, ss.Tf, ss.V, f_plein, C)
    t_plein = {k: b_plein["res"][k]["t"] if isinstance(b_plein["res"][k]["t"], float)
               else np.inf for k in m.CONTENANTS}
    # Surface de capteur qui suffit dès le départ (arrondie aux 0,05 m² supérieurs)
    besoin = max(tube["besoin_debut"], tube["besoin_etabli"])
    S_suffit = float(soleil.surface(besoin, capteur["G"], ss.T_amb, CS))
    if np.isfinite(S_suffit):
        S_suffit = np.ceil(S_suffit * 20 - 1e-9) / 20

    return SimpleNamespace(
        B=boissons.BOISSONS[ss.boisson], C=C, CS=CS,
        capteur=capteur, tube=tube, refroid=refroid, frigo=frigo, biere=biere,
        T_tube=tube["T_tube"], T_tube_debut=float(refroid["alu"]["T_tube"][0]),
        demarrage_lent=tube["regle"] and refroid["alu"]["t1"] > 0,
        t_plein=t_plein, T_eq_min=f_plein["T_eq"], S_suffit=S_suffit)
