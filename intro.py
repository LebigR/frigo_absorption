"""
Introduction affichée au démarrage : dix étapes courtes, du soleil jusqu'à la boisson.

Chaque étape dit l'essentiel en deux ou trois phrases (« bref »), à côté du schéma dont la
partie expliquée s'allume. Le détail (« texte ») est dans un volet à ouvrir. Les deux
dernières étapes montrent le système en 3D, puis expliquent les modes du simulateur.
"""
from pathlib import Path

import streamlit as st

import affichage
import reglages

# Membres du groupe, par ordre alphabétique
AUTEURS = "**BEVERLY Thomas**, **CHASLOT-DENIZE Ewen** et **DORGLI Rayan**"
PROJET = "Projet de transferts thermiques, GM4, INSA Strasbourg, 2026-2027."
IMAGE_ACCUEIL = Path(__file__).with_name("accueil.webp")

# Couleurs du schéma : définies dans style.css, en clair et en sombre
ORANGE, BLEU, BLEU_CLAIR = "var(--chaleur)", "var(--froid)", "var(--froid-clair)"
VERT, GRIS = "var(--vert)", "var(--trait)"
TEXTE, TEXTE2 = "var(--encre)", "var(--texte-schema)"

# Éléments du schéma, et leur nom pour les lecteurs d'écran
NOMS = {"four": "le four solaire", "gen": "le générateur", "vap": "la vapeur d'ammoniac",
        "cond": "le condenseur", "det": "la rencontre avec l'hydrogène",
        "evap": "l'évaporateur", "gaz": "la boucle d'hydrogène", "abs": "l'absorbeur",
        "pompe": "la pompe à bulles", "sol": "le retour de l'eau vers l'absorbeur",
        "eau": "le circuit d'eau froide", "enceinte": "l'intérieur du frigo"}


