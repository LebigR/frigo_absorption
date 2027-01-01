"""
Mode expert : tous les réglages (barre latérale), les équations, les coefficients
d'échange, les vérifications d'hypothèses et les constantes.

Un onglet = une fonction, qui reçoit les résultats de reglages.calculer().
"""
import numpy as np
import plotly.graph_objects as go
import streamlit as st

import boissons
import equations
import model as m
import reglages
import soleil
from affichage import (COUL, GRIS, TIRET, afficher_verifs, court, fig_boisson, fr, graphique,
                       style_fig, surface, tableau, temps_ou_non, temps_txt, typo)


def etiquettes_soleil():
    """« 🌤️ Ensoleillé · 650 W/m² » (valeurs de l'onglet Constantes)."""
    return {cle: f"{texte} · {st.session_state[f'cs_G_{cle}']:.0f} W/m²"
            for cle, texte in soleil.NIVEAUX.items()}


def titre(texte, bouton, cle, ouvrir, *args):
    """Titre de l'onglet, avec le bouton qui ouvre ses équations."""
    t_col, e_col = st.columns([4, 1.4], vertical_alignment="center")
    t_col.header(typo(texte), anchor=False)
    if e_col.button(bouton, key=cle, width="stretch"):
        ouvrir(*args)


def section(texte):
    st.subheader(typo(texte), anchor=False)


# --------------------------------------------------------------------------- #
#  Barre latérale : tous les réglages                                          #
# --------------------------------------------------------------------------- #
def barre_laterale():
    ss = st.session_state
    with st.sidebar:
        st.header("Tous les réglages", anchor=False)
        st.button("Réinitialiser", on_click=reglages.reinitialiser,
                  width="stretch", icon=":material/restart_alt:",
                  help="Remet toutes les valeurs par défaut.")
        st.pills("Boisson à refroidir", list(boissons.BOISSONS),
                 format_func=boissons.etiquette, key="boisson", required=True,
                 on_change=reglages.choisir_boisson,
                 help="Change la masse volumique, la capacité thermique et la "
                      "conductivité de la boisson. Le contenant et le volume restent "
                      "les mêmes.")

        section("☀️ Soleil et capteur")
        st.selectbox("Ensoleillement", list(soleil.NIVEAUX), key="soleil",
                     format_func=etiquettes_soleil().get,
                     help="Rayonnement solaire direct à Strasbourg, en milieu de journée "
                          "(été 2025). Valeurs modifiables dans l'onglet Constantes.")
        st.slider("Température extérieure T_ext", 5.0, 40.0, step=1.0, key="T_amb",
                  format="%.0f °C",
                  help="Air autour du frigo et du capteur. C'est aussi la température de "
                       "l'enceinte au départ.")
        st.number_input("Surface du capteur S (m²)", min_value=0.01, max_value=50.0, step=0.05,
                        key="S_capt", format="%g",
                        help="0,4 m² par défaut : environ 140 W au générateur par temps "
                             "ensoleillé, comme un frigo à gaz de 95 L du commerce (135 W). La "
                             "surface nécessaire pour un temps donné se calcule dans l'onglet "
                             "Optimisation.")

        section("❄️ Enceinte")
        st.slider("Volume intérieur de l'enceinte V", 5.0, 634.0, step=1.0, key="V",
                  format="%.0f L", help="Enceinte cubique d'arête V^(1/3). Rapport : 95 L.")
        st.number_input("Température de fonctionnement du frigo T_c (°C)", step=0.5, key="T_c",
                        format="%g",
                        help="Température de l'**air à l'intérieur du frigo** quand il est prêt "
                             "à l'emploi (4 °C : réglage habituel d'un frigo). Elle sert à "
                             "calculer le temps de mise en froid du frigo vide, dans l'onglet "
                             "Frigo. Elle ne change presque pas le temps de refroidissement des "
                             "boissons.")
        st.number_input("Diamètre des tubes D (mm)", min_value=1.0, step=1.0, key="D_tube",
                        format="%g", help="L'écart entre deux tubes est fixé à 80 mm (onglet Constantes).")

        section(boissons.etiquette(ss.boisson))
        st.slider("Nombre de boissons N", 1, 48, key="N")
        st.number_input("Volume d'une boisson V₁ (cL)", min_value=1.0, step=1.0, key="V1",
                        format="%g")
        st.number_input("Température initiale de la boisson T₀ (°C)", step=0.5, key="T0",
                        format="%g",
                        help="Température de la boisson **quand on la met dans le frigo** "
                             "(13 °C dans le rapport). Plus elle est haute, plus le "
                             "refroidissement est long.")
        st.number_input("Température cible de la boisson T_f (°C)", step=0.5, key="Tf",
                        format="%g",
                        help="Température à laquelle on veut **boire la boisson** (6 °C dans le "
                             "rapport). Le temps affiché est celui qu'il faut pour passer de T₀ "
                             "à T_f. Elle doit rester au-dessus de la température d'équilibre du "
                             "frigo T_eq, sinon la boisson ne l'atteint jamais.")


def manque(r):
    return (f"Pas assez de soleil : le frigo fournit {fr(r.capteur['Q_froid'], 1)} W de froid, il "
            f"en faut {fr(r.tube['besoin_etabli'], 1)} W pour garder l'eau des tubes à "
            f"{fr(r.CS.T_tube_min, 1)} °C. L'eau se stabilise à **T_tube = {fr(r.T_tube, 1)} °C**.")


