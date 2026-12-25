"""How many words carry the running text of today's lessons and readers, before and after words are taken apart."""
import collections
import json
import re
import count as C

_, _, _, made = C.main()
readers = C.CANON['readers']
text = [s[k] for steps in C.CANON['lessons'].values() for s in steps for k in ('sentence', 'aumaText', 'word') if s.get(k)]


def walk(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ('auma', 'text', 'aumaText') and isinstance(v, str):
                text.append(v)
            else:
                walk(v)
    elif isinstance(o, list):
        for x in o:
            walk(x)


walk(readers)
tokens = [p for s in text for t in re.findall(r'[a-z]+(?:-[a-z]+)*', s.lower()) for p in t.split('-') if p in C.WORDS]
pieces = {*C.M.FRONT, *C.M.STRENGTH, *C.M.BUILDER}
# With the pieces known, a built word costs nothing beyond its base word.
base = [next(p for p in C.resolve(t, made) if p not in pieces) if t in made else t for t in tokens]


def cover(tokens):
    c, total, seen, out = collections.Counter(tokens), len(tokens), 0, {}
    for i, (_, n) in enumerate(c.most_common(), 1):
        seen += n
        for p in (80, 90, 95):
            if seen/total >= p/100:
                out.setdefault(p, i)
    return dict(different=len(c), running=total, **{f'for{p}percent': n for p, n in out.items()})


if __name__ == '__main__':
    print('today', cover(tokens))
    print('pieces', cover(base))