# --------------------------------------------------------------------------- #
#  Schéma du système (SVG)                                                     #
# --------------------------------------------------------------------------- #
def schema_svg(actifs=None) -> str:
    """Sans « actifs » : schéma complet, avec toutes les grandeurs du rapport.
    Avec « actifs » (étapes de l'introduction) : seuls ces éléments sont allumés, et il y a
    moins de mots, écrits plus gros."""
    complet = not actifs
    actifs = set(NOMS) if complet else set(actifs)
    taille_titre, taille, petit, inter = (19, 15, 14, 20) if complet else (23, 20, 18.5, 22)
    demi = 85 if complet else 88                      # demi-largeur des quatre boîtes
    G, D = 290, 585                                   # milieu des boîtes, à gauche et à droite

    def g(nom, contenu):
        return f'<g opacity="{1 if nom in actifs else 0.25}">{contenu}</g>'

    def texte(x, y, lignes, t=taille, couleur=TEXTE2, gras=False, ancre="middle", pas=inter):
        gras = ' font-weight="700"' if gras else ""
        return "".join(
            f'<text x="{x}" y="{y + i * pas}" text-anchor="{ancre}" font-size="{t}" '
            f'fill="{couleur}"{gras}>{ligne}</text>' for i, ligne in enumerate(lignes))

    def boite(x, y, fond, bord, titre, lignes):
        return (f'<rect x="{x - demi}" y="{y}" width="{2 * demi}" height="95" rx="12" '
                f'fill="{fond}" stroke="{bord}" stroke-width="2.5"/>'
                + texte(x, y + 31, [titre], taille_titre, TEXTE, True)
                + texte(x, y + 57, lignes))

    def fleche(x1, y1, x2, y2, couleur, marque, pointille=False):
        tirets = ' stroke-dasharray="7 4"' if pointille else ""
        return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{couleur}" '
                f'stroke-width="3"{tirets} marker-end="url(#{marque})"/>')

    def chaleur(x, y, sens, symbole):
        # trois petites flèches ondulées = chaleur rejetée vers l'air
        d = -1 if sens == "haut" else 1
        s = "".join(
            f'<path d="M{x + k} {y} c7 {d * 5} -7 {d * 9} 0 {d * 14} c7 {d * 5} 0 {d * 10} 0 {d * 14}" '
            f'fill="none" stroke="{ORANGE}" stroke-width="2" marker-end="url(#fo)"/>'
            for k in (-22, 0, 22))
        return s + texte(x, y + d * 46 + (0 if d < 0 else 6 if complet else 10),
                         ["chaleur rejetée dans l'air" + (f" ({symbole})" if complet else "")])

    def canette(x, y):
        return (f'<rect x="{x}" y="{y}" width="18" height="34" rx="4" fill="#f2a600" '
                f'stroke="{TEXTE}" stroke-width="1.2"/>'
                f'<rect x="{x + 3}" y="{y + 3}" width="12" height="5" rx="1" fill="#ffffff" opacity="0.6"/>')

    defs = "<defs>" + "".join(
        f'<marker id="{nom}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" '
        f'markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c}"></path></marker>'
        for nom, c in (("fo", ORANGE), ("fb", BLEU), ("fv", VERT), ("fg", GRIS),
                       ("fc", BLEU_CLAIR))) + "</defs>"

    # Soleil + four solaire
    rayons = "".join(
        f'<line x1="{70 + 30 * c}" y1="{58 + 30 * s}" x2="{70 + 40 * c}" y2="{58 + 40 * s}" '
        f'stroke="#f2a600" stroke-width="3" stroke-linecap="round"/>'
        for c, s in [(1, 0), (-1, 0), (0, 1), (0, -1), (0.7, 0.7), (-0.7, 0.7),
                     (0.7, -0.7), (-0.7, -0.7)])
    four = (f'<circle cx="70" cy="58" r="20" fill="#f2a600"/>{rayons}'
            f'<path d="M22 128 L118 128 L104 178 L36 178 Z" fill="var(--four)" stroke="{TEXTE}" stroke-width="1.5"/>'
            f'<rect x="30" y="122" width="80" height="8" rx="2" fill="#bfe0ff" stroke="#6f93b5"/>'
            + texte(70, 203, ["Four solaire"], taille_titre - 2, TEXTE, True)
            + fleche(120, 152, G - demi - 5, 152, ORANGE, "fo")
            + texte(158, 142, ["chaleur"])
            + (texte(155, 173, ["Q_gen"], 13) if complet else ""))

    # Frigo à gaz
    gen = boite(G, 105, "var(--boite-chaude)", ORANGE, "Générateur",
                ["chauffé par le four :", "l'ammoniac s'évapore"] if complet else
                ["l'ammoniac", "s'évapore"])
    cond = (boite(D, 105, "var(--boite-tiede)", ORANGE, "Condenseur", ["l'ammoniac", "redevient liquide"])
            + chaleur(D, 100, "haut", "Q_cond"))
    evap = boite(D, 310, "var(--boite-froide)", BLEU, "Évaporateur",
                 ["l'ammoniac s'évapore :", "il produit le froid"] if complet else
                 ["l'ammoniac", "produit le froid"])
    absb = (boite(G, 310, "var(--boite-neutre)", GRIS, "Absorbeur", ["l'eau absorbe", "l'ammoniac"])
            + chaleur(G, 410, "bas", "Q_abs"))
    milieu = (G + D) / 2
    vap = (fleche(G + demi, 146, D - demi - 3, 146, GRIS, "fg")
           + texte(milieu, 118 if complet else 112, ["vapeur", "d'ammoniac"], petit))
    gaz = (fleche(D - demi, 383, G + demi + 3, 383, BLEU, "fb")
           + fleche(G + demi, 345, D - demi - 3, 345, VERT, "fv")
           + texte(milieu, 335 if complet else 333, ["hydrogène"], petit, VERT, True)
           + texte(milieu, 403 if complet else 406, ["ammoniac", "+ hydrogène"], petit))
    det = (fleche(D, 200, D, 307, GRIS, "fg")
           + texte(D + 15, 233, ["ammoniac liquide,", "descend par gravité"] if complet else
                   ["ammoniac liquide"], ancre="start")
           + f'<circle cx="{D}" cy="282" r="7" fill="var(--carte)" stroke="{VERT}" stroke-width="3"/>'
           + texte(D + 15, 287 if complet else 273,
                   ["rencontre l'hydrogène"] if complet else ["rencontre", "l'hydrogène"],
                   couleur=VERT, gras=True, ancre="start"))
    pompe = (fleche(240, 310, 240, 203, GRIS, "fg")
             + f'<rect x="231" y="222" width="18" height="70" rx="8" fill="var(--carte)" stroke="{TEXTE}" stroke-width="1.5"/>'
             + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{TEXTE2}" stroke-width="1.5"/>'
                       for x, y, r in ((238, 282, 2.5), (243, 270, 3), (237, 258, 3.5), (242, 245, 4), (238, 232, 3.5)))
             + texte(220, 252, ["Pompe à bulles"] if complet else ["Pompe", "à bulles"],
                     couleur=TEXTE, gras=True, ancre="end")
             + (texte(220, 271, ["solution riche"], ancre="end") if complet else ""))
    sol = (fleche(340, 200, 340, 307, GRIS, "fg", True)
           + (texte(325, 280, ["solution", "pauvre"], ancre="end") if complet else
              texte(354, 244, ["l'eau", "redescend"], ancre="start")))

    # Circuit d'eau et intérieur du frigo
    eau = (fleche(D + demi, 338, 790, 338, BLEU, "fb")
           + (texte(730, 309, ["T_tube"], couleur=BLEU, gras=True) if complet else "")
           + texte(732, 328 if complet else 325, ["eau froide"], petit)
           + fleche(790, 385, D + demi + 3, 385, BLEU_CLAIR, "fc")
           + texte(732, 407, ["eau", "réchauffée"], petit))
    tubes = "".join(f'<circle cx="{x}" cy="276" r="4" fill="var(--tube)"/>'
                    for x in range(812, 965, 16))
    tubes += "".join(f'<circle cx="806" cy="{y}" r="4" fill="var(--tube)"/>'
                     for y in range(290, 450, 16))
    enceinte = (texte(887, 246, ["Intérieur du frigo"], taille_titre - 2, TEXTE, True)
                + f'<rect x="795" y="265" width="190" height="195" rx="8" fill="var(--boite-frigo)" stroke="{BLEU}" stroke-width="2.5"/>'
                f'<rect x="975" y="265" width="10" height="195" fill="var(--porte)" stroke="{GRIS}"/>{tubes}'
                + canette(835, 415) + canette(863, 415) + canette(891, 415) + canette(919, 415)
                + (texte(891, 312, ["tôle alu + tubes cuivre", "sur 5 faces, isolant PU"], 14)
                   + texte(891, 362, ["air ≈ T_eq"], 14)
                   + texte(985, 480, ["porte isolée ↑"], 13, ancre="end") if complet else
                   texte(893, 312, ["tubes froids"]) + texte(893, 352, ["air froid"]))
                + texte(891, 402, ["boissons"], couleur=TEXTE, gras=True))

    alt = "Schéma du frigo à absorption couplé au four solaire."
    if not complet:
        alt += " En couleur : " + ", ".join(NOMS[n] for n in NOMS if n in actifs) + "."
    return (f'<svg viewBox="0 0 1000 490" role="img" aria-label="{alt}">{defs}'
            '<rect x="1" y="1" width="998" height="488" rx="16" fill="var(--carte)" stroke="var(--filet)"/>'
            + (texte(462, 246, ["Même pression totale", "dans tout le circuit"], 14)
               if complet else "")
            + g("four", four) + g("gen", gen) + g("vap", vap) + g("cond", cond)
            + g("det", det) + g("evap", evap) + g("gaz", gaz) + g("abs", absb)
            + g("pompe", pompe) + g("sol", sol) + g("eau", eau) + g("enceinte", enceinte)
            + "</svg>")


