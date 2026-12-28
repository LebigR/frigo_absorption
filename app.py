"""
Simulateur — Réfrigérateur à absorption (NH₃–H₂O) couplé à un four solaire.
Interface Streamlit de l'Excel `Simulateur_frigo_absorption.xlsx`.

Lancer en local :  streamlit run app.py
"""
from dataclasses import fields

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import boissons
import equations
import hypotheses
import intro
import model as m
import modelisation
import savoir_plus

st.set_page_config(page_title="Simulateur frigo à absorption", page_icon="🍺",
                   layout="wide")

# Couleurs (palette catégorielle validée : slot 1 bleu, slot 2 orange)
COUL = {"alu": "#257de0", "verre": "#f47230"}
GRIS = "#8a8a8a"

# --------------------------------------------------------------------------- #
#  Valeurs par défaut (valeurs du rapport)                                     #
# --------------------------------------------------------------------------- #
ENTREES = {
    "T_tube": 2.0, "V": 95.0, "T_amb": 20.0, "T_c": 4.0, "D_tube": 10.0,
    "N": 6, "V1": 33.0, "T0": 13.0, "Tf": 6.0,
    "o_N": 6, "o_T_tube": 2.0, "o_t_vise": 5.0, "o_Tf": 6.0,
}
CONTRAINTES = {"k_V_max": 634.0, "k_phi_max": 50.0, "k_dT_eau_max": 1.0,
               "k_dP_max": 10000.0, "k_Re_max": 2300.0}
CONST_DEF = m.constantes_par_defaut()

DEFAUTS = {**ENTREES, **CONTRAINTES,
           **{f"c_{k}": float(v) for k, v in CONST_DEF.items()},
           "boisson": boissons.DEFAUT}
for k, v in DEFAUTS.items():
    # réaffectation : garde les réglages quand on passe par un autre écran
    st.session_state[k] = st.session_state.get(k, v)
st.session_state.setdefault("boisson_active", boissons.DEFAUT)


def reinitialiser():
    for k, v in DEFAUTS.items():
        st.session_state[k] = v
    st.session_state["boisson_active"] = boissons.DEFAUT


def choisir_boisson():
    """Place les propriétés de la boisson choisie dans les constantes du modèle."""
    ss = st.session_state
    if ss.boisson is None:                 # nouveau clic sur la boisson déjà active
        ss.boisson = ss.boisson_active
        return
    ss.boisson_active = ss.boisson
    for k, v in boissons.constantes(ss.boisson).items():
        ss[f"c_{k}"] = v


# --------------------------------------------------------------------------- #
#  Petits utilitaires d'affichage                                              #
# --------------------------------------------------------------------------- #
def fr(x, d=2):
    """Nombre au format français (virgule décimale)."""
    if x is None or isinstance(x, str):
        return x if isinstance(x, str) else "—"
    if x != 0 and (abs(x) >= 1e5 or abs(x) < 1e-3):
        mant, exp = f"{x:.{d}e}".split("e")
        return f"{mant.replace('.', ',')}·10^{int(exp)}"
    return f"{x:,.{d}f}".replace(",", " ").replace(".", ",")


def temps_txt(t_s):
    if isinstance(t_s, str):
        return t_s
    return m.format_h_min(t_s / 3600)


def tableau(lignes, colonnes):
    st.dataframe(pd.DataFrame(lignes, columns=colonnes), hide_index=True,
                 width="stretch")


def afficher_verifs(verifs):
    for nom, critere, val, ok, msg_ok, msg_ko in verifs:
        icone = "✅" if ok else "❌"
        msg = msg_ok if ok else msg_ko
        st.markdown(f"{icone} **{nom}** ({critere}) : valeur = {fr(val, 3)}"
                    + (f" — {msg}" if msg else ""))


def style_fig(fig, x_titre, y_titre):
    fig.update_layout(
        height=420, margin=dict(l=10, r=10, t=30, b=10),
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        xaxis_title=x_titre, yaxis_title=y_titre,
        separators=", ",
    )
    fig.update_xaxes(showgrid=False)
    return fig


