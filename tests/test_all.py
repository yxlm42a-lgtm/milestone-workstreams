#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test suite for milestone-workstreams v2.0.0 (stdlib unittest only)."""
import hashlib
import io
import os
import shutil
import subprocess
import sys
import unittest
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SCAFFOLD = os.path.join(REPO, "scripts", "scaffold.py")
APPLY = os.path.join(REPO, "scripts", "apply_mod.py")
PY = sys.executable
# Sandboxes often deny %TEMP%; keep scratch dirs inside the repo by default.
TMPBASE = os.environ.get("MWS_TEST_ROOT") or os.path.join(REPO, "tests", "_tmp")


def run(script, *args):
    p = subprocess.run([PY, script] + list(args), stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, cwd=REPO)
    return p.returncode, p.stdout.decode("utf-8", "replace") + p.stderr.decode("utf-8", "replace")


def snapshot(root):
    out = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        for name in sorted(filenames):
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, root)
            with io.open(full, "rb") as f:
                out[rel] = hashlib.sha256(f.read()).hexdigest()
    return out


def write(path, text):
    d = os.path.dirname(path)
    if d and not os.path.isdir(d):
        os.makedirs(d)
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


class Base(unittest.TestCase):
    def setUp(self):
        if not os.path.isdir(TMPBASE):
            os.makedirs(TMPBASE)
        # NB: tempfile.mkdtemp() creates a DACL that the DSH Windows sandbox
        # cannot write into, so build a plain directory instead.
        self.tmp = os.path.join(TMPBASE, "case-" + uuid.uuid4().hex[:8])
        os.makedirs(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)


class ScaffoldFullInit(Base):
    def test_creates_expected_tree(self):
        rc, out = run(SCAFFOLD, "--root", self.tmp, "--project-name", "P",
                      "--modules", "M0|baseline|基线|DONE;M1|core|核心")
        self.assertEqual(rc, 0, out)
        expected = [
            "AGENTS.md", "HANDOVER.md", "README.md", ".mws-manifest.json",
            "docs/模块索引.md", "tools/apply-mod.ps1",
            "mods/M0-baseline/AGENTS.md", "mods/M0-baseline/README.md",
            "mods/M0-baseline/M0-REQUIREMENTS.md", "mods/M0-baseline/M0-IMPLEMENTATION.md",
            "mods/M0-baseline/M0-TEST-REPORT.md", "mods/M0-baseline/M0-HANDOVER.md",
            "mods/M1-core/AGENTS.md", "mods/M1-core/M1-HANDOVER.md",
        ]
        for rel in expected:
            self.assertTrue(os.path.isfile(os.path.join(self.tmp, rel)), rel)
        for sub in ("server", "client", "sql", "tests"):
            self.assertTrue(os.path.isdir(os.path.join(self.tmp, "mods/M1-core", sub)))

    def test_repeat_run_is_conflict_and_changes_nothing(self):
        run(SCAFFOLD, "--root", self.tmp, "--project-name", "P", "--modules", "M0|b|B")
        before = snapshot(self.tmp)
        rc, out = run(SCAFFOLD, "--root", self.tmp, "--project-name", "P", "--modules", "M0|b|B")
        self.assertEqual(rc, 3, out)
        self.assertEqual(before, snapshot(self.tmp))

    def test_force_does_not_touch_user_files(self):
        run(SCAFFOLD, "--root", self.tmp, "--project-name", "P", "--modules", "M0|b|B")
        user = os.path.join(self.tmp, "mods/M0-b/notes.txt")
        write(user, "user data")
        rc, out = run(SCAFFOLD, "--root", self.tmp, "--project-name", "P",
                      "--modules", "M0|b|B", "--force")
        self.assertEqual(rc, 0, out)
        with io.open(user, encoding="utf-8") as f:
            self.assertEqual(f.read(), "user data")

    def test_bad_module_spec_exits_2(self):
        rc, out = run(SCAFFOLD, "--root", self.tmp, "--project-name", "P", "--modules", "M0|only")
        self.assertEqual(rc, 2, out)


class ScaffoldMilestone(Base):
    def test_auto_number(self):
        rc, out = run(SCAFFOLD, "--root", self.tmp, "--milestone", "demo")
        self.assertEqual(rc, 0, out)
        d = os.path.join(self.tmp, "milestones", "001-demo")
        for f in ("PLAN.md", "HANDOVER.md", "TEST-REPORT.md"):
            self.assertTrue(os.path.isfile(os.path.join(d, f)), f)

    def test_keeps_explicit_number(self):
        run(SCAFFOLD, "--root", self.tmp, "--milestone", "demo")
        rc, out = run(SCAFFOLD, "--root", self.tmp, "--milestone", "002-login")
        self.assertEqual(rc, 0, out)
        self.assertTrue(os.path.isdir(os.path.join(self.tmp, "milestones", "002-login")))

    def test_duplicate_slug_conflicts(self):
        run(SCAFFOLD, "--root", self.tmp, "--milestone", "demo")
        before = snapshot(self.tmp)
        rc, out = run(SCAFFOLD, "--root", self.tmp, "--milestone", "demo")
        self.assertEqual(rc, 3, out)
        self.assertEqual(before, snapshot(self.tmp))

    def test_force_rewrites_templates(self):
        run(SCAFFOLD, "--root", self.tmp, "--milestone", "demo")
        plan = os.path.join(self.tmp, "milestones/001-demo/PLAN.md")
        write(plan, "edited")
        rc, out = run(SCAFFOLD, "--root", self.tmp, "--milestone", "001-demo", "--force")
        self.assertEqual(rc, 0, out)
        with io.open(plan, encoding="utf-8") as f:
            self.assertIn("PLAN", f.read())


