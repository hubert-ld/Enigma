import unittest

from EnigmaMachine import EnigmaMachine
from package.Plugboard import Plugboard


class EnigmaMachineTests(unittest.TestCase):
    def setUp(self):
        self.rotors = ["II", "IV", "V"]
        self.reflector = "UKW B"
        self.positions = [2, 21, 12]
        self.pairs = Plugboard.stringToListTuples("AV BS CG DL FU HZ IN KM OW RX")

    def make_machine(self):
        return EnigmaMachine(self.rotors, self.reflector, self.pairs, self.positions)

    def test_known_configuration_is_deterministic(self):
        self.assertEqual(self.make_machine().encryptMessage("HELLO"), "PLXHU")

    def test_same_configuration_deciphers_a_message(self):
        plaintext = "HELLO, WORLD!"
        encrypted = self.make_machine().encryptMessage(plaintext)

        self.assertEqual(self.make_machine().encryptMessage(encrypted), plaintext)

    def test_non_letters_are_preserved_without_advancing_rotors(self):
        machine = self.make_machine()
        initial_positions = [
            machine.rotors.rotor1.position,
            machine.rotors.rotor2.position,
            machine.rotors.rotor3.position,
        ]

        self.assertEqual(machine.encryptMessage(" 123!?"), " 123!?")
        self.assertEqual(
            [
                machine.rotors.rotor1.position,
                machine.rotors.rotor2.position,
                machine.rotors.rotor3.position,
            ],
            initial_positions,
        )

    def test_reset_restores_initial_rotor_positions(self):
        machine = self.make_machine()
        machine.encryptMessage("ABC")
        machine.reset()

        self.assertEqual(
            [
                machine.rotors.rotor1.position,
                machine.rotors.rotor2.position,
                machine.rotors.rotor3.position,
            ],
            self.positions,
        )

    def test_encrypt_message_advances_the_first_rotor(self):
        machine = self.make_machine()
        start_position = machine.rotors.rotor1.position

        machine.encryptMessage("A")

        self.assertEqual(machine.rotors.rotor1.position, (start_position + 1) % 26)

    def test_encrypt_letter_requires_one_letter(self):
        with self.assertRaises(ValueError):
            self.make_machine().encryptLetter("12")


class PlugboardTests(unittest.TestCase):
    def test_parses_whitespace_separated_pairs(self):
        self.assertEqual(
            Plugboard.stringToListTuples("AV   BS\nCG"),
            [("A", "V"), ("B", "S"), ("C", "G")],
        )

    def test_rejects_invalid_or_reused_letters(self):
        for pairs in ("A", "A1", "AB AC"):
            with self.subTest(pairs=pairs):
                with self.assertRaises(ValueError):
                    Plugboard.stringToListTuples(pairs)

    def test_accepts_empty_configuration_and_noop_pair(self):
        self.assertEqual(Plugboard.stringToListTuples(""), [])
        self.assertEqual(Plugboard.stringToListTuples("AA"), [("A", "A")])


class ConfigurationValidationTests(unittest.TestCase):
    def test_requires_three_rotors_and_positions(self):
        with self.assertRaises(ValueError):
            EnigmaMachine(["I", "II"], "UKW A")
        with self.assertRaises(ValueError):
            EnigmaMachine(["I", "II", "III"], "UKW A", rotorsPos=[0, 1])

    def test_rejects_out_of_range_rotor_position(self):
        with self.assertRaises(ValueError):
            EnigmaMachine(["I", "II", "III"], "UKW A", rotorsPos=[26, 0, 0])


if __name__ == "__main__":
    unittest.main()
