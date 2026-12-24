"""Run Game's ignored database tests with local Docker and a fresh PostgreSQL cluster."""

import argparse
from contextlib import ExitStack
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
TASK = GAME.parents[3]  # Same ancestor as Fixture::new in account_pg_tests.rs.
PORT = 55432
IMAGE = 'postgres:16-alpine'
TESTS = sorted([
    'player::account_pg_tests::progress_postgres_replacement_mixed_invalid_and_unowned',
    'player::account_pg_tests::progress_postgres_weapon_rechecks_locked_profession',
    'player::account_pg_tests::account_postgres_accepted_sql_commit_precedes_verified_replacement_and_read',
    'player::account_pg_tests::account_postgres_offline_accepted_sql_commits_and_cleans_original_state',
    'player::profession::pg_tests::weapon_postgres_rejects_invalid_records_and_preserves_manual_slots',
    'player::profession::pg_tests::hotbar_sixteen_slots_postgres_save_restore_and_profession_defaults',
    'player::profession::pg_tests::profession_postgres_rolls_back_both_slot_replacements',
    'player::profession::pg_tests::profession_postgres_retry_preserves_manual_slots_and_rejects_stale_save',
    'player::skill_upgrade::tests::skill_upgrade_postgres_persists_serializes_replays_and_restores_levels',
])


def require(condition, message):
    if not condition:
        raise SystemExit(message)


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
    parser.add_argument('--offline', action='store_true', help='Use cached Cargo dependencies only')
    args = parser.parse_args()
    require(all(shutil.which(tool) for tool in ('docker', 'python3', 'cargo')), 'Need Docker, python3 and Cargo')
    require((GAME.parent / 'Cargo.lock').is_file() and (GAME.parents[2] / 'AxmolFighter-Config/table').is_dir(),
            'Check out Server with Cargo.lock and Config first')
    endpoint = docker('context', 'inspect', '--format', '{{.Endpoints.docker.Host}}')
    require(endpoint.startswith('unix://') and os.getenv('DOCKER_HOST', endpoint).startswith('unix://'),
            'Use a local Docker socket')
    cargo = ['cargo', 'test', '--release', '--locked', '-p', 'game']
    if args.offline:
        cargo.append('--offline')
    cargo += ['--', '--ignored', '--color=never']
    env = {k: v for k, v in os.environ.items() if not k.startswith(('PG', 'AXMOL_', 'DATABASE_URL'))}
    env['CARGO_PROFILE_RELEASE_DEBUG_ASSERTIONS'] = 'true'
    listing = subprocess.check_output([*cargo, '--list'], cwd=GAME.parent, env=env, text=True)
    require(sorted(re.findall(r'^(.+): test$', listing, re.M)) == TESTS, 'Unexpected ignored Game test list')

    run_id = secrets.token_hex(12)
    name, db, user = f'axmol-pg-{run_id}', f'db_{run_id}', f'u_{run_id}'
    password = secrets.token_hex(32)
    root = TASK / 'isolation' / 'prerelease-20261213' / run_id
    with ExitStack() as cleanup:
        for parent in (root.parent.parent, root.parent):
            if not parent.exists():
                parent.mkdir(mode=0o700)
                cleanup.callback(parent.rmdir)
            require(parent.is_dir() and not parent.is_symlink(), 'Invalid isolation directory')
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

        docker('create', '--cidfile', str(cidfile), '--name', name, '--publish', f'127.0.0.1:{PORT}:5432',
               '--tmpfs', '/var/lib/postgresql/data', '-e', 'POSTGRES_PASSWORD',
               '-e', f'POSTGRES_DB={db}', '-e', f'POSTGRES_USER={user}', IMAGE,
               env=dict(os.environ, POSTGRES_PASSWORD=password))
        cid = cidfile.read_text().strip()
        require(re.fullmatch('[0-9a-f]{64}', cid), 'Invalid Docker container ID')
        docker('start', cid)
        psql, system_id = attest(cid, name, db, user)
        manifest = dict(task_root=str(TASK), run_root=str(root), run_id=run_id, recorded_at=time.time(),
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
        require(len(records) == 4 and all(p.read_text() == f'schema={p.stem}\nstate=dropped\n' for p in records),
                'Incomplete account schema cleanup records')
        require(tests.returncode == 0 and sorted(re.findall(r'^test (\S+) \.\.\. ok$', tests.stdout, re.M)) == TESTS,
                'Expected all nine ignored Game tests to pass')


if __name__ == '__main__':
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))
    main()
