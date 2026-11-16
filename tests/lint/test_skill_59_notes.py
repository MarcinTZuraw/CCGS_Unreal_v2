"""Every note about a UE 5.9 feature in a skill says explicitly that it is not available on the pinned engines.

The kit supports UE 5.7.4 and 5.8.4 only. A bullet, paragraph or table row in .claude/skills/**/*.md that mentions
"5.9" must also carry a prohibition ("NOT available", "do not use", ...) unless it is only a link to release notes
or an engine deprecation message that names 5.9.
"""
import glob, os, re, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OK = re.compile(r"(?i)not available|do not use|must not|never use|forbidden|unsupported in 5\.9|5-9-release-notes\)")


def paragraphs(text):
    """Bullets and table rows with their wrapped continuation lines."""
    cur = []
    for line in text.split("\n"):
        starts = re.match(r"\s*([-*]|\d+\.|\|)\s", line) or not line.strip() or line.startswith("#")
        if starts and cur:
            yield " ".join(cur)
            cur = []
        if line.strip():
            cur.append(line.strip())
    if cur:
        yield " ".join(cur)


class FiveNineNotes(unittest.TestCase):
    def test_59_notes_carry_a_prohibition(self):
        bad = []
        for f in glob.glob(os.path.join(ROOT, ".claude", "skills", "**", "*.md"), recursive=True):
            t = open(f, encoding="utf-8").read()
            for p in paragraphs(t):
                if re.search(r"(?<![\d.])5\.9(?![\d])", p) and not OK.search(p):
                    bad.append((os.path.relpath(f, ROOT), p[:120]))
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
