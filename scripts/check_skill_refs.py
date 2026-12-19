#!/usr/bin/env python3
"""Check that skill files do not reference skills they must not name.

Rule A: no skill file names a current skill of another plugin. The foreign names come
from the committed snapshot scripts/foreign-skills.json, so the check needs no network.
The snapshot holds the "Skills" group of each foreign skills.sh.json (the "Deprecated"
group does not count) with the source commit and the date. --update-snapshot rewrites it
from the live main of each source; --compare-snapshot reports drift from live main as a
GitHub warning and always exits 0.
Rule B: an isolated skill (--isolated) names no other skill at all, its own plugin's
included.

Only reference forms count: a backtick span that starts with the name (optionally after
/ or $), /<name> and $<name> after whitespace or punctuation, skills/<name>, ../<name>/,
in non-Markdown files a quoted string equal to the name, and in a Markdown fenced block a
hyphenated name as a standalone token. Plain prose words such as
debug or verify are not references. CHANGELOG.md files are history and are skipped.
"""
import argparse
import datetime
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

SKIP_NAMES = {'CHANGELOG.md', 'LICENSE'}
SNAPSHOT = Path('scripts/foreign-skills.json')
SOURCES = ('sentimony/skills', 'sentimony/cross-agent')
NETWORK_TIMEOUT = 30
# A state path under ~/.sentimony/<name>/ names a data directory, not a skill.
STATE_PREFIX = '.sentimony'


def skills_group(data, origin):
    for group in data.get('groupings', []):
        if group.get('title') == 'Skills':
            return sorted(group.get('skills', []))
    raise ValueError(f'{origin}: no "Skills" group')


def live_source(repo):
    """Return (commit, skills) of the live main of repo."""
    url = f'https://github.com/{repo}'
    out = subprocess.run(['git', 'ls-remote', url, 'refs/heads/main'], capture_output=True, text=True,
                         timeout=NETWORK_TIMEOUT, check=True).stdout.split()
    if not out:
        raise OSError(f'{url}: no main branch')
    commit = out[0]
    raw = f'https://raw.githubusercontent.com/{repo}/{commit}/skills.sh.json'
    with urllib.request.urlopen(raw, timeout=NETWORK_TIMEOUT) as response:
        return commit, skills_group(json.load(response), raw)


def read_snapshot(root):
    return json.loads((root / SNAPSHOT).read_text('utf-8'))


def update_snapshot(root):
    sources = []
    for repo in SOURCES:
        commit, skills = live_source(repo)
        sources.append({'repo': repo, 'commit': commit, 'skills': skills})
    data = {'generated': datetime.datetime.now(datetime.timezone.utc).date().isoformat(), 'sources': sources}
    (root / SNAPSHOT).write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')
    print(f'{SNAPSHOT}: ' + ', '.join(f"{s['repo']}@{s['commit'][:7]}" for s in sources))


def compare_snapshot(root):
    """Warn about drift between the snapshot and live main; never fail."""
    title = '::warning title=Foreign skill snapshot::'
    hint = f'refresh with python3 scripts/check_skill_refs.py --update-snapshot and commit {SNAPSHOT}'
    for source in read_snapshot(root)['sources']:
        repo = source['repo']
        try:
            commit, skills = live_source(repo)
        except Exception as error:  # a failed fetch must not fail CI
            print(f'{title}{repo}: live main unavailable ({error}); the check used the snapshot')
            continue
        new = sorted(set(skills) - set(source['skills']))
        gone = sorted(set(source['skills']) - set(skills))
        if new or gone:
            print(f"{title}{repo}: snapshot {source['commit'][:7]} differs from main {commit[:7]}"
                  f"; new: {', '.join(new) or 'none'}; gone: {', '.join(gone) or 'none'}; {hint}")
        else:
            print(f'{repo}: snapshot names match main {commit[:7]}')
    return 0


