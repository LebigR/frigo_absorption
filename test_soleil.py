"""
Vérifie soleil.py : le temps en deux phases (formules exactes, coefficients constants) est
comparé à un calcul pas à pas où T_tube et la convection sont recalculés à chaque instant.
La puissance de froid est imposée : le test ne dépend pas du COP ni du rendement du capteur.

Usage : python test_soleil.py
"""
import itertools
import math

import numpy as np

import model as m
import soleil as so

c, k = m.Constantes(), so.ConstantesSolaires()
V1, T0, Tf, T_c, D, S_TUBES = 33, 13.0, 6.0, 4.0, 10.0, c.s_tubes
PUISSANCES = (2, 4, 6, 8, 10, 12, 14, 17, 20, 25, 30, 40, 60)      # froid produit (W)
ECART_MAX = {"froid suffisant": 0.02, "froid juste au démarrage": 0.08, "froid insuffisant": 0.16}


def pas_a_pas(Q, V, T_ext, N, kk="alu", dt=30):
    """À chaque pas : T_tube le plus bas (≥ 2 °C) que la puissance Q permet, puis bilan."""
    geo = m.geometrie_biere(V1, c)
    g = np.linspace(k.T_tube_min, T_ext, 600)          # valeurs possibles de T_tube
    co = so.coefficients(g, V, N, V1, T0, Tf, T_ext, T_c, D, S_TUBES, c)
    A, B, IS, Teq = co["UfSf"], co["KSp"], co["IS"], co["T_eq"]
    T, t = T0, 0
    while T > Tf:
        dT = np.maximum(T - Teq, 0.01)
        Ra = c.g / (Teq + dT / 2 + c.T_K) * dT * geo["H"] ** 3 / (c.nu_air * c.alpha_air)
        h = (0.825 + 0.387 * Ra ** (1 / 6) / (1 + (0.492 / c.Pr) ** (9 / 16))
             ** (8 / 27)) ** 2 * c.lambda_air / geo["H"]
        n = N * h * geo["S"]
        T_air = (A * g + B * T_ext + n * T) / (A + B + n)
        P, q = A * (T_air - g) + IS * (T_ext - g), h * geo["S"] * (T - T_air)
        flux = q[0] if P[0] <= Q else np.interp(-Q, -P, q)
        if flux <= 1e-3 or t > 200 * 3600:
            return math.inf
        T, t = T - flux * dt / geo["C"][kk], t + dt
    return t / 3600


def main():
    ecarts = {}
    for V, N, T_ext, Q in itertools.product((50, 95, 200), (6, 12, 24), (15, 20, 30), PUISSANCES):
        tube = so.temperature_tube(Q, V, N, V1, T0, Tf, T_ext, T_c, D, S_TUBES, c, k)
        r = so.refroidissement(Q, tube, N, T0, Tf, T_ext)["alu"]
        t, ref = r["t"] / 3600, pas_a_pas(Q, V, T_ext, N)
        assert np.isfinite(t) == np.isfinite(ref), (V, N, T_ext, Q)
        cas = ("froid suffisant" if r["t1"] == 0 else
               "froid juste au démarrage" if tube["regle"] else "froid insuffisant")
        ecarts.setdefault(cas, []).append(abs(t / ref - 1) if np.isfinite(t) else None)
    ok = True
    for cas, e in ecarts.items():
        vus = [x for x in e if x is not None]
        ok = ok and max(vus) < ECART_MAX[cas]
        print(f"{cas:26s} {len(e):4d} cas, cible atteinte {len(vus):3d} fois, "
              f"écart max {100 * max(vus):.1f} %")
    return ok


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
