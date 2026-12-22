"""Vecteurs connus et messages d'époque : la seule vraie preuve de fidélité.

Une machine fausse peut très bien se déchiffrer elle-même. Déchiffrer un message émis par
une véritable Enigma, en revanche, ne pardonne aucune erreur.
"""

import pytest

from enigma import EnigmaMachine


def test_reference_vector():
    assert EnigmaMachine(["I", "II", "III"]).encipher("AAAAA") == "BDZGO"


def test_reference_vector_with_rings():
    assert EnigmaMachine(["I", "II", "III"], rings="BBB").encipher("AAAAA") == "EWTYX"


MESSAGES = {
    "manuel de 1930": (
        dict(
            rotors=["II", "I", "III"],
            reflector="UKW A",
            rings=[23, 12, 21],
            positions="ABL",
            plugboard="AM FI NV PS TU WZ",
        ),
        "GCDSE AHUGW TQGRK VLFGX UCALX VYMIG MMNMF DXTGN VHVRM MEVOU YFZSL RHDRR XFJWC FHUHM "
        "UNZEF RDISI KBGPM YVXUZ",
        "FEIND LIQEI NFANT ERIEK OLONN EBEOB AQTET XANFA NGSUE DAUSG ANGBA ERWAL DEXEN DEDRE "
        "IKMOS TWAER TSNEU STADT",
    ),
    "Barbarossa, 1941": (
        dict(
            rotors=["II", "IV", "V"],
            reflector="UKW B",
            rings="BUL",
            positions="BLA",
            plugboard="AV BS CG DL FU HZ IN KM OW RX",
        ),
        "EDPUD NRGYS ZRCXN UYTPO MRMBO FKTBZ REZKM LXLVE FGUEY SIOZV EQMIK UBPMM YLKLT TDEIS "
        "MDICA GYKUA CTCDO MOHWX MUUIA UBSTS LRNBZ SZWNR FXWFY SSXJZ VIJHI DISHP RKLKA YUPAD "
        "TXQSP INQMA TLPIF SVKDA SCTAC DPBOP VHJK",
        "AUFKL XABTE ILUNG XVONX KURTI NOWAX KURTI NOWAX NORDW ESTLX SEBEZ XSEBE ZXUAF FLIEG "
        "ERSTR ASZER IQTUN GXDUB ROWKI XDUBR OWKIX OPOTS CHKAX OPOTS CHKAX UMXEI NSAQT DREIN "
        "ULLXU HRANG ETRET ENXAN GRIFF XINFX RGTX",
    ),
    "U-264 (M4), 1942": (
        dict(
            rotors=["BETA", "II", "IV", "I"],
            reflector="UKW BRUNO",
            rings="AAAV",
            positions="VJNA",
            plugboard="AT BL DF GJ HM NW OP QY RZ VX",
        ),
        "NCZW VUSX PNYM INHZ XMQX SFWX WLKJ AHSH NMCO CCAK UQPM KCSM HKSE INJU SBLK IOSX CKUB "
        "HMLL XCSJ USRR DVKO HULX WCCB GVLI YXEO AHXR HKKF VDRE WEZL XOBA FGYU JQUK GRTV UKAM "
        "EURB VEKS UHHV OYHA BCJW MAKL FKLM YFVN RIZR VVRT KOFD ANJM OLBG FFLE OPRG TFLV RHOW "
        "OPBE KVWM UQFM PWPA RMFH AGKX IIBG",
        "VONV ONJL OOKS JHFF TTTE INSE INSD REIZ WOYY QNNS NEUN INHA LTXX BEIA NGRI FFUN TERW "
        "ASSE RGED RUEC KTYW ABOS XLET ZTER GEGN ERST ANDN ULAC HTDR EINU LUHR MARQ UANT ONJO "
        "TANE UNAC HTSE YHSD REIY ZWOZ WONU LGRA DYAC HTSM YSTO SSEN ACHX EKNS VIER MBFA ELLT "
        "YNNN NNNO OOVI ERYS ICHT EINS NULL",
    ),
}


@pytest.mark.parametrize("name", MESSAGES)
def test_historical_message(name):
    settings, ciphertext, plaintext = MESSAGES[name]
    assert EnigmaMachine(**settings).encipher(ciphertext) == plaintext
    assert EnigmaMachine(**settings).encipher(plaintext) == ciphertext
