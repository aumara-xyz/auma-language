"""Everyday built words that sound like another word. Prints one count for -ina and one for the -sa on offer."""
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


if __name__ == '__main__':
    small = SMALL | NUMBER | C.WORDS.keys() & set('mi tu ta we mili iti ita aku itino siri weto esi sapa kosa ketu kemo keno komo kwanto a ya au nau ante pos hiro tiro wa yei he uf hm sh opa autsi'.split())
    bases = [w for w in C.main()[2] if '-' not in w and w not in small]
    print(len(bases), 'words left to learn that can take pieces,', sum(w[-1] == 'i' for w in bases), 'end in -i')
    print('-ina:', len(clashes(bases)), sorted(clashes(bases)))
    M.BUILDER = {k: v for k, v in M.BUILDER.items() if k != 'ina'} | {'sa': 'the quality of'}
    print('-sa: ', len(clashes(bases)), sorted(clashes(bases)))
