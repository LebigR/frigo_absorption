"""
Affichage : nombres et durées au format français, tableaux, graphiques, et les trois
dessins du mode simple (frise des heures, barres, matériel à l'échelle).

Les dessins sont du HTML mis en forme par style.css. Chaque information portée par une
couleur est aussi écrite en toutes lettres.
"""
import math
import re
from html import escape

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import model as m
import reglages

# Couleurs des contenants dans les graphiques : les mêmes en thème clair et en thème sombre
# (contraste d'au moins 3 avec les deux fonds, et daltonisme vérifiés)
COUL = {"alu": "#2878d0", "verre": "#cf5f14"}
TIRET = {"alu": "solid", "verre": "dash"}      # le trait aussi change, pas que la couleur
GRIS = "#6f8296"
POLICE_MALVOYANT = "Atkinson Hyperlegible Next, sans-serif"


# --------------------------------------------------------------------------- #
#  Nombres et durées                                                           #
# --------------------------------------------------------------------------- #
EXPOSANTS = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def fr(x, d=2):
    """Nombre au format français : virgule décimale, 7,31·10⁵ pour les très grands nombres."""
    if x is None or isinstance(x, str):
        return x if isinstance(x, str) else "—"
    if x != 0 and (abs(x) >= 1e5 or abs(x) < 1e-3):
        mant, exp = f"{x:.{d}e}".split("e")
        return f"{mant.replace('.', ',')}·10{str(int(exp)).translate(EXPOSANTS)}".replace("-", "−")
    return f"{x:,.{d}f}".replace(",", "\u00a0").replace(".", ",").replace("-", "−")


def typo(texte):
    """Espaces insécables du français : « 4 h 54 » et « 6 °C » ne sont jamais coupés, un
    « ? » ne se retrouve jamais seul au début d'une ligne."""
    texte = re.sub(r" ([?!:;»%])", "\u00a0\\1", texte).replace("« ", "«\u00a0")
    texte = re.sub(r"(\d) (?=(?:°C|W|m²|cm|mm|m|cL|mL|L|h|min|s|K|g|kg|J|Pa|kPa)(?!\w))",
                   "\\1\u00a0", texte)
    return re.sub(r"(\d\u00a0h) (?=\d)", "\\1\u00a0", texte)


def court(x, d=1):
    """Nombre sans décimale inutile : 13.0 → « 13 », 6.5 → « 6,5 »."""
    return fr(round(x, d), d).rstrip("0").rstrip(",") if d else fr(x, 0)


def surface(S):
    """Surface en m², avec trois décimales si elle est petite (0,043 plutôt que 0,04)."""
    return fr(S, 3 if S < 0.0995 else 2)


def watts(x):
    """Puissance lisible : entière au-dessus de 10 W, une décimale en dessous."""
    return typo(f"{fr(x, 0 if abs(x) >= 9.95 else 1)} W")


def duree(t_s):
    """17665 s → « 4 h 54 » ; 2700 s → « 45 min »."""
    minutes = round(t_s / 60)
    if minutes < 60:
        return typo(f"{minutes} min")
    h, mn = divmod(minutes, 60)
    return typo(f"{h} h {mn:02d}" if mn else f"{h} h")


def temps_txt(t_s):
    """Temps donné par model.py (secondes, ou texte si la cible n'est pas atteignable)."""
    return t_s if isinstance(t_s, str) else typo(m.format_h_min(t_s / 3600))


def temps_ou_non(t_s):
    return typo(m.format_h_min(t_s / 3600)) if np.isfinite(t_s) else m.NON_ATTEIGNABLE


# --------------------------------------------------------------------------- #
#  Mode malvoyant (mise en forme : malvoyant.css)                              #
# --------------------------------------------------------------------------- #
def barre_outils():
    """Boutons en haut à droite de la page, côte à côte."""
    return st.container(key="outils", horizontal=True, horizontal_alignment="right",
                        vertical_alignment="center", gap="small")


def interrupteur_malvoyant():
    st.toggle("Mode malvoyant", key="malvoyant", on_change=reglages.changer_affichage,
              help="Agrandit les textes, les graphiques et les boutons, renforce les "
                   "contrastes et utilise une police dessinée pour les personnes qui voient "
                   "mal.")


