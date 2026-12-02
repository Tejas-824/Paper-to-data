# GSTIN pattern: 2 digits, 5 letters, 4 digits, 1 letter, 1 entity char, Z, 1 check char
DIGIT_FIX = {"O": "0", "D": "0", "I": "1", "L": "1", "S": "5", "B": "8", "Z": "2", "G": "6"}
LETTER_FIX = {"0": "O", "1": "I", "5": "S", "8": "B", "2": "Z", "6": "G"}


def fix_gstin(value: str) -> str:
    gstin = value.replace(" ", "").upper()
    if len(gstin) != 15:
        return value  # not the right length, leave it for the validator to flag

    fixed = []
    for i, ch in enumerate(gstin):
        if i in (0, 1, 7, 8, 9, 10):  # must be digits
            ch = DIGIT_FIX.get(ch, ch)
        elif i in (2, 3, 4, 5, 6, 11, 13):  # must be letters (position 13 is always Z)
            ch = LETTER_FIX.get(ch, ch)
        fixed.append(ch)
    return "".join(fixed)