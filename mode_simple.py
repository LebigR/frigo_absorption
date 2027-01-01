"""
Mode simple : quelques choix, une réponse, des mots de tous les jours.

Les calculs sont exactement ceux du mode expert (reglages.calculer) ; seule la façon de les
montrer change. Ce qui est technique (équations, coefficients, vérifications, constantes)
est dans mode_expert.py.
"""
import math

import numpy as np
import streamlit as st

import affichage as a
import boissons
import reglages
import soleil

CONTENANTS = {"alu": "Canette", "verre": "Bouteille en verre"}
EN = {"alu": "En canette", "verre": "En bouteille en verre"}


def sujet(r):
    """« Tes 6 canettes de bière » et l'accord du verbe."""
    n = st.session_state.N
    nom = {"alu": "canette", "verre": "bouteille"}[st.session_state.contenant]
    if n == 1:
        return f"Ta {nom} {r.B['de']}", False
    return f"Tes {n} {nom}s {r.B['de']}", True


def degres(T):
    return a.typo(f"{a.court(T)} °C")


def _capteur(surface):
    st.session_state.S_capt = surface


def _temps_vise(heures):
    st.session_state.o_t_vise = heures


# --------------------------------------------------------------------------- #
#  Onglet « Ma boisson »                                                       #
# --------------------------------------------------------------------------- #
def choix():
    with st.container(key="choix"):
        st.pills("Quelle boisson ?", list(boissons.BOISSONS), key="boisson", required=True,
                 format_func=boissons.etiquette, on_change=reglages.choisir_boisson)
        st.pills("Dans quoi ?", list(CONTENANTS), key="contenant", required=True,
                 format_func=CONTENANTS.get)
        st.slider("Combien ?", 1, 48, key="N")
        st.pills(a.typo("Quel temps fait-il ?"), list(soleil.NIVEAUX), key="soleil", required=True,
                 format_func=soleil.NIVEAUX.get)
        with st.expander("Plus de réglages"):
            st.markdown("Température de la boisson")
            c = st.columns(2)
            c[0].number_input("Au départ (°C)", step=1.0, format="%g", key="T0",
                              help="Quand tu la mets dans le frigo.")
            c[1].number_input("Voulue (°C)", step=1.0, format="%g", key="Tf",
                              help="Quand tu veux la boire.")
            st.number_input("Contenance d'une boisson (cL)", min_value=1.0, step=1.0,
                            format="%g", key="V1")
            st.slider("Température dehors", 5.0, 40.0, step=1.0, format="%.0f °C", key="T_amb",
                      help="Plus il fait chaud, plus le frigo doit travailler.")
            st.slider("Taille du frigo", 5.0, 634.0, step=1.0, format="%.0f L", key="V",
                      help="95 L : un petit frigo. 634 L : un grand frigo américain.")
            st.number_input("Surface du capteur solaire (m²)", min_value=0.01, max_value=50.0,
                            step=0.1, format="%g", key="S_capt",
                            help="C'est le four solaire : il concentre les rayons du soleil "
                                 "pour chauffer le frigo. L'onglet Optimisation calcule la "
                                 "surface qu'il te faut.")
            st.button("Revenir aux réglages de départ", on_click=reglages.reinitialiser,
                      type="tertiary", icon=":material/restart_alt:")


def reponse(phrase, fort="", non=False, aussi=""):
    phrase, fort = a.typo(phrase), a.typo(fort)
    a.html(f'<h2 class="reponse{" non" if non else ""}">{phrase}'
           + (f" <strong>{fort}</strong>" if fort else "") + "</h2>"
           + (f'<p class="aussi">{aussi}</p>' if aussi else ""))


def verdict(icone, gras, suite):
    a.html(f'<p class="verdict"><span aria-hidden="true">{icone}</span> '
           f'<b>{a.typo(gras)}</b> {a.typo(suite)}</p>')


def bouton_capteur(r):
    st.button(f"Prendre un capteur de {a.court(r.S_suffit, 2)} m²", on_click=_capteur,
              args=(r.S_suffit,), icon=":material/solar_power:")


