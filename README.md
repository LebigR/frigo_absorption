# 🍺 Refroidir une bière avec le soleil

![Maquette 3D du système : four solaire, frigo à gaz et enceinte](apercu.png)

**Peut-on refroidir une bière uniquement avec l'énergie du soleil, et en combien de temps ?**

Pour répondre, nous étudions un **frigo à gaz** (absorption ammoniac-eau-hydrogène) alimenté par
un **four solaire**, et nous avons construit un simulateur en ligne pour calculer le temps de
refroidissement et la surface de capteur nécessaire.

### 👉 [Essayer le simulateur en ligne](https://frigo-absorption-insagm4.streamlit.app/)

*Projet de transferts thermiques, GM4, INSA Strasbourg, 2026-2027.*
*Réalisé par BEVERLY Thomas, CHASLOT-DENIZE Ewen et DORGLI Rayan.*

## Comment ça marche

1. ☀️ Le **four solaire** fournit de la chaleur.
2. 🔥 Cette chaleur fait fonctionner le **frigo à gaz**, qui produit du froid sans électricité
   ni pièce mobile.
3. 💧 Un **circuit d'eau** froide parcourt un serpentin de cuivre autour du frigo.
4. 🍺 L'air du frigo se refroidit, et refroidit les boissons par convection naturelle.

## Le résultat

Pour 6 bières de 33 cL, de 13 °C à 6 °C, dans un frigo de 95 L, avec un capteur de 0,4 m² par
temps ensoleillé à Strasbourg :

| Contenant | Temps de refroidissement |
|---|---|
| Canette en aluminium | **4 h 54** |
| Bouteille en verre | **5 h 27** |

Avec assez de soleil, l'eau des tubes reste à 2 °C et c'est l'air autour des boissons qui limite
la vitesse : un capteur plus grand n'y change rien. Par temps nuageux, ce capteur est trop juste :
il faut 6 h 05 pour les canettes et 6 h 46 pour les bouteilles.

## Trois façons de l'utiliser

| Mode | Pour qui | Ce qu'on voit |
|---|---|---|
| 🙂 **Simple** (par défaut) | Tout le monde | Quelques choix, une réponse, des dessins |
| 🔬 **Expert** ([lien direct](https://frigo-absorption-insagm4.streamlit.app/?mode=expert)) | Ceux qui veulent vérifier | Tous les réglages, les équations, les coefficients et les vérifications |
| 👁️ **Malvoyant** ([lien direct](https://frigo-absorption-insagm4.streamlit.app/?affichage=malvoyant)) | Ceux qui voient mal | Textes agrandis et contrastes renforcés, en simple comme en expert |

Les calculs sont les mêmes dans tous les modes. On passe de l'un à l'autre avec les interrupteurs
en haut de la page. Le site suit aussi le thème clair ou sombre du navigateur.

## Ce que propose le site

- 📖 Une **présentation** du fonctionnement du frigo, en dix étapes courtes
- 🧊 Le système complet en **maquette 3D** ou en schéma 2D
- 🥤 Le choix de la **boisson** : bière, coca, ice tea, vin ou eau
- ☀️ L'**ensoleillement** à Strasbourg (4 niveaux) et la température extérieure en entrée
- 🎯 Une **optimisation** pour un temps visé : surface du capteur, volume de l'enceinte et diamètre
  des tubes
- 📐 Les **hypothèses** et les **équations** utilisées

L'intérieur du frigo à gaz n'est pas simulé : il est résumé par son rendement, COP = 1, la moyenne
haute des machines à absorption actuelles (un petit frigo à gaz fait moins). Le rendement du four
solaire dépend de la météo : 53 % par temps ensoleillé, 19 % sous les nuages. Ces valeurs se
modifient en mode expert.

## Lancer le projet

```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

| Fichiers | Contenu |
|---|---|
| `model.py`, `soleil.py`, `boissons.py` | Les calculs : boissons et frigo, soleil et capteur, propriétés des boissons |
| `app.py`, `reglages.py` | La page principale, les valeurs par défaut et le changement de mode |
| `mode_simple.py`, `mode_expert.py` | Les onglets de chaque mode |
| `intro.py`, `comprendre.py`, `hypotheses.py`, `equations.py`, `modelisation.py`, `savoir_plus.py` | Les pages d'explication |
| `affichage.py` | Les nombres, les graphiques et les dessins |
| `style.css`, `malvoyant.css`, `theme.py`, `police_titres.css`, `police_malvoyant.css` | Les couleurs (thème clair et thème sombre) et les polices |
| `test_model.py`, `test_soleil.py` | Les vérifications des calculs |

Fait avec Python, Streamlit, Plotly et three.js, avec l'aide d'une IA (détails dans l'onglet
« Comprendre » du site, bouton « En savoir plus »). Polices sous licence libre OFL, voir
`LICENCE-polices-OFL.txt`.
