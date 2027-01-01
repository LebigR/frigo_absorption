"""
Côté chaud du système : soleil → capteur → frigo à gaz → froid disponible.

Ce module ajoute au modèle de l'Excel (model.py) :
  1. l'ensoleillement (4 niveaux, données de Strasbourg) et le rendement du capteur ;
  2. le COP du frigo à gaz, d'où la puissance de froid disponible ;
  3. T_tube, qui n'est plus une entrée : l'eau des tubes est à la température qui équilibre
     le froid disponible et la chaleur à évacuer (2 °C au minimum) ;
  4. la surface de capteur nécessaire pour un temps de refroidissement visé.

Aucune dépendance à Streamlit.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

import model as m


@dataclass
class ConstantesSolaires:
    # Ensoleillement : rayonnement solaire direct moyen (W/m²)
    G_tres: float = 780.0
    G_ens: float = 650.0
    G_peu: float = 425.0
    G_nuag: float = 170.0
    # Capteur à concentration : η = η₀ − U·(T_e − T_ext)/G
    eta0: float = 0.648          # η = 55, 53, 47 et 19 % pour les quatre niveaux, à 20 °C
    U_capt: float = 0.483        # W/(m²·K)
    T_e: float = 180.0           # °C, fluide à l'entrée du capteur (retour du générateur)
    qm: float = 0.005            # kg/s
    cp_fl: float = 2100.0        # J/(kg·K), huile thermique
    # Frigo à gaz
    COP: float = 1.0             # choix du groupe : moyenne haute des machines à absorption
    T_tube_min: float = 2.0      # °C, régulation : l'eau des tubes ne doit pas geler


# clé, étiquette du menu, nom court
NIVEAUX = {
    "tres": "☀️ Très ensoleillé",
    "ens": "🌤️ Ensoleillé",
    "peu": "⛅ Peu ensoleillé",
    "nuag": "☁️ Nuageux",
}
DEFAUT = "ens"
SURFACE_DEFAUT = 0.4             # m² : 138 W au générateur par temps ensoleillé, comme un frigo
#                                  à absorption de 95 L du commerce (135 W)


def nom(cle: str) -> str:
    """« ☀️ Très ensoleillé » → « Très ensoleillé »."""
    return NIVEAUX[cle].split(" ", 1)[1]


def irradiance(cle: str, k: ConstantesSolaires) -> float:
    return getattr(k, f"G_{cle}")


# --------------------------------------------------------------------------- #
#  Capteur + frigo à gaz                                                       #
# --------------------------------------------------------------------------- #
def rendement_capteur(G, T_ext, k: ConstantesSolaires) -> float:
    if G <= 0:
        return 0.0
    return max(0.0, k.eta0 - k.U_capt * (k.T_e - T_ext) / G)


def calcul_capteur(G, S_capt, T_ext, k: ConstantesSolaires) -> dict:
    eta = rendement_capteur(G, T_ext, k)
    P_sol = G * S_capt
    Q_gen = eta * P_sol
    return dict(G=G, S=S_capt, eta=eta, P_sol=P_sol, Q_gen=Q_gen,
                T_s=k.T_e + Q_gen / (k.qm * k.cp_fl), Q_froid=k.COP * Q_gen)


# --------------------------------------------------------------------------- #
#  Refroidissement avec un froid limité par le soleil                          #
# --------------------------------------------------------------------------- #
def coefficients(T_tube, V_L, N, V1_cL, T0, Tf, T_ext, T_c, D_mm, s_mm,
                 c: m.Constantes) -> dict:
    """Conductances et coefficients de model.calcul_frigo + model.calcul_biere, en version
    vectorisée (T_tube et V_L peuvent être des tableaux)."""
    T_tube, V_L = np.broadcast_arrays(np.asarray(T_tube, float), np.asarray(V_L, float))
    geo = m.geometrie_biere(V1_cL, c)
    a = (V_L / 1000) ** (1 / 3)
    S_f, S_p = 5 * a ** 2, a ** 2
    dT_ref = np.maximum((T_ext - T_tube + np.maximum(T_c - T_tube, 0)) / 2, 0.1)
    h_int = c.C_h * (dT_ref / a) ** 0.25
    ml = np.sqrt(h_int / (c.lambda_tole * c.e_tole)) * (s_mm - D_mm) / 2000
    eta = np.where(np.abs(ml) < 1e-6, 1.0, np.tanh(ml) / np.where(ml == 0, 1, ml))
    _, R_eau = m.resistance_eau(s_mm, D_mm, c)
    UfSf = S_f / (1 / (h_int * eta) + R_eau)
    KSp = S_p / (1 / h_int + c.e_isol / c.lambda_isol + 1 / c.h_ext)
    G_fr = UfSf + KSp
    T_eq = (UfSf * T_tube + KSp * T_ext) / G_fr

    ok = (T0 > Tf) & (T_eq < Tf)
    ln_ = np.log(np.where(ok, (T0 - T_eq) / np.where(ok, Tf - T_eq, 1), math.e))
    dT = np.where(ok, (T0 - Tf) / ln_, np.abs(T0 - T_eq))
    Ra = (c.g / (T_eq + dT / 2 + c.T_K) * dT * geo["H"] ** 3 / (c.nu_air * c.alpha_air))
    Nu = (0.825 + 0.387 * Ra ** (1 / 6)
          / (1 + (0.492 / c.Pr) ** (9 / 16)) ** (8 / 27)) ** 2
    h = Nu * c.lambda_air / geo["H"]
    IS = m.U_isolant(c) * S_f                       # isolant derrière les parois froides
    return dict(T_tube=T_tube, S_f=S_f, h_int=h_int, UfSf=UfSf, KSp=KSp, IS=IS, G=G_fr,
                T_eq=T_eq, h=h, NhS=N * h * geo["S"], hS=h * geo["S"], C=geo["C"],
                permanent=KSp * (T_ext - T_eq) + IS * (T_ext - T_tube))


def besoin(T, co, T_ext):
    """Chaleur reçue par l'eau des tubes (W) quand les boissons sont à T et les tubes à
    co["T_tube"] : air (boissons + porte) et isolant."""
    A, B, n, Tt = co["UfSf"], co["KSp"], co["NhS"], co["T_tube"]
    T_air = (A * Tt + B * T_ext + n * T) / (A + B + n)
    return A * (T_air - Tt) + co["IS"] * (T_ext - Tt)


def duree(Q, co, N, T0, Tf, T_ext, kk) -> dict:
    """Temps (s) pour aller de T0 à Tf avec une puissance de froid Q (W).

    Phase 1, pleine puissance : le froid disponible ne suffit pas pour tenir T_tube, l'eau
    des tubes est plus chaude au début et se refroidit peu à peu. En éliminant T_tube des
    bilans, on retrouve la même équation que le rapport, avec G_Q et T_lim :
        G_Q = K·S_p + U_f·S_f·U_isol·S_f/(U_f·S_f + U_isol·S_f)
        T_lim = T_ext − [U_f·S_f/(U_f·S_f + U_isol·S_f)]·Q/G_Q
    Phase 2, frigo réglé : T_tube est constante, formule du rapport (G_fr et T_eq).
    On change de phase quand les boissons passent par T1.
    """
    A, B, IS, n, Tt = co["UfSf"], co["KSp"], co["IS"], co["NhS"], co["T_tube"]
    C = co["C"][kk]
    G_Q = B + A * IS / (A + IS)
    T_lim = T_ext - A / (A + IS) * Q / G_Q
    T_air1 = Tt + (Q - IS * (T_ext - Tt)) / A
    T1 = np.clip(T_air1 + (A * (T_air1 - Tt) - B * (T_ext - T_air1)) / n, Tf, T0)
    tau_Q, tau = C / co["hS"] + N * C / G_Q, C / co["hS"] + N * C / co["G"]
    with np.errstate(divide="ignore", invalid="ignore"):
        t1 = np.where(T1 < T0, tau_Q * np.log((T0 - T_lim) / (T1 - T_lim)), 0.0)
        t2 = np.where(T1 > Tf, tau * np.log((T1 - co["T_eq"]) / (Tf - co["T_eq"])), 0.0)
        possible = (co["T_eq"] < Tf) & ((T1 >= T0) | (T_lim < T1))
        t = np.where(possible, t1 + t2, np.inf)
    return dict(t=t, t1=np.where(possible, t1, np.inf), T1=T1, tau_Q=tau_Q, tau=tau,
                T_lim=T_lim, G_Q=G_Q)


def temperature_tube(Q, V_L, N, V1_cL, T0, Tf, T_ext, T_c, D_mm, s_mm,
                     c: m.Constantes, k: ConstantesSolaires) -> dict:
    """T_tube en régime établi, une fois les boissons froides.

    Le frigo se règle à T_tube_min si le soleil le permet ; sinon T_tube remonte jusqu'à ce
    que la chaleur qui entre (porte + isolant) soit égale au froid disponible Q.
    """
    def co(T):
        return coefficients(T, V_L, N, V1_cL, T0, Tf, T_ext, T_c, D_mm, s_mm, c)

    T_min, c_min = k.T_tube_min, co(k.T_tube_min)
    T_tube = T_min
    if c_min["permanent"] > Q and T_ext > T_min:
        lo, hi = T_min, float(T_ext)
        for _ in range(60):
            x = (lo + hi) / 2
            lo, hi = (x, hi) if co(x)["permanent"] > Q else (lo, x)
        T_tube = hi
    return dict(T_tube=T_tube, co=co(T_tube), regle=T_tube == T_min,
                besoin_debut=float(besoin(max(T0, Tf), c_min, T_ext)),
                besoin_etabli=float(c_min["permanent"]),
                atteignable=bool(c_min["T_eq"] < Tf))


def refroidissement(Q, tube: dict, N, T0, Tf, T_ext, n=240) -> dict:
    """Temps par contenant et courbes T(t), T_tube(t) avec la puissance de froid Q."""
    co, out = tube["co"], {}
    A, B, IS, nhs, Tt = (float(co[x]) for x in ("UfSf", "KSp", "IS", "NhS", "T_tube"))
    d = {kk: duree(Q, co, N, T0, Tf, T_ext, kk) for kk in m.CONTENANTS}
    fins = [float(d[kk]["t"]) for kk in m.CONTENANTS]
    if T0 <= Tf:
        fins = [0.0, 0.0]
    if all(np.isfinite(fins)) and max(fins) > 0:
        fin = 1.3 * max(fins)
    else:
        fin = 3 * float(d["verre"]["tau"])
    temps = np.linspace(0, max(fin, 1800), n)
    for kk, t_fin in zip(m.CONTENANTS, fins):
        x = {y: float(z) for y, z in d[kk].items()}
        # au-delà de T_f, le refroidissement continue : on garde la vraie fin de phase 1
        T_air1 = Tt + (Q - IS * (T_ext - Tt)) / A
        T1 = T_air1 + (A * (T_air1 - Tt) - B * (T_ext - T_air1)) / nhs
        if T1 >= T0:
            t1 = 0.0
        elif tube["regle"] and T1 > x["T_lim"]:
            t1 = x["tau_Q"] * math.log((T0 - x["T_lim"]) / (T1 - x["T_lim"]))
        else:
            t1 = math.inf
        phase1 = temps < t1
        T = np.where(phase1, x["T_lim"] + (T0 - x["T_lim"]) * np.exp(-temps / x["tau_Q"]),
                     float(co["T_eq"]) + (min(T0, T1) - float(co["T_eq"]))
                     * np.exp(-(temps - (t1 if math.isfinite(t1) else 0)) / x["tau"]))
        T_air = (nhs * T + (B + A * IS / (A + IS)) * T_ext - A / (A + IS) * Q) / (
            nhs + B + A * IS / (A + IS))
        T_tube = np.where(phase1, (A * T_air + IS * T_ext - Q) / (A + IS), Tt)
        out[kk] = dict(t=t_fin, t1=t1, T=T, T_tube=T_tube, tau=x["tau"], tau_Q=x["tau_Q"],
                       T_lim=x["T_lim"], T1=min(max(T1, Tf), T0), G_Q=x["G_Q"])
    out["temps"] = temps
    return out


# --------------------------------------------------------------------------- #
#  Optimisation : surface de capteur pour un temps visé                        #
# --------------------------------------------------------------------------- #
def froid_minimal(N, t_vises, Tf, T0, V1_cL, T_ext, T_c, D_mm, s_mm, c: m.Constantes,
                  k: ConstantesSolaires, K: m.ContraintesOptim) -> dict:
    """Pour chaque temps visé (h) : la plus petite puissance de froid, et son volume.

    Pour chaque volume, dichotomie sur la puissance de froid Q jusqu'à t(Q) = t_visé. Q ne
    dépend pas du soleil : la surface de capteur s'en déduit pour n'importe quel
    ensoleillement. La puissance est décrite par un seul paramètre x : de 0 à 1, T_tube en
    régime établi descend de T_f à T_tube_min ; de 1 à 2, le frigo est réglé à T_tube_min et
    la puissance monte jusqu'au besoin du démarrage (au-delà, on ne gagne plus de temps).
    """
    t_vises = np.atleast_1d(np.asarray(t_vises, float))
    V_min = max(N * V1_cL / 100 / K.phi_max, 1)
    V = np.geomspace(V_min, max(K.V_max, V_min), K.n_points)
    args = (N, V1_cL, T0, Tf, T_ext, T_c, D_mm, s_mm, c)
    T_min = k.T_tube_min
    c_min = coefficients(T_min, V, *args)
    Q_max = np.maximum(besoin(T0, c_min, T_ext), c_min["permanent"])

    def etat(x):
        T = T_min + np.clip(1 - x, 0, 1) * max(Tf - T_min, 0)
        co = coefficients(T, V[None, :], *args)
        Q = co["permanent"] + np.clip(x - 1, 0, 1) * (Q_max - c_min["permanent"])[None, :]
        return co, Q

    out = dict(V=V, V_min=V_min)
    for kk in m.CONTENANTS:
        t_mini = duree(Q_max, c_min, N, T0, Tf, T_ext, kk)["t"]
        cible = t_vises[:, None] * 3600
        possible = t_mini[None, :] <= cible
        lo, hi = np.zeros(possible.shape), np.full(possible.shape, 2.0)
        for _ in range(40):
            x = (lo + hi) / 2
            co, Q = etat(x)
            tient = duree(Q, co, N, T0, Tf, T_ext, kk)["t"] <= cible
            lo, hi = np.where(tient, lo, x), np.where(tient, x, hi)
        co, Q = etat(hi)
        Q = np.where(possible, np.maximum(Q, 0), np.inf)
        i, j = np.argmin(Q, axis=1), np.arange(len(t_vises))
        ok = np.isfinite(Q[j, i])
        out[kk] = dict(Q=np.where(ok, Q[j, i], np.nan), V_opt=np.where(ok, V[i], np.nan),
                       Q_V=Q, faisable=ok, t_mini=float(t_mini.min() / 3600),
                       t_mini_V=t_mini / 3600)
    return out


def surface(Q_froid, G, T_ext, k: ConstantesSolaires):
    """Surface de capteur (m²) qui fournit Q_froid ; inf si le capteur ne rend rien."""
    q = k.COP * rendement_capteur(G, T_ext, k) * G
    return Q_froid / q if q > 0 else np.full_like(np.asarray(Q_froid, float), np.inf)


def optimiser(N, t_vise, Tf, T0, V1_cL, T_ext, T_c, D_mm, s_mm, G, c: m.Constantes,
              k: ConstantesSolaires, K: m.ContraintesOptim) -> dict:
    """Solution pour un temps visé et un ensoleillement : S, V, T_tube, puis les tubes."""
    fm = froid_minimal(N, t_vise, Tf, T0, V1_cL, T_ext, T_c, D_mm, s_mm, c, k, K)
    geo = m.geometrie_biere(V1_cL, c)
    out = dict(V=fm["V"], V_min=fm["V_min"], eta=rendement_capteur(G, T_ext, k))
    for kk in m.CONTENANTS:
        r = fm[kk]
        res = dict(faisable=bool(r["faisable"][0]), t_mini=r["t_mini"],
                   t_mini_V=r["t_mini_V"], S_V=surface(r["Q_V"][0], G, T_ext, k))
        if res["faisable"]:
            Q, V = float(r["Q"][0]), float(r["V_opt"][0])
            tube = temperature_tube(Q, V, N, V1_cL, T0, Tf, T_ext, T_c, D_mm, s_mm, c, k)
            co, d = tube["co"], refroidissement(Q, tube, N, T0, Tf, T_ext)
            ligne = {x: float(co[x]) for x in ("UfSf", "KSp", "S_f", "h_int", "h")}
            tubes = m.dimensionner_tubes(N, ligne, geo, kk, tube["T_tube"], t_vise, Tf,
                                         T0, T_ext, D_mm, s_mm, c, K)
            # temps recalculé avec le diamètre retenu, même puissance de froid
            t2 = temperature_tube(Q, V, N, V1_cL, T0, Tf, T_ext, T_c, tubes["D_retenu"],
                                  s_mm, c, k)
            t_verif = float(duree(Q, t2["co"], N, T0, Tf, T_ext, kk)["t"]) / 3600
            res.update(T_tube=tube["T_tube"], T_tube_debut=float(d[kk]["T_tube"][0]),
                       V_opt=V, Q=Q, S=float(surface(Q, G, T_ext, k)),
                       besoin_debut=tube["besoin_debut"],
                       besoin_etabli=tube["besoin_etabli"], T_eq=float(co["T_eq"]),
                       arete_cm=(V / 1000) ** (1 / 3) * 100, t=d[kk]["t"] / 3600,
                       t_verif=t_verif, tubes=tubes)
        out[kk] = res
    return out