# --------------------------------------------------------------------------- #
#  Onglet MA BOISSON                                                           #
# --------------------------------------------------------------------------- #
def onglet_boisson(r):
    ss, B, biere, tube, refroid = st.session_state, r.B, r.biere, r.tube, r.refroid
    titre(typo(f"Refroidir {ss.N} × {court(ss.V1)} cL {B['de']} de {court(ss.T0)} °C à "
               f"{court(ss.Tf)} °C"), "🧮 Équations utilisées", "eq_b",
          equations.dialog_boisson, B, r.C)
    if not biere["statut"].startswith("OK"):
        if biere["statut"] == m.DEJA_FROIDE or tube["regle"]:
            st.error(typo(biere["statut"]))
        else:
            st.error(typo(f"{manque(r)} La boisson n'atteindra pas {fr(ss.Tf, 1)} °C."
                     + (" Augmente la surface du capteur ou choisis un meilleur "
                        "ensoleillement." if tube["atteignable"] else "")))
    elif not tube["regle"]:
        st.warning(typo(f"{manque(r)} La cible est atteinte, mais plus lentement."))
    elif r.demarrage_lent:
        st.success(typo(f"{soleil.NIVEAUX[ss.soleil]}, capteur de {fr(ss.S_capt)} m² : il manque du "
                   f"froid au démarrage. L'eau des tubes met "
                   f"{temps_ou_non(refroid['alu']['t1'])} à descendre de "
                   f"{fr(r.T_tube_debut, 1)} °C à {fr(r.T_tube, 1)} °C, ce qui ralentit un peu "
                   "le refroidissement."))
    else:
        st.success(typo(f"{soleil.NIVEAUX[ss.soleil]}, capteur de {fr(ss.S_capt)} m² : il y a assez "
                   f"de froid pour garder l'eau des tubes à {fr(r.T_tube, 1)} °C du début à la "
                   "fin."))

    cols = st.columns(5)
    for i, k in enumerate(m.CONTENANTS):
        res = biere["res"][k]
        cols[i].metric(f"{m.NOMS_CONTENANTS[k]}",
                       temps_ou_non(refroid[k]["t"]) if np.isfinite(refroid[k]["t"])
                       else "Jamais",
                       help="Modèle couplé : N boissons + réchauffement de l'air")
        if isinstance(res["t1"], float):
            cols[i].caption(typo(f"Boisson seule (rapport) : {temps_txt(res['t1'])}"))
    cols[2].metric("Tube froid T_tube", f"{fr(r.T_tube, 1)} °C",
                   help="Résultat, en régime établi : température de l'eau des tubes qui "
                        "équilibre le froid disponible et la chaleur à évacuer "
                        "(onglet Soleil).")
    cols[2].caption(typo(f"Air de l'enceinte : T_eq = {fr(biere['T_eq'], 1)} °C"))
    cols[3].metric("Convection h", fr(biere["conv"]["h"]),
                   help="Coefficient de convection naturelle air / boisson")
    cols[3].caption(typo("W/(m²·K), air / boisson"))
    cols[4].metric("Nombre de Biot", fr(biere["Bi"], 3))
    cols[4].caption(typo(f"✅ Bi < 0,1 : température uniforme {B['dans']}"
                    if biere["Bi"] < 0.1 else "❌ Bi ≥ 0,1 : modèle à revoir"))

    section(f"Température {B['du']} pendant le refroidissement")
    graphique(fig_boisson(r),
              "Température de la boisson en fonction du temps, pour les deux "
                        "contenants, avec la cible et la température d'équilibre.")

    with st.expander("Calculs intermédiaires"):
        g, cv, res = biere["geo"], biere["conv"], biere["res"]
        tableau([
            ["Volume d'une boisson", "V₁", fr(g["V1"] * 1e6, 0), "cm³", "10·V₁ (cL)"],
            ["Hauteur du cylindre", "H", fr(g["H"], 4), "m", "H = 4·V₁/(π·D²)"],
            ["Surface d'échange", "S", fr(g["S"], 4), "m²", "S = 4·V₁/D + π·D²/2"],
            ["Température d'équilibre de l'air", "T_eq", fr(biere["T_eq"]), "°C", "onglet Frigo"],
            ["Conductance de l'enceinte", "G_fr", fr(biere["G"], 3), "W/K", "onglet Frigo"],
            ["Logarithme du rapport des écarts", "ln(…)", fr(cv["ln"], 4), "–", "ln[(T₀−T_ef)/(T_f−T_ef)]"],
            ["Écart moyen logarithmique", "ΔT", fr(cv["dT"], 3), "K", "ΔT = (T₀−T_f)/ln[…]"],
            ["Température de film", "T_film", fr(cv["T_film"], 3), "°C", "T_ef + ΔT/2"],
            ["Coefficient de dilatation", "β", fr(cv["beta"], 5), "1/K", "1/T_film (K)"],
            ["Nombre de Rayleigh", "Ra", fr(cv["Ra"]), "–", "g·β·ΔT·H³/(ν·α)"],
            ["Nombre de Nusselt", "Nu", fr(cv["Nu"], 3), "–", "Churchill et Chu"],
            ["Coefficient de convection", "h", fr(cv["h"], 3), "W/(m²·K)", "Nu·λ_air/H"],
        ], ["Désignation", "Symbole", "Valeur", "Unité", "Formule"])
        tableau([
            ["Capacité boisson + contenant", "C", fr(res["alu"]["C"], 1), fr(res["verre"]["C"], 1), "J/K"],
            ["Constante de temps convective", "τ_conv", fr(res["alu"]["tau_conv"], 0), fr(res["verre"]["tau_conv"], 0), "s"],
            ["Constante de temps de charge", "τ_charge = N·C/G_fr", fr(res["alu"]["tau_charge"], 0), fr(res["verre"]["tau_charge"], 0), "s"],
            ["Constante de temps totale", "τ", fr(res["alu"]["tau"], 0), fr(res["verre"]["tau"], 0), "s"],
            ["Temps si T_tube est tenue dès le départ", "τ·ln(…)", temps_txt(res["alu"]["t"]), temps_txt(res["verre"]["t"]), "h min"],
            ["Temps de refroidissement", "t", temps_ou_non(refroid["alu"]["t"]), temps_ou_non(refroid["verre"]["t"]), "h min"],
        ], ["Désignation", "Symbole", "Canette alu", "Bouteille verre", "Unité"])

    section("Vérification des hypothèses")
    afficher_verifs(biere["verifs"])


