"""
Écran « Hypothèses de modélisation » : affiché après la présentation et
réaffichable avec le bouton « 📐 Hypothèses ».

Chaque hypothèse = (énoncé, justification ou vérification, origine).
Origine : "rapport" = hypothèse du rapport du groupe ; "simu" = ajoutée par le
simulateur (choix supplémentaire pour traiter N bières, l'optimisation, etc.).
"""
import streamlit as st

import intro

ETAPES = [
    dict(
        titre="🍺 Hypothèses — Refroidissement de la bière",
        intro="Modèle « à constante localisée » : chaque bière est un bloc à température "
              "uniforme qui échange avec l'air de l'enceinte par convection naturelle.",
        items=[
            ("Bière assimilée à de l'eau",
             "ρ = 1000 kg/m³, c_p = 4180 J/(kg·K), λ_b = 0,6 W/(m·K).", "rapport"),
            ("Contenant = cylindre de diamètre D = 6,6 cm, entièrement entouré d'air",
             "Diamètre standard d'une canette. Les deux disques échangent aussi : "
             "S = 4V₁/D + πD²/2 et H = 4V₁/(πD²). Même géométrie pour la bouteille.",
             "rapport"),
            ("Bière et contenant forment un seul ensemble à la même température",
             "Capacité C = (m·c_p)_bière + (m·c_p)_contenant. ✅ Vérifié : la résistance "
             "de la paroi (e/λ)·h reste inférieure à 5 % de celle de l'air.", "rapport"),
            ("Température uniforme dans la bière",
             "✅ Vérifié par le nombre de Biot : Bi = h·(V₁/S)/λ_b ≈ 0,08 < 0,1. "
             "Valable tant que T_ef ≥ −5 °C environ (h < 4,9 W/(m²·K)).", "rapport"),
            ("Air de l'enceinte à température uniforme T_ef",
             "L'air entoure toutes les bières à la même température.", "rapport"),
            ("Convection naturelle, air au repos : cylindre vertical (Churchill et Chu)",
             "Longueur caractéristique = hauteur H de la canette. ✅ Régime laminaire : "
             "Ra ≈ 7·10⁵ < 10⁹.", "rapport"),
            ("Propriétés de l'air prises à T_film ≈ 5 °C",
             "ν = 1,394·10⁻⁵ m²/s, α = 1,962·10⁻⁵ m²/s, λ_air = 0,0245 W/(m·K), "
             "Pr = 0,713. Faible variation entre 0 et 13 °C.", "rapport"),
            ("Rayonnement négligé (enceinte cloisonnée)",
             "Bières et parois sont à des températures proches.", "rapport"),
            ("Seule la convection de l'air limite l'échange",
             "Sa résistance est très grande devant celles de la bière et du contenant.",
             "rapport"),
            ("Températures : T₀ = 13 °C au départ, cible T_f = 6 °C",
             "Valeurs par défaut, modifiables dans la barre latérale.", "rapport"),
        ],
    ),
    dict(
        titre="☀️ Hypothèses — Soleil, capteur et frigo à gaz",
        intro="Le soleil fixe la puissance de froid disponible, et donc la température T_tube "
              "de l'eau des tubes : T_tube est un résultat, plus une donnée d'entrée.",
        items=[
            ("Quatre niveaux d'ensoleillement à Strasbourg",
             "Très ensoleillé 780, ensoleillé 650, peu ensoleillé 425, nuageux 170 W/m². "
             "Rayonnement direct en milieu de journée, été 2025 (Open-Meteo, "
             "Strasbourg-Entzheim). Chaque niveau est la moyenne d'un quart des journées.",
             "simu"),
            ("Seul le rayonnement direct compte",
             "Un four solaire concentre le soleil : il n'utilise pas la lumière diffusée par "
             "les nuages. Le capteur est supposé orienté vers le soleil.", "simu"),
            ("Ensoleillement constant pendant le refroidissement",
             "Pas de passage de nuage ni de variation entre midi et le soir. Le temps de "
             "chauffe du générateur n'est pas compté.", "simu"),
            ("Surface du capteur : S = 0,4 m² pour le calcul de base",
             "Par temps ensoleillé, le générateur reçoit 138 W, comme un frigo à absorption "
             "de 95 L du commerce (Dometic RM 8400 : 135 W). Valeur modifiable dans la barre "
             "latérale ; l'onglet Optimisation calcule la surface nécessaire.", "simu"),
            ("Rendement du capteur : η = η₀ − U·(T_e − T_ext)/G",
             "η₀ = 0,648 et U = 0,483 W/(m²·K), mesurés sur un petit capteur "
             "cylindro-parabolique (Kalogirou et al.). ⚠️ À confirmer : la droite est "
             "prolongée au-delà des températures testées, surtout par temps nuageux.", "simu"),
            ("Fluide chaud à T_e = 180 °C à l'entrée du capteur",
             "C'est l'ordre de grandeur de la température du générateur d'un frigo à gaz "
             "(175 à 215 °C mesurés). Pertes des tuyaux entre capteur et générateur "
             "négligées.", "simu"),
            ("Frigo à gaz standard : COP = 0,20, constant",
             "Mesuré entre 0,11 et 0,26 sur un frigo ammoniac-eau-hydrogène (Najjaran et "
             "al.). ⚠️ Valeur provisoire, modifiable dans l'onglet Constantes.", "simu"),
            ("Le frigo se règle à T_tube = 2 °C quand il y a assez de soleil",
             "C'est la valeur du rapport : en dessous, l'eau gèlerait dans les tubes. S'il "
             "manque du froid, T_tube remonte jusqu'à équilibrer la chaleur qui entre.",
             "simu"),
            ("Démarrage : pleine puissance tant que le froid manque",
             "Des boissons tièdes demandent plus de froid que des boissons froides. L'eau des "
             "tubes descend alors peu à peu jusqu'à 2 °C. ✅ Comparé à un calcul pas à pas "
             "sur 324 cas : moins de 2 % d'écart si le froid suffit, 10 % au plus sinon.",
             "simu"),
        ],
    ),
    dict(
        titre="❄️ Hypothèses — Enceinte du frigo",
        intro="On cherche la température d'équilibre de l'air et le temps de mise en froid "
              "de l'enceinte, en fonction du volume V et de la température du tube.",
        items=[
            ("Enceinte cubique de volume V",
             "Arête a = V^(1/3), S_froide = 5·V^(2/3), S_porte = V^(2/3).", "rapport"),
            ("Paroi : tôle d'alu 1 mm + tubes cuivre soudés, isolant PU 45 mm derrière",
             "Les tubes sont parcourus par l'eau refroidie par le frigo à gaz. "
             "5 faces sont refroidies, la porte est seulement isolée.", "rapport"),
            ("Air de l'enceinte à température uniforme T",
             "Air bien mélangé par la convection naturelle.", "rapport"),
            ("Température de l'eau des tubes constante = T_tube",
             "T_tube est calculée à partir du soleil (page précédente). Elle n'est plus chaude "
             "qu'au démarrage, si le froid manque. Épaisseur du tube négligée (D_i = D_e = D).",
             "rapport"),
            ("Tôle refroidie par conduction directe vers les tubes",
             "Entre deux tubes, la tôle se comporte comme une ailette de demi-largeur "
             "l = (s − D)/2, avec un pas s = 80 mm.", "rapport"),
            ("Paroi quasi isotherme : U_f ≈ h_int",
             "Le rapport prend η = 1 et néglige la résistance de l'eau. Le simulateur garde "
             "le modèle complet (η et R_eau). ✅ L'écart n'est que d'environ 4 %, ce qui "
             "valide la simplification.", "rapport"),
            ("Eau en écoulement laminaire établi : Nu = 3,66",
             "h_eau ≈ 210 W/(m²·K) ≫ h_int ≈ 3 W/(m²·K).", "rapport"),
            ("Convection naturelle air/paroi : h_int = 1,42·(ΔT_ref/H)^(1/4)",
             "Corrélation simplifiée pour l'air, paroi verticale de hauteur H = a. ΔT_ref "
             "(non défini dans le rapport) = moyenne des écarts air/tube au début et à la "
             "fin de la mise en froid. Limite : s'il fait froid dehors, h_int baisse un peu.",
             "simu"),
            ("Porte : convection intérieure + conduction PU + convection extérieure",
             "1/K = 1/h_int + e_isol/λ_isol + 1/h_ext avec h_ext = 10 W/(m²·K), "
             "d'où K ≈ 0,45 à 0,5 W/(m²·K).", "rapport"),
            ("Pertes à travers l'isolant des 5 faces froides négligées",
             "Elles sont absorbées par les tubes sans réchauffer l'air. Le simulateur les "
             "calcule seulement pour estimer la puissance froid.", "rapport"),
            ("Seule l'inertie de l'air compte pour la mise en froid",
             "Inertie de la tôle et des clayettes négligée, d'où une mise en froid très "
             "rapide de l'enceinte vide : c'est une limite du modèle.", "rapport"),
            ("T_ext = 20 °C = température initiale de l'air de l'enceinte",
             "Le frigo est dehors, près du capteur. Valeur modifiable. À Strasbourg, la "
             "moyenne annuelle va de 5 °C (minimales) à 15 °C (maximales), "
             "source Météo-France.", "rapport"),
        ],
    ),
    dict(
        titre="➕ Hypothèses ajoutées par le simulateur",
        intro="Pour aller plus loin que le rapport (plusieurs boissons, choix du "
              "contenant), le simulateur ajoute les hypothèses suivantes.",
        items=[
            ("Coca, ice tea, vin ou eau à la place de la bière",
             "Seules ρ, c_p et λ_b changent ; volume et contenant restent les mêmes. "
             "Coca et ice tea = eau sucrée (10,6 et 4 g pour 100 mL), vin = eau + éthanol "
             "à 13,5 % vol. L'eau donne le même résultat que la bière, puisque le rapport "
             "assimile la bière à de l'eau. Bulles négligées.", "simu"),
            ("Plusieurs bières : air en équilibre instantané",
             "L'air a une inertie négligeable : il s'équilibre à chaque instant entre les "
             "bières et les parois. Deux résistances en série : 1/(N·h·S) et 1/G_fr, d'où "
             "τ = τ_conv + N·C/G_fr. ✅ Inertie de l'air < 10 % de celle des bières.",
             "simu"),
            ("Le volume total N × 33 cL n'entre pas dans H et S",
             "Chaque bière garde sa géométrie de canette ; N agit via le réchauffement de "
             "l'air. Avec une seule bière et G_fr grand, on retrouve la formule du rapport.",
             "simu"),
            ("Deux contenants comparés : canette alu ou bouteille verre",
             "Alu : 10 g, c_p = 903 J/(kg·K). Verre : 220 g, c_p = 750 J/(kg·K). Seule la "
             "capacité thermique C change.", "simu"),
            ("Taux de remplissage de l'enceinte ≤ 50 %",
             "Il doit rester de l'air autour des bières pour la convection naturelle.",
             "simu"),
            ("Pas de thermostat sur l'air de l'enceinte",
             "L'air tend vers T_eq (inférieure à T_f) : la cible 6 °C est un seuil atteint "
             "au temps t, pas une consigne. Si T_eq ≥ T_f, la cible n'est pas atteignable.",
             "simu"),
            ("Pas d'ouverture de porte, bières sans contact avec les parois",
             "Pas d'apport d'air chaud ni de conduction par les clayettes.", "simu"),
            ("Pas des tubes fixé à s = 80 mm",
             "✅ U_f ≥ 95 % de h_int sur toute la plage de volumes. Faire varier s de 60 à "
             "100 mm change le temps de moins de 1 %.", "simu"),
        ],
    ),
    dict(
        titre="🎯 Hypothèses de l'optimisation",
        intro="L'onglet Optimisation cherche la plus petite surface de capteur qui refroidit "
              "les bières dans le temps visé, puis le diamètre de tube adapté.",
        items=[
            ("Volume cherché entre V_min et V_max",
             "V_min = N·V₁/50 % (remplissage maximal), V_max = 634 L (taille d'un frigo "
             "américain, ex. Samsung RS68). Balayage de 200 volumes.", "simu"),
            ("Critère : la plus petite surface de capteur telle que t = t_visé",
             "Une enceinte trop petite ne tient pas le délai, une enceinte trop grande laisse "
             "entrer plus de chaleur. On teste 200 volumes et on garde le meilleur.", "simu"),
            ("Le diamètre est choisi sur des critères hydrauliques",
             "Son effet thermique est négligeable (rapport). Diamètres normalisés de 4 à "
             "22 mm ; on retient le plus petit qui respecte les contraintes.", "simu"),
            ("Débit d'eau dimensionné sur la puissance maximale",
             "Au démarrage, bières à T₀, plus le flux à travers l'isolant, avec un "
             "échauffement de l'eau ΔT_eau ≤ 1 K.", "simu"),
            ("Écoulement laminaire et perte de charge limitée",
             "Re ≤ 2300 (cohérent avec Nu = 3,66) et ΔP ≤ 10 kPa (petite pompe de "
             "circulation). Un seul serpentin de longueur L = S_froide/s.", "simu"),
            ("Vérification finale",
             "Le temps est recalculé avec le couple (V, D) retenu.", "simu"),
        ],
    ),
]

