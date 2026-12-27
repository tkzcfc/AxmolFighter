"""Run Game's ignored database tests with local Docker and a fresh PostgreSQL cluster."""

import argparse
from contextlib import ExitStack, contextmanager
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import signal
import socket
import subprocess
import sys
import time


GAME = Path(__file__).resolve().parents[1] / 'AxmolFighter-Server/game/game'
ALICE = Path('/Volumes/Alice')
PORT = 55432
IMAGE = 'postgres:16-alpine'
TESTS = sorted([
    'player::character::create::tests::creation_and_snapshot_are_atomic_and_ordered',
    'player::character::tests::duel_selection_verifies_owner_reloads_requested_after_terminal_and_reads_only_current',
    'player::progress::fashion::pg_tests::wardrobe_postgres_preserves_instances_and_rejects_ambiguous_or_unowned',
    'player::progress::fashion::pg_tests::wardrobe_postgres_rollback_and_post_commit_reconciliation',
    'player::account_pg_tests::progress_postgres_replacement_mixed_invalid_and_unowned',
    'player::account_pg_tests::progress_postgres_weapon_rechecks_locked_profession',
    'player::account_pg_tests::account_postgres_accepted_sql_commit_precedes_verified_replacement_and_read',
    'player::account_pg_tests::account_postgres_offline_accepted_sql_commits_and_cleans_original_state',
    'player::profession::pg_tests::weapon_postgres_rejects_invalid_records_and_preserves_manual_slots',
    'player::profession::pg_tests::hotbar_sixteen_slots_postgres_save_restore_and_profession_defaults',
    'player::account_pg_tests::pets_postgres_partial_targets_and_ordered_read',
    'player::account_pg_tests::story_postgres_idempotent_completion_and_recovery',
    'player::profession::pg_tests::loadout_recovers_after_commit_and_rejects_corrupt_or_changed_rows',
    'player::profession::pg_tests::profession_postgres_rolls_back_both_slot_replacements',
    'player::profession::pg_tests::profession_postgres_retry_preserves_manual_slots_and_rejects_stale_save',
])


def require(condition, message):
    if not condition:
        raise SystemExit(message)


@contextmanager
def exclusive_task(task):
    require(task.is_absolute() and task.is_dir() and task.resolve() == task,
            'Use an existing absolute task directory without symlinks')
    require(task != Path(task.anchor) and not task.is_mount() and os.access(task, os.W_OK | os.X_OK),
            'Use a writable task directory, not a volume root')
    if sys.platform == 'darwin':
        require(ALICE.is_mount() and ALICE.stat().st_dev != ALICE.parent.stat().st_dev,
                'Mount Alice as an independent volume')
        require(ALICE / 'CodexTmp' in task.parents and task.stat().st_dev == ALICE.stat().st_dev,
                'Use a dedicated task directory under /Volumes/Alice/CodexTmp')
    target = task / 'cargo-target'
    require(not target.is_symlink() and (not target.exists() or target.is_dir()),
            'Invalid Cargo target directory')
    # Never reuse an interrupted run's container ID, manifest or cleanup records.
    isolation = task / 'pg-tests'
    try:
        isolation.mkdir(mode=0o700)
    except FileExistsError:
        raise SystemExit('A previous or running database test owns this task directory') from None
    try:
        yield isolation
    finally:
        isolation.rmdir()


def cargo_environment(task):
    env = {k: v for k, v in os.environ.items() if not k.startswith(('PG', 'AXMOL_', 'DATABASE_URL'))}
    env.update(TMPDIR=str(task), TMP=str(task), TEMP=str(task), CARGO_TARGET_DIR=str(task / 'cargo-target'),
               CARGO_PROFILE_RELEASE_DEBUG_ASSERTIONS='true', AXMOL_TEST_TASK_ROOT=str(task))
    return env


def docker(*args, env=None):
    return subprocess.run(['docker', *args], env=env, check=True, text=True,
                          stdout=subprocess.PIPE).stdout.strip()