# --------------------------------------------------------------------------- #
#  Présentation au démarrage (bouton « Passer » / « Revoir »)                  #
# --------------------------------------------------------------------------- #
# Onglets Bière / Frigo / Optimisation plus grands et plus lisibles
st.markdown("""
<style>
.stTabs [role="tablist"] { gap: 0.8rem; }
.stTabs [role="tab"] { height: auto; padding: 0.6rem 1.3rem; }
.stTabs [role="tab"] p { font-size: 1.35rem !important; font-weight: 600; }
</style>
""", unsafe_allow_html=True)

ecran = intro.ecran_courant()
if ecran == "intro":
    intro.afficher()
    st.stop()
if ecran == "modele":
    modelisation.afficher()
    st.stop()
if ecran == "hyp":
    hypotheses.afficher()
    st.stop()

# --------------------------------------------------------------------------- #
#  En-tête + barre latérale (entrées communes Bière / Frigo)                   #
# --------------------------------------------------------------------------- #
B = boissons.BOISSONS[st.session_state.boisson_active]

st.title(f"{B['emoji']} Simulateur — Réfrigérateur à absorption + four solaire")
st.caption("Projet Transferts Thermiques GM4 — INSA Strasbourg 2026-2027 · "
           "Combien de temps faut-il pour refroidir une boisson ?")
b1, b2, b3, b4 = st.columns(4)
b1.button("📖 Présentation", on_click=intro.ouvrir_presentation, width="stretch",
          key="revoir_haut", help="Revoir l'explication du projet et du frigo")
b2.button("🧊 Modélisation système", on_click=intro.ouvrir_modele, width="stretch",
          key="modele_haut", help="Voir le système complet en 3D ou en schéma 2D")
b3.button("📐 Hypothèses", on_click=intro.ouvrir_hypotheses, width="stretch",
          key="hyp_haut", help="Revoir les hypothèses de modélisation")
if b4.button("ℹ️ En savoir plus", width="stretch", key="savoir_plus",
             help="La part de l'IA et la part des étudiants dans ce projet"):
    savoir_plus.dialog()

with st.sidebar:
    st.button("📖 Revoir la présentation", on_click=intro.ouvrir_presentation,
              width="stretch")
    st.button("📐 Revoir les hypothèses", on_click=intro.ouvrir_hypotheses,
              width="stretch")
    st.header("Paramètres")
    st.button("↺ Réinitialiser (valeurs du rapport)", on_click=reinitialiser,
              width="stretch")
    st.pills("Boisson à refroidir", list(boissons.BOISSONS),
             format_func=boissons.etiquette, key="boisson",
             on_change=choisir_boisson,
             help="Change la masse volumique, la capacité thermique et la "
                  "conductivité de la boisson. Le contenant et le volume restent "
                  "les mêmes.")

    st.subheader("❄️ Enceinte et circuit froid")
    st.slider("Température du tube froid T_tube (°C)", -5.0, 15.0, step=0.5,
              key="T_tube",
              help="Eau refroidie par le cycle à absorption. Eau liquide ⇒ "
                   "T_tube > 0 °C (sinon eau glycolée).")
    st.slider("Volume intérieur de l'enceinte V (L)", 5.0, 634.0, step=1.0,
              key="V", help="Enceinte cubique d'arête V^(1/3). Rapport : 95 L.")
    st.number_input("Température ambiante T_amb (°C)", step=1.0, key="T_amb")
    st.number_input("Température de fonctionnement visée T_c (°C)", step=0.5,
                    key="T_c", help="Doit être supérieure à T_eq.")
    st.number_input("Diamètre des tubes D (mm)", min_value=1.0, step=1.0,
                    key="D_tube",
                    help="Pas entre tubes fixé à 80 mm (onglet Constantes).")

    st.subheader(boissons.etiquette(st.session_state.boisson_active))
    st.slider("Nombre de boissons N", 1, 48, key="N")
    st.number_input("Volume d'une boisson V₁ (cL)", min_value=1.0, step=1.0,
                    key="V1")
    c1, c2 = st.columns(2)
    c1.number_input("T initiale T₀ (°C)", step=0.5, key="T0")
    c2.number_input("T cible T_f (°C)", step=0.5, key="Tf")

