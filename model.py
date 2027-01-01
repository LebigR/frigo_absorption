"""
Modèle physique du simulateur « Réfrigérateur à absorption + bières ».

Traduction fidèle (cellule par cellule) du classeur Excel
`Simulateur_frigo_absorption.xlsx` (onglets Bière, Frigo et Optimisation).
Aucune dépendance à Streamlit : ce module peut être importé seul
(tests, notebook, autre interface).

Unités : SI dans les calculs ; les entrées utilisateur sont en °C, L, cL, mm, h
comme dans l'Excel.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, asdict

import numpy as np

NON_ATTEIGNABLE = "Non atteignable"
DEJA_FROIDE = "Boissons déjà à T_f"


# --------------------------------------------------------------------------- #
#  Constantes (cellules en bleu dans l'Excel : modifiables)                    #
# --------------------------------------------------------------------------- #
@dataclass
class Constantes:
    # Bière (propriétés de l'eau, rapport)
    rho_b: float = 1000.0      # kg/m³
    cp_b: float = 4180.0       # J/(kg·K)
    lambda_b: float = 0.6      # W/(m·K)
    # Contenant (même géométrie pour alu et verre)
    D_cont: float = 0.066      # m
    m_alu: float = 0.010       # kg
    m_verre: float = 0.220     # kg
    cp_alu: float = 903.0      # J/(kg·K)
    cp_verre: float = 750.0
    lambda_alu_c: float = 237.0  # W/(m·K)
    lambda_verre_c: float = 1.4
    e_alu_c: float = 0.0001    # m
    e_verre_c: float = 0.003   # m
    # Air de l'enceinte (≈ 5 °C, rapport)
    nu_air: float = 1.394e-5   # m²/s
    alpha_air: float = 1.962e-5  # m²/s
    lambda_air: float = 0.0245  # W/(m·K)
    Pr: float = 0.713
    g: float = 9.81
    T_K: float = 273.15
    # Frigo
    rho_air: float = 1.27      # kg/m³
    c_air: float = 1006.0      # J/(kg·K)
    lambda_tole: float = 237.0  # W/(m·K) tôle alu
    e_tole: float = 0.001      # m
    lambda_isol: float = 0.025  # W/(m·K) PU
    e_isol: float = 0.045      # m
    h_ext: float = 10.0        # W/(m²·K)
    lambda_eau: float = 0.57   # W/(m·K)
    Nu_tube: float = 3.66
    C_h: float = 1.42          # h_int = C_h·(ΔT/H)^(1/4)
    s_tubes: float = 80.0      # mm, pas entre deux tubes (valeur fixée :
    #   U_f > 93 % de h_int pour tous les volumes et toutes les températures)


@dataclass
class ContraintesOptim:
    V_max: float = 634.0        # L (frigo américain)
    phi_max: float = 0.5        # taux de remplissage max
    dT_eau_max: float = 1.0     # K
    dP_max: float = 10000.0     # Pa
    Re_max: float = 2300.0
    rho_eau: float = 1000.0     # kg/m³
    mu_eau: float = 0.00152     # Pa·s
    cp_eau: float = 4200.0      # J/(kg·K)
    diametres: tuple = (4, 5, 6, 8, 10, 12, 14, 16, 18, 22)  # mm
    n_points: int = 200


CONTENANTS = ("alu", "verre")
NOMS_CONTENANTS = {"alu": "Canette alu", "verre": "Bouteille verre"}


# --------------------------------------------------------------------------- #
#  Briques communes                                                            #
# --------------------------------------------------------------------------- #
def geometrie_biere(V1_cL: float, c: Constantes) -> dict:
    V1 = V1_cL / 1e5                                   # m³
    H = 4 * V1 / (math.pi * c.D_cont ** 2)
    S = 4 * V1 / c.D_cont + math.pi * c.D_cont ** 2 / 2
    C = {
        "alu": c.rho_b * c.cp_b * V1 + c.m_alu * c.cp_alu,
        "verre": c.rho_b * c.cp_b * V1 + c.m_verre * c.cp_verre,
    }
    return {"V1": V1, "H": H, "S": S, "C": C}


def ln_ecarts(T0: float, Tf: float, Teq: float):
    """ln[(T0 − Teq)/(Tf − Teq)] ou None si la cible n'est pas atteignable."""
    if T0 > Tf and Tf > Teq:
        return math.log((T0 - Teq) / (Tf - Teq))
    return None