def attest(cid, name, db, user):
    info = json.loads(docker('container', 'inspect', cid))[0]
    ports = {'5432/tcp': [{'HostIp': '127.0.0.1', 'HostPort': str(PORT)}]}
    require(info['Id'] == cid and info['Name'] == '/' + name and info['State']['Running']
            and info['Config']['Image'] == IMAGE and info['NetworkSettings']['Ports'] == ports,
            'Unexpected Docker container or port binding')
    # TCP excludes the socket-only bootstrap server used during image initialization.
    psql = ['exec', cid, 'sh', '-ec', 'PGPASSWORD="$POSTGRES_PASSWORD" exec psql '
            '-XAtw -v ON_ERROR_STOP=1 -h 127.0.0.1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "$1"', 'sh']
    identity = 'SELECT current_database(), current_user, system_identifier FROM pg_control_system()'
    for _ in range(60):
        result = subprocess.run(['docker', *psql, identity], capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            break
        time.sleep(1)
    else:
        raise SystemExit('PostgreSQL did not become ready')
    database, role, system_id = result.stdout.strip().split('|')
    require((database, role) == (db, user) and re.fullmatch('[1-9][0-9]*', system_id),
            'Unexpected PostgreSQL identity')
    return psql, system_id


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--task-root', required=True, type=Path, help='Existing private directory for this test run')
    parser.add_argument('--offline', action='store_true', help='Use cached Cargo dependencies and local Docker image only')
    args = parser.parse_args()
    with exclusive_task(args.task_root) as isolation:
        run_tests(isolation, args.offline)


def run_tests(isolation, offline):
    task = isolation.parent
    require(all(shutil.which(tool) for tool in ('docker', 'cargo')), 'Need Docker and Cargo')
    require((GAME.parent / 'Cargo.lock').is_file() and (GAME.parents[2] / 'AxmolFighter-Config/table').is_dir(),
            'Check out Server with Cargo.lock and Config first')
    endpoint = docker('context', 'inspect', '--format', '{{.Endpoints.docker.Host}}')
    require(endpoint.startswith('unix://') and os.getenv('DOCKER_HOST', endpoint).startswith('unix://'),
            'Use a local Docker socket')
    cargo = ['cargo', 'test', '--release', '--locked', '-p', 'game']
    if offline:
        cargo.append('--offline')
    cargo += ['--', '--ignored', '--color=never']
    env = cargo_environment(task)
    listing = subprocess.check_output([*cargo, '--list'], cwd=GAME.parent, env=env, text=True)
    require(sorted(re.findall(r'^(.+): test$', listing, re.M)) == TESTS, 'Unexpected ignored Game test list')

    run_id = secrets.token_hex(12)
    name, db, user = f'axmol-pg-{run_id}', f'db_{run_id}', f'u_{run_id}'
    password = secrets.token_hex(32)
    root = isolation / run_id
    with ExitStack() as cleanup:
        root.mkdir(mode=0o700)
        cleanup.callback(shutil.rmtree, root)
        with socket.socket() as probe:
            probe.bind(('127.0.0.1', PORT))
        cidfile = root / 'container.id'
        cid = None

        @cleanup.callback
        def remove_container():
            # Docker can record ownership before the create command is interrupted.
            owned = cid or (cidfile.read_text().strip() if cidfile.is_file() else '')
            if re.fullmatch('[0-9a-f]{64}', owned):
                docker('rm', '-fv', owned)

        pull_args = ['--pull=never'] if offline else []
        docker('create', *pull_args, '--cidfile', str(cidfile), '--name', name, '--publish', f'127.0.0.1:{PORT}:5432',
               '--tmpfs', '/var/lib/postgresql/data', '-e', 'POSTGRES_PASSWORD',
               '-e', f'POSTGRES_DB={db}', '-e', f'POSTGRES_USER={user}', IMAGE,
               env=dict(os.environ, POSTGRES_PASSWORD=password))
        cid = cidfile.read_text().strip()
        require(re.fullmatch('[0-9a-f]{64}', cid), 'Invalid Docker container ID')
        docker('start', cid)
        psql, system_id = attest(cid, name, db, user)
        manifest = dict(task_root=str(task), run_root=str(root), run_id=run_id, recorded_at=time.time(),
                        synthetic_only=True, database_verified=True, container_id=cid, ports={'postgres': PORT},
                        db_name=db, db_user=user, pg_system_identifier=system_id)
        with (root / 'manifest-verified.json').open('x') as file:
            json.dump(manifest, file)
        env.update(AXMOL_PRERELEASE_RUN=run_id,
                   AXMOL_TEST_DATABASE_URL=f'postgres://{user}:{password}@127.0.0.1:{PORT}/{db}')
        tests = subprocess.run([*cargo, '--test-threads=1', '--format=pretty'], cwd=GAME.parent,
                               env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        print(tests.stdout.replace(password, '[redacted]'), flush=True)
        remaining = docker(*psql, "SELECT count(*) FROM pg_namespace WHERE nspname NOT IN "
                           "('public','information_schema','pg_catalog','pg_toast') AND nspname !~ '^pg_'")
        require(remaining == '0', 'Test schemas remain in PostgreSQL')
        records = list(root.glob('*.cleanup'))
        require(len(records) == sum(name.startswith(('player::account_pg_tests::', 'player::progress::fashion::pg_tests::'))
                                    for name in TESTS) and all(p.read_text() == f'schema={p.stem}\nstate=dropped\n' for p in records),
                'Incomplete account schema cleanup records')
        require(tests.returncode == 0 and sorted(re.findall(r'^test (\S+) \.\.\. ok$', tests.stdout, re.M)) == TESTS,
                f'Expected all {len(TESTS)} ignored Game tests to pass')
        print(f'Verified {len(TESTS)} tests, {len(records)} account cleanup records and no remaining schemas.')


if __name__ == '__main__':
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))
    main()
