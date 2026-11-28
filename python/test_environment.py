"""Portable script checks; --integration requires installed oj dependencies and acc."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import pty
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

SOURCE = Path(__file__).resolve().parent
SOURCE_URL = "# Source: https://github.com/ToRaAaAaAaaaaaa/atcoder-cli-nodejs"
LEGACY_SOURCE_URL = "# Source: https://github.com/ToRaAaAaAaaaaaa/atcoder-env"


class Fixture(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="atcoder portable ")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.python = self.root / "template with spaces" / "python"
        shutil.copytree(SOURCE, self.python, ignore=shutil.ignore_patterns(
            "venv", ".venv", "__pycache__", ".coach-logs"))
        self.bin = self.root / "commands with spaces"
        self.bin.mkdir()
        self.home = self.root / "isolated home"
        self.home.mkdir()
        self.env = {
            **os.environ,
            "HOME": str(self.home),
            "XDG_CONFIG_HOME": str(self.home / "config"),
            "PATH": str(self.bin) + os.pathsep + os.environ["PATH"],
            "OJ_LOG": str(self.root / "oj.jsonl"),
            "PYTHON_LOG": str(self.root / "python.jsonl"),
            "TEMPLATE_ROOT": str(self.python),
        }

    def run_command(self, *args, cwd=None, expected=0, stdin=None):
        result = subprocess.run(args, cwd=cwd or self.python, env=self.env,
                                stdin=stdin, text=True, capture_output=True, timeout=60)
        if expected is not None:
            self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result

    def run_in_terminal(self, *args, response, expected=0):
        master, slave = pty.openpty()
        try:
            os.write(master, response.encode())
            return self.run_command(*args, expected=expected, stdin=slave)
        finally:
            os.close(slave)
            os.close(master)

    def executable(self, path, body):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("#!/bin/sh\nexec " + shlex.quote(sys.executable) + " -c "
                        + shlex.quote(body) + ' "$@"\n', encoding="utf-8")
        path.chmod(0o755)

    def problem(self, name="problem with spaces"):
        problem = self.python / "practice with spaces" / name
        (problem / "tests").mkdir(parents=True)
        (problem / "main.py").write_text("print(3)\n", encoding="utf-8")
        (problem / "tests/sample-1.in").write_text("1 2\n", encoding="utf-8")
        (problem / "tests/sample-1.out").write_text("3\n", encoding="utf-8")
        return problem


class PortabilityTests(Fixture):
    def setUp(self):
        super().setUp()
        package = self.root / "stub modules" / "onlinejudge_command"
        package.mkdir(parents=True)
        (package / "__init__.py").write_text("", encoding="utf-8")
        (package / "main.py").write_text(
            "import json, os, sys\n"
            "from pathlib import Path\n"
            "from types import SimpleNamespace\n"
            "def unchecked():\n"
            "    raise AssertionError('update check was not disabled')\n"
            "update_checking = SimpleNamespace(run=unchecked)\n"
            "def main():\n"
            "    update_checking.run()\n"
            "    with open(os.environ['OJ_LOG'], 'a') as f:\n"
            "        f.write(json.dumps(sys.argv[1:]) + '\\n')\n"
            "    if sys.argv[1:2] == ['d']:\n"
            "        target = Path(sys.argv[sys.argv.index('-d') + 1])\n"
            "        target.mkdir(parents=True, exist_ok=True)\n"
            "        (target / 'sample-1.in').write_text('1\\n')\n"
            "        (target / 'sample-1.out').write_text('1\\n')\n"
            "    sys.exit(int(os.environ.get('OJ_EXIT', '0')))\n",
            encoding="utf-8")
        self.env["PYTHONPATH"] = str(package.parent)
        self.executable(self.bin / "python3",
                        "import os, sys\nos.execv(" + repr(sys.executable)
                        + ", [" + repr(sys.executable) + "] + sys.argv[1:])\n")
        self.executable(self.bin / "acc",
            "import os, shutil, sys\nfrom pathlib import Path\n"
            "source = Path(os.environ['TEMPLATE_ROOT'])\n"
            "if sys.argv[1:] == ['config-dir']:\n"
            "    print(source.parent)\n"
            "elif sys.argv[1] in ('new', 'add'):\n"
            "    root = Path.cwd() / sys.argv[2] if sys.argv[1] == 'new' else Path.cwd()\n"
            "    task = root / ('a' if sys.argv[1] == 'new' else 'b')\n"
            "    task.mkdir(parents=True, exist_ok=True)\n"
            "    shutil.copyfile(source / 'main.py', task / 'main.py')\n"
            "else:\n"
            "    sys.exit(2)\n")

    def interpreter(self, relative, label):
        self.executable(self.python / relative,
            "import json, os, sys\n"
            "with open(os.environ['PYTHON_LOG'], 'a') as f:\n"
            "    f.write(json.dumps(" + repr(label) + ") + '\\n')\n"
            "os.execv(" + repr(sys.executable) + ", ["
            + repr(sys.executable) + "] + sys.argv[1:])\n")

    def oj_calls(self):
        return [json.loads(line) for line in
                Path(self.env["OJ_LOG"]).read_text().splitlines()]

    def test_new_copy_fallback_and_existing_data(self):
        self.run_command("bash", "new.sh", "practice one/a")
        target = self.python / "practice one/a"
        self.assertEqual((target / "main.py").read_bytes(),
                         (self.python / "main_bare.py").read_bytes())
        (target / "main.py").write_text("answer\n")
        (target / "tests/sample-1.in").write_text("keep input\n")
        self.run_command("bash", "new.sh", "practice one/a")
        self.assertEqual((target / "main.py").read_text(), "answer\n")
        self.assertEqual((target / "tests/sample-1.in").read_text(), "keep input\n")
        (target / "main.py").write_text("")
        self.run_command("bash", "new.sh", "practice one/a")
        self.assertEqual((target / "tests/sample-1.in").read_text(), "")
        (self.python / "main_bare.py").unlink()
        self.run_command("bash", "new.sh", "fallback")
        self.assertEqual((self.python / "fallback/main.py").read_bytes(),
                         (self.python / "main.py").read_bytes())

    def test_contest_resolution_new_add_and_sample_recovery(self):
        self.env["DRYRUN"] = "1"
        result = self.run_command("zsh", "contest.sh", "arc", "5", "awc144",
                                  "https://atcoder.jp/contests/ABC463/tasks/")
        self.assertEqual(result.stdout.splitlines(), ["arc005", "awc0144", "abc463"])
        self.env.pop("DRYRUN")
        self.run_command("zsh", "contest.sh", "abc463")
        task = self.python / "abc463/a"
        self.assertEqual((task / "main.py").read_bytes(),
                         (self.python / "main.py").read_bytes())
        self.assertTrue((task / "tests/sample-1.in").exists())
        (task / "tests/sample-1.in").unlink()
        self.run_command("zsh", "contest.sh", "abc463")
        self.assertTrue((task / "tests/sample-1.in").exists())
        self.assertTrue((self.python / "abc463/b/tests/sample-1.in").exists())
        self.assertEqual(sum(call[0] == "d" for call in self.oj_calls()), 3)

    def test_template_root_selects_problem(self):
        self.run_command("bash", "new.sh", "local problem")
        problem = self.problem()
        self.problem(".hidden problem")
        missing = self.python / "missing samples"
        missing.mkdir()
        (missing / "main.py").touch()
        (self.python / "tests").mkdir()
        (self.python / "linked problem").symlink_to(problem, target_is_directory=True)

        result = self.run_in_terminal("zsh", "-c", 'zsh "$(acc config-dir)/python/t.sh"',
                                      response="invalid\n2\n")
        relative = problem.relative_to(self.python)
        self.assertIn("1) local problem", result.stderr)
        self.assertIn(f"2) {relative}", result.stderr)
        for excluded in ("hidden problem", "missing samples", "linked problem"):
            self.assertNotIn(excluded, result.stderr)
        self.assertIn("一覧の番号", result.stderr)
        record, = (self.python / ".coach-logs").glob("*/*/runs/*/run.json")
        self.assertEqual(json.loads(record.read_text())["problem"], relative.as_posix())
        self.assertEqual([call[0] for call in self.oj_calls()], ["t"])

    def test_template_root_without_problem_or_selection(self):
        result = self.run_in_terminal("zsh", "t.sh", response="q\n", expected=1)
        self.assertIn("テストできる問題フォルダがありません", result.stderr)
        self.problem()
        result = self.run_command("zsh", "t.sh", stdin=subprocess.DEVNULL, expected=1)
        self.assertIn("端末から実行してください", result.stderr)
        self.run_in_terminal("zsh", "t.sh", response="q\n")
        self.run_in_terminal("zsh", "t.sh", response="\x04", expected=1)
        self.assertFalse(Path(self.env["OJ_LOG"]).exists())

    def test_python_precedence_arguments_and_exit(self):
        problem = self.problem()
        self.interpreter(".tools/venv/bin/python", "dedicated")
        self.interpreter(".venv/bin/python", "legacy")
        for label, remove in [
            ("dedicated", ".tools/venv/bin/python"),
            ("legacy", ".venv/bin/python"),
            (None, None),
        ]:
            before = Path(self.env["PYTHON_LOG"])
            before.write_text("")
            self.run_command("zsh", str(self.python / "t.sh"), cwd=problem)
            self.run_command(str(self.python / ".tools/oj"), "literal argument", "a b")
            markers = [json.loads(line) for line in before.read_text().splitlines()]
            if label:
                self.assertTrue(markers)
                self.assertEqual(set(markers), {label})
            else:
                self.assertEqual(markers, [])
            self.assertEqual(self.oj_calls()[-1], ["literal argument", "a b"])
            if remove:
                (self.python / remove).unlink()
        self.env["OJ_EXIT"] = "7"
        self.run_command(str(self.python / ".tools/oj"), "--version", expected=7)
        self.run_command("zsh", str(self.python / "t.sh"), cwd=problem, expected=7)

    def test_template_commands_and_source_retention(self):
        problem = self.problem()
        for name in ("main.py", "main_bare.py", "template_full.py"):
            text = (self.python / name).read_text()
            self.assertTrue(text.startswith(SOURCE_URL + "\n"))
            self.assertEqual(text.count(SOURCE_URL), 1)
            commands = [line for line in text.splitlines() if line.startswith("zsh ")]
            self.assertTrue(commands)
            for command in commands:
                self.run_command("zsh", "-c", command, cwd=problem)
        self.assertEqual(len(list((problem / "tests").glob("sample-*.in"))), 5)
        spec = importlib.util.spec_from_file_location("mkbare", self.python / "mkbare.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for source_url in (SOURCE_URL, LEGACY_SOURCE_URL):
            stripped = module.strip_source(
                source_url + "\n'''module command'''\n"
                "def f():\n    '''remove this'''\n    return '# kept' # remove\n")
            self.assertIn(source_url, stripped)
            self.assertIn("module command", stripped)
            self.assertIn("'# kept'", stripped)
            self.assertNotIn("remove this", stripped)
            compile(stripped, "<stripped>", "exec")


class IntegrationTests(Fixture):
    def test_real_dependencies_oj_and_isolated_acc(self):
        acc = shutil.which("acc")
        self.assertIsNotNone(acc, "Install atcoder-cli before --integration")
        venv = SOURCE / ".tools/venv"
        if not (venv / "bin/python").is_file():
            self.assertNotEqual(sys.prefix, sys.base_prefix,
                                "Run --integration using the dependency venv")
            venv = Path(sys.prefix)
        (self.python / ".tools/venv").symlink_to(venv, target_is_directory=True)
        self.run_command(str(venv / "bin/python"), "-c",
                         "import onlinejudge_command.main, networkx, sortedcontainers, atcoder")
        self.env["PATH"] = str(self.python / ".tools") + os.pathsep + self.env["PATH"]
        config = Path(self.run_command(acc, "config-dir").stdout.strip())
        self.assertTrue(config.is_relative_to(self.home),
                        f"acc configuration is not isolated: {config}")
        config.mkdir(parents=True, exist_ok=True)
        (config / "python").symlink_to(self.python, target_is_directory=True)
        self.run_command(acc, "config", "default-template", "python")
        self.assertEqual(self.run_command(acc, "config", "default-template").stdout.strip(),
                         "python")
        self.run_command(acc, "config", "oj-path", "oj")
        available = self.run_command(acc, "check-oj")
        self.assertIn("available", available.stdout)
        self.assertNotIn("not available", available.stdout)
        self.run_command(str(self.python / ".tools/oj"), "--version")
        help_output = self.run_command(str(self.python / ".tools/oj"), "--help")
        self.assertIn("usage: oj ", help_output.stdout)
        problem = self.problem()
        (problem / "main.py").write_text("a,b=map(int,input().split()); print(a+b)\n")
        result = self.run_in_terminal("zsh", str(config / "python/t.sh"), response="1\n")
        self.assertIn("AC", result.stdout + result.stderr)
        (problem / "main.py").write_text("print(-1)\n")
        result = self.run_command("zsh", str(self.python / "t.sh"), cwd=problem, expected=1)
        self.assertIn("WA", result.stdout + result.stderr)
        records = list((self.python / ".coach-logs").glob("*/*/runs/*/run.json"))
        self.assertEqual(sorted(json.loads(path.read_text())["exitCode"] for path in records), [0, 1])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--integration", action="store_true")
    args = parser.parse_args()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(
        IntegrationTests if args.integration else PortabilityTests)
    sys.exit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