# --------------------------------------------------------------------------- #
#  Tableaux, vérifications, graphiques                                         #
# --------------------------------------------------------------------------- #
def tableau(lignes, colonnes, alt=None):
    df = pd.DataFrame(lignes, columns=colonnes)
    if st.session_state.malvoyant:       # tableau en texte : il grandit avec la page
        st.table(df, hide_index=True, alt=alt)
    else:
        st.dataframe(df, hide_index=True, width="stretch", alt=alt)


def _mesure(critere, val):
    """Valeur obtenue, écrite dans la même unité que le critère."""
    if "%" in critere:
        return f"valeur = {fr(100 * val, 1)} %"
    if "T_" in critere:
        return f"{'T_eq' if 'T_eq' in critere else 'T_tube'} = {fr(val)} °C"
    return f"valeur = {fr(val, 3 if abs(val) < 1 else 1)}"


def afficher_verifs(verifs):
    """Résumé en une ligne ; le détail de chaque vérification est dans le volet."""
    n = sum(1 for v in verifs if not v[3])
    s = "s" if n > 1 else ""
    titre = (f"❌ {n} hypothèse{s} non vérifiée{s} sur {len(verifs)}" if n
             else f"✅ {len(verifs)} hypothèses vérifiées sur {len(verifs)}")
    with st.expander(titre, expanded=n > 0):
        for nom, critere, val, bon, msg_ok, msg_ko in verifs:
            msg = msg_ok if bon else msg_ko
            st.markdown(typo(f"{'✅' if bon else '❌'} **{nom}** ({critere}) : "
                             f"{_mesure(critere, val)}."
                             + (f" {msg[0].upper()}{msg[1:]}." if msg else "")))


def style_fig(fig, x_titre, y_titre, hauteur=400):
    grand = st.session_state.malvoyant
    # la couleur des textes est celle du thème, clair ou sombre
    texte = dict(size=22, family=POLICE_MALVOYANT) if grand else dict(size=14)
    fig.update_layout(
        height=hauteur * (1.35 if grand else 1), margin=dict(l=10, r=10, t=30, b=10),
        hovermode="x unified", hoverlabel_font=texte,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, font=texte),
        xaxis_title=x_titre, yaxis_title=y_titre,
        separators=", ", font=texte,
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
    )
    fig.update_xaxes(showgrid=False, tickfont=texte, title_font=texte)
    fig.update_yaxes(tickfont=texte, title_font=texte)
    if grand:
        fig.update_annotations(font=texte)
        fig.update_traces(line_width=5, selector=dict(type="scatter"))
        fig.update_traces(marker_size=17, selector=dict(type="scatter", mode="markers"))
        fig.update_shapes(line_width=3)
    return fig


def fig_boisson(r, technique=True):
    """Courbe T(t) de la boisson dans les deux contenants. technique=True ajoute T_eq."""
    Tf, B = st.session_state.Tf, r.B
    fig = go.Figure()
    for k in m.CONTENANTS:
        nom, tk = m.NOMS_CONTENANTS[k], r.refroid[k]["t"]
        fig.add_scatter(x=r.refroid["temps"] / 3600, y=r.refroid[k]["T"], name=nom,
                        line=dict(color=COUL[k], width=2.5, dash=TIRET[k]),
                        hovertemplate="%{y:.1f} °C")
        if np.isfinite(tk) and tk > 0:
            fig.add_scatter(x=[tk / 3600], y=[Tf], mode="markers", showlegend=False,
                            marker=dict(color=COUL[k], size=11,
                                        line=dict(color="white", width=2)),
                            hovertemplate=f"{nom} : cible atteinte en {duree(tk)}"
                                          "<extra></extra>")
    fig.add_hline(y=Tf, line=dict(color=GRIS, dash="dash", width=1.5),
                  annotation_text=f"Cible {court(Tf)} °C", annotation_position="top left")
    if technique:
        T_eq = r.biere["T_eq"]
        fig.add_hline(y=T_eq, line=dict(color=GRIS, dash="dot", width=1),
                      annotation_text=f"T_eq {fr(T_eq, 1)} °C",
                      annotation_position="bottom right")
    return style_fig(fig, "Temps (h)", f"Température {B['du']} (°C)")