def afficher_schema(actifs=None, cadre=None):
    """cadre = (x, y, largeur, hauteur) : partie du schéma montrée seule sur un téléphone, où
    le schéma entier serait trop petit pour être lu."""
    style = ""
    if cadre:
        style = ' style="' + ";".join(f"--{n}:{v}" for n, v in zip("xywh", cadre)) + '"'
    st.markdown(f'<div class="schema{" zoom" if cadre else ""}"{style}>{schema_svg(actifs)}</div>',
                unsafe_allow_html=True)


def afficher_blocs():
    """Le système en quatre blocs, du soleil à la boisson (orange = chaleur, bleu = froid)."""
    st.markdown('<ol class="blocs">' + "".join(
        f'<li class="{classe}"><i aria-hidden="true">{icone}</i>'
        f'<div><b>{nom}</b><span>{role}</span></div></li>'
        for classe, icone, nom, role in BLOCS) + "</ol>", unsafe_allow_html=True)


# --------------------------------------------------------------------------- #
#  Contenu des étapes                                                          #
# --------------------------------------------------------------------------- #
# Le système en quatre blocs : (couleur, icône, nom, rôle)
BLOCS = [
    ("chaud", "☀️", "Le four solaire", "Il concentre les rayons du soleil et fournit de la "
                                       "chaleur."),
    ("froid", "❄️", "Le frigo à gaz", "Il transforme cette chaleur en froid, sans électricité."),
    ("froid", "💧", "Le circuit d'eau", "Une eau très froide circule contre les parois du frigo."),
    ("froid", "🍺", "L'intérieur du frigo", "Les parois refroidissent l'air, et l'air refroidit "
                                            "les boissons."),
]

