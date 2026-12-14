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

    # --- Tirages aleatoires, un par qubit ---
    bits_a = np.random.randint(0, 2, n)      # bit qu'Alice veut envoyer (0 ou 1)
    bases_a = np.random.randint(0, 2, n)     # base choisie par Alice (0=Z, 1=X)
    bases_b = np.random.randint(0, 2, n)     # base choisie par Bob
    # eve_ecoute[i] vaut True si Eve intercepte le qubit i (probabilite p_eve)
    eve_ecoute = np.random.rand(n) < p_eve
    bases_e = np.random.randint(0, 2, n)     # base choisie par Eve (si elle intercepte)
    bits_b = np.zeros(n, dtype=int)          # on remplira avec les resultats de Bob

    # --- Choix du simulateur ---
    # Nos circuits n'utilisent que X, H et CNOT (des portes "de Clifford").
    # La methode "stabilizer" sait simuler ca tres vite, meme avec beaucoup de
    # qubits (la methode normale, statevector, serait beaucoup trop lente).
    # Le bruit depolarisant est compatible avec cette methode.
    sim = AerSimulator(method="stabilizer", noise_model=modele_bruit(lam))

    # On decoupe les n qubits en paquets de 500 pour ne pas faire un circuit enorme.
    taille = 500
    for debut in range(0, n, taille):
        # idx = numeros (dans les tableaux de depart) des qubits de ce paquet
        idx = list(range(debut, min(debut + taille, n)))
        m = len(idx)                                    # nombre de qubits du paquet
        # espions = numeros des qubits de ce paquet qu'Eve intercepte
        espions = [i for i in idx if eve_ecoute[i]]

        # Le circuit contient :
        #   - m qubits "photon"  (numeros 0 a m-1)       : ceux qu'Alice envoie
        #   - 1 qubit "memoire d'Eve" par photon intercepte (numeros m, m+1, ...)
        # On a autant de bits classiques (pour stocker les mesures) que de qubits.
        qc = QuantumCircuit(m + len(espions), m + len(espions))

        # ---------- ETAPE 1 : Alice prepare ses qubits ----------
        # j = position du qubit dans le circuit, i = numero global du qubit
        for j, i in enumerate(idx):
            if bits_a[i] == 1:
                qc.x(j)          # bit 1 -> on passe de |0> a |1>
            if bases_a[i] == 1:
                qc.h(j)          # base X -> on applique H
            # Resultat : (bit 0, base Z) -> |0>     (bit 1, base Z) -> |1>
            #            (bit 0, base X) -> |+>     (bit 1, base X) -> |->

        # ---------- ETAPE 2 : Eve intercepte (si elle le fait) ----------
        # Eve mesure le photon dans sa base puis le renvoie a Bob.
        # On ne peut PAS copier un qubit (theoreme de non-clonage). A la place,
        # on utilise une porte CNOT qui fait interagir le photon avec un qubit
        # auxiliaire (la memoire d'Eve), dans la base d'Eve. C'est cette
        # interaction qui represente sa mesure : le resultat est enregistre dans
        # le qubit auxiliaire, et le photon qui repart vers Bob n'est plus en
        # superposition dans cette base.
        for k, i in enumerate(espions):
            j = i - debut                 # position du photon dans le circuit
            if bases_e[i] == 1:
                qc.h(j)                   # base X : on se ramene a une mesure en Z
            qc.cx(j, m + k)               # CNOT : photon (controle) -> memoire d'Eve (cible)
            if bases_e[i] == 1:
                qc.h(j)                   # on remet le photon dans sa base d'origine
        # Si Eve a la meme base qu'Alice : le photon n'est pas modifie.
        # Sinon : le photon etait en superposition, il est perturbe, et Bob aura
        # 1 chance sur 2 de se tromper. C'est ce qui trahit Eve.

        # ---------- ETAPE 3 : la fibre (bruit eventuel) ----------
        # La porte id ne fait rien en theorie, mais c'est elle qui porte le bruit
        # defini dans modele_bruit(lam).
        for j in range(m):
            qc.id(j)

        # ---------- ETAPE 4 : Bob mesure ----------
        for j, i in enumerate(idx):
            if bases_b[i] == 1:
                qc.h(j)          # base X : on applique H, puis on mesure en Z
        # On mesure uniquement les m photons (qubit j -> bit classique j).
        # La memoire d'Eve n'est pas mesuree : on n'utilise pas ses bits.
        qc.measure(range(m), range(m))

        # ---------- Execution ----------
        # optimization_level=0 : evite que transpile supprime les portes id
        # (il les trouverait inutiles et enleverait le bruit).
        # shots=1 : on lance le circuit une seule fois (un resultat = un tirage).
        # memory=True : on recupere la chaine de bits de chaque tirage.
        # seed_simulator : graine aleatoire pour Aer (tiree avec numpy).
        res = sim.run(transpile(qc, sim, optimization_level=0), shots=1,
                      memory=True, seed_simulator=np.random.randint(10**9)).result()
        # get_memory()[0] = chaine du seul tirage ; [:m] = seulement les bits de Bob
        bits_b[idx] = bits_qiskit(res.get_memory()[0])[:m]

    return bits_a, bases_a, bases_b, bits_b


def tri_des_bases(bits_a, bases_a, bases_b, bits_b):
    # Etape de "tri" de BB84 : Alice et Bob s'annoncent leurs bases
    # (pas leurs bits) et gardent seulement les positions ou les bases sont
    # identiques. Quand elles sont differentes, le resultat de Bob est aleatoire.
    garde = bases_a == bases_b        # tableau de True/False, un par qubit
    return bits_a[garde], bits_b[garde]   # cle d'Alice, cle de Bob
