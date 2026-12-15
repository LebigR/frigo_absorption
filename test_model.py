"""
Vérifie que model.py redonne exactement les valeurs du classeur Excel.

Usage : python test_model.py chemin/vers/Simulateur_frigo_absorption.xlsx
(nécessite openpyxl ; le classeur doit avoir été enregistré par Excel pour que
les valeurs calculées soient présentes.)
"""
import sys

import openpyxl

import model as m


def main(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    B, F, O = wb["Bière"], wb["Frigo"], wb["Optimisation"]
    c = m.Constantes()

    fr = m.calcul_frigo(B["D7"].value, B["D8"].value, F["D9"].value,
                        F["D10"].value, F["D11"].value, F["D40"].value, c)
    bi = m.calcul_biere(B["D9"].value, B["D10"].value, B["D12"].value,
                        B["D13"].value, B["D8"].value, fr, c)
    op = m.calcul_optimisation(O["D7"].value, O["D8"].value, O["D9"].value,
                               O["D10"].value, B["D12"].value, B["D10"].value,
                               F["D9"].value, F["D10"].value, F["D11"].value,
                               F["D40"].value, c)

    def num(x):
        return x if isinstance(x, (int, float)) else None

    checks = [
        ("Frigo h_int", fr["h_int"], F["D50"].value),
        ("Frigo η", fr["eta"], F["D54"].value),
        ("Frigo U_f", fr["U_f"], F["D57"].value),
        ("Frigo K", fr["K"], F["D61"].value),
        ("Frigo G_fr", fr["G"], F["D65"].value),
        ("Frigo T_eq", fr["T_eq"], F["D66"].value),
        ("Frigo τ", fr["tau"], F["D68"].value),
        ("Frigo t_c", num(fr["t_c"]), num(F["D18"].value)),
        ("Frigo Φ_perm", fr["phi_perm"], F["D73"].value),
        ("Bière Ra", bi["conv"]["Ra"], B["D59"].value),
        ("Bière h", bi["conv"]["h"], B["D61"].value),
        ("Bière t alu (s)", num(bi["res"]["alu"]["t"]), num(B["D67"].value)),
        ("Bière t verre (s)", num(bi["res"]["verre"]["t"]), num(B["E67"].value)),
        ("Bière t1 alu (s)", num(bi["res"]["alu"]["t1"]), num(B["D68"].value)),
        ("Bière t1 verre (s)", num(bi["res"]["verre"]["t1"]), num(B["E68"].value)),
        ("Bière Biot", bi["Bi"], B["D72"].value),
        ("Optim V_min", op["V_min"], O["D21"].value),
        ("Optim V_opt alu", op["alu"]["V_opt"], num(O["D38"].value)),
        ("Optim V_opt verre", op["verre"]["V_opt"], num(O["E38"].value)),
        ("Optim t(V_opt) alu", op["alu"]["t_Vopt"], num(O["D40"].value)),
        ("Optim t(V_max) alu", op["alu"]["t_Vmax"], O["D41"].value),
        ("Optim t(V_max) verre", op["verre"]["t_Vmax"], O["E41"].value),
        ("Optim D_opt alu", op["alu"]["D_opt"], num(O["D43"].value)),
        ("Optim D_opt verre", op["verre"]["D_opt"], num(O["E43"].value)),
        ("Optim ṁ alu", op["alu"]["mdot"], O["D44"].value),
        ("Optim ṁ verre", op["verre"]["mdot"], O["E44"].value),
        ("Optim Re alu", op["alu"]["Re_opt"], num(O["D46"].value)),
        ("Optim ΔP verre", op["verre"]["dP_opt"], num(O["E47"].value)),
        ("Optim L verre", op["verre"]["L"], O["E48"].value),
        ("Optim t vérif alu", op["alu"]["t_verif"], num(O["D49"].value)),
        ("Optim t vérif verre", op["verre"]["t_verif"], num(O["E49"].value)),
    ]
    worst = 0
    for name, py, xl in checks:
        if py is None and xl is None:
            err, flag = 0, "ok (les deux vides)"
        elif py is None or xl is None:
            err, flag = 1, "ÉCART"
        else:
            err = abs(py - xl) / max(abs(xl), 1e-12)
            flag = "ok" if err < 1e-9 else "ÉCART"
        worst = max(worst, err)
        print(f"{name:24s} python={py!s:22.22s} excel={xl!s:22.22s} {flag}")
    print(f"\nÉcart relatif max : {worst:.2e}")
    return worst < 1e-9


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1]) else 1)
