# Enigma

Un simulateur des machines de chiffrement **Enigma I, M3 et M4**, en Python pur, avec une
interface graphique qui montre le chemin du courant à chaque frappe.

![L'interface : rotors, lampes, clavier, tableau de connexions et chemin du courant](docs/interface.png)

Le simulateur est compatible avec les vraies machines : la suite de tests déchiffre trois messages
d'époque, dont un message de l'opération Barbarossa (1941) et celui du sous-marin U-264 (1942).

## Démarrage

Avec [uv](https://docs.astral.sh/uv/), qui installe aussi une version de Python munie de Tkinter :

```bash
git clone https://github.com/hubert-ld/Enigma.git
cd Enigma
uv run enigma
```

Sans uv, il faut Python 3.10 ou plus récent :

```bash
pip install .
enigma
```

Le projet n'a aucune dépendance à l'exécution. Si Tkinter manque, installez `python3-tk`
(Debian, Ubuntu), `python3-tkinter` (Fedora) ou `python-tk` (Homebrew).

## L'interface

- **Chiffrer** : tapez au clavier, ou cliquez sur les touches. La lampe allumée donne la lettre
  chiffrée.
- **Choisir la machine** : le bouton « Modèle » passe de trois rotors (I / M3) à quatre (M4). Les
  menus changent les rotors et le réflecteur.
- **Régler la clé** : les flèches tournent les rotors, les boutons − et + règlent les anneaux.
- **Câbler le tableau** : cliquez deux lettres pour les relier, puis l'une d'elles pour retirer
  le câble.
- **Déchiffrer** : « Déchiffrer la sortie » ramène les rotors au départ et repasse le résultat dans
  la machine. Le message d'origine réapparaît.

Changer un réglage commence un nouveau message. `Échap` revient à la position de départ, et
`Ctrl`/`Cmd` + `C` et `V` copient la sortie ou chiffrent le presse-papiers.

## En ligne de commande

Le début du message Barbarossa, avec sa clé d'origine :

```bash
uv run enigma "EDPUD NRGYS ZRCXN UYTPO" --rotors "II IV V" --reflector "UKW B" \
  --rings "02 21 12" --positions BLA --plugs "AV BS CG DL FU HZ IN KM OW RX"
# AUFKL XABTE ILUNG XVONX
```

« Aufklärungsabteilung von… », soit « unité de reconnaissance de… ». `X` sert de séparateur.
Avec `-` à la place du texte, la commande lit l'entrée standard.

## En Python

```python
from enigma import EnigmaMachine

machine = EnigmaMachine(
    ["II", "IV", "V"],  # de gauche à droite : le rotor rapide est le dernier
    "UKW B",
    rings="BUL",  # Ringstellung 02 21 12
    positions="BLA",  # lettres visibles dans les fenêtres
    plugboard="AV BS CG DL FU HZ IN KM OW RX",
)
secret = machine.encipher("BONJOUR")

machine.reset()  # retour à BLA
machine.encipher(secret)  # 'BONJOUR'
```

Les caractères autres que A-Z sont recopiés sans faire avancer les rotors.

| Pièce | Choix |
| --- | --- |
| Rotors | `I` à `VIII` |
| Quatrième rotor (M4) | `BETA`, `GAMMA` |
| Réflecteurs à trois rotors | `UKW A`, `UKW B`, `UKW C` |
| Réflecteurs de la M4 | `UKW BRUNO`, `UKW CASAR` |

Un montage impossible, comme deux fois le même rotor ou une lettre branchée deux fois, lève une
`ValueError`.

## Comment ça marche

```text
clavier → tableau → rotors (droite à gauche) → réflecteur → rotors (gauche à droite) → tableau → lampe
```

1. **Chaque frappe fait d'abord avancer les rotors**, puis le courant passe. Une même lettre est donc
   chiffrée différemment à chaque fois.
2. **Le réflecteur renvoie le courant** par un autre chemin. Chiffrer et déchiffrer sont ainsi la même
   opération, mais aucune lettre ne peut être chiffrée en elle-même. Cette faiblesse a aidé Bletchley
   Park à casser le code.
3. **Le rotor central peut avancer deux fois de suite.** Cette anomalie mécanique, le « double pas »,
   est reproduite : `ADU → ADV → AEW → BFX`.

### Organisation du code

Le projet est né en 2020 comme exercice de programmation orientée objet. Chaque pièce de la machine
est une classe :

| Fichier | Rôle |
| --- | --- |
| [`catalog.py`](src/enigma/catalog.py) | Câblages et encoches historiques |
| [`components.py`](src/enigma/components.py) | `Rotor`, `Reflector`, `Plugboard` |
| [`machine.py`](src/enigma/machine.py) | `EnigmaMachine` : assemblage, avance des rotors, chiffrement |
| [`gui.py`](src/enigma/gui.py) | Interface Tkinter |
| [`cli.py`](src/enigma/cli.py) | Commande `enigma` |

### Performance

Le moteur chiffre environ 3 millions de lettres par seconde sur un Mac Apple Silicon, soit une
dizaine de fois plus que la version 1 :

- les deux sens de traversée d'un rotor sont précalculés pour ses 26 positions ;
- tout ce qui se trouve à gauche du rotor rapide est condensé en une seule table, recalculée
  seulement quand un rotor lent bouge, soit environ une frappe sur 26.

## Développement

```bash
uv run pytest
uv run ruff check
```

## Ce qui change depuis la version 1

La version 1 savait déchiffrer ses propres messages, mais **pas ceux d'une vraie Enigma**. Ses
câblages étaient justes, sa mécanique non :

- les rotors tournaient à l'envers ;
- ils entraînaient leur voisin au mauvais moment, et une fois de trop au passage par `A` ;
- le double pas était incorrect ;
- le rotor rapide était à gauche, et les anneaux n'existaient pas.

Un message chiffré avec la version 1 ne se déchiffre donc pas avec la version 2. L'API a aussi changé :
`from enigma import EnigmaMachine` remplace l'ancien module, et `encipher` remplace `encryptMessage`.

## Limites

Le réflecteur recâblable `UKW D`, l'`Uhr` et les modèles commerciaux ne sont pas simulés. Enigma est
cassée depuis les années 1930 : ne l'utilisez pas pour protéger de vraies données.

## Sources

- [Crypto Museum : câblages des rotors](https://www.cryptomuseum.com/crypto/enigma/wiring.htm)
- [Wikipédia : Enigma rotor details](https://en.wikipedia.org/wiki/Enigma_rotor_details)
