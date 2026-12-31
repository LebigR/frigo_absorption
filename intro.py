"""
Présentation du projet affichée au démarrage de l'application :
une suite d'étapes qui racontent le fonctionnement du système
(four solaire → frigo à absorption → circuit d'eau → enceinte → bières),
avec un schéma dont la partie expliquée s'allume à chaque étape.
"""
import base64

import streamlit as st

# Membres du groupe, par ordre alphabétique
AUTEURS = "**BEVERLY Thomas**, **CHASLOT-DENIZE Ewen** et **DORGLI Rayan**"

ORANGE = "#f47230"
BLEU = "#257de0"
GRIS = "#7a7a7a"
VERT = "#2e8b57"
TEXTE = "#1f1f1f"
TEXTE2 = "#5c5c5c"

TOUS = {"four", "gen", "cond", "det", "evap", "abs", "pompe", "sol", "vap",
        "eau", "enceinte"}


# --------------------------------------------------------------------------- #
#  Schéma du système (SVG)                                                     #
# --------------------------------------------------------------------------- #
def schema_svg(actifs=None) -> str:
    actifs = TOUS if not actifs else set(actifs)

    def g(nom, contenu):
        op = 1 if nom in actifs else 0.28
        return f'<g opacity="{op}">{contenu}</g>'

    def boite(x, y, w, h, fond, bord, titre, l1, l2=""):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" '
                f'fill="{fond}" stroke="{bord}" stroke-width="2"/>'
                f'<text x="{x + w / 2}" y="{y + 32}" text-anchor="middle" '
                f'font-size="17" font-weight="700" fill="{TEXTE}">{titre}</text>'
                f'<text x="{x + w / 2}" y="{y + 56}" text-anchor="middle" '
                f'font-size="13" fill="{TEXTE2}">{l1}</text>'
                f'<text x="{x + w / 2}" y="{y + 75}" text-anchor="middle" '
                f'font-size="13" fill="{TEXTE2}">{l2}</text>')

    def chaleur(x, y, sens, label, ancre="middle", dx=0):
        # trois petites flèches ondulées = chaleur rejetée vers l'air
        d = -1 if sens == "haut" else 1
        s = ""
        for k in (-22, 0, 22):
            x0 = x + k
            s += (f'<path d="M{x0} {y} c7 {d * 5} -7 {d * 9} 0 {d * 14} c7 {d * 5} 0 {d * 10} 0 {d * 14}" '
                  f'fill="none" stroke="{ORANGE}" stroke-width="2" '
                  f'marker-end="url(#fo)"/>')
        ty = y + d * 46 + (4 if d > 0 else 0)
        s += (f'<text x="{x + dx}" y="{ty}" text-anchor="{ancre}" font-size="13" '
              f'fill="{TEXTE2}">{label}</text>')
        return s

    def canette(x, y):
        return (f'<rect x="{x}" y="{y}" width="18" height="34" rx="4" fill="#f2a600" '
                f'stroke="#b57b00" stroke-width="1"/>'
                f'<rect x="{x + 3}" y="{y + 3}" width="12" height="5" rx="1" fill="#ffffff" opacity="0.6"/>')

    defs = (
        '<defs>'
        f'<marker id="fo" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{ORANGE}"/></marker>'
        f'<marker id="fb" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{BLEU}"/></marker>'
        f'<marker id="fv" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{VERT}"/></marker>'
        f'<marker id="fg" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{GRIS}"/></marker>'
        '</defs>'
    )

    fond = ('<rect x="1" y="1" width="998" height="478" rx="16" fill="#fbfbfa" '
            'stroke="#e3e3e3"/>'
            f'<text x="462" y="245" text-anchor="middle" font-size="13" fill="{GRIS}">Même pression totale</text>'
            f'<text x="462" y="263" text-anchor="middle" font-size="13" fill="{GRIS}">dans tout le circuit</text>')

    # Soleil + four solaire
    rayons = "".join(
        f'<line x1="{70 + 30 * c}" y1="{58 + 30 * s}" x2="{70 + 40 * c}" y2="{58 + 40 * s}" '
        f'stroke="#f2a600" stroke-width="3" stroke-linecap="round"/>'
        for c, s in [(1, 0), (-1, 0), (0, 1), (0, -1), (0.7, 0.7), (-0.7, 0.7),
                     (0.7, -0.7), (-0.7, -0.7)])
    four = (f'<circle cx="70" cy="58" r="20" fill="#f2a600"/>{rayons}'
            f'<path d="M22 128 L118 128 L104 178 L36 178 Z" fill="#3b3b3b" stroke="#222" stroke-width="1.5"/>'
            f'<rect x="30" y="122" width="80" height="8" rx="2" fill="#bfe0ff" stroke="#8fb6d9"/>'
            f'<text x="70" y="200" text-anchor="middle" font-size="14" font-weight="700" fill="{TEXTE}">Four solaire</text>'
            f'<line x1="120" y1="152" x2="200" y2="152" stroke="{ORANGE}" stroke-width="3" marker-end="url(#fo)"/>'
            f'<text x="160" y="142" text-anchor="middle" font-size="13" fill="{TEXTE2}">Q_gen</text>')

    gen = boite(205, 105, 170, 95, "#fde4d6", ORANGE, "Générateur", "chauffé par le four :",
                "le NH₃ se vaporise")
    cond = (boite(500, 105, 170, 95, "#fff3e8", ORANGE, "Condenseur", "NH₃ gaz → liquide",
                  "cède sa chaleur")
            + chaleur(585, 100, "haut", "Q_cond → air ambiant"))
    vap = (f'<line x1="375" y1="140" x2="497" y2="140" stroke="{GRIS}" stroke-width="3" marker-end="url(#fg)"/>'
           f'<text x="437" y="128" text-anchor="middle" font-size="13" fill="{TEXTE2}">NH₃ vapeur</text>'
           f'<line x1="500" y1="383" x2="378" y2="383" stroke="{BLEU}" stroke-width="3" marker-end="url(#fb)"/>'
           f'<text x="437" y="402" text-anchor="middle" font-size="13" fill="{TEXTE2}">NH₃ vapeur + H₂</text>'
           f'<line x1="375" y1="345" x2="497" y2="345" stroke="{VERT}" stroke-width="3" marker-end="url(#fv)"/>'
           f'<text x="437" y="334" text-anchor="middle" font-size="13" font-weight="700" fill="{VERT}">H₂</text>')
    det = (f'<line x1="585" y1="200" x2="585" y2="307" stroke="{GRIS}" stroke-width="3" marker-end="url(#fg)"/>'
           f'<text x="600" y="238" font-size="13" fill="{TEXTE2}">NH₃ liquide,</text>'
           f'<text x="600" y="255" font-size="13" fill="{TEXTE2}">descend par gravité</text>'
           f'<circle cx="585" cy="284" r="7" fill="#ffffff" stroke="{VERT}" stroke-width="3"/>'
           f'<text x="600" y="289" font-size="13" font-weight="700" fill="{VERT}">rencontre l’hydrogène</text>')
    evap = boite(500, 310, 170, 95, "#dcebfd", BLEU, "Évaporateur", "le NH₃ s'évapore :",
                 "il produit le froid")
    absb = (boite(205, 310, 170, 95, "#eeeeee", GRIS, "Absorbeur", "l'eau absorbe",
                  "la vapeur de NH₃")
            + chaleur(290, 410, "bas", "Q_abs → air ambiant"))
    pompe = (f'<line x1="240" y1="310" x2="240" y2="203" stroke="{GRIS}" stroke-width="3" marker-end="url(#fg)"/>'
             f'<rect x="231" y="222" width="18" height="70" rx="8" fill="#ffffff" stroke="{TEXTE}" stroke-width="1.5"/>'
             + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{TEXTE2}" stroke-width="1.5"/>'
                       for x, y, r in ((238, 282, 2.5), (243, 270, 3), (237, 258, 3.5), (242, 245, 4), (238, 232, 3.5)))
             + f'<text x="220" y="252" text-anchor="end" font-size="13" font-weight="700" fill="{TEXTE}">Pompe à bulles</text>'
             f'<text x="220" y="270" text-anchor="end" font-size="12" fill="{TEXTE2}">solution riche</text>')
    sol = (f'<line x1="340" y1="200" x2="340" y2="307" stroke="{GRIS}" stroke-width="3" stroke-dasharray="7 4" marker-end="url(#fg)"/>'
           f'<text x="324" y="282" text-anchor="end" font-size="12" fill="{TEXTE2}">solution</text>'
           f'<text x="324" y="297" text-anchor="end" font-size="12" fill="{TEXTE2}">pauvre</text>')
    eau = (f'<line x1="670" y1="338" x2="790" y2="338" stroke="{BLEU}" stroke-width="3" marker-end="url(#fb)"/>'
           f'<text x="730" y="328" text-anchor="middle" font-size="12" fill="{TEXTE2}">eau froide</text>'
           f'<text x="730" y="315" text-anchor="middle" font-size="12" font-weight="700" fill="{BLEU}">T_tube</text>'
           f'<line x1="790" y1="385" x2="673" y2="385" stroke="#8fb6d9" stroke-width="3" marker-end="url(#fb)"/>'
           f'<text x="730" y="403" text-anchor="middle" font-size="12" fill="{TEXTE2}">eau réchauffée</text>')
    tubes = "".join(f'<circle cx="{x}" cy="276" r="4" fill="#c46a2d"/>'
                    for x in range(812, 965, 16))
    tubes += "".join(f'<circle cx="806" cy="{y}" r="4" fill="#c46a2d"/>'
                     for y in range(290, 450, 16))
    enceinte = (f'<text x="887" y="232" text-anchor="middle" font-size="15" font-weight="700" fill="{TEXTE}">Enceinte (frigo)</text>'
                f'<rect x="795" y="265" width="190" height="195" rx="8" fill="#eef5fe" stroke="{BLEU}" stroke-width="2"/>'
                f'<rect x="975" y="265" width="10" height="195" fill="#d9d9d9" stroke="{GRIS}"/>'
                f'{tubes}'
                + canette(835, 405) + canette(860, 405) + canette(885, 405) + canette(910, 405)
                + f'<text x="887" y="312" text-anchor="middle" font-size="12" fill="{TEXTE2}">tôle alu + tubes cuivre</text>'
                f'<text x="887" y="328" text-anchor="middle" font-size="12" fill="{TEXTE2}">sur 5 faces, isolant PU</text>'
                f'<text x="887" y="356" text-anchor="middle" font-size="12" fill="{TEXTE2}">air ≈ T_eq</text>'
                f'<text x="887" y="392" text-anchor="middle" font-size="12" font-weight="700" fill="{TEXTE}">bières</text>'
                f'<text x="985" y="474" text-anchor="end" font-size="11" fill="{TEXTE2}">porte isolée →</text>')

    return ('<svg viewBox="0 0 1000 480" xmlns="http://www.w3.org/2000/svg" '
            'role="img" aria-label="Schéma du frigo à gaz couplé au four solaire" '
            'font-family="Arial, Helvetica, sans-serif">'
            + defs + fond
            + g("four", four) + g("gen", gen) + g("vap", vap) + g("cond", cond)
            + g("det", det) + g("evap", evap) + g("abs", absb) + g("pompe", pompe)
            + g("sol", sol) + g("eau", eau) + g("enceinte", enceinte)
            + '</svg>')


