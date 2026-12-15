# Simulation des protocoles BB84 et E91 — Projet IQ01

Simulation de deux protocoles de distribution quantique de clés (QKD) avec Qiskit :

- **BB84** : Alice envoie des qubits codés dans deux bases (Z ou X), Bob les mesure, puis ils trient les bases et estiment le taux d'erreur (QBER) pour détecter un espion.
- **E91** : une source envoie des paires de photons intriqués (état singulet) ; la clé vient des mesures faites dans la même direction, et le test de Bell (valeur de S) vérifie l'intrication.

Deux types d'attaque sont simulées: 
1. Une espionne, Eve, peut intercepter une proportion `p_eve` des qubits (attaque « intercepter-renvoyer »), et un bruit de paramètre `lam` peut être ajouté sur la fibre.
2. Pour le protocole E91, un opérateur malveillant usurpe l'identité de la source tierce qui doit envoyer les paires de photons intriqués. Eve remplace la
paire intriquée par des réponses décidées d’avance.

Projet réalisé par Anne-Rose Tourre et Tyfenn Forner.

## Installation

Python 3.9 ou plus récent, puis :

```bash
pip install -r requirements.txt
```

## Utilisation

Depuis le dossier du projet :

```bash
python main.py # lance toutes les expériences
python main.py bb84 # seulement les expériences de BB84
python main.py e91 # seulement celles de E91
python main.py chiffrement # seulement le chiffrement du message
python main.py --no-show # n'ouvre pas les fenêtres des figures
```

Les résultats s'affichent dans le terminal et les figures sont enregistrées dans le dossier `figures/`.

Durée indicative : environ 4 minutes pour toutes les expériences.

## Organisation du code

```
simulation_qkd/
├── main.py                  point d'entrée : lance les expériences
├── requirements.txt         bibliothèques nécessaires
├── qkd/                     les briques de la simulation
│   ├── outils.py            bruit de la fibre, lecture des résultats Qiskit, QBER
│   ├── bb84.py              protocole BB84 et tri des bases
│   ├── e91.py               protocole E91, corrélations, test de Bell (S), clé, source truquée
│   └── chiffrement.py       conversion texte/bits et masque jetable (XOR)
├── experiences/             une fonction par expérience du rapport
│   ├── exp_bb84.py          sans espion, avec Eve, QBER selon p_eve, détection, bruit
│   ├── exp_e91.py           sans espion, avec Eve (|S| et QBER), source truquée
│   └── exp_chiffrement.py   chiffrement d'un message avec la clé de BB84
└── figures/                 les figures apparaissent ici après avoir run les expériences
```

## Expériences et figures

#: Expérience | Figure produite

1: BB84 sans espion : clés identiques, QBER nul | — 

2: BB84, Eve intercepte tous les qubits : QBER ≈ 25 % | — 

3: BB84 : QBER en fonction de `p_eve` | `bb84_qber_vs_eve.png` 

4: BB84 : probabilité de détecter Eve selon le nombre de bits comparés | `bb84_detection.png` 

5: BB84 : QBER en fonction du bruit, sans espion | `bb84_bruit.png` 

6: E91 sans espion : clé et valeur de S | — 

7: E91 : \|S\| et QBER en fonction de `p_eve` | `e91_chsh.png` 

8: E91: \|S\| et QBER selon si la source est honnête ou truquée | `e91_source_truquee.png` 

9: Chiffrement d'un message, avec et sans Eve | — 

## Reproductibilité

La graine aléatoire est fixée à 42 dans `main.py`. En lançant `python main.py`, on obtient exactement les résultats présentés dans le rapport. Lancer une seule partie (par exemple `python main.py e91`) donne des valeurs légèrement différentes, car les tirages aléatoires ne se font plus dans le même ordre.

## Choix de simulation

- BB84 utilise la méthode `stabilizer` d'Aer (portes X, H et CNOT uniquement), qui simule rapidement des milliers de qubits. Les qubits sont traités par paquets de 500.
- E91 utilise des rotations d'angle quelconque (`ry`) : on construit un circuit par combinaison d'angles et on le lance autant de fois qu'il y a de paires.
- La mesure d'Eve est représentée par une porte CNOT vers un qubit auxiliaire (sa « mémoire ») : le résultat y est enregistré, ce qui revient à mesurer le photon. Le qubit n'est pas copié (théorème de non-clonage).
- Le bruit est un bruit dépolarisant appliqué sur la porte `id`, qui représente le passage dans la fibre.