def convection_biere(T0, Tf, Teq, H, c: Constantes) -> dict:
    """Churchill & Chu, cylindre vertical (onglet Bière, lignes 55-61)."""
    ln_ = ln_ecarts(T0, Tf, Teq)
    dT = (T0 - Tf) / ln_ if ln_ is not None else abs(T0 - Teq)
    T_film = Teq + dT / 2
    beta = 1 / (T_film + c.T_K)
    Ra = c.g * beta * dT * H ** 3 / (c.nu_air * c.alpha_air)
    Nu = (0.825 + 0.387 * Ra ** (1 / 6)
          / (1 + (0.492 / c.Pr) ** (9 / 16)) ** (8 / 27)) ** 2
    h = Nu * c.lambda_air / H
    return {"ln": ln_, "dT": dT, "T_film": T_film, "beta": beta,
            "Ra": Ra, "Nu": Nu, "h": h}


def efficacite_ailette(h_int, s_mm, D_mm, c: Constantes):
    m = math.sqrt(h_int / (c.lambda_tole * c.e_tole))
    l = (s_mm - D_mm) / 2000
    ml = m * l
    eta = 1.0 if ml < 1e-6 else math.tanh(ml) / ml
    return m, l, ml, eta


def resistance_eau(s_mm, D_mm, c: Constantes):
    h_eau = c.Nu_tube * c.lambda_eau / (D_mm / 1000)
    R = (s_mm / 1000) / (h_eau * math.pi * D_mm / 1000)
    return h_eau, R


def delta_T_ref(T_amb, T_c, T_tube):
    return max((T_amb - T_tube + max(T_c - T_tube, 0)) / 2, 0.1)


def U_isolant(c: Constantes):
    return 1 / (c.e_isol / c.lambda_isol + 1 / c.h_ext)


# --------------------------------------------------------------------------- #
#  Onglet FRIGO                                                                #
# --------------------------------------------------------------------------- #
def calcul_frigo(T_tube, V_L, T_amb, T_c, D_mm, s_mm, c: Constantes) -> dict:
    V = V_L / 1000
    a = V ** (1 / 3)
    S_f = 5 * a ** 2
    S_p = a ** 2
    dT_ref = delta_T_ref(T_amb, T_c, T_tube)
    h_int = c.C_h * (dT_ref / a) ** 0.25
    m, l, ml, eta = efficacite_ailette(h_int, s_mm, D_mm, c)
    h_eau, R_eau = resistance_eau(s_mm, D_mm, c)
    U_f = 1 / (1 / (h_int * eta) + R_eau)
    U_f_simple = h_int
    dU = (U_f_simple - U_f) / U_f
    K = 1 / (1 / h_int + c.e_isol / c.lambda_isol + 1 / c.h_ext)
    UfSf = U_f * S_f
    KSp = K * S_p
    G = UfSf + KSp
    T_eq = (UfSf * T_tube + KSp * T_amb) / G
    mc_enc = c.rho_air * c.c_air * V
    tau = mc_enc / G
    if T_amb <= T_c:
        t_c = 0.0                        # l'air est déjà assez froid
    elif T_c > T_eq + 0.001:
        t_c = tau * math.log((T_amb - T_eq) / (T_c - T_eq))
    else:
        t_c = NON_ATTEIGNABLE
    phi_porte = KSp * (T_amb - T_eq)
    U_isol = U_isolant(c)
    phi_isol = U_isol * S_f * (T_amb - T_tube)
    phi_perm = phi_porte + phi_isol

    verifs = [
        ("Température de fonctionnement atteignable", "T_c > T_eq", T_eq,
         T_c > T_eq, "T_c est atteinte",
         "T_c ≤ T_eq : il manque du froid, ou T_c est trop basse"),
        ("Tôle quasi isotherme (η ≈ 1)", "m·l < 0,3", ml, ml < 0.3,
         "la tôle est à la température des tubes (hypothèse du rapport)",
         "efficacité d'ailette à prendre en compte"),
        ("Résistance côté eau négligeable", "|ΔU_f| < 5 %", dU, abs(dU) < 0.05,
         "U_f ≈ h_int (simplification du rapport valable)",
         "garder le modèle complet"),
        ("Eau liquide dans les tubes", "T_tube > 0 °C", T_tube, T_tube > 0,
         "", "l'eau gèle : utiliser de l'eau glycolée"),
        ("Convection eau ≫ convection air", "h_eau / h_int > 20",
         h_eau / h_int, h_eau / h_int > 20, "", ""),
    ]
    return dict(V=V, a=a, S_f=S_f, S_p=S_p, dT_ref=dT_ref, h_int=h_int, m=m,
                l=l, ml=ml, eta=eta, h_eau=h_eau, R_eau=R_eau, U_f=U_f,
                U_f_simple=U_f_simple, dU=dU, K=K, UfSf=UfSf, KSp=KSp, G=G,
                T_eq=T_eq, mc_enc=mc_enc, tau=tau, t_c=t_c,
                phi_porte=phi_porte, U_isol=U_isol, phi_isol=phi_isol,
                phi_perm=phi_perm, T_amb=T_amb, T_c=T_c, verifs=verifs)