class ScaffoldStatus(Base):
    def test_status_is_read_only(self):
        run(SCAFFOLD, "--root", self.tmp, "--milestone", "demo")
        before = snapshot(self.tmp)
        rc, out = run(SCAFFOLD, "--root", self.tmp, "--status")
        self.assertEqual(rc, 0, out)
        self.assertEqual(before, snapshot(self.tmp))
        self.assertIn("001-demo", out)

    def test_status_reports_unknown_without_handover(self):
        os.makedirs(os.path.join(self.tmp, "milestones", "001-x"))
        rc, out = run(SCAFFOLD, "--root", self.tmp, "--status")
        self.assertEqual(rc, 0, out)
        self.assertIn("Unknown", out)


class ApplyMod(Base):
    def setUp(self):
        Base.setUp(self)
        self.mod = os.path.join(self.tmp, "mods", "M1-core")
        write(os.path.join(self.mod, "server", "a.txt"), "new-a")
        write(os.path.join(self.mod, "server", "sub", "b.txt"), "new-b")
        write(os.path.join(self.mod, "client", "c.txt"), "new-c")

    def test_default_mapping(self):
        rc, out = run(APPLY, "M1-core", "--root", self.tmp)
        self.assertEqual(rc, 0, out)
        self.assertTrue(os.path.isfile(os.path.join(self.tmp, "upstream/source/a.txt")))
        self.assertTrue(os.path.isfile(os.path.join(self.tmp, "upstream/source/sub/b.txt")))
        self.assertTrue(os.path.isfile(os.path.join(self.tmp, "upstream/source-client/c.txt")))

    def test_backup_before_overwrite(self):
        write(os.path.join(self.tmp, "upstream/source/a.txt"), "old")
        rc, out = run(APPLY, "M1-core", "--root", self.tmp)
        self.assertEqual(rc, 0, out)
        baks = [n for n in os.listdir(os.path.join(self.tmp, "upstream/source")) if n.endswith(".bak")]
        self.assertEqual(len(baks), 1, baks)
        with io.open(os.path.join(self.tmp, "upstream/source/a.txt"), encoding="utf-8") as f:
            self.assertEqual(f.read(), "new-a")

    def test_no_backup(self):
        write(os.path.join(self.tmp, "upstream/source/a.txt"), "old")
        rc, out = run(APPLY, "M1-core", "--root", self.tmp, "--no-backup")
        self.assertEqual(rc, 0, out)
        names = os.listdir(os.path.join(self.tmp, "upstream/source"))
        self.assertFalse([n for n in names if ".bak" in n], names)

    def test_dry_run_changes_nothing(self):
        write(os.path.join(self.tmp, "upstream/source/a.txt"), "old")
        before = snapshot(self.tmp)
        rc, out = run(APPLY, "M1-core", "--root", self.tmp, "--dry-run")
        self.assertEqual(rc, 0, out)
        self.assertEqual(before, snapshot(self.tmp))

    def test_same_second_backup_collision(self):
        write(os.path.join(self.tmp, "upstream/source/a.txt"), "old")
        run(APPLY, "M1-core", "--root", self.tmp)
        run(APPLY, "M1-core", "--root", self.tmp)
        baks = [n for n in os.listdir(os.path.join(self.tmp, "upstream/source")) if ".bak" in n]
        self.assertGreaterEqual(len(baks), 2, baks)
        self.assertEqual(len(set(baks)), len(baks))

    def test_custom_sync_map(self):
        write(os.path.join(self.mod, "shared", "s.txt"), "shared")
        write(os.path.join(self.mod, "sync-map.json"),
              '{"server": "upstream/source/src", "shared": "upstream/shared"}')
        rc, out = run(APPLY, "M1-core", "--root", self.tmp)
        self.assertEqual(rc, 0, out)
        self.assertTrue(os.path.isfile(os.path.join(self.tmp, "upstream/source/src/a.txt")))
        self.assertTrue(os.path.isfile(os.path.join(self.tmp, "upstream/shared/s.txt")))

    def test_rejects_escaping_target(self):
        write(os.path.join(self.mod, "sync-map.json"), '{"server": "../outside"}')
        rc, out = run(APPLY, "M1-core", "--root", self.tmp)
        self.assertEqual(rc, 3, out)
        self.assertFalse(os.path.exists(os.path.join(os.path.dirname(self.tmp), "outside")))

    def test_rejects_absolute_target(self):
        write(os.path.join(self.mod, "sync-map.json"), '{"server": "C:/Windows/Temp/x"}')
        rc, out = run(APPLY, "M1-core", "--root", self.tmp)
        self.assertEqual(rc, 3, out)

    def test_missing_module_exits_2(self):
        rc, out = run(APPLY, "nope", "--root", self.tmp)
        self.assertEqual(rc, 2, out)

    def test_help(self):
        rc, out = run(APPLY, "--help")
        self.assertEqual(rc, 0, out)
        self.assertIn("sync-map.json", out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
