import numpy as np

def texte_en_bits(texte):
    # texte.encode() donne les octets du texte ; format(c, "08b") ecrit chaque
    # octet en binaire sur 8 chiffres ; on met tous les bits dans un tableau.
    return np.array([int(b) for c in texte.encode() for b in format(c, "08b")])


def bits_en_texte(bits):
    # Operation inverse : on regroupe les bits par paquets de 8, on convertit
    # chaque paquet en entier (base 2) puis en octet, et on decode le texte.
    octets = [int("".join(str(b) for b in bits[i:i + 8]), 2)
              for i in range(0, len(bits), 8)]
    return bytes(octets).decode(errors="replace")


def xor(message_bits, cle):
    # XOR bit a bit entre le message et le debut de la cle (la cle doit etre au
    # moins aussi longue que le message). Appliquer deux fois le meme XOR
    # redonne le message : c'est le chiffrement et le dechiffrement.
    return message_bits ^ cle[:len(message_bits)]