def courbe_frigo(fr: dict, n=200):
    t_c_min = fr["t_c"] / 60 if isinstance(fr["t_c"], float) else 0
    duree = max(4 * fr["tau"] / 60, 1.3 * t_c_min)
    t = np.linspace(0, duree, n)
    T = fr["T_eq"] + (fr["T_amb"] - fr["T_eq"]) * np.exp(-t * 60 / fr["tau"])
    return t, T


# --------------------------------------------------------------------------- #
#  Onglet BIÈRE                                                                #
# --------------------------------------------------------------------------- #
def calcul_biere(N, V1_cL, T0, Tf, V_L, fr: dict, c: Constantes) -> dict:
    geo = geometrie_biere(V1_cL, c)
    Teq, G = fr["T_eq"], fr["G"]
    conv = convection_biere(T0, Tf, Teq, geo["H"], c)
    h, S = conv["h"], geo["S"]
    res = {}
    for k in CONTENANTS:
        C = geo["C"][k]
        tau_conv = C / (h * S)
        tau_charge = N * C / G
        tau = tau_conv + tau_charge
        if conv["ln"] is not None:
            t = tau * conv["ln"]
            t1 = tau_conv * conv["ln"]
        elif T0 <= Tf:
            t = t1 = 0.0
        else:
            t = t1 = NON_ATTEIGNABLE
        res[k] = dict(C=C, tau_conv=tau_conv, tau_charge=tau_charge, tau=tau,
                      t=t, t1=t1)

    if T0 <= Tf:
        statut = DEJA_FROIDE
    elif Tf <= Teq:
        statut = "T_f inatteignable : T_eq ≥ T_f (choisir une cible plus haute)"
    else:
        statut = "OK ✓"

    Bi = h * (geo["V1"] / S) / c.lambda_b
    paroi = {"alu": c.e_alu_c / c.lambda_alu_c * h,
             "verre": c.e_verre_c / c.lambda_verre_c * h}
    V_tot = N * V1_cL / 100
    remplissage = V_tot / V_L
    inertie = {k: fr["mc_enc"] / (N * res[k]["C"]) for k in CONTENANTS}
    verifs = [
        ("Nombre de Biot : température uniforme dans la boisson", "Bi < 0,1",
         Bi, Bi < 0.1,
         "Bi = h·(V₁/S)/λ_b < 0,1 : modèle à température uniforme valable",
         "Bi ≥ 0,1 : gradient de température dans la boisson"),
        ("Régime laminaire autour de la boisson", "Ra < 10⁹", conv["Ra"],
         conv["Ra"] < 1e9, "convection naturelle laminaire",
         "régime turbulent"),
        ("Résistance de la paroi / résistance convective", "(e_c/λ_c)·h < 5 %",
         max(paroi.values()), max(paroi.values()) < 0.05,
         "la paroi du contenant est négligeable (hypothèse du rapport)",
         "paroi non négligeable"),
        ("Taux de remplissage de l'enceinte", "N·V₁/V < 50 %", remplissage,
         remplissage < 0.5, "les boissons tiennent dans l'enceinte avec de l'air autour",
         "enceinte trop pleine"),
        ("Inertie de l'air / inertie des boissons", "< 10 %",
         max(inertie.values()), max(inertie.values()) < 0.1,
         "l'air suit les boissons quasi instantanément (modèle couplé valable)",
         "inertie de l'air non négligeable"),
        ("Température d'équilibre de l'enceinte", "T_eq < T_f", Teq, Teq < Tf,
         "l'enceinte peut descendre sous la température cible",
         "T_eq ≥ T_f : la boisson n'atteindra jamais la cible"),
    ]
    return dict(geo=geo, conv=conv, res=res, statut=statut, Bi=Bi, paroi=paroi,
                V_tot=V_tot, remplissage=remplissage, inertie=inertie,
                verifs=verifs, T_eq=Teq, G=G, T0=T0, Tf=Tf, N=N)