# --------------------------------------------------------------------------- #
#  Onglet SOLEIL                                                               #
# --------------------------------------------------------------------------- #
def onglet_soleil(r):
    ss, CS, capteur, tube, refroid = st.session_state, r.CS, r.capteur, r.tube, r.refroid
    titre("Du soleil au froid : température du tube T_tube", "🧮 Équations utilisées", "eq_s",
          equations.dialog_soleil, CS)
    st.caption(typo(f"{etiquettes_soleil()[ss.soleil]} · T_ext = {fr(ss.T_amb, 0)} °C · capteur de "
               f"{fr(ss.S_capt)} m² (réglages de la barre latérale)."))
    if not tube["regle"]:
        st.warning(typo(manque(r)))

    cols = st.columns(3)
    cols[0].metric("Soleil reçu par le capteur", f"{fr(capteur['P_sol'], 0)} W", help="G × S")
    cols[1].metric("Rendement du capteur η", f"{fr(capteur['eta'] * 100, 0)} %",
                   help="η = η₀ − U·(T_e − T_ext)/G")
    cols[2].metric("Chaleur au générateur", f"{fr(capteur['Q_gen'], 0)} W",
                   help="Q_gen = η × G × S")
    cols[2].caption(typo(f"Fluide chaud : {fr(CS.T_e, 0)} → {fr(capteur['T_s'], 0)} °C"))
    cols = st.columns(3)
    cols[0].metric("Froid disponible", f"{fr(capteur['Q_froid'], 1)} W",
                   help=f"Q_froid = COP × Q_gen, avec COP = {fr(CS.COP)}")
    cols[1].metric("Froid nécessaire au démarrage", f"{fr(tube['besoin_debut'], 1)} W",
                   help=f"Pour garder l'eau des tubes à {fr(CS.T_tube_min, 1)} °C avec les "
                        "boissons encore tièdes : boissons, porte et isolant.")
    cols[1].caption(typo(f"puis {fr(tube['besoin_etabli'], 1)} W une fois les boissons froides"))
    cols[2].metric("Tube froid T_tube", f"{fr(r.T_tube, 1)} °C",
                   help=f"Le frigo ne descend pas sous {fr(CS.T_tube_min, 1)} °C (l'eau "
                        "risquerait de geler). S'il manque du froid, T_tube remonte.")
    cols[2].caption(typo(f"{fr(r.T_tube_debut, 1)} °C au démarrage"
                    if refroid["alu"]["t1"] > 0 else "du début à la fin"))

    section("Froid disponible selon l'ensoleillement")
    niveaux = {cle: reglages.calcul_complet(cle, r.C, CS) for cle in soleil.NIVEAUX}
    fig = go.Figure()
    fig.add_bar(x=[f"{soleil.nom(cle)}<br><b>{fr(x[0]['Q_froid'], 1)} W</b>"
                   for cle, x in niveaux.items()],
                y=[x[0]["Q_froid"] for x in niveaux.values()], width=0.5,
                marker=dict(color=[COUL["alu"] if cle == ss.soleil else "#8296ab"
                                   for cle in niveaux], cornerradius=4),
                hovertemplate="%{y:.1f} W<extra></extra>", showlegend=False)
    # les deux besoins sont nommés dans la légende : sur le graphique, les textes se
    # chevaucheraient quand le froid disponible est grand
    for cle, tirets, texte in (("besoin_debut", "dash", "Nécessaire au démarrage"),
                               ("besoin_etabli", "dot", "Boissons froides")):
        trait = dict(color=GRIS, dash=tirets, width=1.5)
        fig.add_hline(y=tube[cle], line=trait)
        fig.add_scatter(x=[None], y=[None], mode="lines", line=trait,
                        name=f"{texte} : {fr(tube[cle], 1)} W")
    style_fig(fig, None, "Froid disponible (W)", 340)
    fig.update_layout(hovermode="closest", showlegend=True,
                      legend=dict(itemclick=False, itemdoubleclick=False))
    fig.update_traces(line_width=3 if ss.malvoyant else 1.5, selector=dict(type="scatter"))
    graphique(fig,
              "Froid disponible pour les quatre niveaux d'ensoleillement, comparé au "
                        "froid nécessaire. Les valeurs sont dans le tableau qui suit.")

    tableau([[soleil.NIVEAUX[cle], fr(cap["G"], 0), fr(cap["eta"] * 100, 0) + " %",
              fr(cap["Q_gen"], 0), fr(cap["Q_froid"], 1), fr(tub["T_tube"], 1),
              temps_ou_non(ref["alu"]["t"]), temps_ou_non(ref["verre"]["t"])]
             for cle, (cap, tub, ref) in niveaux.items()],
            ["Ensoleillement", "G (W/m²)", "η capteur", "Q_gen (W)", "Q_froid (W)",
             "T_tube (°C)", "Temps canette alu", "Temps bouteille verre"])
    st.info(typo("**Au-dessus du trait du haut**, plus de soleil ne refroidit pas plus vite : c'est "
            "l'air autour des boissons qui limite. **Entre les deux traits**, le démarrage est "
            "plus lent. **Sous le trait du bas**, le frigo ne tient plus "
            f"{fr(CS.T_tube_min, 1)} °C."))

    if refroid["alu"]["t1"] > 0:
        section("Température de l'eau des tubes pendant le refroidissement")
        fig = go.Figure()
        for k in m.CONTENANTS:
            fig.add_scatter(x=refroid["temps"] / 3600, y=refroid[k]["T_tube"],
                            name=m.NOMS_CONTENANTS[k],
                            line=dict(color=COUL[k], width=2.5, dash=TIRET[k]),
                            hovertemplate="%{y:.2f} °C")
        graphique(style_fig(fig, "Temps (h)", "T_tube (°C)", 320),
              "Température de l'eau des tubes en fonction du temps.")

    with st.expander("Calculs intermédiaires"):
        a, v = refroid["alu"], refroid["verre"]
        if a["t1"] == 0:
            st.markdown(typo(
                "Le froid suffit dès le départ : il n'y a pas de phase à pleine puissance. Le "
                f"temps ({temps_ou_non(a['t'])} en canette, {temps_ou_non(v['t'])} en bouteille) "
                "vient directement de la formule de l'onglet Ma boisson."))
            return

        def phase(x):
            return temps_ou_non(x["t1"]) if np.isfinite(x["t1"]) else "tout le refroidissement"
        tableau([
            ["Conductance à pleine puissance", "G_Q", fr(a["G_Q"], 3), fr(v["G_Q"], 3), "W/K"],
            ["Température limite à pleine puissance", "T_lim", fr(a["T_lim"]), fr(v["T_lim"]), "°C"],
            ["Constante de temps à pleine puissance", "τ_Q", fr(a["tau_Q"], 0), fr(v["tau_Q"], 0), "s"],
            ["Boisson quand le frigo devient réglé", "T₁", fr(a["T1"]), fr(v["T1"]), "°C"],
            ["Durée à pleine puissance", "t₁", phase(a), phase(v), "h min"],
            ["Temps de refroidissement total", "t", temps_ou_non(a["t"]), temps_ou_non(v["t"]), "h min"],
        ], ["Désignation", "Symbole", "Canette alu", "Bouteille verre", "Unité"])