def resultat(r):
    ss = st.session_state
    k = ss.contenant
    autre = "verre" if k == "alu" else "alu"
    t, t_plein = float(r.refroid[k]["t"]), r.t_plein[k]
    qui, pluriel = sujet(r)
    trajet = f"de {degres(ss.T0)} à {degres(ss.Tf)}"

    with st.container(key="feuille"):
        if ss.T0 <= ss.Tf:
            reponse(f"{qui} {'sont' if pluriel else 'est'} déjà à la bonne température.")
            verdict("👉", "Choisis une température voulue plus basse",
                    "que la température de départ, dans « Plus de réglages ».")
            return

        if np.isfinite(t):
            reponse(f"{qui} {'passent' if pluriel else 'passe'} {trajet} en", a.duree(t),
                    aussi=f"{EN[autre]}, il faudrait "
                          f"{a.duree(float(r.refroid[autre]['t']))}.")
            a.frise(r.refroid, k, t, ss.Tf)
            retard = t - t_plein
            if r.refroid[k]["t1"] == 0:
                verdict("☀️", "Il y a assez de soleil.",
                        "Avec un capteur plus grand, ça n'irait pas plus vite : c'est l'air du "
                        "frigo, lent à refroidir les boissons, qui fixe la durée.")
            elif retard < 300:
                verdict("🌤️", "Le soleil est un peu juste au démarrage,",
                        f"mais ça change peu : {max(round(retard / 60), 1)} min de plus.")
            else:
                verdict("⛅", f"Le manque de soleil ajoute {a.duree(retard)}.",
                        f"Avec un capteur de {a.court(r.S_suffit, 2)} m² au lieu de "
                        f"{a.court(ss.S_capt, 2)} m², ce serait prêt en {a.duree(t_plein)}.")
                if retard >= 600 and r.S_suffit <= 50:
                    bouton_capteur(r)
            return

        negation = "n'arriveront" if pluriel else "n'arrivera"
        if r.tube["atteignable"]:
            reponse(f"{qui} {negation} pas à {degres(ss.Tf)}.", "Il manque du soleil", non=True)
            a.frise(r.refroid, k)
            T_fin = r.biere["T_eq"]
            if abs(T_fin - ss.T0) < 0.5:          # ni refroidies, ni réchauffées
                pronom, fin = "elles restent" if pluriel else "elle reste", degres(ss.T0)
            else:
                pronom = "elles se stabilisent" if pluriel else "elle se stabilise"
                fin = degres(round(T_fin))
            if r.S_suffit <= 50:
                verdict("☁️", f"Avec ce temps, {pronom} à {fin}.",
                        f"Il faudrait un capteur de {a.court(r.S_suffit, 2)} m² au lieu de "
                        f"{a.court(ss.S_capt, 2)} m², ou un temps plus ensoleillé.")
                bouton_capteur(r)
            else:
                verdict("☁️", f"Avec ce temps, {pronom} à {fin}.",
                        "Même un très grand capteur ne suffirait pas. Choisis un temps plus "
                        "ensoleillé.")
        else:
            reponse(f"{qui} {negation} pas à {degres(ss.Tf)}.", "Trop froid pour ce frigo",
                    non=True)
            verdict("❄️", f"L'air du frigo ne descend pas sous {degres(r.T_eq_min)},",
                    "et une boisson ne peut pas devenir plus froide que lui. Choisis une "
                    f"température voulue d'au moins {math.floor(r.T_eq_min) + 1} °C, dans "
                    "« Plus de réglages ».")


def chaine(r):
    """Du soleil au froid : quatre puissances, de plus en plus petites."""
    cap, besoin = r.capteur, r.tube["besoin_debut"]
    st.header(a.typo("D'où vient ce froid ?"), anchor=False,
              help="Les puissances sont en watts (W). Une ampoule LED consomme environ 10 W.")
    gauche, droite = st.columns([6, 8], gap="large")
    part = 100 * cap["Q_froid"] / cap["P_sol"] if cap["P_sol"] else 0
    if cap["Q_froid"] >= besoin:
        assez = "C'est assez pour tes boissons."
    elif cap["Q_froid"] >= r.tube["besoin_etabli"]:
        assez = "C'est un peu juste au départ, quand les boissons sont encore tièdes."
    else:
        assez = "Ce n'est pas assez pour tes boissons."
    gauche.markdown(a.typo(
        "Le soleil chauffe un capteur (le four solaire). Cette chaleur fait marcher le frigo, "
        f"sans électricité. Pour 100 W de soleil, on obtient **{a.watts(part)} de froid**. Le reste "
        f"repart en chaleur dans l'air. {assez}"))
    with droite:
        a.barres([
            ("☀️", "Le soleil envoie", a.watts(cap["P_sol"]), cap["P_sol"], "soleil", False),
            ("🔥", "Le capteur en garde", a.watts(cap["Q_gen"]), cap["Q_gen"], "chaleur", False),
            ("❄️", "Le frigo en fait du froid", a.watts(cap["Q_froid"]), cap["Q_froid"],
             "froid", False),
            (r.B["emoji"], "Il en faut, au départ", a.watts(besoin), besoin, "besoin", False),
        ], "Puissances, du soleil jusqu'au froid")


def onglet_boisson(r):
    gauche, droite = st.columns([6, 8], gap="large")
    with gauche:
        choix()
    with droite:
        resultat(r)
    st.space("small")
    chaine(r)
    st.space("small")
    with st.expander("Voir la courbe de température"):
        a.graphique(a.fig_boisson(r, technique=False),
                    "Température de la boisson en fonction du temps, en canette et en "
                    "bouteille. Les mêmes valeurs sont écrites dans la frise des heures.")


