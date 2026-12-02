"""Skills of this plugin print no `Next step` line; the stage order lives in agentic-workflow.

Also keeps the shared manual-mode sentences of the stage skills that state the transition
contract (formerly part of the Next step contract test).
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / 'skills'
NEXT_STEP = re.compile(r'next step', re.I)
TRANSITION_SKILLS = ('verify', 'finalize')
RUN_CONTRACT = SKILLS / 'resolve-issue' / 'run-contract.md'

INDEPENDENT = re.compile(
    r"While the next transition waits for the user's answer, start agreed independent work "
    r"from the session queue in the same turn; stop only when there is none\.")
BASE_MANUAL = re.compile(r"Without `--auto`, finish this meaningful stage and request its next transition;")
POINT_4 = re.compile(r"^4\. Manual mode completes a stage and waits\.", re.M)


def norm(text):
    return re.sub(r'\s+', ' ', text)


def next_step_lines(root):
    """(path, line number) of every `Next step` mention in skill files outside CHANGELOG.md."""
    found = []
    for path in sorted(root.rglob('*')):
        if not path.is_file() or path.name == 'CHANGELOG.md' or '__pycache__' in path.parts:
            continue
        for number, line in enumerate(path.read_text('utf-8', errors='replace').splitlines(), 1):
            if NEXT_STEP.search(line):
                found.append((str(path.relative_to(root)), number))
    return found


def problems(name, text):
    flat = norm(text)
    out = []
    if not INDEPENDENT.search(flat):
        out.append('%s: no sentence about independent work while a question waits' % name)
    if not BASE_MANUAL.search(flat):
        out.append('%s: manual mode no longer finishes the stage and requests the transition' % name)
    return out


def read(name):
    return (SKILLS / name / 'SKILL.md').read_text(encoding='utf-8')


class NoNextStep(unittest.TestCase):
    def test_skills_have_no_next_step_line(self):
        self.assertEqual(next_step_lines(SKILLS), [])

    def test_a_next_step_line_is_found(self):
        import tempfile
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'x').mkdir()
            (root / 'x' / 'SKILL.md').write_text('# x\n\nNext step: `/y`\n', encoding='utf-8')
            (root / 'x' / 'CHANGELOG.md').write_text('Removed the Next step line.\n', encoding='utf-8')
            self.assertEqual(next_step_lines(root), [('x/SKILL.md', 3)])


class TransitionContract(unittest.TestCase):
    def test_stage_skills_keep_the_manual_mode_sentences(self):
        for name in TRANSITION_SKILLS:
            with self.subTest(skill=name):
                self.assertEqual(problems(name, read(name)), [])

    def test_missing_sentences_fail(self):
        for name in TRANSITION_SKILLS:
            for pattern, word in ((INDEPENDENT, 'independent work'), (BASE_MANUAL, 'finishes the stage')):
                with self.subTest(skill=name, rule=word):
                    mutated, n = pattern.subn('', norm(read(name)))
                    self.assertEqual(n, 1)
                    found = problems(name, mutated)
                    self.assertEqual(len(found), 1)
                    self.assertIn(word, found[0])

    def test_run_contract_keeps_manual_point_4(self):
        text = RUN_CONTRACT.read_text(encoding='utf-8')
        self.assertRegex(text, POINT_4)
        self.assertIsNone(POINT_4.search(POINT_4.sub('4. Manual mode continues on its own.', text)))


if __name__ == '__main__':
    unittest.main()