# --------------------------------------------------------------------------- #
#  Onglet FRIGO                                                                #
# --------------------------------------------------------------------------- #
def onglet_frigo(r):
    ss, frigo = st.session_state, r.frigo
    titre("Mise en froid de l'enceinte et coefficients d'échange", "🧮 Équations utilisées",
          "eq_f", equations.dialog_frigo)
    st.caption(typo(
        f"Enceinte cubique de {fr(ss.V, 0)} L (arête {fr(frigo['a'] * 100, 1)} cm) : tôle alu "
        f"{court(r.C.e_tole * 1000)} mm + tubes cuivre sur 5 faces, porte isolée PU "
        f"{court(r.C.e_isol * 1000)} mm. Eau des tubes : T_tube = {fr(r.T_tube, 1)} °C (calculée "
        "dans l'onglet Soleil)."))
    if isinstance(frigo["t_c"], str):
        st.error(typo("T_c inatteignable : T_eq ≥ T_c. Il manque du froid : il faut plus de soleil, un "
                 "capteur plus grand ou une T_c plus haute."))

    cols = st.columns(4)
    cols[0].metric("Température d'équilibre T_eq", f"{fr(frigo['T_eq'])} °C",
                   help=f"Avec T_tube = {fr(r.T_tube, 1)} °C, calculée dans l'onglet Soleil")
    cols[1].metric("Mise en froid T_ext → T_c",
                   f"{fr(frigo['t_c'] / 60)} min" if isinstance(frigo["t_c"], float)
                   else "Jamais")
    cols[2].metric("Conductance totale G_fr", f"{fr(frigo['G'], 3)} W/K")
    cols[3].metric("Puissance en régime établi", f"{fr(frigo['phi_perm'], 1)} W",
                   help="Puissance de froid : chaleur que le frigo à gaz doit retirer à l'eau "
                        "des tubes (enceinte vide).")
    cols = st.columns(4)
    cols[0].metric("U_f paroi froide", fr(frigo["U_f"], 3))
    cols[1].metric("K porte isolée", fr(frigo["K"], 3))
    cols[2].metric("h_int air/paroi", fr(frigo["h_int"], 3))
    for c in cols[:3]:
        c.caption(typo("W/(m²·K)"))
    cols[3].metric("Constante de temps τ", f"{fr(frigo['tau'], 1)} s")

    section("Température de l'air du frigo vide pendant la mise en froid")
    t, T = m.courbe_frigo(frigo)
    fig = go.Figure()
    fig.add_scatter(x=t, y=T, name="T air", line=dict(color=COUL["alu"], width=2.5),
                    hovertemplate="%{y:.2f} °C")
    fig.add_hline(y=ss.T_c, line=dict(color=GRIS, dash="dash", width=1.5),
                  annotation_text=f"T_c {fr(ss.T_c, 1)} °C",
                  annotation_position="top right")
    fig.add_hline(y=frigo["T_eq"], line=dict(color=GRIS, dash="dot", width=1),
                  annotation_text=f"T_eq {fr(frigo['T_eq'], 1)} °C",
                  annotation_position="bottom right")
    fig.update_layout(showlegend=False)
    graphique(style_fig(fig, "Temps (min)", "Température de l'air (°C)"),
              "Température de l'air du frigo vide en fonction du temps, avec la "
                        "température visée et la température d'équilibre.")
    st.info(typo("Comme dans le rapport, seule l'inertie de l'air est prise en compte "
            "(pas celle des parois) : la mise en froid de l'enceinte vide est donc "
            "très rapide. C'est une limite du modèle."))

    with st.expander("Calculs intermédiaires"):
        f = frigo
        tableau([
            ["Arête du cube = hauteur des parois", "a = H", fr(f["a"], 4), "m", "a = V^(1/3)"],
            ["Surface des 5 faces froides", "S_froide", fr(f["S_f"], 4), "m²", "5·a²"],
            ["Surface de la porte", "S_porte", fr(f["S_p"], 4), "m²", "a²"],
            ["Écart air / paroi de référence", "ΔT_ref", fr(f["dT_ref"]), "K", "[(T_ext−T_tube)+(T_c−T_tube)]/2"],
            ["Convection air / paroi", "h_int", fr(f["h_int"], 4), "W/(m²·K)", "1,42·(ΔT_ref/H)^(1/4)"],
            ["Paramètre d'ailette", "m", fr(f["m"], 4), "1/m", "√(h_int/(λ_alu·e_alu))"],
            ["Demi-largeur de tôle", "l", fr(f["l"], 4), "m", "(s − D)/2"],
            ["Efficacité d'ailette", "η", fr(f["eta"], 4), "–", "tanh(m·l)/(m·l)"],
            ["Convection eau / tube", "h_eau", fr(f["h_eau"], 1), "W/(m²·K)", "3,66·λ_eau/D"],
            ["Résistance côté eau", "R_eau", fr(f["R_eau"], 5), "m²·K/W", "s/(h_eau·π·D)"],
            ["Coefficient global paroi froide", "U_f", fr(f["U_f"], 4), "W/(m²·K)", "1/U_f = 1/(h_int·η) + R_eau"],
            ["Écart modèle simplifié (U_f ≈ h_int)", "ΔU_f", fr(f["dU"] * 100) + " %", "", "(h_int − U_f)/U_f"],
            ["Coefficient global porte", "K", fr(f["K"], 4), "W/(m²·K)", "1/K = 1/h_int + e_isol/λ_isol + 1/h_ext"],
            ["Conductance faces froides", "U_f·S_f", fr(f["UfSf"], 4), "W/K", ""],
            ["Conductance porte", "K·S_p", fr(f["KSp"], 4), "W/K", ""],
            ["Conductance totale", "G_fr", fr(f["G"], 4), "W/K", "U_f·S_f + K·S_p"],
            ["Capacité thermique de l'air", "(m·c)_enc", fr(f["mc_enc"], 1), "J/K", "ρ_air·c_air·V"],
            ["Flux par la porte", "Φ_porte", fr(f["phi_porte"]), "W", "K·S_p·(T_ext − T_eq)"],
            ["Flux à travers l'isolant", "Φ_isol", fr(f["phi_isol"]), "W", "U_isol·S_f·(T_ext − T_tube)"],
        ], ["Désignation", "Symbole", "Valeur", "Unité", "Formule"])

    section("Vérification des hypothèses")
    afficher_verifs(frigo["verifs"])


