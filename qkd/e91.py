import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

from qkd.outils import modele_bruit, bits_qiskit

ANGLES_A = [0, 45, 90] # angles possibles pour Alice
ANGLES_B = [45, 90, 135] # angles possibles pour Bob


def e91(n, p_eve=0, lam=0):
    """Simule n paires intriquees (etat singulet). Eve intercepte le photon de Bob
    avec la probabilite p_eve et le mesure dans un des angles de Bob.
    Renvoie : angles d'Alice, angles de Bob, resultats d'Alice, resultats de Bob
    """

    # Tirages aleatoires, un par paire
    ang_a = np.random.choice(ANGLES_A, n) # angle de mesure d'Alice
    ang_b = np.random.choice(ANGLES_B, n) # angle de mesure de Bob
    eve_ecoute = np.random.rand(n) < p_eve # True si Eve intercepte cette paire
    # angle d'Eve : un des angles de Bob si elle intercepte, sinon -1 (= pas d'Eve)
    ang_e = np.where(eve_ecoute, np.random.choice(ANGLES_B, n), -1)

    res_a = np.zeros(n, dtype=int) # resultats d'Alice (0 ou 1)
    res_b = np.zeros(n, dtype=int) # resultats de Bob
    sim = AerSimulator(noise_model=modele_bruit(lam))

    # Toutes les paires qui ont la meme combinaison (angle Alice, angle Bob, angle Eve) ont exactement le meme circuit.
    # On construit donc UN circuit par combinaison et on le lance autant de fois (shots) qu'il y a de paires.
    for a in ANGLES_A:
        for b in ANGLES_B:
            for e in [-1] + ANGLES_B: # -1 = pas d'Eve
                idx = np.where((ang_a == a) & (ang_b == b) & (ang_e == e))[0] # numeros des paires qui ont cette combinaison
                if len(idx) == 0:
                    continue

                # 3 qubits s'il y a Eve (le 3e est sa memoire), sinon 2.
                # 2 bits classiques : resultat d'Alice (bit 0) et de Bob (bit 1).
                qc = QuantumCircuit(3 if e >= 0 else 2, 2)

                # Creation de l'etat singulet (|01> - |10>)/racine(2)
                qc.x(0) # |00> -> |10>
                qc.x(1) # |10> -> |11>
                qc.h(0) # |11> -> (|01> - |11>)/racine(2)
                qc.cx(0, 1) # CNOT : |11> devient |10>, d'ou (|01> - |10>)/racine(2)
                # Les deux qubits sont intriques : le qubit 0 va chez Alice, le qubit 1 va chez Bob.

                # Eve sur le photon de Bob (meme principe que BB84)
                if e >= 0:
                    qc.ry(-np.deg2rad(e), 1) # on tourne pour que la direction d'Eve devienne l'axe Z
                    qc.cx(1, 2) # CNOT : le photon interagit avec la memoire d'Eve
                    qc.ry(np.deg2rad(e), 1) # on remet le photon dans sa direction d'origine

                # La fibre vers Bob (bruit eventuel, seulement cote Bob)
                qc.id(1)

                # Mesures

                # Mesurer dans la direction d'angle a = tourner le qubit de -a (ry(-a)) puis mesurer en Z
                # np.deg2rad convertit en radians.
                qc.ry(-np.deg2rad(a), 0)
                qc.ry(-np.deg2rad(b), 1)
                qc.measure(0, 0) # qubit 0 (Alice) -> bit classique 0
                qc.measure(1, 1) # qubit 1 (Bob)   -> bit classique 1

                # On lance le circuit len(idx) fois : chaque tirage = une paire
                res = sim.run(transpile(qc, sim, optimization_level=0),
                              shots=len(idx), memory=True,
                              seed_simulator=np.random.randint(10**9)).result()
                # get_memory() = une chaine par tirage, dans le meme ordre que idx.
                # On associe chaque paire i a son tirage s.
                for i, s in zip(idx, res.get_memory()):
                    bits = bits_qiskit(s)
                    res_a[i] = bits[0]       # resultat d'Alice
                    res_b[i] = bits[1]       # resultat de Bob

    return ang_a, ang_b, res_a, res_b


def correlation(ang_a, ang_b, res_a, res_b, a, b):
    # E(a, b) = moyenne du produit des resultats, ou l'on remplace 0 par +1 et 1 par -1 (c'est le role de 1 - 2*res).
    # Si les resultats sont egaux le produit vaut +1, s'ils sont opposes il vaut -1.
    # Donc E = (nb identiques - nb opposes) / nb total.
    m = (ang_a == a) & (ang_b == b) # paires mesurees aux angles (a, b)
    return np.mean((1 - 2 * res_a[m]) * (1 - 2 * res_b[m]))


def chsh(ang_a, ang_b, res_a, res_b):
    # S = E(0,45) - E(0,135) + E(90,45) + E(90,135)
    # - sans espion, S vaut environ -2,83 (donc |S| = 2*racine(2))
    # - si |S| > 2 : pas d'explication "classique" (variables cachees)
    # - si |S| <= 2 : l'intrication est detruite (par exemple par Eve)
    E = lambda a, b: correlation(ang_a, ang_b, res_a, res_b, a, b)
    return E(0, 45) - E(0, 135) + E(90, 45) + E(90, 135)


def cle_e91(ang_a, ang_b, res_a, res_b):
    # La cle vient des paires ou Alice et Bob ont mesure dans le MEME angle
    m = ((ang_a == 45) & (ang_b == 45)) | ((ang_a == 90) & (ang_b == 90))
    # Etat singulet : leurs resultats sont OPPOSES. Bob inverse donc son bit (1 - res_b) pour obtenir la meme cle qu'Alice.
    return res_a[m], 1 - res_b[m]


def source_truquee(n):
    # Eve controle la SOURCE. Pour chaque paire, elle choisit un bit secret x et
    # donne a l'appareil d'Alice et a celui de Bob des reponses decidees d'avance :
    #  - Alice repond x, quel que soit l'angle
    #  - Bob repond le contraire de x pour 45 et 90 (les angles de la cle),
    #    et x pour 135
    # Les reponses ne dependent pas de l'angle choisi apres : ce n'est pas de
    # l'intrication, c'est une "variable cachee" que seule Eve connait.
    # On renvoie le meme format que e91() : (angles A, angles B, resultats A, resultats B)
    ang_a = np.random.choice(ANGLES_A, n)
    ang_b = np.random.choice(ANGLES_B, n)
    x = np.random.randint(0, 2, n)
    res_a = x
    res_b = np.where(ang_b == 135, x, 1 - x)
    return ang_a, ang_b, res_a, res_b