# actifs = éléments allumés dans le schéma ; cadre = partie montrée sur un téléphone
ETAPES = [
    dict(
        titre="🍺 Une bière fraîche grâce au soleil ?",
        bref=("Pas d'électricité, beaucoup de soleil et des boissons tièdes. Peut-on les "
              "refroidir, et en combien de temps ?"),
        texte="""
Imagine un endroit sans électricité, en plein été. On a du soleil, et des bières tièdes.

**Notre question :** peut-on refroidir une bière **uniquement avec l'énergie du soleil**, et
surtout **en combien de temps** ?

Pour y répondre, on étudie un **frigo à gaz**, c'est-à-dire un réfrigérateur à absorption à
l'ammoniac, alimenté par un **four solaire**.

Cette application est le **simulateur** du projet : elle part de l'ensoleillement à Strasbourg,
calcule les échanges thermiques jusqu'aux bières, et donne le temps pour passer de
**13 °C à 6 °C**, pour une canette en alu ou une bouteille en verre.
""",
    ),
    dict(
        titre="🔭 Le système en un coup d'œil",
        bref=("Le soleil chauffe un four. Cette chaleur fait marcher un frigo sans électricité, "
              "et le frigo refroidit les boissons."),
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
        actifs={"gen", "abs", "pompe", "sol"}, cadre=(95, 90, 385, 400),
        bref=("Un frigo classique a besoin d'un moteur électrique. Celui-ci a seulement besoin de "
              "chaleur, comme les frigos de camping-car. Aucune pièce ne bouge : il est "
              "silencieux."),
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
        titre="🔥 Le générateur : le soleil entre en jeu",
        actifs={"four", "gen", "vap", "pompe"}, cadre=(0, 8, 505, 312),
        bref=("Le four chauffe un mélange d'eau et d'ammoniac. L'ammoniac s'évapore le premier et "
              "quitte l'eau : c'est lui qui va produire le froid."),
        texte="""
Le **four solaire** chauffe le **générateur** (ou bouilleur), vers **180 °C**. Il contient une
solution d'eau riche en ammoniac.

L'ammoniac est beaucoup plus volatil que l'eau : sous l'effet de la chaleur **Q_gen**, il se
**sépare de l'eau et se vaporise**. C'est la **désorption**.

Les bulles de vapeur montent dans un tube étroit et entraînent le liquide avec elles, comme
dans une cafetière électrique à filtre : c'est la **pompe à bulles**, qui fait circuler la
solution sans moteur.

On obtient :
- de la **vapeur d'ammoniac**, qui part vers le condenseur ;
- une **solution pauvre** en ammoniac, qui redescend vers l'absorbeur.
""",
    ),
    dict(
        titre="💨 Le condenseur, puis l'hydrogène",
        actifs={"vap", "cond", "det"}, cadre=(375, 20, 385, 300),
        bref=("La vapeur d'ammoniac refroidit au contact de l'air et redevient liquide. Elle "
              "rencontre ensuite un autre gaz, l'hydrogène, qui lui permet de s'évaporer à très "
              "basse température."),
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
        titre="❄️ L'évaporateur : là où le froid est produit",
        actifs={"det", "evap", "eau"}, cadre=(480, 195, 325, 250),
        bref=("En s'évaporant, l'ammoniac prend de la chaleur à l'eau qui l'entoure, un peu comme "
              "la sueur rafraîchit la peau en séchant. L'eau ressort froide."),
        texte="""
Dans l'**évaporateur**, l'ammoniac **s'évapore dans l'hydrogène**. Pour changer d'état, il a
besoin d'énergie : la **chaleur latente de vaporisation**. Il la prend au milieu qui l'entoure,
ici **l'eau du circuit**.

➡️ L'eau ressort **refroidie à T_tube**. La chaleur qu'elle a cédée chaque seconde est la
**puissance frigorifique Q_froid** : c'est elle qui intéresse nos bières.

L'efficacité du frigo se mesure par le **COP** :

$$COP = \\frac{Q_{froid}}{Q_{gen}} = 1$$

Nous prenons un COP de 1 : 100 W de chaleur donnent 100 W de froid. C'est la moyenne haute des
machines à absorption actuelles, un petit frigo à gaz fait moins. Et cette chaleur est
**gratuite**, c'est celle du soleil.
""",
    ),
    dict(
        titre="🧽 L'absorbeur : on referme la boucle",
        actifs={"gaz", "abs", "pompe", "sol"}, cadre=(95, 190, 410, 298),
        bref=("L'eau absorbe à nouveau l'ammoniac, comme une éponge, et le mélange repart vers le "
              "générateur. Tout recommence, tant qu'il y a du soleil."),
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
        titre="🍺 Du froid jusqu'à la boisson",
        actifs={"eau", "enceinte"}, cadre=(668, 222, 332, 248),
        bref=("L'eau froide circule dans des tubes collés aux parois du frigo. Les parois "
              "refroidissent l'air, et l'air refroidit les boissons. Cette dernière étape est la "
              "plus lente."),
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
        titre="🧊 Le système complet en 3D",
        bref="Fais tourner la maquette, ouvre la porte du frigo et clique sur un élément pour "
             "savoir à quoi il sert.",
    ),
    dict(
        titre="🎛️ Deux modes : simple ou expert",
        bref="Le simulateur calcule le temps de refroidissement à partir de tes choix. Il a "
             "deux modes, avec exactement les mêmes calculs.",
        texte="""
**Le calcul suit la chaleur :** l'ensoleillement et la surface du capteur donnent la chaleur
fournie au générateur, le **COP** donne le froid disponible, puis on en déduit la température
de l'eau **T_tube** et le temps de refroidissement. L'intérieur du frigo à gaz n'est pas
détaillé : il est résumé par son COP.

**Les onglets :**
- 🍺 **Ma boisson** : temps de refroidissement, en canette alu ou en bouteille en verre.
- 🎯 **Optimisation** : pour un temps visé, trois grandeurs optimales : la **surface du
  capteur**, le **volume de l'enceinte** et le **diamètre des tubes**.
- 📖 **Comprendre** : cette présentation, le système en 3D, les hypothèses, la part de l'IA et
  les mots à connaître.

**En plus dans le mode expert :**
- **Barre latérale** : tous les réglages, dont la température de fonctionnement du frigo et le
  diamètre des tubes.
- ☀️ **Soleil** : froid disponible selon l'ensoleillement et température de l'eau T_tube.
- ❄️ **Frigo** : température d'équilibre, coefficients d'échange, mise en froid, puissance.
- 📚 **Constantes** : toutes les propriétés physiques, modifiables.
- 🧮 **Équations utilisées** : dans chaque onglet de calcul, un bouton affiche les équations.
""",
    ),
]


