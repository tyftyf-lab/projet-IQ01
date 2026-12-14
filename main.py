#   python main.py              -> toutes les experiences
#   python main.py bb84         -> seulement celles de BB84
#   python main.py e91          -> seulement celles de E91
#   python main.py chiffrement  -> seulement le chiffrement du message
#   python main.py --no-show    -> n'ouvre pas les fenetres des figures

import os
import sys

import numpy as np
import matplotlib

# Avec --no-show, on utilise un moteur de dessin qui n'ouvre aucune fenetre
# (utile sur un serveur ou pour juste regenerer les images).
if "--no-show" in sys.argv:
    matplotlib.use("Agg")
import matplotlib.pyplot as plt

from experiences import exp_bb84, exp_e91, exp_chiffrement

DOSSIER_FIGURES = "figures"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    choix = args[0] if args else "tout"

    # On fixe la graine du generateur aleatoire de numpy : si on relance le
    # programme, on obtient exactement les memes tirages et donc les memes resultats.
    # (Les graines envoyees a Aer viennent aussi de numpy, donc tout est
    # reproductible.) Attention : les resultats exacts dependent aussi de l'ordre
    # dans lequel les experiences sont lancees.
    np.random.seed(42)
    os.makedirs(DOSSIER_FIGURES, exist_ok=True)

    if choix in ("tout", "bb84"):
        exp_bb84.sans_espion()
        exp_bb84.avec_eve()
        exp_bb84.qber_selon_eve(DOSSIER_FIGURES)
        exp_bb84.detection(DOSSIER_FIGURES)
        exp_bb84.bruit(DOSSIER_FIGURES)

    if choix in ("tout", "e91"):
        exp_e91.sans_espion()
        exp_e91.avec_eve(DOSSIER_FIGURES)

    if choix in ("tout", "chiffrement"):
        exp_chiffrement.chiffrement_message()

    if choix not in ("tout", "bb84", "e91", "chiffrement"):
        print(f"Choix inconnu : {choix}. Valeurs possibles : bb84, e91, chiffrement.")
        return

    print(f"\nFigures enregistrees dans le dossier '{DOSSIER_FIGURES}/'.")
    if "--no-show" not in sys.argv:
        plt.show()    # affiche les figures a l'ecran (elles sont deja enregistrees en .png)


if __name__ == "__main__":
    main()
