"""Delegation tests with scratch Git and an opt-in actual launcher with fake CLIs."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SKILLS = Path(__file__).resolve().parents[1] / 'skills'


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


delegation = module('workflow_delegation', SKILLS / 'cross-cr/scripts/delegation.py')
owner = module('workflow_review_owner', SKILLS / 'cr-request/scripts/owner_adapter.py')

FAKE_CLI = '''#!/usr/bin/env python3
import json, re, sys, uuid
from pathlib import Path

family = Path(sys.argv[0]).name
args = sys.argv[1:]
brief = sys.stdin.read()
sid = str(uuid.uuid4())
answer = {'schema_version': 1, 'status': 'COMPLETED', 'output': 'checked fixture'}
if family in ('codex', 'claude'):
    Path('code.txt').write_text(f'fix by {family}\\n')
if family == 'codex':
    print(json.dumps({'type': 'thread.started', 'thread_id': sid}))
    print(json.dumps({'type': 'session_meta', 'payload': {
        'model': 'gpt-6.1-sol', 'reasoning_effort': 'medium'}}))
    Path(args[args.index('-o') + 1]).write_text(json.dumps(answer))
elif family == 'claude':
    print(json.dumps({'session_id': args[args.index('--session-id') + 1],
                      'result': json.dumps(answer), 'model': 'claude-opus-5-5'}))
else:
    tree = re.search(r'"tree": "([0-9a-f]+)"', brief).group(1)
    a = re.search(r'Candidate A: ([0-9a-f]+)', brief).group(1)
    b = re.search(r'Candidate B: ([0-9a-f]+)', brief).group(1)
    assert '+fix by codex' in brief and '+fix by claude' in brief
    answer['output'] = '\\n'.join([
        f'Target reviewed: {tree}', 'Reviewer model: fixture', 'Coverage: both patches',
        'Intent: PASS - scoped', 'System: PASS - compatible', 'Craft: PASS - clear',
        'Summary: Critical 0 | Important 0 | Minor 0', 'Merge readiness: ready',
        'Findings: none', 'Evidence attribution: inspected candidate text',
        'Not checkable from the diff: none', 'Set aside: none', 'Open questions: none',
        'Strengths: scoped fixes', 'Proposal round: R1', f'Candidate A: {a} PASS - scoped',
        f'Candidate B: {b} PASS - scoped', 'Recommendation: A - fixture preference'])
    print(json.dumps({'conversation_id': sid, 'response': json.dumps(answer), 'status': 'SUCCESS',
                      'model': 'gemini-4-argon', 'effort': 'medium'}))
'''


class DelegationFixtures(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='agentflow-proposals-')
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.repo = self.root / 'repo'
        self.repo.mkdir()
        self.artifacts = self.root / 'artifacts'
        self.artifacts.mkdir(mode=0o700)
        self.git('init', '-q')
        (self.repo / 'code.txt').write_text('original\n')
        self.git('add', '.')
        self.git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid',
                 '-c', 'core.hooksPath=/dev/null', '-c', 'commit.gpgsign=false',
                 'commit', '-qm', 'Fixture')
        self.head = self.git('rev-parse', 'HEAD').strip().decode('ascii')
        self.identity = owner.capture_identity(self.repo, base=self.head)
        self.writer_identity = {key: self.identity[key] for key in ('head', 'tree')}

    def git(self, *args):
        return delegation.git(self.repo, *args)

    def worktrees(self):
        paths = (self.root / 'codex', self.root / 'claude')
        for path in paths:
            self.git('worktree', 'add', '--detach', str(path), self.head)
        return paths

    def test_separate_worktrees_and_check_patch_leave_host_untouched(self):
        paths = self.worktrees()
        self.assertEqual(delegation.check_worktrees(self.repo, self.head, paths), list(paths))
        with self.assertRaisesRegex(ValueError, 'separate'):
            delegation.check_worktrees(self.repo, self.head, (paths[0], paths[0]))
        with self.assertRaisesRegex(ValueError, 'separate'):
            delegation.check_worktrees(self.repo, self.head, (paths[0], self.repo))
        (paths[0] / 'code.txt').write_text('candidate A\n')
        with self.assertRaisesRegex(ValueError, 'clean'):
            delegation.check_worktrees(self.repo, self.head, paths)
        patch = delegation.git(paths[0], 'diff', '--binary')
        root = self.artifacts / 'fixture'
        root.mkdir(mode=0o700)
        artifact = root / 'changes.patch'
        artifact.write_bytes(patch)
        artifact.chmod(0o600)
        digest = hashlib.sha256(patch).hexdigest()
        delegation.check_patch(self.repo, self.head, self.artifacts, artifact, digest)
        self.assertEqual(self.git('status', '--porcelain'), b'')
        artifact.write_bytes(patch + b'changed')
        with self.assertRaisesRegex(ValueError, 'SHA-256'):
            delegation.check_patch(self.repo, self.head, self.artifacts, artifact, digest)
        self.assertEqual((self.repo / 'code.txt').read_text(), 'original\n')
        self.assertEqual((paths[1] / 'code.txt').read_text(), 'original\n')

    def test_unavailable_writer_and_handoff_do_not_yield_a_candidate(self):
        with self.assertRaisesRegex(delegation.Unavailable, 'no verified writer'):
            delegation.candidate({}, 'antigravity', self.artifacts, self.writer_identity)
        handoff = {'question': 'Which contract?', 'options': ['old', 'new'],
                   'evidence': [], 'consultants': []}
        reply = {'schema_version': 1, 'results': [
            {'status': 'USER_INPUT_REQUIRED', 'handoff': handoff, 'output': 'partial'}]}
        self.assertEqual(delegation.candidate(reply, 'codex', self.artifacts, self.writer_identity),
                         {'status': 'USER_INPUT_REQUIRED', 'handoff': handoff})
        with self.assertRaisesRegex(ValueError, 'captured candidate'):
            delegation.candidate({'schema_version': 1, 'status': 'COMPLETED'}, 'codex',
                                 self.artifacts, self.writer_identity)
        with self.assertRaisesRegex(delegation.Unavailable, 'no patch-capture capability'):
            delegation.launcher_supports_capture(Path(sys.executable), Path(__file__).resolve())

    def test_common_git_metadata_drift_blocks_post_writer_checks(self):
        self.worktrees()
        before = delegation.git_snapshot(self.repo, self.head)
        delegation.check_snapshot(before)
        self.git('config', '--local', 'core.hooksPath', 'untrusted-hooks')
        with self.assertRaisesRegex(ValueError, 'protected Git metadata changed'):
            delegation.check_snapshot(before)

    def proposal_receipt(self, *, verdict='PASS', recommendation='A', findings='', dispositions='none'):
        run = Path(tempfile.mkdtemp(prefix='comparison-', dir=self.artifacts))
        archive = run / 'review.md'
        selected, other = 'a' * 64, 'b' * 64
        text = (f'Proposal round: R1\nCandidate A: {selected} {verdict} - fixture\n'
                f'Candidate B: {other} PASS - fixture\n'
                f'Recommendation: {recommendation} - fixture\n{findings}')
        archive.write_text(text)
        archive.chmod(0o600)
        (run / 'identity.json').write_text(json.dumps(self.identity))
        return {'status': 'eligible', 'route': 'verification', 'base': self.head,
                'round': 'R1', 'candidate': 'A', 'sha256': selected,
                'review_path': str(archive),
                'review_sha256': hashlib.sha256(archive.read_bytes()).hexdigest(),
                'received': f'Received R1: {dispositions} Re-review: not needed'}

    def check_receipt(self, receipt):
        delegation.check_intake(receipt, self.artifacts, self.repo, self.head, receipt['sha256'])

    def test_local_intake_cannot_override_reject_both(self):
        with self.assertRaisesRegex(ValueError, 'rejects both candidates'):
            self.check_receipt(self.proposal_receipt(recommendation='reject'))

    def test_selected_findings_verdict_needs_a_matching_disposition(self):
        with self.assertRaisesRegex(ValueError, 'selected candidate verdict has no matching finding'):
            self.check_receipt(self.proposal_receipt(verdict='FINDINGS'))
        with self.assertRaisesRegex(ValueError, 'selected candidate verdict has no matching finding'):
            self.check_receipt(self.proposal_receipt(verdict='FINDINGS',
                findings='R1-B-F1 [Important]\n', dispositions='R1-B-F1 REJECT'))
        for scope in ('A', 'both'):
            with self.subTest(scope=scope):
                finding = f'R1-{scope}-F1'
                record = f'{finding} [Important]\n'
                with self.assertRaisesRegex(ValueError, 'every candidate finding'):
                    self.check_receipt(self.proposal_receipt(verdict='FINDINGS', findings=record))
                self.check_receipt(self.proposal_receipt(verdict='FINDINGS', findings=record,
                    dispositions=f'{finding} REJECT'))

    def test_numbered_finding_header_counts_as_a_candidate_finding(self):
        finding = '1. R1-A-F1 [Important]\n'
        with self.assertRaisesRegex(ValueError, 'every candidate finding'):
            self.check_receipt(self.proposal_receipt(verdict='FINDINGS', findings=finding))
        self.check_receipt(self.proposal_receipt(verdict='FINDINGS', findings=finding,
            dispositions='R1-A-F1 REJECT'))

    def test_unresolved_escalation_on_rejected_candidate_stops_application_only(self):
        finding = 'R1-B-F1 [Important]\n'
        with self.assertRaisesRegex(ValueError, 'unresolved or escalated'):
            self.check_receipt(self.proposal_receipt(findings=finding,
                dispositions='R1-B-F1 ESCALATE'))
        self.check_receipt(self.proposal_receipt(findings=finding,
            dispositions='R1-B-F1 REJECT'))

    def test_actual_launcher_captures_separate_writers_and_archives_bound_comparison(self):
        launcher = os.environ.get('LAUNCHER_TEST_ENTRY')
        if not launcher:
            self.skipTest('LAUNCHER_TEST_ENTRY is required for the paired fake-CLI fixture')
        launcher = Path(launcher).resolve()
        delegation.launcher_supports_capture(Path(sys.executable), launcher)
        paths = self.worktrees()
        home, bin_path = self.root / 'home', self.root / 'bin'
        home.mkdir(mode=0o700)
        bin_path.mkdir(mode=0o700)
        (bin_path / 'python3').symlink_to(sys.executable)
        (bin_path / 'git').symlink_to(shutil.which('git'))
        for name in ('codex', 'claude', 'agy'):
            executable = bin_path / name
            executable.write_text(FAKE_CLI)
            executable.chmod(0o700)
        env = {'HOME': str(home), 'PATH': str(bin_path), 'LANG': 'C'}
        config_path = self.root / 'agents.json'
        config = json.loads((launcher.parents[1] / 'config/default.json').read_text())
        config['agents']['antigravity']['capabilities']['read-only'] = 'supported'
        config_path.write_text(json.dumps(config))
        registry = self.root / 'registry'
        registry.mkdir(mode=0o700)
        base_context = {
            'task_context': {'registry_path': str(registry), 'repo': str(self.repo),
                             'conversation_id': 'fixture'},
            'host_family': 'codex', 'assignment_kind': 'consultation',
            'artifact_root': str(self.artifacts), 'timeout_seconds': 10,
        }
        host_json, assignment = self.root / 'host.json', self.root / 'brief.txt'

        def launch(context, brief, family, *args):
            host_json.write_text(json.dumps(base_context | context))
            assignment.write_text(brief)
            result = subprocess.run(
                [sys.executable, str(launcher), 'run', '--host-context', str(host_json),
                 '--config', str(config_path), '--assignment-file', str(assignment),
                 '--task', 'new', family, *args], text=True, capture_output=True, env=env,
                timeout=20, check=False)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            return json.loads(result.stdout)

        prior_index = (self.repo / '.git/index').read_bytes()
        git_snapshot = delegation.git_snapshot(self.repo, self.head)
        patch_proofs = []
        for family, path in zip(delegation.WRITERS, paths):
            document = launch({'workspace': str(path), 'target_identity': self.writer_identity,
                               'role': 'execution', 'profile': 'full'},
                              'Fix the bounded fixture and run local checks.', family,
                              '--patch-base', self.head)
            patch_proofs.append(delegation.candidate(document, family, self.artifacts,
                                                     self.writer_identity))
        delegation.check_snapshot(git_snapshot)
        owner_entry = Path(owner.__file__)
        review_context = {
            'workspace': str(self.repo), 'target_identity': self.identity,
            'role': 'review', 'profile': 'read-only', 'integration_required': True,
            'integration': {'owner_id': owner.OWNER_ID, 'adapter_id': owner.ADAPTER_ID,
                            'protocol_version': 1, 'contract_version': 1,
                            'capabilities': list(owner.CAPABILITIES),
                            'installed_root': str(owner_entry.parents[1]),
                            'entrypoint': str(owner_entry), 'interpreter': sys.executable},
            'owner_context': {'artifact_root': str(self.artifacts), 'proposal_comparison': {
                'round': 'R1', 'A': patch_proofs[0]['sha256'], 'B': patch_proofs[1]['sha256']}},
        }
        patch_bodies = [Path(proof['path']).read_text() for proof in patch_proofs]
        reply = launch(review_context, 'cr-request Compare screened candidates\n' +
                       '\n'.join(patch_bodies), 'antigravity')['results'][0]
        self.assertEqual(reply['profile'], 'read-only')
        self.assertEqual(reply['domain_result']['finding_ids'], [])
        archive = Path(reply['domain_intake']['review_path'])
        self.assertIn('Recommendation: A', archive.read_text())
        self.assertEqual(json.loads(archive.with_name('identity.json').read_text()), self.identity)
        self.assertEqual((self.repo / '.git/index').read_bytes(), prior_index)
        self.assertEqual(self.git('status', '--porcelain'), b'')
        self.assertEqual(self.git('rev-parse', 'HEAD').strip().decode(), self.head)
        chosen = patch_proofs[0]
        receipt = {'status': 'eligible', 'route': 'verification', 'base': self.head,
                   'round': 'R1', 'candidate': 'A', 'sha256': chosen['sha256'],
                   'review_path': str(archive),
                   'review_sha256': hashlib.sha256(archive.read_bytes()).hexdigest()}
        with self.assertRaisesRegex(ValueError, 'Received line'):
            delegation.check_intake(receipt, self.artifacts, self.repo, self.head, chosen['sha256'])
        self.assertEqual((self.repo / 'code.txt').read_text(), 'original\n')
        receipt['received'] = 'Received R1: none Re-review: not needed'
        delegation.check_intake(receipt, self.artifacts, self.repo, self.head, chosen['sha256'])
        delegation.check_patch(self.repo, self.head, self.artifacts, Path(chosen['path']), chosen['sha256'])
        self.git('apply', chosen['path'])
        self.assertEqual((self.repo / 'code.txt').read_text(), 'fix by codex\n')
        self.assertNotEqual(owner.capture_identity(self.repo, target='working', base=self.head)['tree'],
                            self.identity['tree'])
