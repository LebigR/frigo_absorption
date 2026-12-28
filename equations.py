"""
Fenêtres « 🧮 Équations utilisées » : une par onglet (Boisson, Frigo, Optimisation).
"""
import streamlit as st

NOTE = ("📄 = équation du rapport · ➕ = ajout du simulateur. "
        "Unités SI dans les calculs (températures en K dans β).")

BOISSON = r"""
#### 1. Géométrie et capacité thermique d'une boisson 📄
Cylindre de diamètre $D = 6{,}6$ cm et de volume $V_1$ :

$$H = \frac{4\,V_1}{\pi D^2} \qquad S = \frac{4\,V_1}{D} + \frac{\pi D^2}{2}
\qquad C = (m\,c_p)_{\text{boisson}} + (m\,c_p)_{\text{contenant}}$$

#### 2. Bilan d'énergie sur une boisson 📄
Air de l'enceinte à $T_{ef}$, boisson à température uniforme $T$ :

$$C\,\frac{dT}{dt} = -\,h\,S\,(T - T_{ef})
\quad\Longrightarrow\quad
T(t) = T_{ef} + (T_0 - T_{ef})\,e^{-t/\tau_{conv}}
\qquad \tau_{conv} = \frac{C}{h\,S}$$

$$t_1 = \tau_{conv}\,\ln\!\left(\frac{T_0 - T_{ef}}{T_f - T_{ef}}\right)
\qquad \text{(temps pour une seule boisson, formule du rapport)}$$

#### 3. Coefficient de convection naturelle (cylindre vertical, Churchill et Chu) 📄
$$\Delta T = \frac{T_0 - T_f}{\ln\!\left(\dfrac{T_0 - T_{ef}}{T_f - T_{ef}}\right)}
\qquad T_{film} = T_{ef} + \frac{\Delta T}{2}
\qquad \beta = \frac{1}{T_{film}}$$

$$Ra = \frac{g\,\beta\,\Delta T\,H^3}{\nu\,\alpha}
\qquad
Nu = \left(0{,}825 + \frac{0{,}387\,Ra^{1/6}}
{\left[1 + (0{,}492/Pr)^{9/16}\right]^{8/27}}\right)^{2}
\qquad h = \frac{Nu\;\lambda_{air}}{H}$$

#### 4. N boissons dans l'enceinte ➕
L'air (inertie négligeable) s'équilibre à chaque instant entre les boissons et les parois.
La chaleur traverse deux résistances en série, $\tfrac{1}{N h S}$ (boissons → air) et
$\tfrac{1}{G_{fr}}$ (air → parois froides) :

$$N\,C\,\frac{dT}{dt} = -\,\frac{T - T_{eq}}{\dfrac{1}{N h S} + \dfrac{1}{G_{fr}}}
\quad\Longrightarrow\quad
\tau = \tau_{conv} + \frac{N\,C}{G_{fr}}$$

$$\boxed{\,t = \tau\,\ln\!\left(\frac{T_0 - T_{eq}}{T_f - T_{eq}}\right)\,}
\qquad T_{eq} \text{ et } G_{fr} \text{ viennent de l'onglet Frigo}$$

Avec une seule boisson et $G_{fr}$ grand, on retrouve la formule du rapport ($\tau \to \tau_{conv}$).

#### 5. Vérification de l'hypothèse de température uniforme 📄
$$Bi = \frac{h\,(V_1/S)}{\lambda_b} < 0{,}1$$
"""

FRIGO = r"""
#### 1. Géométrie de l'enceinte cubique 📄
$$a = H = V^{1/3} \qquad S_{froide} = S_f = 5\,a^2 \qquad S_{porte} = S_p = a^2
\qquad (m\,c)_{enc} = \rho_{air}\,c_{air}\,V$$

#### 2. Convection naturelle air / paroi 📄
$$h_{int} = 1{,}42\left(\frac{\Delta T_{ref}}{H}\right)^{1/4}
\qquad \Delta T_{ref} = \frac{(T_{amb} - T_{tube}) + (T_c - T_{tube})}{2}$$

$\Delta T_{ref}$ n'est pas défini dans le rapport : c'est un choix du simulateur ➕
(moyenne des écarts air/tube au début et à la fin de la mise en froid).

#### 3. Coefficient global de la paroi froide 📄
La tôle entre deux tubes est une ailette de demi-largeur $l$ ; côté eau, écoulement
laminaire établi ($Nu = 3{,}66$) :

$$m = \sqrt{\frac{h_{int}}{\lambda_{alu}\,e_{alu}}} \qquad l = \frac{s - D}{2}
\qquad \eta = \frac{\tanh(m\,l)}{m\,l} \qquad h_{eau} = \frac{3{,}66\,\lambda_{eau}}{D}$$

$$\frac{1}{U_f} = \frac{1}{h_{int}\,\eta} + \frac{s}{h_{eau}\,\pi D}$$

Le rapport simplifie en $U_f \approx h_{int}$ ($\eta \approx 1$, résistance de l'eau
négligeable). Le simulateur garde la formule complète ; l'écart est d'environ 4 %.

#### 4. Porte isolée 📄
$$\frac{1}{K} = \frac{1}{h_{int}} + \frac{e_{isol}}{\lambda_{isol}} + \frac{1}{h_{ext}}$$

#### 5. Bilan d'énergie sur l'air de l'enceinte 📄
$$(m\,c)_{enc}\,\frac{dT}{dt} = K\,S_p\,(T_{amb} - T) - U_f\,S_f\,(T - T_{tube})$$

$$G_{fr} = U_f S_f + K S_p \qquad
\boxed{\,T_{eq} = \frac{U_f S_f\,T_{tube} + K S_p\,T_{amb}}{G_{fr}}\,}
\qquad \tau = \frac{(m\,c)_{enc}}{G_{fr}}$$

$$t_c = \tau\,\ln\!\left(\frac{T_{amb} - T_{eq}}{T_c - T_{eq}}\right)$$

#### 6. Puissances en régime établi ➕
$$\Phi_{porte} = K\,S_p\,(T_{amb} - T_{eq}) \qquad
\Phi_{isol} = U_{isol}\,S_f\,(T_{amb} - T_{tube}) \quad\text{avec}\quad
U_{isol} = \frac{1}{e_{isol}/\lambda_{isol} + 1/h_{ext}}$$

$$\Phi_{froid} = \Phi_{porte} + \Phi_{isol}
\qquad\text{(chaleur que le cycle doit retirer à l'eau, enceinte vide)}$$
"""

