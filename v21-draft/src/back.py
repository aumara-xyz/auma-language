"""Write ../BACK.md from changes/4-back.json: January's small words that have a home again."""
from pathlib import Path
import json
import machine as M

OUT = Path(__file__).resolve().parents[1]
ROWS = json.loads((OUT/'src/changes/4-back.json').read_bytes())['back']

if __name__ == '__main__':
    part = lambda r: '\n'.join([
        f"## {r['idea']}: `{r['say']}`", '', f"**Where it stands:** {r['place']}", '',
        *(f'- `{a}` {b}' for a, b in r['talk']), '',
        *([f"**Strict:** {' '.join('`'+s+'`' for s in r['strict'])}", ''] if r['strict'] else []), r['note'], '', f"*{r['why']}*", ''])
    M.save(OUT/'BACK.md', '\n'.join([
        '# Five small things that came back', '',
        '**On offer, not locked.** January could say these and version 20 can’t. Three use words that are there. Two are words to learn, `tari` and `bado`.', '',
        *map(part, ROWS),
        '**[read]** marks a meaning looked up in a dictionary on 25 December 2026. No native speaker has been asked. Every sentence here is read by the [everyday reader](src/clear.py) or the [strict one](src/strict.py) in the tests.', '']))
    print(len(ROWS), 'came back')
