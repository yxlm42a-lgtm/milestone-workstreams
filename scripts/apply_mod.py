#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""apply_mod.py — copy a milestone module's sources into the upstream tree (v2.0.0).

Behaviour preserved from 1.x apply-mod.ps1:
  mods/<module>/server/**  ->  <root>/upstream/source/**
  mods/<module>/client/**  ->  <root>/upstream/source-client/**
  mods/<module>/sync-map.json overrides defaults:
      { "server": "upstream/source/src", "client": "upstream/source-client/src/source" }
  keys are short module-relative directory names; values are root-relative targets.

New in 2.0: per-file backup before overwrite (default), --no-backup, path/symlink
containment checks, per-file error isolation, explicit exit codes.
"""
import argparse
import io
import json
import os
import shutil
import sys
import time

VERSION = "2.0.0"
DEFAULTS = {"server": "upstream/source", "client": "upstream/source-client"}

EXIT_OK, EXIT_USAGE, EXIT_CONFLICT, EXIT_PARTIAL = 0, 2, 3, 4


def is_safe_rel(p):
    """Root-relative, no drive, no .., no absolute, no backslash escapes."""
    if not isinstance(p, str) or not p.strip():
        return False
    q = p.replace("\\", "/")
    if q.startswith("/") or (len(q) > 1 and q[1] == ":"):
        return False
    return not any(part == ".." for part in q.split("/"))


def within(child, parent):
    c, p = os.path.realpath(child), os.path.realpath(parent)
    return c == p or c.startswith(p + os.sep)


def load_map(mod_dir):
    mapping = dict(DEFAULTS)
    path = os.path.join(mod_dir, "sync-map.json")
    if os.path.isfile(path):
        with io.open(path, "r", encoding="utf-8") as f:
            try:
                custom = json.load(f)
            except ValueError as e:
                raise ValueError("invalid sync-map.json: %s" % e)
        if not isinstance(custom, dict):
            raise ValueError("sync-map.json must be a JSON object")
        for k, v in custom.items():
            if not isinstance(k, str) or not k.strip() or "/" in k or "\\" in k or k == "..":
                raise ValueError("invalid sync-map key: %r" % (k,))
            if not is_safe_rel(v):
                raise ValueError("unsafe sync-map target for %r: %r" % (k, v))
            mapping[k] = v
    return mapping


def backup_path(dst):
    stamp = time.strftime("%Y%m%d-%H%M%S")
    cand = "%s.%s.bak" % (dst, stamp)
    n = 2
    while os.path.exists(cand):
        cand = "%s.%s-%d.bak" % (dst, stamp, n)
        n += 1
    return cand


def plan_files(mod_dir, mapping, root):
    """Yield (kind, src, dst); raise ValueError on unsafe entries."""
    for kind, value in sorted(mapping.items()):
        src_dir = os.path.join(mod_dir, kind)
        if not os.path.isdir(src_dir):
            continue
        if not within(src_dir, mod_dir):
            raise ValueError("source dir escapes module: %s" % kind)
        dst_root = os.path.join(root, value)
        if not within(dst_root, root):
            raise ValueError("target escapes root: %s" % value)
        for dirpath, dirnames, filenames in os.walk(src_dir):
            dirnames.sort()
            for name in sorted(filenames):
                src = os.path.join(dirpath, name)
                real = os.path.realpath(src)
                if not within(real, src_dir):
                    raise ValueError("symlink escapes source dir: %s" % src)
                rel = os.path.relpath(src, src_dir)
                dst = os.path.join(dst_root, rel)
                if not within(dst, root):
                    raise ValueError("target escapes root: %s" % dst)
                yield kind, src, dst


def run(root, module, dry_run, no_backup):
    root = os.path.abspath(root)
    mod_dir = os.path.join(root, "mods", module)
    if not os.path.isdir(mod_dir):
        print("ERROR: module not found: %s" % mod_dir)
        return EXIT_USAGE
    if not within(mod_dir, os.path.join(root, "mods")):
        print("ERROR: module path escapes mods/: %s" % mod_dir)
        return EXIT_USAGE

    try:
        mapping = load_map(mod_dir)
        items = list(plan_files(mod_dir, mapping, root))
    except ValueError as e:
        print("ERROR: %s" % e)
        return EXIT_CONFLICT

    copied = backed = missing = 0
    failures = []
    for kind, src, dst in items:
        if dry_run:
            print("[dry-run] %s -> %s" % (src, dst))
            continue
        try:
            if not os.path.isdir(os.path.dirname(dst)):
                os.makedirs(os.path.dirname(dst))
            if os.path.exists(dst):
                if no_backup:
                    pass
                else:
                    bak = backup_path(dst)
                    try:
                        shutil.copy2(dst, bak)
                        backed += 1
                    except (OSError, IOError) as e:
                        failures.append((dst, "backup failed: %s" % e))
                        continue
            shutil.copy2(src, dst)
            copied += 1
            print("%s -> %s" % (kind, dst))
        except (OSError, IOError) as e:
            failures.append((dst, "copy failed: %s" % e))

    if dry_run:
        print("apply-mod dry-run: %s (%d file(s) would be copied)" % (module, len(items)))
        return EXIT_OK

    print("apply-mod done: %s (%d copied, %d backed up%s)"
          % (module, copied, backed, ", %d missing" % missing if missing else ""))
    for path, why in failures:
        print("  FAIL %s (%s)" % (path, why))
    return EXIT_PARTIAL if failures else EXIT_OK


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog="apply_mod.py",
        description="Sync a milestone module's sources into the upstream tree. "
                    "Default map: server->upstream/source, client->upstream/source-client. "
                    "Override per module with sync-map.json (keys = module subdirectory "
                    "names, values = root-relative targets). Files are copied one by one "
                    "with shutil.copy2; existing targets are backed up as "
                    "<name>.<ext>.YYYYmmdd-HHMMSS.bak unless --no-backup. "
                    "--dry-run writes nothing at all. Exit: 0 ok, 2 usage, 3 rejected "
                    "mapping/path, 4 partial failure.")
    ap.add_argument("module", help='module directory name, e.g. "M2-titles"')
    ap.add_argument("--root", default=".", help="project root (default: .)")
    ap.add_argument("--dry-run", action="store_true", help="print actions, change nothing")
    ap.add_argument("--no-backup", action="store_true",
                    help="do not back up overwritten targets (v1.x behaviour)")
    ap.add_argument("--version", action="version", version=VERSION)
    args = ap.parse_args(argv)
    return run(args.root, args.module, args.dry_run, args.no_backup)


if __name__ == "__main__":
    sys.exit(main())