def graphique(fig, alt):
    """alt : ce que montre le graphique, pour les lecteurs d'écran."""
    st.plotly_chart(fig, width="stretch", alt=alt, config={"displayModeBar": False})


def html(contenu):
    st.markdown(contenu, unsafe_allow_html=True)


# --------------------------------------------------------------------------- #
#  Frise des heures : une canette (ou une bouteille) par repère de temps        #
# --------------------------------------------------------------------------- #
# Du bleu (froid) à l'ambre puis au rouge (chaud), en °C
ECHELLE = [(0, (11, 74, 158)), (3, (21, 96, 189)), (6, (52, 136, 222)),
           (8, (148, 200, 238)), (9.5, (236, 224, 190)), (13, (242, 162, 27)),
           (20, (224, 89, 27)), (30, (176, 42, 29))]


def couleur(T):
    """Couleur associée à une température."""
    T = min(max(T, ECHELLE[0][0]), ECHELLE[-1][0])
    for (T1, c1), (T2, c2) in zip(ECHELLE, ECHELLE[1:]):
        if T <= T2:
            u = (T - T1) / (T2 - T1)
            return "#" + "".join(f"{round(a + u * (b - a)):02x}" for a, b in zip(c1, c2))


CANETTE = (
    '<svg viewBox="0 0 44 76" aria-hidden="true">'
    '<path class="metal" d="M11 7h22l2 6H9z"/>'
    '<path class="corps" d="M9 13h26l4 6v44l-4 6H9l-4-6V19z"/>'
    '<path class="bande" d="M5 33h34v15H5z"/><path class="reflet" d="M12 23v4M12 54v3"/></svg>')
BOUTEILLE = (
    '<svg viewBox="0 0 44 104" aria-hidden="true">'
    '<path class="corps" d="M17 9h10v24c0 9 9 11 9 23v39a5 5 0 0 1-5 5H13a5 5 0 0 1-5-5V56'
    'c0-12 9-14 9-23z"/><path class="bande" d="M8 66h28v17H8z"/>'
    '<rect class="metal" x="16" y="3" width="12" height="7" rx="1.5"/>'
    '<path class="reflet" d="M14 57v4M14 89v4"/></svg>')
DESSIN = {"alu": CANETTE, "verre": BOUTEILLE}


def reperes(t_fin_h):
    """Heures affichées avant l'arrivée : 6 à 7 au plus, à intervalle rond."""
    for pas in (0.25, 0.5, 1, 2, 3, 4, 6, 8, 12, 24, 48, 96, 240):
        if t_fin_h / pas <= 6.4:
            break
    return [float(h) for h in np.arange(0, t_fin_h - 0.4 * pas, pas)]


def frise(refroid, contenant, t_fin_s=None, T_cible=None):
    """Température de la boisson au fil des heures. t_fin_s = arrivée à la cible ;
    sans arrivée, on montre jusqu'où la température se stabilise."""
    temps, T = refroid["temps"] / 3600, refroid[contenant]["T"]
    if t_fin_s is not None:
        fin = t_fin_s / 3600
        heures = reperes(fin)
        # pas deux fois la même température (arrondie) à la fin
        while len(heures) > 1 and round(np.interp(heures[-1], temps, T)) == round(T_cible):
            heures.pop()
        heures.append(fin)
    else:
        heures = reperes(min(temps[-1], 24))
    cases = []
    for i, h in enumerate(heures):
        T_h = float(np.interp(h, temps, T))
        arrivee = t_fin_s is not None and i == len(heures) - 1
        texte = court(T_h, 1) if arrivee else fr(T_h, 0)
        cases.append(
            f'<li class="{"arrivee" if arrivee else ""}" style="--c:{couleur(T_h)}">'
            f'<b>{texte}\u00a0°C</b>{DESSIN[contenant]}'
            f'<span>{"départ" if i == 0 else duree(h * 3600)}</span></li>')
    html(f'<ol class="frise {contenant}" style="--n:{len(cases)}" '
         'aria-label="Température de la boisson au fil des heures">'
         + "".join(cases) + "</ol>")


