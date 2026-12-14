import os

import numpy as np
import matplotlib.pyplot as plt

from qkd.bb84 import bb84, tri_des_bases
from qkd.outils import qber


def sans_espion(n=4000):
    # ---- Experience : BB84 sans espion ----
    print("--- 1) BB84 sans espion ---")
    # Exemple a 8 qubits, pour voir les etapes du protocole
    ba, Ba, Bb, bb = bb84(8)
    print("exemple sur 8 qubits")
    print("bits Alice :", ba)
    print("bases Alice:", Ba, "(0=Z, 1=X)")
    print("bases Bob  :", Bb)
    print("bits Bob   :", bb)
    ca, cb = tri_des_bases(ba, Ba, Bb, bb)
    print("cle triee Alice:", ca, " Bob:", cb)

    # Avec n qubits : la cle triee fait environ n/2 bits (une fois sur deux
    # les bases sont les memes), le QBER vaut 0 et les cles sont identiques.
    # (*bb84(n) "deplie" les 4 tableaux renvoyes comme 4 arguments)
    ca, cb = tri_des_bases(*bb84(n))
    print(f"n={n} : cle triee de {len(ca)} bits (environ n/2), "
          f"QBER = {qber(ca, cb):.3f}, cles identiques : {np.array_equal(ca, cb)}")


def avec_eve(n=4000):
    # ---- Experience : BB84 avec Eve qui intercepte tout ----
    print("\n--- 2) BB84 avec Eve (elle intercepte tout) ---")
    ca, cb = tri_des_bases(*bb84(n, p_eve=1))
    print(f"QBER = {qber(ca, cb):.3f} (theorie : 0.25)")
    # Theorie : Eve choisit la mauvaise base 1 fois sur 2, et dans ce cas Bob se
    # trompe 1 fois sur 2 -> 1/2 * 1/2 = 1/4 = 25 %.


def qber_selon_eve(dossier_figures, n=6000):
    # ---- Experience : QBER en fonction de la proportion interceptee ----
    print("\n--- 3) QBER selon p_eve ---")
    ps = np.linspace(0, 1, 11)       # 11 valeurs de 0 a 1 : 0, 0.1, ..., 1
    qs = []                          # QBER mesures
    for p in ps:
        ca, cb = tri_des_bases(*bb84(n, p_eve=p))
        qs.append(qber(ca, cb))
        print(f"p_eve = {p:.1f}  QBER = {qs[-1]:.3f}  (theorie {p / 4:.3f})")

    # Figure : points = simulation, tirets = theorie p/4, pointilles = seuil 11 %
    plt.figure()
    plt.plot(ps, qs, "o", label="simulation")
    plt.plot(ps, ps / 4, "--", label="theorie p/4")
    plt.axhline(0.11, color="gray", linestyle=":", label="seuil 11 %")
    plt.xlabel("proportion de qubits interceptes par Eve")
    plt.ylabel("QBER")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.savefig(os.path.join(dossier_figures, "bb84_qber_vs_eve.png"), dpi=200)


def detection(dossier_figures, n=24000):
    # ---- Experience : probabilite de detecter Eve ----
    print("\n--- 4) Detection d'Eve selon le nombre de bits compares ---")
    plt.figure()
    ks = range(1, 21)                # on compare k = 1, 2, ..., 20 bits
    for p in [1, 0.5, 0.25]:
        ca, cb = tri_des_bases(*bb84(n, p_eve=p))
        # erreurs[i] = 1 si le i-eme bit de la cle triee est faux, 0 sinon
        erreurs = (ca != cb).astype(int)
        proba = []
        for k in ks:
            # On decoupe la cle en blocs de k bits. Un bloc = ce qu'Alice et Bob
            # comparent. Eve est detectee si le bloc contient au moins 1 erreur.
            nb = len(erreurs) // k                       # nombre de blocs complets
            blocs = erreurs[:nb * k].reshape(nb, k)      # tableau (nb blocs) x (k bits)
            # blocs.any(axis=1) = True si le bloc contient une erreur ;
            # la moyenne = proportion de blocs ou Eve est detectee.
            proba.append(np.mean(blocs.any(axis=1)))
        plt.plot(ks, proba, "o", label=f"simulation p_eve={p}")
        # Theorie : chaque bit est faux avec la proba p/4, donc la proba qu'aucun
        # des k bits ne soit faux est (1-p/4)^k ; detection = 1 - (1-p/4)^k.
        plt.plot(ks, [1 - (1 - p / 4) ** k for k in ks], "-", color="k", linewidth=0.8)
        print(f"p_eve={p} : k=10 -> {proba[9]:.2f} (theorie {1 - (1 - p / 4) ** 10:.2f})")
    # Courbe vide : sert seulement a ajouter la theorie dans la legende
    plt.plot([], [], "-", color="k", linewidth=0.8, label="theorie 1-(1-p/4)^k")
    plt.xlabel("nombre de bits compares k")
    plt.ylabel("probabilite de detecter Eve")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.savefig(os.path.join(dossier_figures, "bb84_detection.png"), dpi=200)


def bruit(dossier_figures, n=6000):
    # ---- Experience : effet du bruit (sans espion) ----
    print("\n--- 5) BB84 avec bruit ---")
    lams = np.linspace(0, 0.5, 11)   # 11 valeurs du bruit lam
    qs = []
    for lam in lams:
        ca, cb = tri_des_bases(*bb84(n, lam=lam))
        qs.append(qber(ca, cb))
        print(f"lam = {lam:.2f}  QBER = {qs[-1]:.3f}  (theorie {lam / 2:.3f})")

    plt.figure()
    plt.plot(lams / 2, qs, "o", label="simulation")
    plt.plot(lams / 2, lams / 2, "--", label="theorie QBER = lam/2")
    plt.axhline(0.11, color="gray", linestyle=":", label="seuil 11 %")
    plt.xlabel("QBER theorique lam/2")
    plt.ylabel("QBER mesure")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.savefig(os.path.join(dossier_figures, "bb84_bruit.png"), dpi=200)
