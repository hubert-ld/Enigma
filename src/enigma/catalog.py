"""Câblages historiques des rotors et des réflecteurs.

Source : https://www.cryptomuseum.com/crypto/enigma/wiring.htm
"""

from typing import NamedTuple


class RotorSpec(NamedTuple):
    wiring: str
    #: Lettres visibles dans la fenêtre au moment où le rotor va entraîner son voisin.
    notches: str


ROTORS = {
    "I": RotorSpec("EKMFLGDQVZNTOWYHXUSPAIBRCJ", "Q"),
    "II": RotorSpec("AJDKSIRUXBLHWTMCQGZNPYFVOE", "E"),
    "III": RotorSpec("BDFHJLCPRTXVZNYEIWGAKMUSQO", "V"),
    "IV": RotorSpec("ESOVPZJAYQUIRHXLNFTGKDCMWB", "J"),
    "V": RotorSpec("VZBRGITYUPSDNHLXAWMJQOFECK", "Z"),
    "VI": RotorSpec("JPGVOUMFYQBENHZRDKASXLICTW", "ZM"),
    "VII": RotorSpec("NZJHGRCXMYSWBOUFAIVLPEKQDT", "ZM"),
    "VIII": RotorSpec("FKQHTLXOCBJSPDZRAMEWNIUYGV", "ZM"),
}

#: Quatrième rotor de la M4 : plus fin, il ne tourne jamais tout seul.
GREEK_ROTORS = {
    "BETA": RotorSpec("LEYJVCNIXWPBQMDRTAKZGFUHOS", ""),
    "GAMMA": RotorSpec("FSOKANUERHMBTIYCWLQPZXVGJD", ""),
}

REFLECTORS = {
    "UKW A": "EJMZALYXVBWFCRQUONTSPIKHGD",
    "UKW B": "YRUHQSLDPXNGOKMIEBFZCWVJAT",
    "UKW C": "FVPJIAOYEDRZXWGCTKUQSBNMHL",
}

#: Réflecteurs fins de la M4, qui laissent la place au quatrième rotor.
THIN_REFLECTORS = {
    "UKW BRUNO": "ENKQAUYWJICOPBLMDXZVFTHRGS",
    "UKW CASAR": "RDOBJNTKVEHMLFCWZAXGYIPSUQ",
}
