"""Run from the repository with python3 -m unittest discover -s v19.0/tests."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import garden as g


def sample(name="bag-word"):
    return g.read(g.ROOT / "garden" / "examples" / (name + ".json"))


def changed(**fields):
    return dict(sample(), **fields)


def revision(d):
    return dict(d, revision=d["revision"]+1, previousSha256=g.digest(d))


class Garden(unittest.TestCase):
    def test_distinguish_existing_phrases_candidate_senses_and_gaps(self):
        rows = g.check([sample(), sample("phone-call-sense"), sample("head-pain-phrase")])
        self.assertEqual([row["label"] for row in rows], ["PROPOSED"]*3)
        bag, pain, call = rows
        self.assertEqual(bag["checkScope"], ["bagajo (luggage / baggage)"])
        self.assertIn("paketo (package / parcel)", bag["distanceTwo"])
        self.assertEqual(set(pain["dependsOn"]), {"dolo", "en", "kapo"})
        self.assertEqual(call["candidateDependencies"], ["apela"])
        self.assertIn("telefona (phone)", call["glossOverlap"])
        self.assertTrue(all(not d["usage"] and not d["dissentIssues"] for d in rows))
        self.assertNotIn("sakelo", g.VOCAB)

    def test_no_silent_authority_or_retargeting(self):
        for bogus in ({"status": "accepted_canon"}, {"status": "candidate"}, {"votes": 99},
                      {"ownerApproved": True}, {"baseSha256": "0"*64}, {"sourceGroups": ["G999"]},
                      {"culturalRisk": ""}, {"revision": True}, {"introducedDayRecommendation": True}):
            with self.subTest(bogus=bogus), self.assertRaises(ValueError):
                g.check([changed(**bogus)])
        with self.assertRaises(ValueError):
            json.loads('{"status":"accepted_canon","status":"community_garden"}', object_pairs_hook=g.unique)

    def test_locked_and_retired_senses(self):
        for t in ("kira", "penso", "mi", "menta"):
            d = dict(sample("phone-call-sense"), proposedToken=t, pronunciation=g.VOCAB[t]["pronunciation"])
            with self.assertRaisesRegex(ValueError, "protected or locked"):
                g.check([d])
        d = dict(sample("phone-call-sense"), proposedToken="feka", pronunciation="feh-kah", intendedMeaning="fake")
        with self.assertRaisesRegex(ValueError, "retired sense"):
            g.check([d])

    def test_spelling_retired_forms_and_one_edit_neighbours(self):
        for token in ("sega", "na", "nu", "lingua", "kanita", "vola", "deja", "siti", "mi", "sakelo ",
                      "sa\u200bke", "ｓakelo", "sаkelo", "sAcelo", "sha", "maaao", "ghena", "hmora", "-iva", "sak-elo"):
            with self.subTest(token=token), self.assertRaises(ValueError):
                g.check([changed(proposedToken=token)])
        for t, sound, collision in [("sako", "sah-koh", "salo"), ("skirva", "skeer-vah", "skirvi")]:
            with self.assertRaisesRegex(ValueError, collision):
                g.check([changed(proposedToken=t, pronunciation=sound)])
        with self.assertRaisesRegex(ValueError, "pronunciation"):
            g.check([changed(pronunciation="sah-koh")])

    def test_shape_and_day_do_not_certify_meaning(self):
        for line in ("mi porta sakeloni", "mi porta sakelo pruvo", "mi porta sakelo apelaa",
                     "mi porta sakelo paketo", "mi porta sakelo siti", "mi porta sakelo.", "mi porta sakelo!"):
            d = changed(exampleSentences=[{"auma": line, "english": "Any translation still needs human review."}])
            if line.endswith((".", "!")):
                self.assertEqual(g.check([d])[0]["label"], "PROPOSED")
            else:
                with self.subTest(line=line), self.assertRaises(ValueError):
                    g.check([d])
        with self.assertRaisesRegex(ValueError, "unavailable"):
            g.check([changed(introducedDayRecommendation=18)])

    def test_boundary_and_sound_warnings(self):
        self.assertIn("ama (love (verb/noun))", g.screen("a ma", "join")["near"])
        self.assertIn("a ma", g.screen("ama", "love")["twoWordReadings"])
        self.assertIn("luna (moon)", g.screen("nula", "zero")["folds"]["liquids/n"])

    def test_competing_drafts_are_compared_without_a_winner(self):
        rows = g.check([sample(), changed(proposalId="other-bag")])
        self.assertEqual([r["compareDrafts"] for r in rows], [["other-bag"], ["bag-word"]])

    def test_public_feedback_without_claiming_authenticity(self):
        report = dict(issue=111, consent="public-aggregate", context="conversation", finding="confused")
        for usage in ([report, report], [dict(report, consent=False)], [dict(report, transcript="private")],
                      [dict(report, issue=True)], [dict(report, finding="approved")]):
            with self.assertRaises(ValueError):
                g.check([changed(usage=usage)])
        row, = g.check([changed(usage=[report], dissentIssues=[111])])
        self.assertEqual((row["label"], row["dissentIssues"]), ("PROPOSED", [111]))

    def test_history_is_order_independent_and_dissent_survives(self):
        old = changed(dissentIssues=[42])
        new = dict(revision(old), reason="Revised motivation.", dissentIssues=[42, 107])
        self.assertEqual(g.check([new, old]), g.check([old, new]))
        self.assertEqual(g.check([old, new])[0]["sha256"], g.digest(new))
        for chain in ([old, old], [new], [dict(old, reason="Silent edit."), new],
                      [old, dict(new, meaningId="another-sense")], [old, dict(new, dissentIssues=[])]):
            with self.assertRaises(ValueError):
                g.check(chain)


if __name__ == "__main__":
    unittest.main()