# --------------------------------------------------------------------------- #
#  Contenu des étapes                                                          #
# --------------------------------------------------------------------------- #
ETAPES = [
    dict(
        titre="🍺 Une bière fraîche grâce au soleil ?",
        actifs=None,
        texte="""
Imagine un endroit sans électricité, en plein été. On a du soleil, et des bières tièdes.

**Notre question :** peut-on refroidir une bière **uniquement avec l'énergie du soleil**, et
surtout **en combien de temps** ?

Pour y répondre, on étudie un **frigo à gaz**, c'est-à-dire un réfrigérateur à absorption à
l'ammoniac, alimenté par un **four solaire**.

Cette application est le **simulateur** du projet : elle part de l'ensoleillement à Strasbourg,
calcule les échanges thermiques jusqu'aux bières, et donne le temps pour passer de
**13 °C à 6 °C**, pour une canette en alu ou une bouteille en verre.

*Projet Transferts Thermiques GM4 — INSA Strasbourg 2026-2027.*

Réalisé par """ + AUTEURS + """.
""",
    ),
    dict(
        titre="🔭 Le système en un coup d'œil",
        actifs=None,
        texte="""
Le système complet tient en quatre blocs :

1. ☀️ **Le four solaire** concentre le rayonnement du soleil et fournit de la **chaleur**.
2. ❄️ **Le frigo à gaz** transforme cette chaleur en **froid**, sans compresseur
   électrique.
3. 💧 **Un circuit d'eau** transporte ce froid : l'eau refroidie à **T_tube** passe dans des
   tubes en cuivre soudés sur les parois de l'enceinte.
4. 🍺 **L'enceinte** (le frigo lui-même) refroidit son air, et l'air refroidit les bières.

Les étapes suivantes détaillent le cœur du système : **le frigo à gaz**.
""",
    ),
    dict(
        titre="❓ Un frigo qui marche… à la chaleur ?",
        actifs={"gen", "abs", "pompe", "sol"},
        texte="""
Un frigo classique fonctionne avec un **compresseur électrique**. Le frigo à gaz
(Platen-Munters, type Electrolux) n'en a pas : il fonctionne avec une **source de chaleur**.
On le trouve par exemple dans les camping-cars.

Trois fluides circulent dedans :
- l'**ammoniac (NH₃)**, le **frigorigène** : c'est lui qui produit le froid en s'évaporant ;
- l'**eau (H₂O)**, l'**absorbant** : elle dissout très bien l'ammoniac ;
- l'**hydrogène (H₂)**, le **gaz auxiliaire** : il permet à l'ammoniac de s'évaporer à basse
  température.

Grâce à l'hydrogène, la **pression totale est la même partout**. Il n'y a donc **ni pompe
mécanique, ni détendeur, ni aucune pièce mobile** : le frigo est totalement silencieux.
""",
    ),
    dict(
        titre="① Le générateur : le soleil entre en jeu",
        actifs={"four", "gen", "vap", "pompe"},
        texte="""
Le **four solaire** chauffe le **générateur** (ou bouilleur), vers **180 °C**. Il contient une
solution d'eau riche en ammoniac.

L'ammoniac est beaucoup plus volatil que l'eau : sous l'effet de la chaleur **Q_gen**, il se
**sépare de l'eau et se vaporise**. C'est la **désorption**.

Les bulles de vapeur montent dans un tube étroit et entraînent le liquide avec elles, comme
dans une cafetière italienne : c'est la **pompe à bulles**, qui fait circuler la solution sans
moteur.

On obtient :
- de la **vapeur d'ammoniac**, qui part vers le condenseur ;
- une **solution pauvre** en ammoniac, qui redescend vers l'absorbeur.
""",
    ),
    dict(
        titre="② Le condenseur, puis l'hydrogène",
        actifs={"vap", "cond", "det"},
        texte="""
**Au condenseur**, la vapeur d'ammoniac chaude cède sa chaleur **Q_cond** à l'air ambiant à
travers des ailettes, et redevient **liquide**. Elle descend ensuite par gravité.

**À l'entrée de l'évaporateur**, l'ammoniac liquide **rencontre l'hydrogène**. La pression
totale ne change pas, mais l'ammoniac n'en représente plus qu'une petite partie : sa
**pression partielle** chute.

$$P_{totale} = P_{NH_3} + P_{H_2}$$

C'est elle qui fixe la température d'évaporation : l'ammoniac peut maintenant s'évaporer à
**très basse température**. L'hydrogène joue le rôle du **détendeur** d'un frigo classique.
""",
    ),
    dict(
        titre="③ L'évaporateur : là où le froid est produit",
        actifs={"det", "evap", "eau"},
        texte="""
Dans l'**évaporateur**, l'ammoniac **s'évapore dans l'hydrogène**. Pour changer d'état, il a
besoin d'énergie : la **chaleur latente de vaporisation**. Il la prend au milieu qui l'entoure,
ici **l'eau du circuit**.

➡️ L'eau ressort **refroidie à T_tube** : c'est la **puissance frigorifique Q_froid**,
c'est-à-dire tout ce qui intéresse nos bières.

L'efficacité du frigo se mesure par le **COP** :

$$COP = \\frac{Q_{froid}}{Q_{gen}} \\approx 0{,}2$$

C'est peu : 100 W de chaleur donnent environ 20 W de froid. Mais cette chaleur est
**gratuite**, c'est celle du soleil.
""",
    ),
    dict(
        titre="④ L'absorbeur : on referme la boucle",
        actifs={"vap", "abs", "pompe", "sol"},
        texte="""
Le mélange **ammoniac + hydrogène** arrive dans l'**absorbeur**. Il y rencontre la **solution
pauvre** revenue du générateur : l'eau **absorbe l'ammoniac**, mais pas l'hydrogène.

- L'**hydrogène**, resté seul, **retourne à l'évaporateur**.
- La **solution**, redevenue **riche**, repart vers le générateur par la pompe à bulles.

L'absorption dégage de la chaleur **Q_abs**, évacuée vers l'air.

**Bilan d'énergie du frigo :**

$$Q_{gen} + Q_{froid} = Q_{cond} + Q_{abs}$$

Toute l'énergie qui entre arrive sous forme de **chaleur** : il n'y a pas d'électricité.
""",
    ),
    dict(
        titre="⑤ Du froid jusqu'à la bière",
        actifs={"eau", "enceinte"},
        texte="""
L'eau froide circule dans des **tubes en cuivre** soudés sur une **tôle d'alu** qui tapisse
5 faces de l'enceinte. La 6ᵉ face, la porte, est seulement isolée.

La chaleur des bières doit traverser toute une **chaîne de résistances thermiques** :

**bière** → *convection naturelle* → **air de l'enceinte** → *convection naturelle* →
**tôle alu** (ailette) → *conduction* → **tube** → *convection laminaire* → **eau froide**

En parallèle, de la chaleur entre par la **porte isolée** (conduction dans le PU) et par
l'isolant des parois.

Le bilan donne une **température d'équilibre T_eq** de l'air, et une **constante de temps τ**
pour les bières :

$$T(t) = T_{eq} + (T_0 - T_{eq})\\,e^{-t/\\tau}$$
""",
    ),
    dict(
        titre="🧮 Ce que fait le simulateur",
        actifs=None,
        texte="""
**Le calcul suit la chaleur :** l'ensoleillement et la surface du capteur donnent la chaleur
fournie au générateur, le **COP** donne le froid disponible, puis on en déduit la température
de l'eau **T_tube** et le temps de refroidissement. L'intérieur du frigo à gaz n'est pas
détaillé : il est résumé par son COP.

**Comment utiliser l'application :**
- **Barre latérale** : choisis la boisson et l'**ensoleillement**, puis règle la température
  extérieure, la surface du capteur, le volume de l'enceinte, le nombre de boissons…
- 🍺 **Boisson** : temps de refroidissement (canette alu ou bouteille verre) et courbe T(t).
- ☀️ **Soleil** : froid disponible selon l'ensoleillement et température de l'eau T_tube.
- ❄️ **Frigo** : température d'équilibre, coefficients d'échange, mise en froid, puissance.
- 🎯 **Optimisation** : **surface de capteur nécessaire** pour un temps visé, avec le volume
  d'enceinte et le diamètre des tubes qui vont avec.
- 📚 **Constantes** : toutes les propriétés physiques, modifiables.
- 🧮 **Équations utilisées** : dans chaque onglet, un bouton affiche les équations de la page.

Juste après : le **système en 3D**, puis les **hypothèses de modélisation**. Tu peux tout
revoir à tout moment avec les boutons **📖 Présentation**, **🧊 Modélisation système** et
**📐 Hypothèses**.
""",
    ),
]


