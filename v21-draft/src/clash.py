"""Everyday built words that sound like another word."""
import collections
import count as C
import machine as M
from strict import SMALL, NUMBER


def clashes(bases):
    made = collections.defaultdict(list)
    for b in bases:
        for p, w in M.forms(b).items():
            if sum(map(bool, p)) <= 1:
                made[w].append((p, b))
    return {w: x for w, x in made.items() if len(x) > 1}


def words():
    """The words left to learn that can take pieces."""
    small = SMALL | NUMBER | C.WORDS.keys() & set('mi tu ta we mili iti ita aku itino siri weto esi sapa kosa ketu kemo keno komo kwanto a ya au nau ante pos hiro tiro wa yei he uf hm sh opa autsi tari bado'.split())
    return [w for w in C.main()[2] if '-' not in w and w not in small]


if __name__ == '__main__':
    bases = words()
    print(len(bases), 'words left to learn that can take pieces,', sum(w[-1] == 'i' for w in bases), 'end in -i')
    print(len(clashes(bases)), 'forms sound like another word:', sorted(clashes(bases)))
