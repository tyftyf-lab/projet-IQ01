import numpy as np
from qiskit_aer.noise import NoiseModel, depolarizing_error


def modele_bruit(lam):
    # Cree un modele de bruit "depolarisant" pour representer une fibre imparfaite.
    # Avec la probabilite lam, le qubit est remplace par un etat completement aleatoire.
    # Dans ce cas, le resultat de la mesure est faux 1 fois sur 2.
    # Donc un bit de la cle triee est faux avec la probabilite lam/2.
    if lam == 0:
        return None # pas de bruit : on ne cree pas de modele

    nm = NoiseModel()
    # Le bruit est attache a la porte "id" (identite) : dans nos circuits, la porte id represente le passage dans la fibre.
    nm.add_all_qubit_quantum_error(depolarizing_error(lam, 1), ["id"])
    return nm


def bits_qiskit(chaine):
    return np.array([int(c) for c in chaine[::-1]])


def qber(cle_a, cle_b):
    # proportion de bits différents entre la clé triée d'Alice et celle de Bob
    return np.mean(cle_a != cle_b)
