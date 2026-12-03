"""E2E-0312: чистая функция проверки алгоритмом Луна (синтетика)."""


def luhn_valid(s: str) -> bool:
    digits = s.replace(" ", "")
    if not digits or not (digits.isascii() and digits.isdigit()):
        return False
    total = 0
    for i, ch in enumerate(reversed(digits)):
        d = int(ch)
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0