# --------------------------------------------------------------------------- #
#  Navigation entre les écrans : "intro" (introduction), "modele" (système en   #
#  3D ou 2D), "hyp" (hypothèses), "app" (simulateur)                            #
# --------------------------------------------------------------------------- #
def ecran_courant() -> str:
    ss = st.session_state
    if "ecran" not in ss:
        # ?intro=vue dans l'adresse : introduction déjà vue dans cet onglet ;
        # ?mode=expert : lien direct vers le mode expert
        direct = st.query_params.get("intro") == "vue" or "mode" in st.query_params
        ss.ecran = "app" if direct else "intro"
        ss.etape = 0
        ss.retour_app = False
    return ss.ecran


def aller(i):
    st.session_state.etape = i


def lancer_simulateur():
    st.session_state.update(ecran="app", etape=0)
    st.query_params["intro"] = "vue"


def lancer_mode(expert):
    reglages.ouvrir_mode(expert)
    st.session_state["onglet"] = reglages.BOISSON
    lancer_simulateur()


def ouvrir_presentation():
    st.session_state.update(ecran="intro", etape=0, retour_app=True)


def ouvrir_hypotheses():
    st.session_state.update(ecran="hyp", retour_app=True)


def ouvrir_modele():
    st.session_state.update(ecran="modele", retour_app=True)


