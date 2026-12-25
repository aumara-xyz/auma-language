"""Write ../HANDS.md from ../signs.json, which comes from the hands study."""
from pathlib import Path
import json
import machine as M

OUT = Path(__file__).resolve().parents[1]
signs = json.loads((OUT/'signs.json').read_bytes())
rows = [f"| **{x['auma']}** | {x['meaning']} | {x['how']} |" for x in signs.values()]
M.save(OUT/'HANDS.md', '''# A hand beside the voice

> **Not a sign language. Deaf signers need to check it before anyone teaches it.**

Sign languages are full languages and belong to Deaf communities. These are gestures that go with speaking. No person has tried them. The full study, with pictures, sources and what was thrown out, is in its own folder, [hands/](hands/HANDS.md).

## Four rules

1. **The way a sign ends says how strong it is.** -la: two tiny bounces. -ra: sink slowly and hold. -na: slide away in waves. It goes on any sign, or on a flat hand while you say the word. Hand on your heart is `ama`. Hand on your heart, sinking slow and deep, is `amara`.
2. **Point only at yourself.** Give others an open hand.
3. **Eyebrows up makes it a question,** until you finish asking. `nuna?` needs nothing more.
4. **Numbers go in the same order as the words.** Fingers up for 1 to 5, hand sideways adds five, one hop for each zero after ten. 47 is four, ten, seven.

**The hands tell `no` and `no-` apart, and the voice does not.** `no` wags a finger, `no-` touches the other shoulder.

## The signs

| Piece | Meaning | How |
| --- | --- | --- |
'''+'\n'.join(rows)+'''

`fabulo` has a sign ready, but the word waits for Peter.

**Missing:** past and future, a million, `de`, `ta`, `tuli`, `weto`, greetings and most words.
''')
print(len(rows), 'signs')