ss = st.session_state
C = m.Constantes(**{f.name: ss[f"c_{f.name}"] for f in fields(m.Constantes)})

frigo = m.calcul_frigo(ss.T_tube, ss.V, ss.T_amb, ss.T_c, ss.D_tube, C.s_tubes, C)
biere = m.calcul_biere(ss.N, ss.V1, ss.T0, ss.Tf, ss.V, frigo, C)

tab_b, tab_f, tab_o, tab_c = st.tabs(
    [f"{B['emoji']} {B['nom']}", "❄️ Frigo", "🎯 Optimisation", "📚 Constantes"])

# --------------------------------------------------------------------------- #
#  Onglet BOISSON                                                              #
# --------------------------------------------------------------------------- #
with tab_b:
    t_col, e_col = st.columns([4, 1.2], vertical_alignment="center")
    t_col.subheader(f"Temps pour refroidir {ss.N} × {fr(ss.V1, 0)} cL {B['de']} "
                    f"de {fr(ss.T0, 1)} °C à {fr(ss.Tf, 1)} °C")
    if e_col.button("🧮 Équations utilisées", key="eq_b", width="stretch"):
        equations.dialog_boisson(B, C)
    if biere["statut"].startswith("OK"):
        st.success(f"Calcul valide · air de l'enceinte en régime établi : "
                   f"T_eq = {fr(biere['T_eq'])} °C")
    else:
        st.error(biere["statut"])

    cols = st.columns(4)
    for i, k in enumerate(m.CONTENANTS):
        r = biere["res"][k]
        cols[i].metric(f"{m.NOMS_CONTENANTS[k]}", temps_txt(r["t"]),
                       help="Modèle couplé : N boissons + réchauffement de l'air")
        if isinstance(r["t1"], float):
            cols[i].caption(f"Boisson seule (rapport) : "
                            f"{temps_txt(r['t1'])}")
    cols[2].metric("Coefficient h air/boisson", f"{fr(biere['conv']['h'])} W/(m²·K)")
    cols[3].metric("Nombre de Biot", fr(biere["Bi"], 3))
    cols[3].caption(f"✅ Bi < 0,1 : température uniforme {B['dans']}"
                    if biere["Bi"] < 0.1 else "❌ Bi ≥ 0,1 : modèle à revoir")

    t, T = m.courbe_biere(biere)
    fig = go.Figure()
    for k in m.CONTENANTS:
        fig.add_scatter(x=t, y=T[k], name=m.NOMS_CONTENANTS[k],
                        line=dict(color=COUL[k], width=2),
                        hovertemplate="%{y:.2f} °C")
        tk = biere["res"][k]["t"]
        if isinstance(tk, float) and tk > 0:
            fig.add_scatter(x=[tk / 3600], y=[ss.Tf], mode="markers",
                            marker=dict(color=COUL[k], size=10,
                                        line=dict(color="white", width=2)),
                            showlegend=False,
                            hovertemplate=f"{m.NOMS_CONTENANTS[k]} atteint la "
                                          f"cible à {temps_txt(tk)}<extra></extra>")
    fig.add_hline(y=ss.Tf, line=dict(color=GRIS, dash="dash", width=1.5),
                  annotation_text=f"Cible {fr(ss.Tf, 1)} °C",
                  annotation_position="top right")
    fig.add_hline(y=biere["T_eq"], line=dict(color=GRIS, dash="dot", width=1),
                  annotation_text=f"T_eq {fr(biere['T_eq'], 1)} °C",
                  annotation_position="bottom right")
    st.plotly_chart(style_fig(fig, "Temps (h)", f"Température {B['du']} (°C)"),
                    width="stretch")

    with st.expander("Calculs intermédiaires"):
        g, cv, res = biere["geo"], biere["conv"], biere["res"]
        tableau([
            ["Volume d'une boisson", "V₁", fr(g["V1"] * 1e6, 0) + " cm³", "", "V₁ (cL)/10⁵"],
            ["Hauteur du cylindre", "H", fr(g["H"], 4), "m", "H = 4·V₁/(π·D²)"],
            ["Surface d'échange", "S", fr(g["S"], 4), "m²", "S = 4·V₁/D + π·D²/2"],
            ["Température d'équilibre de l'air", "T_eq", fr(biere["T_eq"]), "°C", "onglet Frigo"],
            ["Conductance de l'enceinte", "G_fr", fr(biere["G"], 3), "W/K", "onglet Frigo"],
            ["Logarithme du rapport des écarts", "ln(…)", fr(cv["ln"], 4), "–", "ln[(T₀−T_ef)/(T_f−T_ef)]"],
            ["Écart moyen logarithmique", "ΔT", fr(cv["dT"], 3), "K", "ΔT = (T₀−T_f)/ln[…]"],
            ["Température de film", "T_film", fr(cv["T_film"], 3), "°C", "T_ef + ΔT/2"],
            ["Coefficient de dilatation", "β", fr(cv["beta"], 5), "1/K", "1/T_film (K)"],
            ["Nombre de Rayleigh", "Ra", fr(cv["Ra"]), "–", "g·β·ΔT·H³/(ν·α)"],
            ["Nombre de Nusselt", "Nu", fr(cv["Nu"], 3), "–", "Churchill & Chu"],
            ["Coefficient de convection", "h", fr(cv["h"], 3), "W/(m²·K)", "Nu·λ_air/H"],
        ], ["Désignation", "Symbole", "Valeur", "Unité", "Formule"])
        tableau([
            ["Capacité boisson + contenant", "C", fr(res["alu"]["C"], 1), fr(res["verre"]["C"], 1), "J/K"],
            ["Constante de temps convective", "τ_conv", fr(res["alu"]["tau_conv"], 0), fr(res["verre"]["tau_conv"], 0), "s"],
            ["Constante de temps de charge", "τ_charge = N·C/G_fr", fr(res["alu"]["tau_charge"], 0), fr(res["verre"]["tau_charge"], 0), "s"],
            ["Constante de temps totale", "τ", fr(res["alu"]["tau"], 0), fr(res["verre"]["tau"], 0), "s"],
            ["Temps de refroidissement", "t", temps_txt(res["alu"]["t"]), temps_txt(res["verre"]["t"]), "h min"],
        ], ["Désignation", "Symbole", "Canette alu", "Bouteille verre", "Unité"])

    st.markdown("##### Vérification des hypothèses")
    afficher_verifs(biere["verifs"])