OPTIM_DEMARCHE = r"""
#### Démarche d'optimisation ➕

**Étape 1 : entrées.** Nombre de boissons $N$, température du tube $T_{tube}$, temps visé
$t_{visé}$, température cible $T_f$. Les autres données ($T_0$, $V_1$, $T_{amb}$, $T_c$,
$D$, $s$, constantes) sont reprises des autres onglets.

**Étape 2 : bornes du volume.**
$$V_{min} = \frac{N\,V_1}{\varphi_{max}}\;(\varphi_{max} = 50\ \%)
\qquad V_{max} = 634\ \text{L (frigo américain)}$$

**Étape 3 : balayage.** Pour 200 volumes $V$ entre $V_{min}$ et $V_{max}$, on recalcule
toute la chaîne : $a,\ h_{int},\ U_f,\ K \rightarrow T_{eq},\ G_{fr}$ (onglet Frigo),
puis $h,\ \tau \rightarrow t(V)$ (onglet de la boisson) :

$$t(V) = \left(\frac{C}{h\,S} + \frac{N\,C}{G_{fr}(V)}\right)
\ln\!\left(\frac{T_0 - T_{eq}(V)}{T_f - T_{eq}(V)}\right)$$

**Étape 4 : volume optimal.** Le plus petit volume qui tient le délai, c'est-à-dire le frigo
le plus compact :
$$\boxed{\,V_{opt} = \min\{\,V \;:\; t(V) \le t_{visé}\,\}\,}$$
Si même $V_{max}$ ne suffit pas, il faut allonger $t_{visé}$ ou baisser $T_{tube}$.

**Étape 5 : puissance maximale à évacuer** au volume retenu, au démarrage (boissons à $T_0$) :
$$T_{air,0} = \frac{U_f S_f\,T_{tube} + K S_p\,T_{amb} + N h S\,T_0}{U_f S_f + K S_p + N h S}$$
$$\Phi_{max} = U_f S_f\,(T_{air,0} - T_{tube}) + U_{isol} S_f\,(T_{amb} - T_{tube})$$

**Étape 6 : débit d'eau et longueur de tube.**
$$\dot m = \frac{\Phi_{max}}{c_{p,eau}\,\Delta T_{eau,max}}\;(\Delta T_{eau,max} = 1\ \text{K})
\qquad L = \frac{S_f}{s}$$

**Étape 7 : diamètre optimal.** Pour chaque diamètre normalisé (4 à 22 mm) :
$$Re = \frac{4\,\dot m}{\pi\,D\,\mu} \le 2300
\qquad \Delta P = \frac{128\,\mu\,L\,\dot m}{\pi\,\rho\,D^4} \le \Delta P_{max} = 10\ \text{kPa}
\qquad D < s$$
$$\boxed{\,D_{opt} = \text{plus petit diamètre qui respecte les trois conditions}\,}$$
(le diamètre n'a presque pas d'effet thermique, d'où un choix purement hydraulique).

**Étape 8 : vérification.** On recalcule $U_f$, $T_{eq}$ et $t$ avec le couple
$(V_{opt},\ D_{opt})$ et on vérifie que $t \le t_{visé}$.
"""


def _md(texte):
    """Chaque bloc $$…$$ est mis sur ses propres lignes (sinon il n'est pas rendu)."""
    import re
    texte = re.sub(r"\$\$(.+?)\$\$",
                   lambda m: "\n$$\n" + " ".join(m.group(1).split()) + "\n$$\n",
                   texte, flags=re.S)
    st.markdown(texte)


def _nb(x, d=0):
    return f"{x:,.{d}f}".replace(",", " ").replace(".", ",")


@st.dialog("🧮 Équations utilisées — Boisson", width="large")
def dialog_boisson(b, c):
    """b : boisson choisie (boissons.py) ; c : constantes utilisées par le modèle."""
    st.caption(NOTE)
    st.markdown(f"{b['emoji']} **Propriétés utilisées pour {b['la']} :** "
                f"ρ = {_nb(c.rho_b)} kg/m³, c_p = {_nb(c.cp_b)} J/(kg·K), "
                f"λ_b = {_nb(c.lambda_b, 2)} W/(m·K).")
    _md(BOISSON)


@st.dialog("🧮 Équations utilisées — Frigo", width="large")
def dialog_frigo():
    st.caption(NOTE)
    _md(FRIGO)


@st.dialog("🧮 Équations utilisées — Optimisation", width="large")
def dialog_optim():
    st.caption(NOTE + " L'optimisation réutilise toutes les équations des onglets "
               "Boisson et Frigo.")
    _md(OPTIM_DEMARCHE)