def courbe_biere(bi: dict, n=200):
    ts = [bi["res"][k]["t"] for k in CONTENANTS]
    if all(isinstance(x, float) for x in ts):
        duree = max(1.3 * max(ts) / 3600, 0.5)
    else:
        duree = max(3 * bi["res"]["verre"]["tau"] / 3600, 0.5)
    t = np.linspace(0, duree, n)
    T = {k: bi["T_eq"] + (bi["T0"] - bi["T_eq"])
         * np.exp(-t * 3600 / bi["res"][k]["tau"]) for k in CONTENANTS}
    return t, T


# --------------------------------------------------------------------------- #
#  Onglet OPTIMISATION                                                         #
# --------------------------------------------------------------------------- #
def _temps_couple(N, C, h, S, G, ln_):
    tau = C / (h * S) + N * C / G
    return tau, (tau * ln_ / 3600 if ln_ is not None else None)


def dimensionner_tubes(N, r, geo, kk, T_tube, t_vise, Tf, T0, T_amb, D_ref, s_mm,
                       c: Constantes, k: ContraintesOptim) -> dict:
    """Débit d'eau, choix du diamètre et vérification pour un volume retenu.

    r : ligne du balayage (UfSf, KSp, S_f, h_int, h) ; kk : "alu" ou "verre".
    """
    C = geo["C"][kk]
    NhS = N * r["h"] * geo["S"]
    T_air0 = ((r["UfSf"] * T_tube + r["KSp"] * T_amb + NhS * T0)
              / (r["UfSf"] + r["KSp"] + NhS))
    phi_parois = r["UfSf"] * (T_air0 - T_tube)
    phi_isol = U_isolant(c) * r["S_f"] * (T_amb - T_tube)
    phi_max = phi_parois + phi_isol
    mdot = phi_max / (k.cp_eau * k.dT_eau_max)
    L = r["S_f"] / (s_mm / 1000)
    m_fin = math.sqrt(r["h_int"] / (c.lambda_tole * c.e_tole))

    def U_f_avec(D):
        ml = m_fin * (s_mm - D) / 2000
        eta = 1.0 if ml < 1e-6 else math.tanh(ml) / ml
        _, R = resistance_eau(s_mm, D, c)
        return 1 / (1 / (r["h_int"] * eta) + R)

    table_D = []
    for D in k.diametres:
        Dm = D / 1000
        Re = 4 * mdot / (math.pi * Dm * k.mu_eau)
        dP = 128 * k.mu_eau * L * mdot / (math.pi * k.rho_eau * Dm ** 4)
        ok = Re <= k.Re_max and dP <= k.dP_max and D < s_mm
        table_D.append(dict(D=D, Re=Re, dP=dP, U_f=U_f_avec(D), valide=ok))
    D_valides = [d["D"] for d in table_D if d["valide"]]
    D_opt = min(D_valides) if D_valides else None

    # Vérification avec (V retenu, D_opt)
    D_ret = D_opt if D_opt is not None else D_ref
    U_f2 = U_f_avec(D_ret)
    UfSf2 = U_f2 * r["S_f"]
    Teq2 = (UfSf2 * T_tube + r["KSp"] * T_amb) / (UfSf2 + r["KSp"])
    conv2 = convection_biere(T0, Tf, Teq2, geo["H"], c)
    tau2, t2 = _temps_couple(N, C, conv2["h"], geo["S"], UfSf2 + r["KSp"],
                             conv2["ln"])
    if t2 is None:
        statut_verif = NON_ATTEIGNABLE
    else:
        statut_verif = "OK ✓" if t2 <= t_vise + 0.01 else "NON ✗ t > t_visé"
    return dict(
        NhS=NhS, T_air0=T_air0, phi_parois=phi_parois, phi_isol=phi_isol,
        phi_max=phi_max, mdot=mdot, Qv=mdot * 3600 / k.rho_eau * 1000, L=L,
        table_D=table_D, D_opt=D_opt, D_retenu=D_ret, U_f_Dopt=U_f2,
        T_eq_Dopt=Teq2,
        Re_opt=next((d["Re"] for d in table_D if d["D"] == D_opt), None),
        dP_opt=next((d["dP"] for d in table_D if d["D"] == D_opt), None),
        tau_verif=tau2, t_verif=t2, statut_verif=statut_verif)