# --------------------------------------------------------------------------- #
#  Navigation entre les écrans : "intro" (présentation), "modele" (système en   #
#  3D ou 2D), "hyp" (hypothèses), "app" (simulateur)                            #
# --------------------------------------------------------------------------- #
def ecran_courant() -> str:
    ss = st.session_state
    if "ecran" not in ss:
        # ?intro=vue dans l'adresse : présentation déjà vue dans cet onglet
        ss.ecran = "app" if st.query_params.get("intro") == "vue" else "intro"
        ss.etape = 0
        ss.retour_app = False
    return ss.ecran


def aller(i):
    st.session_state.etape = i


def lancer_simulateur():
    st.session_state.ecran = "app"
    st.session_state.etape = 0
    st.query_params["intro"] = "vue"


def vers_modele():
    """De la fin de la présentation (ou du début des hypothèses) vers la 3D."""
    st.session_state.update(ecran="modele", modele_direct=False)


def vers_hypotheses():
    """Du système en 3D vers les hypothèses."""
    st.session_state.ecran = "hyp"
    st.session_state.etape = 0


def retour_presentation():
    """Du système en 3D vers la dernière étape de la présentation."""
    st.session_state.ecran = "intro"
    st.session_state.etape = len(ETAPES) - 1


def ouvrir_presentation():
    """Callback du bouton « Présentation » du simulateur."""
    st.session_state.update(ecran="intro", etape=0, retour_app=True)


