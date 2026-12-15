"""Read-only preflight for AUMA community drafts. It has no accept or publish action."""
import hashlib
import json
from pathlib import Path
import re
import sys

if __package__:
    from . import speech
else:
    import speech

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT.parent / "v18.0"
CANON_FILE = ROOT / "auma-canon-v19.json"
PIN = hashlib.sha256(CANON_FILE.read_bytes()).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON key")
    return obj


def read(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def digest(draft):
    payload = json.dumps(draft, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(payload.encode()).hexdigest()


CANON = read(CANON_FILE)
require(PIN == read(ROOT / "VALIDATION.json")["v19"], "v19 digest mismatch")
VOCAB = {x["token"]:x for x in CANON["vocab"]}
GAPS = {g["id"]: g for g in read(BASE / "concept-coverage.json")}
DEAD = {"sega"}  # Model danger pattern, beyond the deprecatedForms table.
OLD = {}
for row in CANON["deprecatedForms"]:
    forms, _, senses = row["deprecated"].partition(" = ")
    for t in re.split(r", | / ", forms):
        if t in VOCAB:
            OLD[t] = senses.split(" / ")
        else:
            DEAD.add(t)

TEXT = set("""proposalId meaningId kind status baseSha256 proposedToken intendedMeaning
partOfSpeech reason etymology collisionCheck pronunciation culturalRisk migration""".split())
FIELDS = TEXT | set("""revision previousSha256 sourceGroups exampleSentences
introducedDayRecommendation usage dissentIssues""".split())
LETTER = r"[abdefghijklmnoprstuvwyz]"
WORD = LETTER + r"+(?:-" + LETTER + r"+)*"
FOLDS = {"voicing": ("bp", "dt", "gk", "fv", "sz"), "liquids/n": ("rln",), "lips": ("bvpfw",)}


def edit(a, b):
    if abs(len(a) - len(b)) > 2:
        return 3
    costs = list(range(len(b) + 1))
    for i, left in enumerate(a, 1):
        row = [i]
        for j, right in enumerate(b, 1):
            row.append(min(row[-1] + 1, costs[j] + 1, costs[j-1] + (left != right)))
        costs = row
    return costs[-1]


def label(token):
    return f"{token} ({VOCAB[token]['translation']})" if token in VOCAB else f"{token} (retired)"


def screen(form, meaning):
    # Orthographic stress tests only. Never substitute them for blinded listening.
    key = re.sub("[- ]", "", form)
    others = sorted((set(VOCAB) | DEAD) - {form})
    neighbours = {t: edit(key, t.replace("-", "")) for t in others}
    close = [label(t) for t, distance in neighbours.items() if distance <= 1]
    two = [label(t) for t, distance in neighbours.items() if distance == 2]
    sounds = {}
    for name, groups in FOLDS.items():
        table = str.maketrans({c: g[0] for g in groups for c in g})
        matches = [label(t) for t in others if key.translate(table) == t.replace("-", "").translate(table)]
        if matches:
            sounds[name] = matches
    terms = set(re.findall(r"[a-z]+", meaning.lower())) - set("a an the by of at for with from in to or and as one".split())
    overlap = [label(t) for t, row in VOCAB.items() if terms.intersection(re.findall("[a-z]+", row["translation"].lower()))]
    splits = [key[:i] + " " + key[i:] for i in range(1, len(key))
              if key[:i] in VOCAB and key[i:] in VOCAB and key[:i] + " " + key[i:] != form]
    return {"near": close, "distanceTwo": two, "folds": sounds, "twoWordReadings": splits, "glossOverlap": overlap}


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def feedback(d):
    refs = d["dissentIssues"]
    require(type(refs) is list and all(type(n) is int and n > 0 for n in refs)
            and len(set(refs)) == len(refs), "use distinct public issue numbers for dissent")
    require(type(d["usage"]) is list, "usage must be a list")
    seen = set()
    for report in d["usage"]:
        require(type(report) is dict and set(report) == {"issue", "consent", "context", "finding"},
                "cite a public aggregate only, omit names and transcripts")
        issue = report["issue"]
        require(type(issue) is int and issue > 0 and issue not in seen, "expected distinct public usage issues")
        seen.add(issue)
        require(report["consent"] == "public-aggregate" and report["context"] in
                ("conversation", "lesson", "listening", "writing") and report["finding"] in
                ("worked", "confused", "existing-solution", "unclear"), "missing clearance or unknown usage category")


def inspect(d):
    require(type(d) is dict and set(d) == FIELDS, "use exactly the template fields")
    require(all(nonempty(d[k]) for k in TEXT), "missing text")
    require(d["status"] == "community_garden" and d["baseSha256"] == PIN, "only pinned Garden drafts")
    require(all(re.fullmatch("[a-z][a-z0-9-]*", d[k]) for k in ("proposalId", "meaningId")), "invalid ID")
    require(type(d["revision"]) is int and d["revision"] >= 1, "invalid revision")
    refs = d["sourceGroups"]
    require(type(refs) is list and all(isinstance(g, str) and g in GAPS for g in refs)
            and len(set(refs)) == len(refs), "unknown or duplicate v18 group")
    day = d["introducedDayRecommendation"]
    require(type(day) is int and 1 <= day <= 84, "day must be 1–84")
    feedback(d)
    kind, text, aid = d["kind"], d["proposedToken"], d["pronunciation"]
    require(re.fullmatch(WORD + "(?: " + WORD + ")*", text), "lowercase Auma spelling and single spaces required")
    parts = text.split()
    require(kind in ("word", "sense", "phrase") and (kind == "phrase") == (len(parts) > 1), "wrong proposal kind")
    require(not DEAD.intersection(parts), "retired form")
    if kind == "word":
        require(text not in VOCAB, "already registered, check its sense")
        require("-" not in text and re.search("[aeiou]", text) and not re.search("sh|hm|gh|[aeiou]{3}", text),
                "outside the conservative Garden root screen")
        require(re.fullmatch("[a-z]+(?:-[a-z]+)*", aid) and not re.search(r"g(?=ee|eh)", aid)
                and speech.decode(aid) == text, "pronunciation must encode each letter, using gh before ee or eh")
    else:
        require(all(t in VOCAB for t in parts), "use registered words, propose new roots separately")
        require(aid == " ".join(speech.aid(t) for t in parts), "copy the reviewed speech display cues")
        if kind == "sense":
            require(VOCAB[text]["changePolicy"] != "requires_founder_or_canon_council_approval",
                    "protected or locked meaning, route to stewards")
            gloss = d["intendedMeaning"].lower()
            require(not any(re.search(r"\b" + re.escape(s) + r"\b", gloss) for s in OLD.get(text, [])),
                    "retired sense, consult deprecatedForms")
            require(gloss.strip() != VOCAB[text]["translation"].lower(), "same gloss, document usage instead")
    checks = screen(text, d["intendedMeaning"])
    if kind == "word" and checks["near"]:
        raise ValueError("v19 collision screen: " + ", ".join(checks["near"]))
    lines = d["exampleSentences"]
    require(type(lines) is list and lines, "supply an example")
    used = set()
    for example in lines:
        require(type(example) is dict and set(example) == {"auma", "english"} and
                all(nonempty(x) for x in example.values()), "example needs Auma and English")
        s = example["auma"]
        require(re.fullmatch(WORD + "(?:,? " + WORD + r")*[?!.]?", s)
                and re.search(r"(^| )" + re.escape(text) + r"(?=[ ,?!.]|$)", s), "use the full form in a simple example")
        used.update(re.findall(WORD, s))
    if kind == "word":
        used.remove(text)
    for t in sorted(used):
        require(t in VOCAB, "unknown example token: " + t)
        intro = VOCAB[t]["introducedDay"]
        require(intro is not None and intro <= day, "unavailable at this day: " + t)
    return {"label": "PROPOSED", "proposalId": d["proposalId"], "meaningId": d["meaningId"],
            "revision": d["revision"], "sha256": digest(d), "form": text,
            "sources": {g: GAPS[g]["sourceConcept"] for g in refs},
            "checkScope": sorted({label(t) for g in refs for t in GAPS[g]["candidateTokens"]}),
            "dependsOn": {t: label(t) for t in parts if t in VOCAB},
            "adoptedFromV18": sorted(t for t in used if VOCAB[t]["v18Status"] == "candidate"),
            "retiredSenses": {t: OLD[t] for t in sorted(used & OLD.keys())},
            "usage": d["usage"], "dissentIssues": d["dissentIssues"], **checks}


def check(drafts):
    history = {}
    for d in drafts:
        report = inspect(d)
        key = (d["proposalId"], d["revision"])
        require(key not in history, "duplicate proposal revision")
        history[key] = (d, report)
    latest = {}
    for (pid, number), (d, report) in sorted(history.items()):
        if number == 1:
            require(d["previousSha256"] is None, "first revision must start with null")
        else:
            require((pid, number - 1) in history, "missing previous revision")
            old, previous = history[pid, number - 1]
            require(previous["sha256"] == d["previousSha256"], "broken revision link")
            require(all(d[k] == old[k] for k in ("kind", "meaningId")), "changed proposal identity")
            require(set(old["dissentIssues"]) <= set(d["dissentIssues"]), "keep dissent references")
        latest[pid] = report
    for pid, row in latest.items():
        row["compareDrafts"] = [other for other, r in latest.items() if pid != other and
                                (r["meaningId"] == row["meaningId"] or edit(r["form"], row["form"]) <= 1)]
    return list(latest.values())


if __name__ == "__main__":
    try:
        paths = list(map(Path, sys.argv[1:])) or sorted((ROOT / "garden/examples").glob("*.json"))
        print(json.dumps({"review": "Human review required. Usage unverified. No canon changes.",
                          "drafts": check([read(p) for p in paths])}, ensure_ascii=False, indent=2))
    except (ValueError, OSError) as exc:
        sys.exit("Draft check failed: " + str(exc))
