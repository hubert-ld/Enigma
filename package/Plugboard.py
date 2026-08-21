ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

def mod26(input):
    """
    Returne le nombre d'entrée modulo 26
    """
    # Pour forcer l'input à être positif
    while input < 0 :
        input += 26
    # pour forcer l'input à être compris entre 0 et 26
    input = input % 26
    return input

class Plugboard():
    def __init__(self, pairs):
        """Crée le tableau de connexions à partir de paires d'indices 0--25."""
        self.pairs = []
        used_letters = set()
        for pair in pairs:
            if not isinstance(pair, tuple) or len(pair) != 2:
                raise ValueError("Chaque paire du plugboard doit contenir exactement deux lettres.")

            first, second = pair
            if (
                not isinstance(first, int)
                or isinstance(first, bool)
                or not isinstance(second, int)
                or isinstance(second, bool)
                or not 0 <= first < len(ALPHABET)
                or not 0 <= second < len(ALPHABET)
            ):
                raise ValueError("Les connexions du plugboard doivent être des indices entre 0 et 25.")

            pair_letters = {first, second}
            if used_letters.intersection(pair_letters):
                raise ValueError("Une lettre ne peut appartenir qu'à une seule paire du plugboard.")

            used_letters.update(pair_letters)
            self.pairs.append((first, second))
    
    def changeLetter(self, letterNumber):
        letterNumber = mod26(letterNumber)
        for pair in self.pairs: # On regarde toutes les pairs
            if letterNumber in pair: # Si une des pairs contient le numéro en question
                return pair[(pair.index(letterNumber)+1)%2]
        return letterNumber

    def __repr__(self):
        """
        Renvoie une chaîne de caractère représentant l'objet
        """
        represenation = "====== PLUGBOARD ======\n"
        for pair in self.pairs:
            represenation += str(ALPHABET[pair[0]])+str(ALPHABET[pair[1]])+" "
        return represenation

    @staticmethod
    def stringToListTuples(stringPairs):
        """
        Elle permet de saisir plus feacilement les pairs
        :param: stringPairs est une chaîne de caractère avec les pères représentées comme ceci : "AB DE GL JH"
        :return: une liste de tuple où chaque tuple correspond à une paire
        """
        if not isinstance(stringPairs, str):
            raise ValueError("Les paires du plugboard doivent être une chaîne de caractères.")

        pairs = stringPairs.upper().split()
        if len(pairs) > 10:
            raise ValueError("Le plugboard accepte au maximum dix paires.")

        listeTuplePairs = []
        used_letters = set()
        for pair in pairs:
            if len(pair) != 2 or any(letter not in ALPHABET for letter in pair):
                raise ValueError(
                    "Chaque paire doit contenir exactement deux lettres, par exemple « AB CD »."
                )
            if pair[0] in used_letters or pair[1] in used_letters:
                raise ValueError("Une lettre ne peut appartenir qu'à une seule paire du plugboard.")
            used_letters.update(pair)
            listeTuplePairs.append((pair[0], pair[1]))
        return listeTuplePairs

# myPlug = Plugboard([(0,5),(1,6), (2,7), (3,8), (4, 9)])
# print(myPlug)

