import os

import numpy as np
import matplotlib.pyplot as plt

from qkd.e91 import e91, chsh, cle_e91, source_truquee
from qkd.outils import qber

def sans_espion(n=18000):
    # Experience : E91 sans espion
    print("\n6) E91 sans espion")
    d = e91(n) # d = (angles A, angles B, resultats A, resultats B)
    ca, cb = cle_e91(*d)
    # En theorie, la cle vient de 2 combinaisons sur 9 (45/45 et 90/90) -> 2n/9 bits
    print(f"cle de {len(ca)} bits (environ 2n/9 = {2 * n // 9}), QBER = {qber(ca, cb):.3f}")
    # S est negatif pour le singulet : seule sa valeur absolue compte
    print(f"S = {chsh(*d):.3f}  (|S| > 2 -> pas de variable cachee ; "
          f"max 2*racine(2) = {2 * np.sqrt(2):.3f})")


def avec_eve(dossier_figures, n=12000):
    # Experience : E91 avec espion
    print("\n7) E91 avec Eve")
    ps = np.linspace(0, 1, 11)
    S_list, q_list = [], [] # valeurs de |S| et de QBER pour chaque p_eve
    for p in ps:
        d = e91(n, p_eve=p)
        ca, cb = cle_e91(*d)
        S_list.append(abs(chsh(*d)))     # abs : on veut la valeur absolue de S
        q_list.append(qber(ca, cb))
        print(f"p_eve = {p:.1f}  |S| = {S_list[-1]:.3f}  QBER = {q_list[-1]:.3f}")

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

def avec_source_truquee(dossier_figures, n=18000):
    # Experience : Eve controle la source (elle connait toute la cle)
    print("\n9) E91 avec une source truquee par Eve")
    cas = {"source honnete": e91(n), "source truquee": source_truquee(n)}
    noms, S_list, q_list = [], [], []
    for nom, d in cas.items():
        ca, cb = cle_e91(*d)
        noms.append(nom)
        S_list.append(abs(chsh(*d)))
        q_list.append(qber(ca, cb))
        print(f"{nom} : |S| = {S_list[-1]:.3f}  QBER = {q_list[-1]:.3f}")

    plt.figure(figsize=(10, 4))
    plt.subplot(1, 2, 1)
    barres = plt.bar(noms, S_list)
    plt.bar_label(barres, fmt="%.2f")   # ecrit la valeur sur chaque barre
    plt.axhline(2, color="red", linestyle="--", label="limite classique 2")
    plt.ylabel("|S|")
    plt.legend()
    plt.subplot(1, 2, 2)
    barres = plt.bar(noms, q_list)
    plt.bar_label(barres, fmt="%.3f")   # utile ici : les deux QBER valent 0
    plt.ylim(0, 0.25)
    plt.ylabel("QBER sur la cle")
    plt.tight_layout()
    plt.savefig(os.path.join(dossier_figures, "e91_source_truquee.png"), dpi=200)
