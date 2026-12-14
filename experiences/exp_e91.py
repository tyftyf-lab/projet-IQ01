import os

import numpy as np
import matplotlib.pyplot as plt

from qkd.e91 import e91, chsh, cle_e91
from qkd.outils import qber


def sans_espion(n=18000):
    # ---- Experience : E91 sans espion ----
    print("\n--- 6) E91 sans espion ---")
    d = e91(n)                       # d = (angles A, angles B, resultats A, resultats B)
    ca, cb = cle_e91(*d)
    # Theorie : la cle vient de 2 combinaisons sur 9 (45/45 et 90/90) -> 2n/9 bits
    print(f"cle de {len(ca)} bits (environ 2n/9 = {2 * n // 9}), QBER = {qber(ca, cb):.3f}")
    # S est negatif pour le singulet : seule sa valeur absolue compte
    print(f"S = {chsh(*d):.3f}  (|S| > 2 -> pas de variable cachee ; "
          f"max 2*racine(2) = {2 * np.sqrt(2):.3f})")


def avec_eve(dossier_figures, n=12000):
    # ---- Experience : E91 avec espion ----
    print("\n--- 7) E91 avec Eve ---")
    ps = np.linspace(0, 1, 11)
    S_list, q_list = [], []          # valeurs de |S| et de QBER pour chaque p_eve
    for p in ps:
        d = e91(n, p_eve=p)
        ca, cb = cle_e91(*d)
        S_list.append(abs(chsh(*d)))     # abs : on veut la valeur absolue de S
        q_list.append(qber(ca, cb))
        print(f"p_eve = {p:.1f}  |S| = {S_list[-1]:.3f}  QBER = {q_list[-1]:.3f}")

    # Deux graphiques cote a cote : |S| a gauche, QBER a droite
    plt.figure(figsize=(10, 4))
    plt.subplot(1, 2, 1)
    plt.plot(ps, S_list, "o-")
    plt.axhline(2, color="red", linestyle="--", label="limite classique 2")
    plt.axhline(2 * np.sqrt(2), color="gray", linestyle=":", label="2 racine(2)")
    plt.xlabel("proportion de photons interceptes")
    plt.ylabel("|S|")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.subplot(1, 2, 2)
    plt.plot(ps, q_list, "o-")
    plt.xlabel("proportion de photons interceptes")
    plt.ylabel("QBER sur la cle")
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(dossier_figures, "e91_chsh.png"), dpi=200)