# --------------------------------------------------------------------------- #
#  Onglet OPTIMISATION                                                         #
# --------------------------------------------------------------------------- #
def onglet_optimisation(r):
    ss, C, CS = st.session_state, r.C, r.CS
    titre("Capteur, enceinte et tubes optimaux pour le temps visé", "🧮 Équations et démarche",
          "eq_o", equations.dialog_optim)
    st.markdown(typo("""
Pour refroidir les boissons dans le temps visé, on optimise **trois grandeurs** :
1. ☀️ **La surface du capteur** : la plus petite qui fournit assez de froid.
2. ❄️ **Le volume de l'enceinte** : celui qui demande le moins de froid. Trop petite, l'enceinte
   ne tient pas le délai ; trop grande, elle laisse entrer plus de chaleur.
3. 💧 **Le diamètre des tubes** : le plus petit diamètre normalisé qui respecte les contraintes
   d'écoulement de l'eau.
"""))
    st.caption(typo("T₀, V₁, T_c et D (de départ) viennent de la barre latérale."))
    c = st.columns(3)
    c[0].selectbox("Ensoleillement", list(soleil.NIVEAUX), key="o_soleil",
                   format_func=etiquettes_soleil().get)
    c[1].number_input("Température extérieure T_ext (°C)", min_value=5.0, max_value=40.0,
                      step=1.0, key="o_T_ext", format="%g")
    c[2].number_input("Temps visé (h)", min_value=0.5, max_value=48.0, step=0.5,
                      key="o_t_vise", format="%g")
    c = st.columns(3)
    c[0].number_input("Nombre de boissons N", min_value=1, max_value=200, step=1, key="o_N")
    c[1].number_input("Température cible de la boisson T_f (°C)", step=0.5, key="o_Tf",
                      format="%g",
                      help="Température à laquelle on veut boire la boisson, à atteindre "
                           "dans le temps visé.")
    with st.expander("Contraintes d'optimisation"):
        c = st.columns(5)
        c[0].number_input("V_max (L)", min_value=10.0, step=10.0, key="k_V_max", format="%g",
                          help="Frigo américain, ex. Samsung RS68 : 634 L")
        c[1].number_input("Remplissage max (%)", min_value=1.0, max_value=100.0,
                          step=5.0, key="k_phi_max", format="%g")
        c[2].number_input("ΔT eau max (K)", min_value=0.1, step=0.1, key="k_dT_eau_max",
                          format="%g")
        c[3].number_input("ΔP max (Pa)", min_value=100.0, step=1000.0, key="k_dP_max",
                          format="%g")
        c[4].number_input("Re max", min_value=100.0, step=100.0, key="k_Re_max", format="%g")

    if ss.T0 <= ss.o_Tf:
        st.info(typo("Les boissons sont déjà à la bonne température. Choisis une température cible "
                "T_f plus basse que la température initiale T₀ "
                f"({court(ss.T0)} °C, dans la barre latérale)."))
        return

    K = reglages.contraintes()
    G_o = soleil.irradiance(ss.o_soleil, CS)
    communs = (ss.o_Tf, ss.T0, ss.V1, ss.o_T_ext, ss.T_c, ss.D_tube, C.s_tubes)
    opt = soleil.optimiser(ss.o_N, ss.o_t_vise, *communs, G_o, C, CS, K)
    soleil_ok = opt["eta"] > 0
    if not soleil_ok:
        st.error(typo("Trop peu de soleil : le capteur perd plus de chaleur qu'il n'en reçoit "
                 f"à {fr(CS.T_e, 0)} °C. Aucune surface ne suffit."))

    cols = st.columns(2)
    for i, k in enumerate(m.CONTENANTS):
        o = opt[k]
        with cols[i].container(key=f"carte_optim_{k}", height="stretch"):
            section(m.NOMS_CONTENANTS[k])
            if not o["faisable"]:
                if np.isfinite(o["t_mini"]):
                    st.error(typo(f"Impossible en {court(ss.o_t_vise)} h, même avec un très grand "
                             f"capteur. Il faut au moins **{m.format_h_min(o['t_mini'])}** : "
                             "l'air autour des boissons limite l'échange."))
                else:
                    st.error(typo(f"Cible trop froide : l'eau des tubes ne descend pas sous "
                             f"{fr(CS.T_tube_min, 1)} °C."))
                continue
            a, b, d = st.columns(3)
            a.metric("☀️ Capteur", f"{surface(o['S'])} m²" if soleil_ok else "—",
                     help="Surface du capteur, la plus petite possible : "
                          "S = froid à fournir / (COP·η·G)")
            b.metric("❄️ Enceinte", f"{fr(o['V_opt'], 0)} L",
                     help="Volume de l'enceinte qui demande le moins de froid, donc le plus "
                          "petit capteur")
            d.metric("💧 Tubes", f"{o['tubes']['D_opt']} mm"
                     if o["tubes"]["D_opt"] else "Aucun",
                     help="Diamètre des tubes : le plus petit diamètre normalisé avec "
                          "Re ≤ Re_max et ΔP ≤ ΔP_max")
            st.markdown(typo(
                f"Froid à fournir : **{fr(o['Q'], 1)} W**. Eau des tubes : T_tube = "
                f"**{fr(o['T_tube'], 1)} °C** ({fr(o['T_tube_debut'], 1)} °C au démarrage)."))
            st.caption(typo(
                f"Cube de {fr(o['arete_cm'], 0)} cm d'arête. Temps vérifié avec ce diamètre : "
                f"{m.format_h_min(o['t_verif'])} "
                + ("✅" if o["t_verif"] <= ss.o_t_vise + 0.01 else "❌")))

    t_minis = [opt[k]["t_mini"] for k in m.CONTENANTS if np.isfinite(opt[k]["t_mini"])]
    if t_minis and soleil_ok:
        section("☀️ Surface du capteur selon le temps visé")
        t_fin = max(12.0, 1.5 * ss.o_t_vise, 1.5 * max(t_minis))
        temps = np.unique(np.concatenate([
            *[t * 1.0001 + (t_fin - t) * np.linspace(0, 1, 50) ** 2.5 for t in t_minis],
            [ss.o_t_vise]]))
        froid = soleil.froid_minimal(ss.o_N, temps, *communs, C, CS, K)
        fig = go.Figure()
        for k in m.CONTENANTS:
            S = soleil.surface(froid[k]["Q"], G_o, ss.o_T_ext, CS)
            fig.add_scatter(x=temps, y=S, name=m.NOMS_CONTENANTS[k],
                            line=dict(color=COUL[k], width=2.5, dash=TIRET[k]),
                            hovertemplate="%{y:.3f} m²")
            if opt[k]["faisable"]:
                fig.add_scatter(x=[ss.o_t_vise], y=[opt[k]["S"]], mode="markers",
                                showlegend=False, hoverinfo="skip",
                                marker=dict(color=COUL[k], size=11,
                                            line=dict(color="white", width=2)))
        fig.add_vline(x=ss.o_t_vise, line=dict(color=GRIS, dash="dash", width=1.5),
                      annotation_text=f"Temps visé {court(ss.o_t_vise)} h",
                      annotation_position="top right")
        fig.update_yaxes(rangemode="tozero")
        fig.update_xaxes(hoverformat=".1f", ticksuffix=" h")
        graphique(style_fig(fig, "Temps visé (h)", "Surface de capteur (m²)"),
              "Surface de capteur nécessaire en fonction du temps visé : plus le "
                            "délai est court, plus la surface est grande.")
        st.info(typo(f"{etiquettes_soleil()[ss.o_soleil]}. Plus on est pressé, plus il faut une grande "
                "enceinte et un grand capteur. À gauche des courbes, c'est impossible : l'air "
                "autour des boissons limite l'échange, même avec un très grand capteur."))

    if any(opt[k]["faisable"] for k in m.CONTENANTS):
        section(f"Surface nécessaire en {court(ss.o_t_vise)} h selon l'ensoleillement")
        lignes = []
        for cle in soleil.NIVEAUX:
            g_ = soleil.irradiance(cle, CS)
            surf = [soleil.surface(opt[k]["Q"], g_, ss.o_T_ext, CS)
                    if opt[k]["faisable"] else None for k in m.CONTENANTS]
            lignes.append([soleil.NIVEAUX[cle], fr(g_, 0),
                           fr(soleil.rendement_capteur(g_, ss.o_T_ext, CS) * 100, 0) + " %",
                           *["—" if s is None else surface(float(s)) if np.isfinite(s)
                             else "Pas assez de soleil" for s in surf]])
        tableau(lignes, ["Ensoleillement", "G (W/m²)", "η capteur",
                         "Surface canette alu (m²)", "Surface bouteille verre (m²)"])

        with st.expander("❄️ Comment le volume de l'enceinte est choisi"):
            fig = go.Figure()
            for k in m.CONTENANTS:
                if not (opt[k]["faisable"] and soleil_ok):
                    continue
                fig.add_scatter(x=opt["V"], y=np.where(np.isfinite(opt[k]["S_V"]),
                                                       opt[k]["S_V"], None),
                                name=m.NOMS_CONTENANTS[k],
                                line=dict(color=COUL[k], width=2.5, dash=TIRET[k]),
                                hovertemplate="%{y:.3f} m²")
                fig.add_scatter(x=[opt[k]["V_opt"]], y=[opt[k]["S"]], mode="markers",
                                showlegend=False, hoverinfo="skip",
                                marker=dict(color=COUL[k], size=11,
                                            line=dict(color="white", width=2)))
            fig.update_yaxes(rangemode="tozero")
            fig.update_xaxes(range=[0, ss.k_V_max])
            graphique(style_fig(fig, "Volume de l'enceinte (L)",
                                      "Surface de capteur (m²)"),
              "Surface de capteur nécessaire en fonction du volume de "
                                "l'enceinte.")
            st.markdown(typo(f"Un volume trop petit ne tient pas {court(ss.o_t_vise)} h, même avec "
                        f"l'eau à {fr(CS.T_tube_min, 1)} °C : la courbe commence au premier "
                        "volume qui convient. Au-delà, une enceinte plus grande laisse entrer "
                        "plus de chaleur, donc demande plus de capteur."))

        with st.expander("💧 Comment le diamètre des tubes est choisi"):
            st.caption(typo("Valide si Re ≤ Re_max et ΔP ≤ ΔP_max (et D < s). "
                       "Re = 4·ṁ/(π·D·μ) ; ΔP = 128·μ·L·ṁ/(π·ρ·D⁴) (Hagen-Poiseuille)."))
            faisables = [k for k in m.CONTENANTS if opt[k]["faisable"]]
            tables = [opt[k]["tubes"]["table_D"] for k in faisables]
            tableau([[ligne[0]["D"], *[x for d in ligne for x in (
                          fr(d["Re"], 0), fr(d["dP"], 0), fr(d["U_f"], 3),
                          "✅" if d["valide"] else "❌")]] for ligne in zip(*tables)],
                    ["D (mm)", *[f"{x} {k}" for k in faisables
                                 for x in ("Re", "ΔP (Pa)", "U_f", "Valide")]])

        with st.expander("Calculs intermédiaires"):
            def ligne(nom, symbole, f, unite):
                return [nom, symbole, *[f(opt[k]) if opt[k]["faisable"] else "—"
                                        for k in m.CONTENANTS], unite]
            tableau([
                ligne("Froid à fournir", "Q_froid", lambda o: fr(o["Q"]), "W"),
                ligne("Chaleur au générateur", "Q_gen", lambda o: fr(o["Q"] / CS.COP, 1), "W"),
                ligne("Froid nécessaire au démarrage", "Q_néc(T₀)", lambda o: fr(o["besoin_debut"]), "W"),
                ligne("Froid nécessaire, boissons froides", "Q_néc établi", lambda o: fr(o["besoin_etabli"]), "W"),
                ligne("Eau des tubes au démarrage", "T_tube(0)", lambda o: fr(o["T_tube_debut"]), "°C"),
                ligne("Air de l'enceinte en régime établi", "T_eq", lambda o: fr(o["T_eq"]), "°C"),
                ligne("Débit d'eau minimal", "ṁ", lambda o: fr(o["tubes"]["mdot"], 5), "kg/s"),
                ligne("Même débit", "Q_v", lambda o: fr(o["tubes"]["Qv"], 1), "L/h"),
                ligne("Longueur de tube (serpentin unique)", "L", lambda o: fr(o["tubes"]["L"], 1), "m"),
                ligne("Reynolds avec D retenu", "Re", lambda o: fr(o["tubes"]["Re_opt"], 0), "–"),
                ligne("Perte de charge avec D retenu", "ΔP", lambda o: fr(o["tubes"]["dP_opt"], 0), "Pa"),
                ligne("Temps recalculé (V, D retenus)", "t", lambda o: m.format_h_min(o["t_verif"]), "h min"),
            ], ["Désignation", "Symbole", "Canette alu", "Bouteille verre", "Unité"])


