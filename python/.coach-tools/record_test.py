#!/usr/bin/env python3
"""Run oj unchanged in the current problem directory, retaining source/tests/output."""
import datetime
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import threading
import uuid


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def main():
    root = Path(__file__).resolve().parent.parent
    problem = Path.cwd().resolve()
    command = sys.argv[1:]
    if not command:
        print('record_test.py: missing command', file=sys.stderr)
        return 2
    run = None
    metadata = {}
    try:
        relative = problem.relative_to(root)
        if len(relative.parts) != 2 or any(p.startswith('.') for p in relative.parts):
            raise ValueError('not a problem folder inside the practice root')
        run = root / '.coach-logs' / relative / 'runs' / (datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S') + '-' + uuid.uuid4().hex)
        run.mkdir(parents=True, mode=0o700)
        shutil.copy2(problem / 'main.py', run / 'main.py')
        (run / 'tests').mkdir()
        for source in (problem / 'tests').iterdir():
            if source.is_file() and not source.is_symlink() and source.suffix in ('.in', '.out'):
                shutil.copy2(source, run / 'tests' / source.name)
        metadata = {'version':1, 'started':now(), 'problem':relative.as_posix(),
                    'cwd':str(problem), 'command':command, 'finished':None, 'exitCode':None}
        (run / 'run.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2))
    except (OSError, ValueError) as error:
        print(f'[coach] 記録の準備に失敗。テストは続行します: {error}', file=sys.stderr)
        run = None
    if run is None:
        return subprocess.call(command)

    print(f'[coach] 記録先: {run}', file=sys.stderr)
    errors = []
    def forward(pipe, target, filename):
        try:
            logfile = open(filename, 'wb')
        except OSError as error:
            errors.append(str(error))
            logfile = None
        try:
            while True:
                data = os.read(pipe.fileno(), 8192)
                if not data:
                    break
                if logfile is not None:
                    try:
                        logfile.write(data)
                        logfile.flush()
                    except OSError as error:
                        errors.append(str(error))
                        logfile.close()
                        logfile = None
                try:
                    target.buffer.write(data)
                    target.buffer.flush()
                except BrokenPipeError:
                    pass
        finally:
            if logfile is not None:
                logfile.close()
            pipe.close()
    try:
        child = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except OSError as error:
        print(str(error), file=sys.stderr)
        metadata.update(finished=now(), exitCode=127, error=str(error))
        (run / 'run.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2))
        return 127
    threads = [threading.Thread(target=forward, args=(pipe, target, run / name))
               for pipe, target, name in [(child.stdout, sys.stdout, 'stdout.log'), (child.stderr, sys.stderr, 'stderr.log')]]
    for thread in threads:
        thread.start()
    try:
        code = child.wait()
    except KeyboardInterrupt:
        child.send_signal(2)
        code = child.wait()
    for thread in threads:
        thread.join()
    metadata.update(finished=now(), exitCode=code, loggingErrors=errors)
    try:
        (run / 'run.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2))
    except OSError as error:
        errors.append(str(error))
    if errors:
        print('[coach] 記録の一部に失敗: ' + '; '.join(errors), file=sys.stderr)
    return code if code >= 0 else 128 - code


if __name__ == '__main__':
    sys.exit(main())
