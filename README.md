# Enigma

Simulateur pédagogique d'une machine **Enigma** écrit en Python. Le projet propose :

- une interface graphique Tkinter pour configurer la machine et chiffrer au clavier ;
- une API Python légère utilisable sans interface ;
- des rotors I à VIII, BETA et GAMMA, plusieurs réflecteurs et un plugboard.

> Ce projet est destiné à l'apprentissage. Enigma est cryptographiquement obsolète : ne l'utilisez pas pour protéger des données réelles.

## Prérequis

- Python 3.7 ou plus récent ;
- Tkinter pour utiliser l'interface graphique.

Le moteur de chiffrement et les tests n'ont aucune dépendance Python externe.

### Tkinter selon le système

| Système | Installation |
| --- | --- |
| Windows | Inclus avec l'installateur Python officiel. |
| macOS | Inclus avec Python.org ; vérifier avec `python3 -m tkinter`. |
| Debian/Ubuntu | `sudo apt install python3-tk` |
| Fedora | `sudo dnf install python3-tkinter` |

## Installation et lancement

Clonez le dépôt, placez-vous à sa racine, puis activez un environnement virtuel.

```bash
git clone https://github.com/hubert-ld/Enigma.git
cd Enigma
python3 -m venv .venv
source .venv/bin/activate
python Application.py
```

Sous Windows PowerShell, l'activation est :

```powershell
.\.venv\Scripts\Activate.ps1
python Application.py
```

Dans l'environnement de développement de ce projet, l'environnement déjà disponible sur le bureau peut être activé ainsi :

```bash
source ~/Desktop/ml-env/bin/activate
python Application.py
```

L'application peut aussi être lancée depuis un autre répertoire :

```bash
python /chemin/vers/Enigma/Application.py
```

Les ressources optionnelles sont résolues relativement au script ; l'absence d'icône ne bloque donc pas le démarrage.

## Utiliser l'interface graphique

![Interface graphique Enigma](gui.png)

1. Choisissez les trois rotors, leur position initiale (de `0` à `25`) et le réflecteur.
2. Saisissez les connexions du plugboard, par exemple `AV BS CG`. Une paire `AA` est acceptée comme connexion neutre.
3. Cliquez sur **SET** pour appliquer la configuration.
4. Appuyez sur **F1**, puis tapez des lettres. La sortie apparaît à droite et le voyant correspondant s'allume.

Raccourcis :

| Touche | Action |
| --- | --- |
| F1 | Démarrer le chiffrement |
| F2 | Arrêter le chiffrement |
| F11 | Passer en plein écran |
| Échap | Quitter le plein écran |
| RESET | Revenir à la dernière configuration appliquée avec SET |

La fenêtre est maximisée avec une stratégie compatible Windows, macOS et Linux. Son apparence peut toutefois varier légèrement selon le gestionnaire de fenêtres et les polices installées.

## Utilisation comme bibliothèque

Le moteur est exposé par `EnigmaMachine`. Les positions sont des indices alphabétiques : `0` correspond à `A`, `1` à `B`, etc.

```python
from EnigmaMachine import EnigmaMachine
from package.Plugboard import Plugboard

machine = EnigmaMachine(
    ["II", "IV", "V"],
    "UKW B",
    Plugboard.stringToListTuples("AV BS CG DL FU HZ IN KM OW RX"),
    [2, 21, 12],
)

encrypted = machine.encryptMessage("HELLO")
print(encrypted)  # PLXHU

# Pour déchiffrer, recréer une machine avec la même configuration.
decoded = EnigmaMachine(
    ["II", "IV", "V"],
    "UKW B",
    Plugboard.stringToListTuples("AV BS CG DL FU HZ IN KM OW RX"),
    [2, 21, 12],
).encryptMessage(encrypted)
print(decoded)  # HELLO
```

`encryptMessage()` met les lettres en majuscules, avance les rotors avant chaque lettre et conserve les espaces, chiffres et signes de ponctuation. `encryptLetter()` ne fait pas avancer les rotors ; il attend une seule lettre de `A` à `Z`.

## Configuration

| Paramètre | Valeurs / format |
| --- | --- |
| Rotors | `I` à `VIII`, `BETA`, `GAMMA` ; exactement trois identifiants |
| Réflecteurs | `UKW A`, `UKW B`, `UKW C`, `UKW BRUNO`, `UKW CASAR` |
| Positions | Trois entiers de `0` à `25` |
| Plugboard | Jusqu'à 10 paires séparées par des espaces, par exemple `AV BS CG` |

Chaque lettre du plugboard ne peut appartenir qu'à une seule paire. Les configurations invalides signalent désormais une `ValueError` explicite.

## Architecture

```text
Application.py       Interface Tkinter
EnigmaMachine.py     Orchestration du chiffrement
package/Rotors.py    Rotors et avance mécanique
package/Reflector.py Réflecteurs
package/Plugboard.py Connexions du plugboard
tests/               Tests unitaires standard-library
```

Le chemin d'une lettre est :

```text
plugboard → rotors (aller) → réflecteur → rotors (retour) → plugboard
```

## Tests

Après avoir activé l'environnement virtuel, lancez :

```bash
python -m unittest discover -v
```

La suite vérifie un vecteur de configuration reproductible, la réversibilité du chiffrement, l'avance et le reset des rotors, la conservation des caractères non alphabétiques, ainsi que la validation des paramètres.

## Limitations

- Le simulateur emploie trois rotors actifs : les rotors BETA et GAMMA sont sélectionnables mais le modèle M4 à quatre rotors fixes n'est pas implémenté.
- Les réglages historiques complets (Ringstellung, indicateurs, procédures de clés) ne sont pas modélisés.
- L'algorithme d'entraînement des rotors est une simulation pédagogique ; il ne faut pas l'utiliser pour prétendre reproduire toutes les variantes historiques d'Enigma.
- Les réglages de l'interface ne sont pas sauvegardés entre les sessions.