def calcul_optimisation(N, T_tube, t_vise, Tf, T0, V1_cL, T_amb, T_c,
                        D_ref, s_mm, c: Constantes,
                        k: ContraintesOptim = ContraintesOptim()) -> dict:
    geo = geometrie_biere(V1_cL, c)
    V_min = max(N * V1_cL / 100 / k.phi_max, 1)
    n = k.n_points
    dV = (k.V_max - V_min) / (n - 1)
    V_L = np.array([V_min + i * dV for i in range(n - 1)] + [k.V_max])

    dT_ref = delta_T_ref(T_amb, T_c, T_tube)
    _, R_ref = resistance_eau(s_mm, D_ref, c)

    rows = []
    for VL in V_L:
        a = (VL / 1000) ** (1 / 3)
        S_f, S_p = 5 * a ** 2, a ** 2
        h_int = c.C_h * (dT_ref / a) ** 0.25
        _, _, _, eta = efficacite_ailette(h_int, s_mm, D_ref, c)
        U_f = 1 / (1 / (h_int * eta) + R_ref)
        K = 1 / (1 / h_int + c.e_isol / c.lambda_isol + 1 / c.h_ext)
        UfSf, KSp = U_f * S_f, K * S_p
        Teq = (UfSf * T_tube + KSp * T_amb) / (UfSf + KSp)
        conv = convection_biere(T0, Tf, Teq, geo["H"], c)
        row = dict(V=VL, a=a, S_f=S_f, S_p=S_p, h_int=h_int, eta=eta, U_f=U_f,
                   K=K, UfSf=UfSf, KSp=KSp, T_eq=Teq, dT=conv["dT"],
                   Ra=conv["Ra"], Nu=conv["Nu"], h=conv["h"])
        for kk in CONTENANTS:
            tau, t = _temps_couple(N, geo["C"][kk], conv["h"], geo["S"],
                                   UfSf + KSp, conv["ln"])
            row[f"tau_{kk}"] = tau
            row[f"t_{kk}"] = t
        rows.append(row)

    out = {"V_min": V_min, "dV": dV, "dT_ref": dT_ref, "balayage": rows,
           "V_max": k.V_max}
    for kk in CONTENANTS:
        valides = [r["V"] for r in rows
                   if r[f"t_{kk}"] is not None and r[f"t_{kk}"] <= t_vise]
        V_opt = min(valides) if valides else None
        i = ([r["V"] for r in rows].index(V_opt) if V_opt is not None
             else len(rows) - 1)
        r = rows[i]
        t_Vopt = r[f"t_{kk}"] if V_opt is not None else None
        t_Vmax = rows[-1][f"t_{kk}"]

        hyd = dimensionner_tubes(N, r, geo, kk, T_tube, t_vise, Tf, T0, T_amb,
                                 D_ref, s_mm, c, k)

        out[kk] = dict(
            V_opt=V_opt,
            arete_cm=(V_opt / 1000) ** (1 / 3) * 100 if V_opt else None,
            t_Vopt=t_Vopt, t_Vmax=t_Vmax,
            statut_volume=("OK ✓" if V_opt is not None else
                           "Non atteignable : allonger t_visé ou baisser T_tube"),
            V_retenu=r["V"], **hyd,
        )
    return out


def format_h_min(t_h):
    """3.297 h → '3 h 18 min' (même arrondi que l'Excel)."""
    if not isinstance(t_h, (int, float)) or t_h is None:
        return "—"
    mins = round(t_h * 60)
    return f"{mins // 60} h {mins % 60:02d} min"


def constantes_par_defaut() -> dict:
    return asdict(Constantes())