def bouton_sortie(key, width="content"):
    """Quitter l'introduction, ou revenir au simulateur si on en vient."""
    retour = st.session_state.get("retour_app")
    st.button("Retour au simulateur" if retour else "Aller au simulateur",
              on_click=lancer_simulateur, width=width, key=key,
              icon=":material/arrow_back:" if retour else ":material/skip_next:")


def outils(sortie=True):
    """En haut à droite de chaque page : le mode malvoyant et la sortie."""
    with affichage.barre_outils():
        affichage.interrupteur_malvoyant()
        if sortie:
            bouton_sortie("sortie_haut")


# --------------------------------------------------------------------------- #
#  Affichage des étapes                                                        #
# --------------------------------------------------------------------------- #
def _titre(etape):
    st.title(affichage.typo(etape["titre"]), anchor=False)


def _bref(etape):
    st.markdown(f'<p class="bref">{affichage.typo(etape["bref"])}</p>', unsafe_allow_html=True)


def _detail(etape, titre="Voir le détail"):
    with st.expander(titre, expanded=st.session_state.expert):
        st.markdown(affichage.typo(etape["texte"]))


def _accueil(etape):
    outils(sortie=False)
    gauche, droite = st.columns([6, 7], gap="large", vertical_alignment="center")
    with gauche:
        titre = affichage.typo(etape["titre"].split(" ", 1)[1])
        st.markdown(f'<h1 class="accueil">{titre}</h1>', unsafe_allow_html=True)
        _bref(etape)
        st.space("small")
        st.button("Voir comment ça marche", on_click=aller, args=(1,), type="primary",
                  width="stretch", icon=":material/play_arrow:")
        bouton_sortie("sortie_accueil", width="stretch")
    droite.image(IMAGE_ACCUEIL, width="stretch",
                 alt="Maquette du système : le soleil éclaire un four solaire, relié à un frigo "
                     "à absorption, qui refroidit l'eau circulant autour d'un frigo ouvert "
                     "contenant six canettes.")
    _detail(etape, "Le projet en détail")
    st.markdown(f'<p class="pied">{PROJET}<br>Réalisé par '
                + AUTEURS.replace("**", "") + ".</p>", unsafe_allow_html=True)