# --------------------------------------------------------------------------- #
#  Barres : comparer quelques valeurs d'un coup d'œil                          #
# --------------------------------------------------------------------------- #
def barres(lignes, titre):
    """lignes = [(icône, texte, valeur écrite, valeur, classe de couleur, choisi)]"""
    haut = max((x[3] for x in lignes if math.isfinite(x[3])), default=1) or 1
    cases = []
    for icone, texte, ecrit, val, classe, choisi in lignes:
        part = 100 * val / haut if math.isfinite(val) else 0
        cases.append(
            f'<li class="{"choisi" if choisi else ""}">'
            f'<span class="nom"><i aria-hidden="true">{icone}</i>{texte}</span>'
            f'<span class="piste" aria-hidden="true"><i class="{classe}" '
            f'style="width:{max(part, 0.6):.1f}%"></i></span>'
            f'<b>{ecrit}</b></li>')
    html(f'<ul class="barres" aria-label="{escape(titre)}">' + "".join(cases) + "</ul>")


# --------------------------------------------------------------------------- #
#  Matériel à l'échelle : capteur, frigo et boisson côte à côte                 #
# --------------------------------------------------------------------------- #
def echelle(S_capteur, V_frigo, N, H_boisson, D_boisson):
    """Dessine le capteur (carré), l'intérieur du frigo (cube) avec les boissons dedans, et
    une canette de 33 cL, tous à la même échelle. Dimensions en m² / L / m."""
    a = math.sqrt(S_capteur) * 100                 # cm
    e = (V_frigo / 1000) ** (1 / 3) * 100
    h, d = H_boisson * 100, D_boisson * 100

    traits = "".join(f"M{a * k / 4:.2f} 0V{a:.2f}M0 {a * k / 4:.2f}H{a:.2f}" for k in (1, 2, 3))
    capteur = (f'<svg viewBox="0 0 {a:.2f} {a:.2f}" aria-hidden="true">'
               f'<rect class="capteur" width="{a:.2f}" height="{a:.2f}"/>'
               f'<path class="maille" d="{traits}"/></svg>')
    pas_x, pas_y = d * 1.08, h * 1.15
    par_rang, rangs = max(int(e // pas_x), 1), max(int(e // pas_y), 1)
    boites = ""
    for i in range(min(N, par_rang * rangs)):
        rang, col = divmod(i, par_rang)
        sur_ce_rang = min(N - rang * par_rang, par_rang)
        x = (e - sur_ce_rang * pas_x) / 2 + col * pas_x + (pas_x - d) / 2
        boites += (f'<rect class="boite" x="{x:.2f}" y="{e - rang * pas_y - h:.2f}" '
                   f'width="{d:.2f}" height="{h:.2f}" rx="{d * .14:.2f}"/>')
    frigo = (f'<svg viewBox="0 0 {e:.2f} {e:.2f}" aria-hidden="true">'
             f'<rect class="frigo" width="{e:.2f}" height="{e:.2f}"/>{boites}</svg>')

    def figure(largeur, dessin, nom, valeur, detail):
        return (f'<li><div class="forme"><div style="--l:{largeur / 100:.4f}">{dessin}</div>'
                f'</div><span>{nom}</span><b>{valeur}</b><small>{detail}</small></li>')

    html(f'<ul class="echelle" style="--m:{max(a, e, 14) / 100:.4f}">'
         + figure(a, capteur, "Capteur solaire", f"{surface(S_capteur)}\u00a0m²",
                  f"carré de {fr(a, 0)}\u00a0cm de côté")
         + figure(e, frigo, "Intérieur du frigo", f"{fr(V_frigo, 0)}\u00a0L",
                  f"cube de {fr(e, 0)}\u00a0cm de côté")
         + figure(6.6, CANETTE, "Une canette", "33\u00a0cL", "pour comparer")
         + '</ul><p class="note">Les trois dessins sont à la même échelle.</p>')