# --------------------------------------------------------------------------- #
#  Onglet FRIGO                                                                #
# --------------------------------------------------------------------------- #
with tab_f:
    t_col, e_col = st.columns([4, 1.2], vertical_alignment="center")
    t_col.subheader("Mise en froid de l'enceinte et coefficients d'échange")
    if e_col.button("🧮 Équations utilisées", key="eq_f", width="stretch"):
        equations.dialog_frigo()
    st.caption(f"Enceinte cubique de {fr(ss.V, 0)} L (arête {fr(frigo['a'] * 100, 1)} cm) : "
               "tôle alu 1 mm + tubes cuivre sur 5 faces, porte isolée PU 45 mm.")
    if isinstance(frigo["t_c"], str):
        st.error("T_c inatteignable : T_eq ≥ T_c (baisser T_tube ou remonter T_c)")

    cols = st.columns(4)
    cols[0].metric("Température d'équilibre T_eq", f"{fr(frigo['T_eq'])} °C")
    cols[1].metric("Mise en froid T_amb → T_c",
                   f"{fr(frigo['t_c'] / 60)} min" if isinstance(frigo["t_c"], float)
                   else "Non atteignable")
    cols[2].metric("Conductance totale G_fr", f"{fr(frigo['G'], 3)} W/K")
    cols[3].metric("Puissance froid en régime établi", f"{fr(frigo['phi_perm'], 1)} W",
                   help="Chaleur que le cycle à absorption doit retirer à l'eau des tubes "
                        "(enceinte vide).")
    cols = st.columns(4)
    cols[0].metric("U_f paroi froide", f"{fr(frigo['U_f'], 3)} W/(m²·K)")
    cols[1].metric("K porte isolée", f"{fr(frigo['K'], 3)} W/(m²·K)")
    cols[2].metric("h_int air/paroi", f"{fr(frigo['h_int'], 3)} W/(m²·K)")
    cols[3].metric("Constante de temps τ", f"{fr(frigo['tau'], 1)} s")

    t, T = m.courbe_frigo(frigo)
    fig = go.Figure()
    fig.add_scatter(x=t, y=T, name="T air", line=dict(color=COUL["alu"], width=2),
                    hovertemplate="%{y:.2f} °C")
    fig.add_hline(y=ss.T_c, line=dict(color=GRIS, dash="dash", width=1.5),
                  annotation_text=f"T_c {fr(ss.T_c, 1)} °C",
                  annotation_position="top right")
    fig.add_hline(y=frigo["T_eq"], line=dict(color=GRIS, dash="dot", width=1),
                  annotation_text=f"T_eq {fr(frigo['T_eq'], 1)} °C",
                  annotation_position="bottom right")
    fig.update_layout(showlegend=False)
    st.plotly_chart(style_fig(fig, "Temps (min)", "Température de l'air (°C)"),
                    width="stretch")
    st.info("Comme dans le rapport, seule l'inertie de l'air est prise en compte "
            "(pas celle des parois) : la mise en froid de l'enceinte vide est donc "
            "très rapide. C'est une limite du modèle à mentionner.")

    with st.expander("Calculs intermédiaires"):
        f = frigo
        tableau([
            ["Arête du cube = hauteur des parois", "a = H", fr(f["a"], 4), "m", "a = V^(1/3)"],
            ["Surface des 5 faces froides", "S_froide", fr(f["S_f"], 4), "m²", "5·a²"],
            ["Surface de la porte", "S_porte", fr(f["S_p"], 4), "m²", "a²"],
            ["Écart air / paroi de référence", "ΔT_ref", fr(f["dT_ref"]), "K", "[(T_amb−T_tube)+(T_c−T_tube)]/2"],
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
            ["Flux par la porte", "Φ_porte", fr(f["phi_porte"]), "W", "K·S_p·(T_amb − T_eq)"],
            ["Flux à travers l'isolant", "Φ_isol", fr(f["phi_isol"]), "W", "U_isol·S_f·(T_amb − T_tube)"],
        ], ["Désignation", "Symbole", "Valeur", "Unité", "Formule"])

    st.markdown("##### Vérification des hypothèses")
    afficher_verifs(frigo["verifs"])