# --------------------------------------------------------------------------- #
#  Onglet CONSTANTES                                                           #
# --------------------------------------------------------------------------- #
def groupes(B):
    """(titre, [(clé, étiquette, source)]) des constantes de model.py."""
    return [
        (f"{B['emoji']} {B['nom']} (boisson choisie dans la barre latérale)", [
            ("rho_b", "Masse volumique ρ_b (kg/m³)", B["source"]),
            ("cp_b", "Capacité thermique c_p,b (J/(kg·K))", B["source"]),
            ("lambda_b", "Conductivité λ_b (W/(m·K))", B["source"]),
        ]),
        ("Contenant", [
            ("D_cont", "Diamètre D (m)", "Canette standard (rapport)"),
            ("m_alu", "Masse canette alu (kg)", "Ball Packaging Europe"),
            ("m_verre", "Masse bouteille verre (kg)", "Verallia Long Neck 33 cL"),
            ("cp_alu", "c_p alu (J/(kg·K))", "Incropera tab. A.1"),
            ("cp_verre", "c_p verre (J/(kg·K))", "Incropera tab. A.3"),
            ("lambda_alu_c", "λ alu (W/(m·K))", "Incropera tab. A.1"),
            ("lambda_verre_c", "λ verre (W/(m·K))", "Incropera tab. A.3"),
            ("e_alu_c", "Épaisseur canette (m)", "≈ 0,1 mm"),
            ("e_verre_c", "Épaisseur bouteille (m)", "≈ 3 mm"),
        ]),
        ("Air de l'enceinte (≈ 5 °C — rapport)", [
            ("nu_air", "Viscosité cinématique ν (m²/s)", "Rapport"),
            ("alpha_air", "Diffusivité α (m²/s)", "Rapport"),
            ("lambda_air", "Conductivité λ_air (W/(m·K))", "Rapport"),
            ("Pr", "Prandtl Pr", "Rapport"),
            ("rho_air", "Masse volumique ρ_air (kg/m³)", "Incropera tab. A.4"),
            ("c_air", "Capacité thermique c_air (J/(kg·K))", "Incropera tab. A.4"),
            ("g", "Pesanteur g (m/s²)", ""),
        ]),
        ("Parois du frigo et circuit d'eau", [
            ("lambda_tole", "λ tôle alu (W/(m·K))", "Incropera tab. A.1"),
            ("e_tole", "Épaisseur tôle (m)", "Rapport : 1 mm"),
            ("lambda_isol", "λ isolant PU (W/(m·K))", "PU rigide : 0,022–0,028"),
            ("e_isol", "Épaisseur isolant (m)", "Rapport : 45 mm"),
            ("h_ext", "h extérieur (W/(m²·K))", "Ordre de grandeur 5–10"),
            ("lambda_eau", "λ eau (W/(m·K))", "Incropera tab. A.6"),
            ("Nu_tube", "Nusselt laminaire dans le tube", "Rapport : 3,66"),
            ("C_h", "Constante C_h de h_int", "Rapport : 1,42"),
            ("s_tubes", "Pas entre deux tubes s (mm)",
             "Valeur fixée à 80 mm (évaporateur tube-sur-tôle : 50 à 100 mm). "
             "Avec s = 80 mm, U_f reste à plus de 93 % de h_int pour tous les volumes "
             "et toutes les températures extérieures (paroi quasi isotherme) ; s entre 60 et "
             "100 mm modifie le temps de refroidissement de moins de 1 %."),
        ]),
    ]


