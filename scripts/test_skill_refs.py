import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import check_skill_refs as refs


def tree(root, files):
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')


def foreign(root, skills):
    path = root / 'foreign.json'
    path.write_text(json.dumps({'groupings': [
        {'title': 'Skills', 'skills': skills},
        {'title': 'Deprecated', 'skills': ['old-skill']}]}), encoding='utf-8')
    return str(path)


class SkillRefs(unittest.TestCase):
    def run_check(self, files, isolated=()):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            tree(root / 'repo', {'skills/own/SKILL.md': '# own\n', 'skills/pair/SKILL.md': '# pair\n', **files})
            args = ['--root', str(root / 'repo'), '--foreign', foreign(root, ['other-skill', 'debug'])]
            for name in isolated:
                args += ['--isolated', name]
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = refs.main(args)
            return code, out.getvalue()

    def test_rule_a_violation_fails(self):
        for text in ('Run `other-skill` next.', 'Run `/other-skill <plan>`.', 'Use $other-skill.',
                     'See ../other-skill/README.md.', 'Path skills/other-skill/x.',
                     'Set skill=/other-skill.', '```text\nrun other-skill --auto\n```',
                     'Call **/other-skill** now.', '1. Step:\n\n  ```text\n  run other-skill --auto\n  ```'):
            with self.subTest(text=text):
                code, out = self.run_check({'skills/own/notes.md': text + '\n'})
                self.assertEqual(code, 1)
                self.assertIn('rule A: names `other-skill`', out)

    def test_rule_a_script_string_fails(self):
        code, out = self.run_check({'skills/own/scripts/x.py': "NAME = 'other-skill'\n"})
        self.assertEqual(code, 1)
        self.assertIn('skills/own/scripts/x.py:1: rule A', out)

    def test_rule_a_clean_passes(self):
        files = {'skills/own/SKILL.md': '# own\n\nDebug the failure, then verify it. See `pair`.\n',
                 'skills/own/CHANGELOG.md': 'Moved `other-skill` away.\n',
                 'skills/own/state.md': 'State lives in `~/.sentimony/other-skill/`.\n',
                 'skills/own/deprecated.md': 'Formerly `old-skill`.\n',
                 'skills/own/git.md': 'Run `git rev-parse --other-skill`.\n',
                 'skills/own/fence.md': '```text\ndebug it, then ~/.sentimony/other-skill/ and --other-skill\n```\n',
                 'skills/own/prose.md': 'An other-skill style note outside any fence.\n'}
        self.assertEqual(self.run_check(files)[0], 0)

    def test_rule_b_violation_fails(self):
        code, out = self.run_check({'skills/own/SKILL.md': '# own\n\nThen run `pair`.\n'}, isolated=['own'])
        self.assertEqual(code, 1)
        self.assertIn('rule B: names `pair`', out)

    def test_rule_b_clean_passes(self):
        files = {'skills/own/SKILL.md': '# own\n\nThis is `own`; pair the results.\n'}
        self.assertEqual(self.run_check(files, isolated=['own'])[0], 0)

    def test_rule_b_does_not_apply_to_other_skills(self):
        files = {'skills/pair/SKILL.md': '# pair\n\nThen run `own`.\n'}
        self.assertEqual(self.run_check(files, isolated=['own'])[0], 0)

    def test_unknown_isolated_skill_is_an_error(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(self.run_check({}, isolated=['missing'])[0], 2)


if __name__ == '__main__':
    unittest.main()