# --------------------------------------------------------------------------- #
#  Onglet OPTIMISATION                                                         #
# --------------------------------------------------------------------------- #
with tab_o:
    t_col, e_col = st.columns([4, 1.2], vertical_alignment="center")
    t_col.subheader("Volume d'enceinte et diamètre des tubes optimaux")
    if e_col.button("🧮 Équations et démarche", key="eq_o", width="stretch"):
        equations.dialog_optim()
    st.caption("On cherche le **plus petit volume** qui refroidit les boissons dans le "
               "temps visé (frigo le plus compact), dans la limite d'un frigo "
               "américain. Le diamètre n'a presque pas d'effet thermique : on retient "
               "le **plus petit diamètre normalisé** qui respecte les contraintes "
               "hydrauliques. T₀, V₁, T_amb, T_c et D viennent de la barre latérale ; s = constante.")
    c = st.columns(4)
    c[0].number_input("Nombre de boissons N", min_value=1, max_value=200, step=1, key="o_N")
    c[1].number_input("Température du tube T_tube (°C)", step=0.5, key="o_T_tube")
    c[2].number_input("Temps visé (h)", min_value=0.1, step=0.5, key="o_t_vise")
    c[3].number_input("Température cible T_f (°C)", step=0.5, key="o_Tf")
    with st.expander("Contraintes et hypothèses d'optimisation"):
        c = st.columns(5)
        c[0].number_input("V_max (L)", min_value=10.0, step=10.0, key="k_V_max",
                          help="Frigo américain, ex. Samsung RS68 : 634 L")
        c[1].number_input("Remplissage max (%)", min_value=1.0, max_value=100.0,
                          step=5.0, key="k_phi_max")
        c[2].number_input("ΔT eau max (K)", min_value=0.1, step=0.1, key="k_dT_eau_max")
        c[3].number_input("ΔP max (Pa)", min_value=100.0, step=1000.0, key="k_dP_max")
        c[4].number_input("Re max", min_value=100.0, step=100.0, key="k_Re_max")

    K = m.ContraintesOptim(V_max=ss.k_V_max, phi_max=ss.k_phi_max / 100,
                           dT_eau_max=ss.k_dT_eau_max, dP_max=ss.k_dP_max,
                           Re_max=ss.k_Re_max)
    opt = m.calcul_optimisation(ss.o_N, ss.o_T_tube, ss.o_t_vise, ss.o_Tf, ss.T0,
                                ss.V1, ss.T_amb, ss.T_c, ss.D_tube, C.s_tubes, C, K)

    cols = st.columns(2)
    for i, k in enumerate(m.CONTENANTS):
        o = opt[k]
        with cols[i]:
            st.markdown(f"#### {m.NOMS_CONTENANTS[k]}")
            if o["V_opt"] is None:
                st.error(o["statut_volume"])
            a, b = st.columns(2)
            a.metric("Volume optimal", f"{fr(o['V_opt'], 0)} L" if o["V_opt"] else "—",
                     help=f"Précision = pas du balayage ({fr(opt['dV'], 1)} L)")
            b.metric("Diamètre optimal des tubes",
                     f"{o['D_opt']} mm" if o["D_opt"] else "Aucun D valide")
            a.metric("Temps avec V_opt", m.format_h_min(o["t_Vopt"]))
            b.metric("Temps minimal (V = V_max)", m.format_h_min(o["t_Vmax"]))
            if o["V_opt"]:
                st.caption(f"Cube d'arête intérieure {fr(o['arete_cm'], 1)} cm · "
                           f"vérification avec (V_opt, D_opt) : "
                           f"{m.format_h_min(o['t_verif'])} → {o['statut_verif']}")

    bal = opt["balayage"]
    fig = go.Figure()
    for k in m.CONTENANTS:
        fig.add_scatter(x=[r["V"] for r in bal], y=[r[f"t_{k}"] for r in bal],
                        name=m.NOMS_CONTENANTS[k],
                        line=dict(color=COUL[k], width=2),
                        hovertemplate="%{y:.2f} h")
        if opt[k]["V_opt"]:
            fig.add_scatter(x=[opt[k]["V_opt"]], y=[opt[k]["t_Vopt"]],
                            mode="markers", showlegend=False,
                            marker=dict(color=COUL[k], size=11,
                                        line=dict(color="white", width=2)),
                            hovertemplate=f"V_opt {m.NOMS_CONTENANTS[k]} : "
                                          "%{x:.0f} L<extra></extra>")
    fig.add_hline(y=ss.o_t_vise, line=dict(color=GRIS, dash="dash", width=1.5),
                  annotation_text=f"Temps visé {fr(ss.o_t_vise, 1)} h",
                  annotation_position="top right")
    st.plotly_chart(style_fig(fig, "Volume de l'enceinte (L)",
                              "Temps de refroidissement (h)"),
                    width="stretch")
    st.info("Au-delà d'un certain volume, le temps ne baisse presque plus : c'est la "
            "convection naturelle autour des boissons qui limite. Le vrai levier est "
            "la température du tube.")

    st.markdown("##### Choix du diamètre de tube au volume retenu")
    st.caption("Valide si Re ≤ Re_max et ΔP ≤ ΔP_max (et D < s). "
               "Re = 4·ṁ/(π·D·μ) ; ΔP = 128·μ·L·ṁ/(π·ρ·D⁴) (Hagen-Poiseuille).")
    lignes = []
    for da, dv in zip(opt["alu"]["table_D"], opt["verre"]["table_D"]):
        lignes.append([da["D"], fr(da["Re"], 0), fr(da["dP"], 0), fr(da["U_f"], 3),
                       "✅" if da["valide"] else "❌",
                       fr(dv["Re"], 0), fr(dv["dP"], 0), fr(dv["U_f"], 3),
                       "✅" if dv["valide"] else "❌"])
    tableau(lignes, ["D (mm)", "Re alu", "ΔP alu (Pa)", "U_f alu", "Valide alu",
                     "Re verre", "ΔP verre (Pa)", "U_f verre", "Valide verre"])

    with st.expander("Calculs de dimensionnement du tube"):
        a, v = opt["alu"], opt["verre"]
        tableau([
            ["Volume retenu", "V", fr(a["V_retenu"], 1), fr(v["V_retenu"], 1), "L"],
            ["Conductance boissons → air", "N·h·S", fr(a["NhS"], 3), fr(v["NhS"], 3), "W/K"],
            ["Air à l'introduction des boissons", "T_air,0", fr(a["T_air0"]), fr(v["T_air0"]), "°C"],
            ["Puissance extraite au démarrage", "Φ_parois", fr(a["phi_parois"]), fr(v["phi_parois"]), "W"],
            ["Flux à travers l'isolant", "Φ_isol", fr(a["phi_isol"]), fr(v["phi_isol"]), "W"],
            ["Puissance max à évacuer", "Φ_max", fr(a["phi_max"]), fr(v["phi_max"]), "W"],
            ["Débit d'eau minimal", "ṁ", fr(a["mdot"], 5), fr(v["mdot"], 5), "kg/s"],
            ["Même débit", "Q_v", fr(a["Qv"], 1), fr(v["Qv"], 1), "L/h"],
            ["Longueur de tube (serpentin unique)", "L", fr(a["L"], 1), fr(v["L"], 1), "m"],
            ["Reynolds avec D_opt", "Re", fr(a["Re_opt"], 0), fr(v["Re_opt"], 0), "–"],
            ["Perte de charge avec D_opt", "ΔP", fr(a["dP_opt"], 0), fr(v["dP_opt"], 0), "Pa"],
            ["U_f avec D_opt", "U_f", fr(a["U_f_Dopt"], 3), fr(v["U_f_Dopt"], 3), "W/(m²·K)"],
            ["T_eq avec D_opt", "T_eq", fr(a["T_eq_Dopt"]), fr(v["T_eq_Dopt"]), "°C"],
            ["Temps recalculé (V, D_opt)", "t", m.format_h_min(a["t_verif"]), m.format_h_min(v["t_verif"]), "h min"],
        ], ["Désignation", "Symbole", "Canette alu", "Bouteille verre", "Unité"])

# --------------------------------------------------------------------------- #
#  Onglet CONSTANTES ET MODÈLE                                                 #
# --------------------------------------------------------------------------- #
GROUPES = [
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
         "Avec s = 80 mm, U_f ≥ 95 % de h_int sur toute la plage de volumes "
         "(paroi quasi isotherme) ; s entre 60 et 100 mm modifie le temps de "
         "refroidissement de moins de 1 %."),
    ]),
]

with tab_c:
    st.subheader("Constantes physiques (modifiables)")
    st.caption("Toute modification est prise en compte immédiatement dans les trois "
               "onglets. Le bouton « Réinitialiser » de la barre latérale remet aussi "
               "ces valeurs par défaut.")
    for titre, items in GROUPES:
        st.markdown(f"**{titre}**")
        cols = st.columns(3)
        for i, (cle, label, source) in enumerate(items):
            cols[i % 3].number_input(label, key=f"c_{cle}", format="%g",
                                     help=source or None)

    st.info("Les équations sont détaillées dans chaque onglet avec le bouton "
            "**🧮 Équations utilisées**, et les hypothèses avec le bouton **📐 Hypothèses**.")
