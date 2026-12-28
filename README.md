# 🍺 Simulateur — Réfrigérateur à absorption + four solaire

Projet Transferts Thermiques GM4 — INSA Strasbourg 2026-2027.

Réalisé par BEVERLY Thomas, CHASLOT-DENIZE Ewen et DORGLI Rayan.

Application web qui reprend le simulateur Excel `Simulateur_frigo_absorption.xlsx`
(onglets de la **boisson**, **Frigo** et **Optimisation**) : on règle les paramètres avec
des curseurs et les temps de refroidissement, les courbes et les vérifications
se mettent à jour en direct.

## Contenu du dépôt

| Fichier | Rôle |
|---|---|
| `app.py` | Interface (Streamlit) : barre latérale + 4 onglets |
| `intro.py` | Présentation au démarrage (le projet, le frigo à absorption étape par étape, schéma animé) |
| `hypotheses.py` | Écran des hypothèses de modélisation (après la présentation, bouton 📐 Hypothèses) |
| `modelisation.py` | Écran « Modélisation système » : sélecteur 2D / 3D |
| `maquette_3d.html` | Maquette 3D interactive du système (three.js, chargé depuis internet) |
| `boissons.py` | Boissons proposées (bière, coca, ice tea, vin, eau) : emoji, ρ, c_p, λ et sources |
| `savoir_plus.py` | Fenêtre « En savoir plus » : la part de l'IA et la part des étudiants |
| `equations.py` | Fenêtres « Équations utilisées » de chaque onglet (et démarche d'optimisation) |
| `model.py` | Toutes les équations, traduites cellule par cellule depuis l'Excel (indépendant de l'interface) |
| `test_model.py` | Compare `model.py` aux valeurs calculées par l'Excel |
| `requirements.txt` | Bibliothèques Python nécessaires |
| `.streamlit/config.toml` | Réglages de Streamlit (couleur, statistiques désactivées) |

## Présentation au démarrage

À l'ouverture, une présentation en 9 étapes explique le projet et le fonctionnement du
frigo à absorption (générateur, condenseur, détendeur, évaporateur, absorbeur), avec un
schéma dont la partie décrite s'allume à chaque étape.

- **Passer l'introduction** : va directement au simulateur. L'adresse prend alors
  `?intro=vue`, donc un rechargement de la page ne remontre pas la présentation.
- **📖 Présentation** (en haut) ou **📖 Revoir la présentation** (barre latérale) :
  réaffiche la présentation depuis le début.
- Après la présentation vient le **système en 3D** (sélecteur 3D / 2D). Bouton
  **🧊 Modélisation système** pour le revoir depuis le simulateur.
- Viennent ensuite les **hypothèses de modélisation** (4 pages : bière,
  enceinte, ajouts du simulateur, optimisation). Bouton **📐 Hypothèses** pour les revoir.
- Dans chaque onglet, le bouton **🧮 Équations utilisées** ouvre les équations de la page
  (et la démarche d'optimisation dans l'onglet Optimisation).

## Choix de la boisson

En haut des paramètres (barre latérale), les boutons 🍺 🥤 🧋 🍷 💧 changent la masse
volumique, la capacité thermique et la conductivité de la boisson. Le contenant et le volume
restent les mêmes, pour comparer à conditions égales. La bière garde les valeurs du rapport
(assimilée à de l'eau), donc l'eau donne le même résultat. Pour ajouter une boisson, il suffit
de compléter `boissons.py`.

## 1. Lancer l'appli sur ton ordinateur

Il faut Python 3.10 ou plus récent.

```bash
cd frigo-absorption
pip install -r requirements.txt
python -m streamlit run app.py
```

L'appli s'ouvre dans le navigateur à l'adresse <http://localhost:8501>.

Pour vérifier que le modèle Python donne les mêmes résultats que l'Excel :

```bash
pip install openpyxl
python test_model.py chemin/vers/Simulateur_frigo_absorption.xlsx
```

## 2. Mettre le code sur GitHub

1. Sur <https://github.com>, clique sur **New repository**, nomme-le par exemple
   `frigo-absorption`, coche **Public**, puis **Create repository**.
2. Sur la page du dépôt vide, clique sur **uploading an existing file** et
   glisse-dépose tous les fichiers du dossier (y compris le dossier `.streamlit`).
   Valide avec **Commit changes**.

   Ou en ligne de commande :

   ```bash
   cd frigo-absorption
   git init
   git add .
   git commit -m "Simulateur frigo à absorption"
   git branch -M main
   git remote add origin https://github.com/<ton-pseudo>/frigo-absorption.git
   git push -u origin main
   ```

## 3. Transformer l'appli en site web (Streamlit Community Cloud, gratuit)

1. Va sur <https://share.streamlit.io> et connecte-toi avec ton compte GitHub
   (clique sur **Authorize streamlit**).
2. Clique sur **Create app** puis choisis de déployer depuis un dépôt GitHub.
3. Renseigne : dépôt `<ton-pseudo>/frigo-absorption`, branche `main`,
   fichier principal `app.py`. Tu peux choisir l'adresse, par exemple
   `frigo-absorption-insa.streamlit.app`.
4. Clique sur **Deploy**. Après une à deux minutes, le site est en ligne et tu
   peux partager le lien.

À chaque fois que tu modifies un fichier sur GitHub, le site se met à jour tout seul.

> Remarque : sur l'offre gratuite, une appli qui n'a pas été ouverte depuis
> quelques jours se met en veille. Il suffit de cliquer sur le bouton de réveil
> pour la relancer (environ 30 s).

## Modèle

Les équations sont celles du rapport du groupe, avec les ajouts de la v1 de l'Excel
(couplage de N bières avec l'air de l'enceinte, optimisation du volume et du
diamètre des tubes). Elles sont détaillées dans chaque onglet de l'appli (bouton **🧮 Équations utilisées**),
les hypothèses dans l'écran **📐 Hypothèses**, et le code est commenté dans `model.py`.