def _etape(etape):
    # mode malvoyant : le schéma passe sous le texte, sur toute la largeur
    gauche, droite = ((st.container(), st.container()) if st.session_state.malvoyant else
                      st.columns([5, 8], gap="large"))
    with gauche:
        _titre(etape)
        _bref(etape)
        _detail(etape)
    with droite:
        if "actifs" in etape:
            afficher_schema(etape["actifs"], etape["cadre"])
            st.caption(affichage.typo("En couleur : ce que cette étape explique."))
        else:
            afficher_blocs()


def _systeme_3d(etape):
    import modelisation                     # ici, car modelisation utilise aussi ce fichier
    _titre(etape)
    _bref(etape)
    modelisation.contenu()


def _modes(etape):
    _titre(etape)
    _bref(etape)
    a, b = st.columns(2, gap="medium")
    with a, st.container(key="carte_simple", height="stretch"):
        st.header("🙂 Mode simple", anchor=False)
        st.markdown(affichage.typo("""
Pour découvrir, **sans rien connaître au sujet**.
- Tu choisis la boisson, le nombre et la météo.
- Tu vois ta boisson refroidir, heure par heure.
- Tu peux chercher le matériel qu'il te faut pour être prêt à l'heure.
"""))
        st.button("Ouvrir le mode simple", on_click=lancer_mode, args=(False,),
                  type="primary", width="stretch", key="ouvrir_simple")
    with b, st.container(key="carte_expert", height="stretch"):
        st.header("🔬 Mode expert", anchor=False)
        st.markdown(affichage.typo("""
Pour **comprendre et vérifier les calculs**.
- Tu as accès à tous les réglages, jusqu'aux constantes physiques.
- Tu vois les équations, les coefficients d'échange et les vérifications.
- Tu as trois onglets en plus : Soleil, Frigo et Constantes.
"""))
        st.button("Ouvrir le mode expert", on_click=lancer_mode, args=(True,),
                  width="stretch", key="ouvrir_expert")
    st.markdown(affichage.typo("""
- **Changer de mode :** interrupteur **Mode expert**, en haut du simulateur. Tes choix sont gardés.
- **Tu vois mal ?** L'interrupteur **Mode malvoyant**, en haut de chaque page, agrandit les textes
  et renforce les contrastes. Il marche avec les deux modes.
- **Les hypothèses que nous avons faites** sont dans l'onglet **📖 Comprendre** du simulateur, avec
  le bouton **📐 Voir les hypothèses**.
"""))
    _detail(etape, "Ce que contient chaque onglet")


def afficher():
    n = len(ETAPES)
    i = min(st.session_state.get("etape", 0), n - 1)
    if i == 0:
        _accueil(ETAPES[0])
        return

    gauche, droite = st.columns([6, 5], vertical_alignment="center")
    gauche.progress((i + 1) / n, text=f"Étape {i + 1} sur {n}")
    with droite:
        outils()

    (_systeme_3d if i == n - 2 else _modes if i == n - 1 else _etape)(ETAPES[i])

    st.space("small")
    with st.container(key="precedent_suivant"):
        b = st.columns([2, 3, 4])
    b[0].button("Précédent", on_click=aller, args=(i - 1,), width="stretch",
                icon=":material/arrow_back:")
    if i < n - 1:
        b[1].button("Suivant", on_click=aller, args=(i + 1,), type="primary", width="stretch",
                    icon=":material/arrow_forward:", icon_position="right")
