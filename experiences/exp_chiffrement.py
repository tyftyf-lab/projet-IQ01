import numpy as np

from qkd.bb84 import bb84, tri_des_bases
from qkd.outils import qber
from qkd.chiffrement import texte_en_bits, bits_en_texte, xor

SEUIL_QBER = 0.11       # au-dessus, on considere qu'il y a un espion
NB_BITS_TEST = 200      # nombre de bits sacrifies pour estimer le QBER


def chiffrement_message(message="Dossier patient 4217 : analyses normales.", n=1600):
    print("\n--- 8) Chiffrement du message ---")
    msg_bits = texte_en_bits(message)      # le message sous forme de bits

    for p in [0, 1]:                       # p = 0 : pas d'Eve ; p = 1 : Eve intercepte tout
        ca, cb = tri_des_bases(*bb84(n, p_eve=p))
        # Alice et Bob sacrifient 200 bits (choisis au hasard) : ils les comparent
        # en public pour estimer le QBER, donc pour savoir s'il y a un espion.
        test = np.random.choice(len(ca), NB_BITS_TEST, replace=False)
        q = qber(ca[test], cb[test])
        # Ces 200 bits sont maintenant publics : on les retire de la cle.
        reste = np.ones(len(ca), dtype=bool)     # True partout...
        reste[test] = False                      # ...sauf sur les bits sacrifies
        ca, cb = ca[reste], cb[reste]

        print(f"Eve = {p} : QBER sur les {NB_BITS_TEST} bits publics = {q:.3f}")
        if q > SEUIL_QBER:
            # QBER trop haut : on suppose que c'est un espion, on abandonne la cle
            print("   -> espion detecte, on abandonne la cle")
        else:
            # Alice chiffre avec sa cle, Bob dechiffre avec la sienne.
            # Les deux cles sont identiques, donc Bob retrouve le message.
            chiffre = xor(msg_bits, ca)
            clair = bits_en_texte(xor(chiffre, cb))
            print("   message dechiffre par Bob :", clair)
