from package.Plugboard import Plugboard
from package.Rotors import Rotors
from package.Reflector import Reflector

ALPHABET = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")

class EnigmaMachine():

    def __init__(self, idRot, idRef, pairs=None, rotorsPos=None):
        if not isinstance(idRot, (list, tuple)) or len(idRot) != 3:
            raise ValueError("La machine requiert exactement trois identifiants de rotor.")
        if rotorsPos is None:
            rotorsPos = [0, 0, 0]
        if not isinstance(rotorsPos, (list, tuple)) or len(rotorsPos) != 3:
            raise ValueError("La machine requiert exactement trois positions de rotor.")
        if any(
            not isinstance(position, int)
            or isinstance(position, bool)
            or not 0 <= position < len(ALPHABET)
            for position in rotorsPos
        ):
            raise ValueError("Les positions des rotors doivent être des entiers entre 0 et 25.")

        if pairs is None:
            pairs = []
        self.FIRST_PARAMS = {
            "idRot": list(idRot),
            "idRef": idRef,
            "pairs": list(pairs),
            "rotorsPos": list(rotorsPos),
        }
        self.rotors = Rotors(idRot, rotorsPos)
        self.refl = Reflector(idRef)
        numericalPairs = []
        for pair in pairs:
            if not isinstance(pair, tuple) or len(pair) != 2:
                raise ValueError("Chaque paire doit contenir exactement deux lettres.")
            first, second = pair
            if not isinstance(first, str) or not isinstance(second, str):
                raise ValueError("Chaque connexion du plugboard doit être une paire de lettres.")
            first, second = first.upper(), second.upper()
            if first not in ALPHABET or second not in ALPHABET:
                raise ValueError("Les connexions du plugboard doivent utiliser les lettres A à Z.")
            numericalPairs.append((ALPHABET.index(first), ALPHABET.index(second)))
        self.plugBoard = Plugboard(numericalPairs)

    def reset(self):
        self.rotors = Rotors(self.FIRST_PARAMS["idRot"], self.FIRST_PARAMS["rotorsPos"])

    def encryptLetter(self, letter):
        if not isinstance(letter, str) or len(letter) != 1 or letter.upper() not in ALPHABET:
            raise ValueError("encryptLetter attend une lettre entre A et Z.")
        indexLetter = ALPHABET.index(letter.upper())
        indexLetter = self.plugBoard.changeLetter(indexLetter) # On change la lettre selon le plugBoard au départ
        indexLetter = self.rotors.runThrough(indexLetter, dansSensAller=True) # Premier Passage
        indexLetter = self.refl.reflect(indexLetter) # Réflecteur
        indexLetter = self.rotors.runThrough(indexLetter, dansSensAller=False) # Retour
        indexLetter = self.plugBoard.changeLetter(indexLetter) # On change la lettre selon le plugBoard à la fin
        return ALPHABET[indexLetter] # Retourne la lettre encryptée

    def encryptMessage(self, message):
        encryptedMessage = ""
        for caractere in message.upper():
            if caractere in ALPHABET: # Si c'est une lettre
                #* La frappe d'une touche provoquait d'abord une avancée sur les rotors et ensuite seulement une connexion électrique.
                self.rotors.moveRotors() 
                encryptedMessage += self.encryptLetter(caractere)
            else: #Signe de poctuation ou autre
                encryptedMessage += caractere
        return encryptedMessage
    
    def __repr__(self):
        return str(self.rotors) + str(self.plugBoard) + '\n'

# MESSAGE = "HELLO"
# ROTORS = ["II", "IV", "V"]
# REFLECTOR = "UKW B"
# POSITIONS = [2,21,12]
# PAIRS = "AV BS CG DL FU HZ IN KM OW RX"

# # ROTORS = ROTORS[-1::-1]
# # POSITIONS = POSITIONS[-1::-1]

# machine = EnigmaMachine(ROTORS, REFLECTOR, Plugboard.stringToListTuples(PAIRS), POSITIONS)
# encryptedMessage = machine.encryptMessage(MESSAGE)
# print(encryptedMessage)
# machine = EnigmaMachine(ROTORS, REFLECTOR, Plugboard.stringToListTuples(PAIRS), POSITIONS)
# print(MESSAGE)
# print(machine.encryptMessage(encryptedMessage))

