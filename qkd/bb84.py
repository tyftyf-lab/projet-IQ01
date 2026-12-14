import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

from qkd.outils import modele_bruit, bits_qiskit


def bb84(n, p_eve=0, lam=0):
    """Simule BB84 sur n qubits.
    p_eve = proportion de qubits interceptes par Eve (0 = pas d'espion, 1 = tous)
    lam   = bruit de la fibre
    base 0 = Z, base 1 = X
    Renvoie : bits d'Alice, bases d'Alice, bases de Bob, bits mesures par Bob
    """

    # Un tirage aléatoire par Qubit
    bits_a = np.random.randint(0, 2, n) # bit qu'Alice veut envoyer (0 ou 1)
    bases_a = np.random.randint(0, 2, n) # base choisie par Alice (0=Z, 1=X)
    bases_b = np.random.randint(0, 2, n) # base choisie par Bob

    eve_ecoute = np.random.rand(n) < p_eve
    bases_e = np.random.randint(0, 2, n) # base choisie par Eve (si elle intercepte)
    bits_b = np.zeros(n, dtype=int) # resultats de bob (initialisés à 0)

    # Choix du simulateur
    # Nos circuits n'utilisent que X, H et CNOT 
    # On utilise la methode "stabilizer" plutot que statevector car elle est compatible avec le bruit depolarisant.
    sim = AerSimulator(method="stabilizer", noise_model=modele_bruit(lam))

    # On decoupe les n qubits en paquets de 500 pour éviter d'avoir un trop gros circuit
    taille = 500
    for debut in range(0, n, taille):
        idx = list(range(debut, min(debut + taille, n))) # numeros (dans les tableaux de depart) des qubits de ce paquet
        m = len(idx) # nombre de qubits du paquet
        espions = [i for i in idx if eve_ecoute[i]] # numeros des qubits de ce paquet qu'Eve intercepte

        # Le circuit contient m qubits "photon" (ceux qu'Alice envoie) et 1 qubit "memoire d'Eve" par photon intercepte (numeros m, m+1, ...)
        # On a autant de bits classiques (pour stocker les mesures) que de qubits.
        qc = QuantumCircuit(m + len(espions), m + len(espions))

        # Etape 1 : Alice prepare ses qubits
        # j = position du qubit dans le circuit, i = numero global du qubit
        for j, i in enumerate(idx):
            if bits_a[i] == 1:
                qc.x(j) # bit 1 -> on passe de |0> a |1>
            if bases_a[i] == 1:
                qc.h(j) # base X -> on applique H

        # Etape 2 : Eve intercepte (si elle le fait)
        # Eve mesure le photon dans sa base puis le renvoie a Bob.
        # Le photon qui repart vers Bob n'est plus en superposition dans cette base.
        for k, i in enumerate(espions):
            j = i - debut # position du photon dans le circuit
            if bases_e[i] == 1:
                qc.h(j) # base X : on se ramene a une mesure en Z
            qc.cx(j, m + k) # CNOT : photon (controle) -> memoire d'Eve (cible)
            if bases_e[i] == 1:
                qc.h(j) # on remet le photon dans sa base d'origine

        # Etape 3 : la fibre (bruit eventuel)
        # La porte id ne fait rien en theorie, mais c'est elle qui porte le bruit defini dans modele_bruit(lam).
        for j in range(m):
            qc.id(j)

        # Etape 4 : Bob mesure
        for j, i in enumerate(idx):
            if bases_b[i] == 1:
                qc.h(j) # base X : on applique H, puis on mesure en Z
        # On mesure uniquement les m photons (qubit j -> bit classique j).
        # La memoire d'Eve n'est pas mesuree : on n'utilise pas ses bits.
        qc.measure(range(m), range(m))

        # Execution du circuit sur le simulateur
        # optimization_level=0 : evite que transpile supprime les portes id (il les trouverait inutiles et enleverait le bruit).
        # shots=1 : on lance le circuit une seule fois (un resultat = un tirage).
        # memory=True : on recupere la chaine de bits de chaque tirage.
        # seed_simulator : graine aleatoire pour Aer (tiree avec numpy).
        res = sim.run(transpile(qc, sim, optimization_level=0), shots=1,
                      memory=True, seed_simulator=np.random.randint(10**9)).result()
        # get_memory()[0] = chaine du seul tirage ; [:m] = seulement les bits de Bob
        bits_b[idx] = bits_qiskit(res.get_memory()[0])[:m]

    return bits_a, bases_a, bases_b, bits_b


def tri_des_bases(bits_a, bases_a, bases_b, bits_b):
    # Etape de tri de BB84 : Alice et Bob s'annoncent leurs bases et gardent seulement les bits des positions ou les bases sont identiques.
    # Quand elles sont differentes, le resultat de Bob est aleatoire.
    garde = bases_a == bases_b        # tableau de True/False, un par qubit
    return bits_a[garde], bits_b[garde]   # cle d'Alice, cle de Bob
