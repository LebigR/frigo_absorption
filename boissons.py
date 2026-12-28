"""
Boissons proposées dans le simulateur.

Changer de boisson ne change que trois propriétés du modèle : la masse volumique
rho (kg/m³), la capacité thermique cp (J/(kg·K)) et la conductivité lam (W/(m·K)).
Le contenant (canette alu ou bouteille verre) et le volume restent les mêmes, pour
comparer les boissons à conditions égales.

Sources
- Bière : hypothèse du rapport (bière assimilée à de l'eau). La référence, inchangée.
- Eau : mêmes valeurs que dans le rapport, donc mêmes résultats que la bière.
- Coca (10,6 g de sucre pour 100 mL) et ice tea (4 g pour 100 mL) : solutions sucrées,
  corrélations de Choi et Okos (1986) à 10 °C.
- Vin (13,5 % vol) : solution eau-éthanol, écarts par rapport à l'eau donnés par
  Kannapinn et al., Applied Sciences 14 (2024) 8997 : 0,9 % en rho, 2,2 % en cp et
  11,5 % en lam.
"""

BOISSONS = {
    "biere": dict(
        nom="Bière", emoji="🍺", de="de bière", du="de la bière", la="la bière", dans="dans la bière",
        rho=1000.0, cp=4180.0, lam=0.60,
        source="Rapport : bière assimilée à de l'eau"),
    "coca": dict(
        nom="Coca", emoji="🥤", de="de coca", du="du coca", la="le coca", dans="dans le coca",
        rho=1040.0, cp=3910.0, lam=0.56,
        source="Solution sucrée à 10,6 g/100 mL (corrélations de Choi et Okos)"),
    "icetea": dict(
        nom="Ice tea", emoji="🧋", de="d'ice tea", du="de l'ice tea", la="l'ice tea", dans="dans l'ice tea",
        rho=1015.0, cp=4070.0, lam=0.58,
        source="Solution sucrée à 4 g/100 mL (corrélations de Choi et Okos)"),
    "vin": dict(
        nom="Vin", emoji="🍷", de="de vin", du="du vin", la="le vin", dans="dans le vin",
        rho=990.0, cp=4270.0, lam=0.53,
        source="Solution eau-éthanol à 13,5 % vol (Kannapinn et al., 2024)"),
    "eau": dict(
        nom="Eau", emoji="💧", de="d'eau", du="de l'eau", la="l'eau", dans="dans l'eau",
        rho=1000.0, cp=4180.0, lam=0.60,
        source="Rapport : mêmes valeurs que la bière"),
}

DEFAUT = "biere"


def etiquette(cle: str) -> str:
    b = BOISSONS[cle]
    return f"{b['emoji']} {b['nom']}"


def constantes(cle: str) -> dict:
    """Valeurs à placer dans les constantes du modèle (rho_b, cp_b, lambda_b)."""
    b = BOISSONS[cle]
    return {"rho_b": b["rho"], "cp_b": b["cp"], "lambda_b": b["lam"]}
