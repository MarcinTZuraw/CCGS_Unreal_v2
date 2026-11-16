"""Every skill carries an enforced, topic-specific contract block.

Required in each .claude/skills/*/SKILL.md, between the skill-contract markers, in this order:
  1. Trigger  2. Mandatory steps  3. Hard prohibitions  4. Definition of Done
  5. AAA quality checklist  6. Availability per engine pin  7. Common mistakes / API pitfalls per pin  8. Sources
plus a frontmatter description that says when the skill must be used.
Boilerplate guard: the steps + checklist text of two skills must not be near-identical.
"""
import difflib, os, re, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SK = os.path.join(ROOT, ".claude", "skills")
BEGIN, END = "<!-- skill-contract:begin", "<!-- skill-contract:end -->"
HEADS = ["### 1. Trigger", "### 2. Mandatory steps", "### 3. Hard prohibitions", "### 4. Definition of Done",
         "### 5. AAA quality checklist", "### 6. Availability per engine pin",
         "### 7. Common mistakes / API pitfalls per pin", "### 8. Sources"]
SIMILARITY_LIMIT = 0.85
# Shared wording every contract must carry; removed before the boilerplate comparison.
FIXED = re.compile(r"^(\d+\. (Resolve the pin|Read the inputs this skill names|Produce every Definition-of-Done)|You MUST NOT skip).*$", re.M)


def rd(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def contract(text):
    i, j = text.find(BEGIN), text.find(END)
    return text[i:j] if i >= 0 and j > i else ""


def parts(block):
    out, idx = {}, [block.find(h) for h in HEADS]
    for n, h in enumerate(HEADS):
        start = idx[n]
        end = idx[n + 1] if n + 1 < len(HEADS) and idx[n + 1] > start else len(block)
        out[h] = block[start + len(h):end].strip() if start >= 0 else ""
    return out, idx


class SkillContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skills = {d: rd(os.path.join(SK, d, "SKILL.md")) for d in sorted(os.listdir(SK))
                      if os.path.isfile(os.path.join(SK, d, "SKILL.md"))}

    def test_sections_present_in_order_and_filled(self):
        bad = []
        for s, t in self.skills.items():
            b = contract(t)
            if not b:
                bad.append((s, "no contract block"))
                continue
            p, idx = parts(b)
            if any(i < 0 for i in idx) or idx != sorted(idx):
                bad.append((s, "sections missing or out of order"))
                continue
            bad += [(s, "empty " + h) for h, v in p.items() if len(v) < 20]
        self.assertEqual(bad, [])

    def test_strong_wording_and_evidence(self):
        bad = []
        for s, t in self.skills.items():
            p, _ = parts(contract(t))
            checks = {
                "trigger says MUST use": "You MUST use this skill when" in p["### 1. Trigger"],
                "ordered steps": len(re.findall(r"(?m)^\d+\. ", p["### 2. Mandatory steps"])) >= 3,
                "pin prohibition": "5.7.4" in p["### 3. Hard prohibitions"] and "5.8.4" in p["### 3. Hard prohibitions"],
                "no-guess prohibition": "NEVER guess" in p["### 3. Hard prohibitions"],
                "topic prohibitions": p["### 3. Hard prohibitions"].count("- NEVER") >= 4,
                "evidence required": "Required evidence:" in p["### 4. Definition of Done"] and "FAIL" in p["### 4. Definition of Done"],
                "checklist items": p["### 5. AAA quality checklist"].count("- [ ]") >= 3,
                "pin table": "| 5.7.4 |" in p["### 6. Availability per engine pin"] and "| 5.8.4 |" in p["### 6. Availability per engine pin"],
                "pitfalls per pin": "5.7.4" in p["### 7. Common mistakes / API pitfalls per pin"] and "5.8.4" in p["### 7. Common mistakes / API pitfalls per pin"],
                "sources": bool(re.search(r"https?://|`(tools|docs)/|MIT|CCGS-authored|wlasny_PP", p["### 8. Sources"])),
            }
            bad += [(s, k) for k, ok in checks.items() if not ok]
        self.assertEqual(bad, [])

    def test_description_is_a_trigger(self):
        bad = []
        for s, t in self.skills.items():
            m = re.search(r"(?m)^description:\s*(.*)$", t.split("\n---", 1)[0])
            d = m.group(1) if m else ""
            if not re.search(r"\b(MUST use|Use when|Use for)\b", d):
                bad.append(s)
        self.assertEqual(bad, [], "description must say when the skill must be used")

    def test_steps_and_checklists_are_topic_specific(self):
        texts = {}
        for s, t in self.skills.items():
            p, _ = parts(contract(t))
            body = FIXED.sub("", p["### 2. Mandatory steps"]) + "\n" + p["### 5. AAA quality checklist"]
            texts[s] = re.sub(r"\s+", " ", body).strip()
        names, pairs = sorted(texts), []
        words = {s: set(v.lower().split()) for s, v in texts.items()}
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                wa, wb = words[a], words[b]
                if len(wa & wb) < 0.6 * max(1, min(len(wa), len(wb))):
                    continue  # cannot reach the limit: too few shared words
                m = difflib.SequenceMatcher(None, texts[a], texts[b], autojunk=False)
                if m.real_quick_ratio() >= SIMILARITY_LIMIT and m.quick_ratio() >= SIMILARITY_LIMIT and m.ratio() >= SIMILARITY_LIMIT:
                    pairs.append((a, b, round(m.ratio(), 2)))
        self.assertEqual(pairs, [], "near-identical steps/checklist (boilerplate)")

    def test_guard_flags_copy_paste(self):
        a = "1. Open the level and measure the frame. 2. Fix the slowest pass. - [ ] Gains are measured - [ ] Captures are archived"
        b = a.replace("level", "map")
        self.assertGreaterEqual(difflib.SequenceMatcher(None, a, b, autojunk=False).ratio(), SIMILARITY_LIMIT)


if __name__ == "__main__":
    unittest.main()