# valeurs strictement positives (elles servent de diviseur)
MINIMUM = {"COP": 0.01, "qm": 0.001, "cp_fl": 1.0}
PAS = {"qm": 0.001, "G_tres": 10.0, "G_ens": 10.0, "G_peu": 10.0, "G_nuag": 10.0,
       "T_e": 5.0, "cp_fl": 50.0}

GROUPES_SOLEIL = [
    ("☀️ Ensoleillement à Strasbourg (rayonnement direct, milieu de journée)", [
        (f"G_{cle}", f"{soleil.nom(cle)} (W/m²)", texte) for cle, texte in (
            ("tres", "Été 2025 : moyenne des 25 % de journées les plus ensoleillées"),
            ("ens", "Été 2025 : moyenne du deuxième quart des journées"),
            ("peu", "Été 2025 : moyenne du troisième quart des journées"),
            ("nuag", "Été 2025 : moyenne des 25 % de journées les plus nuageuses"))
    ]),
    ("🔆 Capteur solaire", [
        ("eta0", "Rendement optique η₀",
         "0,648 : capteur cylindro-parabolique de 14,4 m² mesuré par Kalogirou et Panayiotou "
         "(2013)"),
        ("U_capt", "Pertes du capteur U (W/(m²·K))",
         "Même essai : pente 0,483. Extrapolé au-delà des températures testées."),
        ("T_e", "Fluide à l'entrée du capteur T_e (°C)",
         "≈ température du générateur : 175 à 215 °C mesurés sur un frigo à gaz "
         "(Najjaran et al., 2019)"),
        ("qm", "Débit du fluide chaud q_m (kg/s)",
         "Choix : environ 13 K d'échauffement dans le capteur par temps ensoleillé. Joue "
         "seulement sur T_s."),
        ("cp_fl", "c_p du fluide chaud (J/(kg·K))", "Huile thermique, ordre de grandeur"),
    ]),
    ("🔥 Frigo à gaz", [
        ("COP", "COP du frigo à gaz",
         "Froid produit / chaleur reçue. Choix du groupe : 1, la moyenne haute des machines à "
         "absorption actuelles. Mesuré entre 0,11 et 0,26 sur un petit frigo NH₃–H₂O–H₂ "
         "(Najjaran et al., 2019)"),
        ("T_tube_min", "T_tube minimale (°C)",
         "Réglage du frigo : 2 °C, pour que l'eau des tubes ne gèle pas"),
    ]),
]


