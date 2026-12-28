# 🍺 Refroidir une bière avec le soleil

![Maquette 3D du système : four solaire, cycle à absorption et frigo](apercu.png)

**Peut-on refroidir une bière uniquement avec l'énergie du soleil, et en combien de temps ?**

Pour répondre, nous étudions un **réfrigérateur à absorption** (ammoniac-eau) alimenté par un
**four solaire**, et nous avons construit un simulateur en ligne pour calculer le temps de
refroidissement.

### 👉 [Essayer le simulateur en ligne](https://frigo-absorption-insagm4.streamlit.app/)

*Projet de transferts thermiques, GM4, INSA Strasbourg, 2026-2027.*
*Réalisé par BEVERLY Thomas, CHASLOT-DENIZE Ewen et DORGLI Rayan.*

## Comment ça marche

1. ☀️ Le **four solaire** fournit de la chaleur.
2. 🔥 Cette chaleur fait fonctionner le **cycle à absorption**, qui produit du froid sans
   compresseur électrique.
3. 💧 Un **circuit d'eau** froide parcourt un serpentin de cuivre autour du frigo.
4. 🍺 L'air du frigo se refroidit, et refroidit les boissons par convection naturelle.

## Le résultat

Pour 6 bières de 33 cL, de 13 °C à 6 °C, dans un frigo de 95 L avec de l'eau à 2 °C dans les
tubes :

| Contenant | Temps de refroidissement |
|---|---|
| Canette en aluminium | **4 h 54** |
| Bouteille en verre | **5 h 27** |

C'est l'air autour des boissons qui limite la vitesse. Agrandir le frigo aide peu : le vrai
levier est la température de l'eau dans les tubes.

## Ce que propose le site

- 📖 Une **présentation** du fonctionnement du frigo, étape par étape
- 🧊 Le système complet en **maquette 3D** ou en schéma 2D
- 🥤 Le choix de la **boisson** : bière, coca, ice tea, vin ou eau
- 🎯 Une **optimisation** du volume du frigo et du diamètre des tubes
- 📐 Les **hypothèses** et les **équations** utilisées

Le modèle s'arrête au côté froid : le cycle à absorption n'est pas simulé, on suppose qu'il
maintient l'eau des tubes à température constante.

## Lancer le projet

```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

Le calcul est dans `model.py`, l'interface dans `app.py`. Fait avec Python, Streamlit, Plotly et
three.js, avec l'aide d'une IA (détails dans « En savoir plus » sur le site).