BADGE = {"rapport": "📄 Rapport", "simu": "➕ Simulateur"}


def afficher():
    ss = st.session_state
    n = len(ETAPES)
    i = min(ss.get("etape", 0), n - 1)
    etape = ETAPES[i]

    haut = st.columns([4, 1])
    haut[0].caption("HYPOTHÈSES DE MODÉLISATION · ce que l'on suppose pour écrire les "
                    "équations du simulateur")
    with haut[1]:
        intro.bouton_sortie("Passer les hypothèses ⏭", "hyp_skip_top")
    st.progress((i + 1) / n, text=f"Hypothèses {i + 1} / {n}")

    st.header(etape["titre"])
    st.markdown(etape["intro"])
    st.caption("📄 Rapport = hypothèse du rapport du groupe · ➕ Simulateur = hypothèse "
               "ajoutée par le simulateur · ✅ = hypothèse vérifiée par un calcul "
               "(détail dans les onglets)")

    cols = st.columns(2, gap="medium")
    for k, (enonce, justif, origine) in enumerate(etape["items"]):
        with cols[k % 2].container(border=True):
            st.markdown(f"**{enonce}**  \n"
                        f"<span style='font-size:0.8rem;opacity:0.65'>{BADGE[origine]}</span>",
                        unsafe_allow_html=True)
            if justif:
                st.markdown(f"<span style='font-size:0.92rem'>{justif}</span>",
                            unsafe_allow_html=True)

    st.write("")
    b = st.columns([1, 1.6, 2.4, 1.4])
    if i == 0 and not ss.get("retour_app"):
        b[0].button("◀ Système en 3D", on_click=intro.vers_modele,
                    width="stretch")
    else:
        b[0].button("◀ Précédent", on_click=intro.aller, args=(i - 1,),
                    disabled=i == 0, width="stretch")
    if i < n - 1:
        b[1].button("Suivant ▶", on_click=intro.aller, args=(i + 1,), type="primary",
                    width="stretch")
    with b[3]:
        intro.bouton_sortie("Passer les hypothèses ⏭", "hyp_skip_bas",
                            derniere=(i == n - 1 and not ss.get("retour_app")))