# --------------------------------------------------------------------------- #
#  Onglet « Optimisation »                                                     #
# --------------------------------------------------------------------------- #
DELAIS = [x / 2 for x in range(2, 49)]              # de 1 h à 24 h, par demi-heure


def onglet_optimisation(r):
    ss = st.session_state
    ss.o_t_vise = min(max(round(ss.o_t_vise * 2) / 2, DELAIS[0]), DELAIS[-1])
    k = ss.contenant
    qui, pluriel = sujet(r)
    gauche, droite = st.columns([6, 8], gap="large")
    with gauche, st.container(key="choix"):
        st.header(a.typo("Quel matériel pour être prêt à l'heure ?"), anchor=False)
        st.markdown(f"{qui}, de {degres(ss.T0)} à {degres(ss.Tf)}, par temps "
                    f"**{soleil.nom(ss.soleil).lower()}**, avec {degres(ss.T_amb)} dehors.")
        st.button("Changer ces choix", on_click=reglages.ouvrir_onglet,
                  args=(reglages.BOISSON,), icon=":material/edit:")
        st.select_slider(f"Dans combien de temps {'les' if pluriel else 'la'} veux-tu ?",
                         DELAIS, key="o_t_vise", format_func=lambda h: a.duree(h * 3600))
        st.markdown(a.typo("Le simulateur cherche trois choses : la plus petite **surface de "
                           "capteur** possible, le **volume du frigo** et le **diamètre des "
                           "tubes** qui vont avec."))

    communs = (ss.Tf, ss.T0, ss.V1, ss.T_amb, ss.T_c, ss.D_tube, r.C.s_tubes)
    opt = soleil.optimiser(ss.N, ss.o_t_vise, *communs, r.capteur["G"], r.C, r.CS,
                           reglages.contraintes())
    o = opt[k]
    delai = a.duree(ss.o_t_vise * 3600)
    with droite, st.container(key="feuille_materiel"):
        if ss.T0 <= ss.Tf:
            reponse(f"{qui} {'sont' if pluriel else 'est'} déjà à la bonne température.")
        elif not np.isfinite(o["t_mini"]):
            reponse(f"Aucun frigo de ce type n'arrive à {degres(ss.Tf)}.",
                    "Trop froid", non=True)
            verdict("❄️", "L'eau qui refroidit le frigo reste à "
                    f"{degres(r.CS.T_tube_min)} au minimum,",
                    "sinon elle risquerait de geler. Choisis une température voulue plus haute.")
        elif not o["faisable"]:
            mini = o["t_mini"] * 3600
            possible = math.ceil(o["t_mini"] * 2 - 1e-9) / 2
            reponse(f"{delai}, c'est trop court.", f"Il faut au moins {a.duree(mini)}", non=True)
            verdict("⏱️", "Même un très grand capteur n'y changerait rien :",
                    "l'air du frigo refroidit lentement les boissons.")
            if possible <= DELAIS[-1]:
                st.button(f"Viser {a.duree(possible * 3600)}", on_click=_temps_vise,
                          args=(possible,), icon=":material/schedule:")
        elif opt["eta"] <= 0:
            reponse("Il n'y a pas assez de soleil.", "Aucun capteur ne suffit", non=True)
            verdict("☁️", "Le capteur perd plus de chaleur qu'il n'en reçoit.",
                    "Choisis un temps plus ensoleillé.")
        else:
            reponse(f"Pour être prêt en {delai}, il te faut :")
            a.echelle(o["S"], o["V_opt"], ss.N, r.biere["geo"]["H"], r.C.D_cont)
            tubes = o["tubes"]["D_opt"]
            verdict("💧", f"Et des tubes de {tubes} mm de diamètre" if tubes else
                    "Aucun diamètre de tube ne convient",
                    "pour faire circuler l'eau froide dans les parois du frigo." if tubes else
                    "avec ces contraintes.")

    if ss.T0 > ss.Tf and o["faisable"]:
        st.space("small")
        st.header(a.typo("Et si la météo change ?"), anchor=False)
        gauche, droite = st.columns([6, 8], gap="large")
        gauche.markdown(a.typo(
            f"Voici la surface de capteur nécessaire pour être prêt en {delai}. Moins il y a "
            f"de soleil, plus il faut grand. En dessous de {a.duree(o['t_mini'] * 3600)}, c'est "
            "impossible, même avec un très grand capteur."))
        surfaces = {c: float(soleil.surface(o["Q"], soleil.irradiance(c, r.CS), ss.T_amb, r.CS))
                    for c in soleil.NIVEAUX}
        with droite:
            a.barres([(soleil.NIVEAUX[c].split(" ", 1)[0], soleil.nom(c)
                       + (" (ton choix)" if c == ss.soleil else ""),
                       f"{a.surface(S)}\u00a0m²" if np.isfinite(S) else "impossible", S,
                       "soleil" if c == ss.soleil else "autre", c == ss.soleil)
                      for c, S in surfaces.items()], "Surface de capteur selon la météo")
