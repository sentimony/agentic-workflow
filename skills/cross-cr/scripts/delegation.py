#!/usr/bin/env python3
"""Check a trusted launcher, clean linked worktrees, and captured patch evidence."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys


WRITERS = ('codex', 'claude-code')
PATCH_LIMIT = 262_144
HEX = re.compile(r'[0-9a-f]{40}|[0-9a-f]{64}')
STOP_STATUSES = {'CONSULTATION_REQUIRED', 'USER_INPUT_REQUIRED', 'BLOCKED', 'FAILED',
                 'UNAVAILABLE', 'CANCELLED'}


class Unavailable(ValueError):
    pass


def launcher_supports_capture(interpreter, entrypoint):
    if any(not path.is_absolute() or not path.is_file() for path in (interpreter, entrypoint)):
        raise Unavailable('host-allowlisted interpreter and launcher required')
    try:
        result = subprocess.run([str(interpreter), str(entrypoint), 'run', '--help'],
                                capture_output=True, timeout=10, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise Unavailable('trusted launcher help did not run') from exc
    if result.returncode or not re.search(rb'\[--patch-base(?: |\])', result.stdout):
        raise Unavailable('installed delegation core has no patch-capture capability (--patch-base)')


def git(root, *args, data=None):
    env = {key: value for key, value in os.environ.items() if not key.startswith('GIT_')}
    env.update(GIT_OPTIONAL_LOCKS='0', GIT_TERMINAL_PROMPT='0')
    hooks = () if args[0] == 'config' else ('-c', 'core.hooksPath=/dev/null')
    result = subprocess.run(['git', '-c', 'core.fsmonitor=false', *hooks,
                             '-C', str(root), *args],
                            input=data, env=env, capture_output=True, check=False)
    if result.returncode:
        raise ValueError(f'Git {args[0]} failed (exit {result.returncode})')
    return result.stdout


def clean(root, head, *, isolated=False):
    root = root.resolve(strict=True)
    if not HEX.fullmatch(head) or git(root, 'rev-parse', 'HEAD').strip().decode('ascii') != head:
        raise ValueError('checkout HEAD differs from the full pinned commit')
    if git(root, 'rev-parse', '--show-toplevel') != os.fsencode(root) + b'\n':
        raise ValueError('repository root required')
    if git(root, 'config', '--type=bool', '--default=false', '--get',
           'core.sparseCheckout') == b'true\n':
        raise ValueError('sparse checkout cannot establish a full proposal target')
    tags = git(root, 'ls-files', '-v', '-z').split(b'\0')
    if any(tag.startswith(b'S ') or tag[:1].islower() for tag in tags):
        raise ValueError('hidden index entries cannot establish a clean target')
    ignored = ('--ignored',) if isolated else ()
    if git(root, 'status', '--porcelain=v1', '-z', '--untracked-files=all',
           '--ignore-submodules=none', *ignored):
        raise ValueError('checkout is not clean')
    return root


def check_worktrees(repository, head, paths):
    host = clean(repository, head)
    common_args = ('rev-parse', '--path-format=absolute', '--git-common-dir')
    common = git(host, *common_args)
    roots = [host]
    for path in paths:
        worktree = clean(path, head, isolated=True)
        if any(worktree.is_relative_to(root) or root.is_relative_to(worktree) for root in roots):
            raise ValueError('writer worktrees must be separate from the host and each other')
        if (git(worktree, *common_args) != common
                or git(worktree, 'rev-parse', '--absolute-git-dir') == common
                or git(worktree, 'rev-parse', '--abbrev-ref', 'HEAD') != b'HEAD\n'):
            raise ValueError('writer requires a detached linked worktree of the pinned repository')
        roots.append(worktree)
    return roots[1:]


def metadata_digest(path):
    """Hash protected Git state without executing Git or following directory symlinks."""
    if path.is_symlink():
        # Preserve both the binding and content of an existing symlinked config or hook.
        binding = os.fsencode(os.readlink(path))
        target = path.resolve()
        if target.is_dir():
            raise ValueError('cannot guard a symlinked Git metadata directory')
        return 'link:' + hashlib.sha256(binding).hexdigest() + ':' + metadata_digest(target)
    if path.is_dir():
        listing = {child.name: metadata_digest(child) for child in sorted(path.iterdir())}
        return 'dir:' + hashlib.sha256(json.dumps(listing, sort_keys=True).encode()).hexdigest()
    if not path.exists():
        return 'missing'
    mode = path.stat().st_mode
    if not stat.S_ISREG(mode):
        raise ValueError('unsupported Git metadata entry')
    with path.open('rb') as stream:
        digest = hashlib.sha256()
        for block in iter(lambda: stream.read(64 * 1024), b''):
            digest.update(block)
    return f'file:{stat.S_IMODE(mode):o}:{digest.hexdigest()}'


def git_snapshot(repository, head):
    host = clean(repository, head)
    common = Path(os.fsdecode(git(host, 'rev-parse', '--path-format=absolute',
                                 '--git-common-dir').removesuffix(b'\n')))
    index_root = Path(os.fsdecode(git(host, 'rev-parse', '--absolute-git-dir').removesuffix(b'\n')))
    # Capture common configuration and refs plus the host's worktree Git controls.
    paths = {common / name for name in ('config', 'config.worktree', 'hooks', 'refs',
                                        'packed-refs', 'reftable', 'objects/info/alternates')}
    paths.update(index_root / name for name in ('HEAD', 'index', 'config.worktree', 'logs/HEAD'))
    if (host / '.git').is_file() or (host / '.git').is_symlink():
        paths.add(host / '.git')
    # These reads happen before any launches. Include trusted config origins so a
    # mutable included config cannot evade the post-launch check through indirection.
    config = git(host, 'config', '--show-origin', '--includes', '--null', '--list')
    for origin in config.split(b'\0')[::2]:
        if origin.startswith(b'file:'):
            paths.add(host / os.fsdecode(origin[len(b'file:'):]))
    hooks = git(host, 'config', '--default', '', '--get', 'core.hooksPath').strip()
    if hooks and hooks != b'/dev/null':
        paths.add(host / os.fsdecode(hooks))
    return {str(path): metadata_digest(path) for path in sorted(paths)}


def check_snapshot(snapshot):
    if not isinstance(snapshot, dict) or not snapshot:
        raise ValueError('trusted Git metadata snapshot required')
    if any(not Path(path).is_absolute() or metadata_digest(Path(path)) != digest
           for path, digest in snapshot.items()):
        raise ValueError('protected Git metadata changed; stop before running host Git')


def private_artifact(path, root, digest, filename, limit=PATCH_LIMIT):
    if not isinstance(digest, str) or not re.fullmatch(r'[0-9a-f]{64}', digest):
        raise ValueError('artifact SHA-256 missing or invalid')
    if not root.is_absolute() or not path.is_absolute() or path.name != filename:
        raise ValueError('private artifact path required')
    location = path.resolve(strict=True)
    base = root.resolve(strict=True)
    if location != path or location.parent.parent != base:
        raise ValueError('artifact outside trusted run root or on a symlink')
    for directory in (base, location.parent):
        mode = directory.stat()
        if mode.st_uid != os.getuid() or mode.st_mode & 0o077:
            raise ValueError('run directories must be private')
    fd = os.open(location, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as stream:
        mode = os.fstat(stream.fileno())
        if not stat.S_ISREG(mode.st_mode) or mode.st_uid != os.getuid() or mode.st_mode & 0o077:
            raise ValueError('artifact must be a private regular file')
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError('artifact is too large for a complete comparison')
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError('captured artifact SHA-256 differs')
    return data


def candidate(document, family, root, identity):
    if family not in WRITERS:
        raise Unavailable('Antigravity has no verified writer profile')
    if (not isinstance(identity, dict) or set(identity) != {'head', 'tree'}
            or any(not isinstance(value, str) or not HEX.fullmatch(value) for value in identity.values())):
        raise ValueError('full pinned writer head and tree identity required')
    if (not isinstance(document, dict) or type(document.get('schema_version')) is not int
            or document['schema_version'] != 1):
        raise ValueError('invalid launcher result schema')
    if 'results' not in document:
        return stopped_candidate(document)
    results = document['results']
    if not isinstance(results, list) or len(results) != 1 or not isinstance(results[0], dict):
        raise ValueError('expected a single writer result')
    result = results[0]
    if result.get('status') != 'COMPLETED':
        return stopped_candidate(result)
    if (result.get('family') != family or result.get('role') != 'execution'
            or result.get('profile') not in ('no-network', 'full')
            or document.get('target_identity') != identity or result.get('target_identity') != identity):
        raise ValueError('writer or pinned identity differs from trusted dispatch')
    patch = result.get('patch', {})
    if not isinstance(patch, dict) or patch.get('base') != identity['head']:
        raise ValueError('captured patch base differs from the pinned commit')
    artifact = Path(result.get('artifacts', {}).get('patch', ''))
    digest = patch.get('sha256')
    data = private_artifact(artifact, root, digest, 'changes.patch')
    return {'status': 'COMPLETED', 'family': family, 'base': patch['base'],
            'sha256': digest, 'path': str(artifact), 'size': len(data)}


def stopped_candidate(result):
    status = result.get('status')
    if not isinstance(status, str) or status not in STOP_STATUSES:
        raise ValueError('writer result lacks an authorized stop or a captured candidate')
    return {key: result[key] for key in ('status', 'reason', 'handoff') if key in result}


def check_patch(repository, head, root, artifact, digest):
    repo = clean(repository, head)
    data = private_artifact(artifact, root, digest, 'changes.patch')
    if not data:
        raise ValueError('empty candidate has no changes to apply')
    git(repo, 'apply', '--check', '--index', '-', data=data)


def check_intake(receipt, root, repository, head, digest):
    """Check the host's positive decision against the archived comparison and same bytes."""
    if (not isinstance(receipt, dict) or receipt.get('status') != 'eligible'
            or receipt.get('route') != 'verification' or receipt.get('base') != head
            or receipt.get('sha256') != digest or receipt.get('candidate') not in ('A', 'B')
            or not isinstance(receipt.get('round'), str)
            or not re.fullmatch(r'R[1-9][0-9]*', receipt['round'])):
        raise ValueError('positive local proposal intake for this pin and patch is required')
    selected = receipt['candidate']
    round_id = receipt['round']
    archive = Path(receipt['review_path'])
    text = private_artifact(archive, root, receipt['review_sha256'], 'review.md').decode('utf-8')
    sidecar = archive.with_name('identity.json')
    if sidecar.is_symlink() or not sidecar.is_file() or sidecar.stat().st_size > 16_384:
        raise ValueError('trusted owner archive identity is unavailable')
    identity = json.loads(sidecar.read_text('utf-8'))
    if (identity.get('head') != head or identity.get('base') != head
            or identity.get('repository') != str(repository.resolve())):
        raise ValueError('review archive belongs to a different proposal pin')
    if re.findall(r'(?m)^Proposal round: (.*)$', text) != [round_id]:
        raise ValueError('review archive belongs to a different proposal round')
    recommendations = re.findall(r'(?m)^Recommendation:[ \t]*(.*)$', text)
    if len(recommendations) != 1:
        raise ValueError('one archived proposal recommendation is required')
    recommendation = re.fullmatch(r'(A|B|combine|reject) - \S.*', recommendations[0])
    if recommendation is None:
        raise ValueError('invalid archived proposal recommendation')
    if recommendation[1] == 'reject':
        raise ValueError('archived proposal recommendation rejects both candidates')
    verdicts = {}
    for candidate_id in ('A', 'B'):
        rows = re.findall(rf'(?m)^Candidate {candidate_id}: (.*)$', text)
        expected = re.escape(digest) if candidate_id == selected else r'[0-9a-f]{64}'
        verdict = re.fullmatch(rf'{expected} (PASS|FINDINGS) - \S.*', rows[0]) if len(rows) == 1 else None
        if verdict is None:
            raise ValueError('review does not assess both candidates and name the selected digest')
        verdicts[candidate_id] = verdict[1]
    finding = rf'{round_id}-(?:A|B|both)-F[1-9][0-9]*'
    ids = re.findall(rf'(?m)^[ \t]*(?:\d+[.)][ \t]+)?({finding}) \[', text)
    if verdicts[selected] == 'FINDINGS' and not any(ident.split('-')[1] in (selected, 'both') for ident in ids):
        raise ValueError('selected candidate verdict has no matching finding')
    received = re.fullmatch(rf'Received {round_id}: (.+) Re-review: (?:needed|not needed)',
                            receipt.get('received', ''))
    if not received:
        raise ValueError('matching Received line is required before applying a candidate')
    dispositions = {}
    items = received[1].split(', ') if received[1] != 'none' else ()
    for item in items:
        row = re.fullmatch(rf'({finding}) (ACCEPT|REJECT|PARTIAL|DEFER|ESCALATE|OUTDATED)', item)
        if not row or row[1] in dispositions:
            raise ValueError('invalid or duplicate proposal finding disposition')
        dispositions[row[1]] = row[2]
    if set(ids) != set(dispositions):
        raise ValueError('local intake must decide every candidate finding')
    for ident, decision in dispositions.items():
        if decision == 'ESCALATE' or (ident.split('-')[1] in (selected, 'both')
                                     and decision not in ('REJECT', 'OUTDATED')):
            raise ValueError('selected candidate still has an unresolved or escalated finding')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    probe = sub.add_parser('probe')
    probe.add_argument('interpreter', type=Path)
    probe.add_argument('launcher', type=Path)
    worktrees = sub.add_parser('worktrees')
    worktrees.add_argument('repository', type=Path)
    worktrees.add_argument('head')
    worktrees.add_argument('paths', nargs=2, type=Path)
    snapshot = sub.add_parser('git-snapshot')
    snapshot.add_argument('repository', type=Path)
    snapshot.add_argument('head')
    unchanged = sub.add_parser('git-unchanged')
    unchanged.add_argument('snapshot', type=Path)
    result = sub.add_parser('candidate')
    result.add_argument('family', choices=(*WRITERS, 'antigravity'))
    result.add_argument('result', type=Path)
    result.add_argument('artifact_root', type=Path)
    result.add_argument('identity', type=Path)
    check = sub.add_parser('check-patch')
    check.add_argument('repository', type=Path)
    check.add_argument('head')
    check.add_argument('artifact_root', type=Path)
    check.add_argument('patch', type=Path)
    check.add_argument('sha256')
    check.add_argument('snapshot', type=Path)
    check.add_argument('intake', type=Path)
    args = parser.parse_args()
    output = {'status': 'COMPLETED'}
    try:
        if args.command == 'probe':
            launcher_supports_capture(args.interpreter, args.launcher)
        elif args.command == 'worktrees':
            output['worktrees'] = [str(path) for path in check_worktrees(
                args.repository, args.head, args.paths)]
        elif args.command == 'git-snapshot':
            output['repository'] = str(args.repository.resolve())
            output['head'] = args.head
            output['snapshot'] = git_snapshot(args.repository, args.head)
        elif args.command == 'git-unchanged':
            snapshot_data = json.loads(args.snapshot.read_text('utf-8'))
            check_snapshot(snapshot_data['snapshot'])
        elif args.command == 'candidate':
            if args.family not in WRITERS:
                raise Unavailable('Antigravity has no verified writer profile')
            output = candidate(json.loads(args.result.read_text('utf-8')), args.family,
                               args.artifact_root, json.loads(args.identity.read_text('utf-8')))
        else:
            snapshot_data = json.loads(args.snapshot.read_text('utf-8'))
            if (snapshot_data['repository'] != str(args.repository.resolve())
                    or snapshot_data['head'] != args.head):
                raise ValueError('Git metadata snapshot belongs to a different source pin')
            check_snapshot(snapshot_data['snapshot'])
            check_intake(json.loads(args.intake.read_text('utf-8')),
                         args.artifact_root, args.repository, args.head, args.sha256)
            check_patch(args.repository, args.head, args.artifact_root, args.patch, args.sha256)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RuntimeError) as exc:
        output = {'status': 'UNAVAILABLE' if isinstance(exc, Unavailable) else 'BLOCKED',
                  'reason': str(exc)}
    print(json.dumps(output))
    return 0 if output.get('status') == 'COMPLETED' else 1


if __name__ == '__main__':
    sys.exit(main())
