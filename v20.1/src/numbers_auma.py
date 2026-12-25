"""Whole numbers and decimals in Auma, in both directions.

A small number before a bigger one multiplies it. A small number after a bigger one adds to it.
"""
import re

DIGITS = 'nula un du tri kuatro han heksa seti soka suna'.split()
SCALES = [('trilona', 10**12), ('bilona', 10**9), ('milona', 10**6), ('mila', 1000)]
LIMIT = 10**15


def _group(n):
    """1–999, as parts."""
    out = []
    hundreds, rest = divmod(n, 100)
    if hundreds:
        out += ([DIGITS[hundreds]] if hundreds > 1 else []) + ['sento']
    tens, unit = divmod(rest, 10)
    if tens:
        out += ([DIGITS[tens]] if tens > 1 else []) + ['des']
    if unit:
        out.append(DIGITS[unit])
    return out


def say(n):
    """say(3500) → 'tri-mila-han-sento'"""
    if type(n) is not int or not 0 <= n < LIMIT:
        raise ValueError('Use a whole number from 0 to 999,999,999,999,999')
    if n == 0:
        return 'nula'
    parts = []
    for name, size in SCALES:
        count, n = divmod(n, size)
        if count:
            parts += (_group(count) if count > 1 else []) + [name]
    return '-'.join(parts + (_group(n) if n else []))


def read(text):
    """read('tri-mila-han-sento') → 3500. Refuses any spelling that say() would not produce."""
    parts, total, group = text.split('-'), 0, []
    sizes = dict(SCALES)

    def close(group):
        value, i = 0, 0
        while i < len(group):
            digit = DIGITS.index(group[i]) if group[i] in DIGITS else None
            unit = {'sento': 100, 'des': 10}.get(group[i] if digit is None else (group[i+1] if i+1 < len(group) else ''))
            if digit is None and unit is None:
                raise ValueError('Not a number word: '+group[i])
            value += (1 if digit is None else digit)*(unit or 1)
            i += 2 if digit is not None and unit else 1
        return value

    for part in parts:
        if part in sizes:
            total += (close(group) if group else 1)*sizes[part]
            group = []
        else:
            group.append(part)
    total += close(group)
    if total >= LIMIT or say(total) != text:
        raise ValueError('Not a standard number: '+text)
    return total


def say_decimal(text):
    """say_decimal('3.14') → 'tri pointo un kuatro'"""
    if not re.fullmatch(r'\d+\.\d+', text):
        raise ValueError('Use digits, a point and digits')
    whole, digits = text.split('.')
    return ' '.join([say(int(whole)), 'pointo']+[DIGITS[int(d)] for d in digits])


def date(day, month, year=None):
    """date(25, 12, 2026) → 'du-des-han-imo dina di mensa-des-du di anua-du-mila-du-des-heksa'"""
    if not (1 <= month <= 12 and 1 <= day <= [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month-1]):
        raise ValueError('No such day')
    return f'{say(day)}-imo dina di mensa-{say(month)}' + (f' di anua-{say(year)}' if year else '')


if __name__ == '__main__':
    import sys
    if len(sys.argv) != 2:
        sys.exit('Give one number, such as 3500 or 3.14, or one Auma number, such as tri-mila')
    arg = sys.argv[1].replace(',', '')
    print(say_decimal(arg) if '.' in arg else say(int(arg)) if arg.isdigit() else read(arg))