def own_skills(root):
    return sorted(p.parent.name for p in (root / 'skills').glob('*/SKILL.md'))


def patterns(name, markdown):
    n = re.escape(name)
    edge = r'(?![A-Za-z0-9_-])'
    forms = [
        r'`[/$]?' + n + r'(?:[ \t\[][^`\n]*)?`',
        r'(?:^|(?<=[\s(\[{"\'>,;:|=*_]))[/$]' + n + edge,
        r'(?<![A-Za-z0-9_.-])skills/' + n + edge,
        r'\.\./' + n + r'/',
    ]
    if not markdown:
        forms.append(r'([\'"])' + n + r'\1')
    return [re.compile(form, re.MULTILINE) for form in forms]


FENCE = re.compile(r'^[ \t]*(`{3,}|~{3,})[^\n]*\n(.*?)^[ \t]*\1[ \t]*$', re.MULTILINE | re.DOTALL)


def fenced_hits(text, name):
    """A hyphenated name as a standalone token inside a fenced block: not a prose word."""
    if '-' not in name:
        return []
    token = re.compile(r'(?<![A-Za-z0-9_./~-])' + re.escape(name) + r'(?![A-Za-z0-9_-])')
    hits = []
    for block in FENCE.finditer(text):
        for match in token.finditer(block.group(2)):
            hits.append((block.start(2) + match.start(), match.group(0)))
    return hits


def scan_file(path, names):
    text = path.read_text('utf-8', errors='replace')
    markdown = path.suffix == '.md'
    hits = []
    for name in names:
        if markdown:
            for start, found in fenced_hits(text, name):
                hits.append((text.count('\n', 0, start) + 1, name, found))
        for pattern in patterns(name, markdown):
            for match in pattern.finditer(text):
                if text[max(0, match.start() - len(STATE_PREFIX)):match.start()] == STATE_PREFIX:
                    continue
                line = text.count('\n', 0, match.start()) + 1
                hits.append((line, name, match.group(0)))
    return sorted(set(hits))


def skill_files(root, skill):
    for path in sorted((root / 'skills' / skill).rglob('*')):
        if path.is_file() and path.name not in SKIP_NAMES and '__pycache__' not in path.parts:
            yield path


def check(root, foreign, isolated):
    own = own_skills(root)
    errors = []
    for skill in own:
        names = set(foreign) - {skill}
        if skill in isolated:
            names |= set(own) - {skill}
        for path in skill_files(root, skill):
            for line, name, text in scan_file(path, sorted(names)):
                kind = 'B' if name in own else 'A'
                errors.append(f'{path.relative_to(root)}:{line}: rule {kind}: names `{name}` ({text.strip()})')
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--root', default='.', type=Path)
    parser.add_argument('--isolated', action='append', default=[], help='skill that names no other skill')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--update-snapshot', action='store_true', help=f'rewrite {SNAPSHOT} from live main')
    mode.add_argument('--compare-snapshot', action='store_true', help='warn about drift from live main, exit 0')
    args = parser.parse_args(argv)
    root = args.root.resolve()
    if args.update_snapshot:
        update_snapshot(root)
        return 0
    if args.compare_snapshot:
        return compare_snapshot(root)
    snapshot = read_snapshot(root)
    snapshot_names = {name for source in snapshot['sources'] for name in source['skills']}
    shared = sorted(snapshot_names & set(own_skills(root)))
    if shared:
        print('own skill name also in the foreign snapshot: ' + ', '.join(shared), file=sys.stderr)
        return 2
    foreign = sorted(snapshot_names)
    missing = [s for s in args.isolated if not (root / 'skills' / s / 'SKILL.md').is_file()]
    if missing:
        print('unknown isolated skill: ' + ', '.join(missing), file=sys.stderr)
        return 2
    errors = check(root, foreign, set(args.isolated))
    for error in errors:
        print(error)
    print(f'{len(errors)} reference(s) found', file=sys.stderr)
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