def onglet_constantes(r):
    st.header("Constantes physiques (modifiables)", anchor=False)
    st.caption(typo("Toute modification est prise en compte immédiatement dans tous les "
               "onglets. Le bouton « Réinitialiser » de la barre latérale remet aussi "
               "ces valeurs par défaut."))
    st.caption(typo("Ensoleillement : données horaires d'Open-Meteo pour Strasbourg-Entzheim, "
               "juin à août 2025 (moyenne de 9 h, 12 h et 15 h UTC), réparties en quatre "
               "quarts, des journées les plus ensoleillées aux plus nuageuses."))
    for prefixe, liste in (("cs", GROUPES_SOLEIL), ("c", groupes(r.B))):
        for nom, items in liste:
            section(nom)
            cols = st.columns(4 if len(items) == 4 else 3)
            for i, (cle, label, source) in enumerate(items):
                cols[i % len(cols)].number_input(label, key=f"{prefixe}_{cle}", format="%g",
                                                 min_value=MINIMUM.get(cle),
                                                 step=PAS.get(cle),
                                                 help=source or None)
    st.info(typo("Les équations sont détaillées dans chaque onglet de calcul avec le bouton "
            "**🧮 Équations utilisées**, et les hypothèses dans l'onglet "
            "**📖 Comprendre**, avec le bouton **📐 Voir les hypothèses**."))