def ouvrir_hypotheses():
    """Callback du bouton « Hypothèses » du simulateur."""
    st.session_state.update(ecran="hyp", etape=0, retour_app=True)


def ouvrir_modele():
    """Callback du bouton « Modélisation système » du simulateur."""
    st.session_state.update(ecran="modele", retour_app=True, modele_direct=True)


def afficher_schema(actifs=None):
    svg = schema_svg(actifs).encode("utf-8")
    st.markdown(
        '<img alt="Schéma du frigo à gaz couplé au four solaire" '
        'style="width:100%;height:auto" src="data:image/svg+xml;base64,'
        + base64.b64encode(svg).decode() + '"/>',
        unsafe_allow_html=True)


def bouton_sortie(label_passer, key, derniere=False):
    """Bouton « Passer » / « Retour au simulateur » / « Lancer le simulateur »."""
    ss = st.session_state
    if derniere:
        label, typ = "🚀 Lancer le simulateur", "primary"
    elif ss.get("retour_app"):
        label, typ = "↩ Retour au simulateur", "secondary"
    else:
        label, typ = label_passer, "secondary"
    st.button(label, on_click=lancer_simulateur, type=typ, width="stretch", key=key)


def afficher():
    ss = st.session_state
    n = len(ETAPES)
    i = min(ss.get("etape", 0), n - 1)
    etape = ETAPES[i]

    haut = st.columns([4, 1])
    haut[0].caption("PRÉSENTATION DU PROJET · Frigo à absorption + four solaire")
    with haut[1]:
        bouton_sortie("Passer l'introduction ⏭", "intro_skip_top")
    st.progress((i + 1) / n, text=f"Étape {i + 1} / {n}")

    gauche, droite = st.columns([4, 7], gap="large")
    with gauche:
        st.header(etape["titre"])
        st.markdown(etape["texte"])
    with droite:
        afficher_schema(etape["actifs"])
        if etape["actifs"]:
            st.caption("Les éléments en surbrillance sont ceux décrits à cette étape.")

    st.write("")
    b = st.columns([1, 1.6, 2.4, 1.4])
    b[0].button("◀ Précédent", on_click=aller, args=(i - 1,), disabled=i == 0,
                width="stretch")
    if i < n - 1:
        b[1].button("Suivant ▶", on_click=aller, args=(i + 1,), type="primary",
                    width="stretch")
    else:
        b[1].button("Suivant : le système en 3D ▶", on_click=vers_modele,
                    type="primary", width="stretch")
    with b[3]:
        bouton_sortie("Passer l'introduction ⏭", "intro_skip_bas")
