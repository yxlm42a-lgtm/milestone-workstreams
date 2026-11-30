#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""milestone-workstreams scaffold (v2.0.0).

Modes:
  full init : scaffold.py --root DIR --project-name NAME --modules "M0|baseline|基线;M1|core|核心"
  milestone : scaffold.py --root DIR --milestone demo
  status    : scaffold.py --root DIR --status
"""
import argparse
import io
import json
import os
import re
import subprocess
import sys

VERSION = "2.0.0"
MANIFEST = ".mws-manifest.json"
HERE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.normpath(os.path.join(HERE, os.pardir, "templates"))

EXIT_OK, EXIT_USAGE, EXIT_CONFLICT, EXIT_PARTIAL = 0, 2, 3, 4

KNOWN_RE = re.compile(
    r"^(AGENTS\.md|HANDOVER\.md|README\.md"
    r"|docs/模块索引\.md|tools/apply-mod\.ps1"
    r"|mods/[^/]+/(AGENTS\.md|README\.md|[^/]+-(REQUIREMENTS|IMPLEMENTATION|TEST-REPORT|HANDOVER)\.md)"
    r"|milestones/\d{3}-[^/]+/(PLAN|HANDOVER|TEST-REPORT)\.md)$"
)


def norm(p):
    return os.path.normcase(os.path.abspath(p))


def within(child, parent):
    c, p = os.path.realpath(child), os.path.realpath(parent)
    return c == p or c.startswith(p + os.sep)


def read_tpl(name):
    with io.open(os.path.join(TPL, name), "r", encoding="utf-8") as f:
        text = f.read().replace("\r\n", "\n")
    # 1.x here-strings carry no trailing newline; keep byte-compatibility.
    return text[:-1] if text.endswith("\n") else text


def fill(text, **kw):
    for k, v in kw.items():
        text = text.replace("__%s__" % k, str(v))
    return text


def write_text(path, text):
    d = os.path.dirname(path)
    if d and not os.path.isdir(d):
        os.makedirs(d)
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def load_manifest(root):
    p = os.path.join(root, MANIFEST)
    if os.path.isfile(p):
        try:
            with io.open(p, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict) and isinstance(data.get("generated"), list):
                return data
        except (ValueError, OSError):
            pass
    return {"version": VERSION, "generated": []}


def save_manifest(root, data):
    data["version"] = VERSION
    data["generated"] = sorted(set(data.get("generated", [])))
    write_text(os.path.join(root, MANIFEST), json.dumps(data, ensure_ascii=False, indent=2) + "\n")


class Writer(object):
    """Conflict-safe writer: never clobbers unless --force and path is a known template."""

    def __init__(self, root, force):
        self.root = norm(root)
        self.force = force
        self.created, self.skipped = [], []
        self.manifest = load_manifest(self.root)

    def allowed(self, rel):
        return rel in self.manifest["generated"] or bool(KNOWN_RE.match(rel))

    def put(self, rel, text):
        path = os.path.join(self.root, rel.replace("/", os.sep))
        if not within(path, self.root):
            self.skipped.append((rel, "outside root"))
            return False
        if os.path.exists(path) and not (self.force and self.allowed(rel)):
            self.skipped.append((rel, "exists"))
            return False
        write_text(path, text)
        self.created.append(rel)
        return True

    def finish(self):
        self.manifest["generated"].extend(self.created)
        save_manifest(self.root, self.manifest)


def make_junction(link, target):
    try:
        if os.name == "nt":
            subprocess.check_call(["cmd", "/c", "mklink", "/J", link, target],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            os.symlink(target, link)
        return True
    except (OSError, subprocess.CalledProcessError):
        return False


def parse_modules(spec):
    mods = []
    for raw in (spec or "").split(";"):
        raw = raw.strip()
        if not raw:
            continue
        p = [x.strip() for x in raw.split("|")]
        if len(p) < 3 or not p[0] or not p[1] or not p[2]:
            raise ValueError("bad module spec %r (need id|slug|name[|STATUS])" % raw)
        mods.append({"id": p[0], "slug": p[1], "name": p[2],
                     "status": p[3] if len(p) > 3 and p[3] else "TODO"})
    return mods


def explain(skipped):
    for rel, why in skipped:
        print("  SKIP %-60s (%s)" % (rel, why))


def cmd_full(root, project, modules, upstream, force):
    w = Writer(root, force)
    for d in ("mods", "tools", "docs", "data", "upstream"):
        sub = os.path.join(root, d)
        if not os.path.isdir(sub):
            os.makedirs(sub)

    partial = False
    if upstream:
        link = os.path.join(root, "upstream", "source")
        if os.path.isdir(upstream) and not os.path.exists(link):
            if not make_junction(link, upstream):
                print("WARN: could not create upstream/source link")
                partial = True

    w.put("AGENTS.md", fill(read_tpl("agents-root.md"), PROJECT=project))
    w.put("HANDOVER.md", fill(read_tpl("handover-root.md"), PROJECT=project))

    rows, idx_rows = [], []
    for m in modules:
        mid, slug, name, status = m["id"], m["slug"], m["name"], m["status"]
        d = "%s-%s" % (mid, slug)
        rows.append("| %s | %s | %s | mods\\%s |" % (mid, name, status, d))
        idx_rows.append("| %s | %s | %s | mods\\%s |" % (mid, name, status, d))
        for sub in ("server", "client", "sql", "tests"):
            p = os.path.join(root, "mods", d, sub)
            if not os.path.isdir(p):
                os.makedirs(p)
        v = dict(ID=mid, NAME=name, STATUS=status, DIR=d)
        w.put("mods/%s/AGENTS.md" % d, fill(read_tpl("module-agents.md"), **v))
        w.put("mods/%s/README.md" % d, fill(read_tpl("readme-module.md"), **v))
        w.put("mods/%s/%s-REQUIREMENTS.md" % (d, mid), fill(read_tpl("module-requirements.md"), **v))
        w.put("mods/%s/%s-IMPLEMENTATION.md" % (d, mid), fill(read_tpl("module-implementation.md"), **v))
        w.put("mods/%s/%s-TEST-REPORT.md" % (d, mid), fill(read_tpl("module-test-report.md"), **v))
        w.put("mods/%s/%s-HANDOVER.md" % (d, mid), fill(read_tpl("module-handover.md"), **v))

    w.put("README.md", fill(read_tpl("readme-root.md"), PROJECT=project, ROWS="\n".join(rows)))
    w.put("docs/模块索引.md", fill(read_tpl("index.md"), ROWS="\n".join(idx_rows)) + "\n")
    w.put("tools/apply-mod.ps1", read_tpl("tools-apply-mod.ps1"))
    w.finish()

    print("scaffold done: %s" % root)
    print("created %d file(s), skipped %d" % (len(w.created), len(w.skipped)))
    if w.skipped:
        explain(w.skipped)
        return EXIT_PARTIAL if partial else EXIT_CONFLICT
    return EXIT_PARTIAL if partial else EXIT_OK


def next_index(root):
    d = os.path.join(root, "milestones")
    if not os.path.isdir(d):
        return 1
    nums = []
    for n in os.listdir(d):
        m = re.match(r"^(\d{3})-", n)
        if m and os.path.isdir(os.path.join(d, n)):
            nums.append(int(m.group(1)))
    return max(nums) + 1 if nums else 1


def cmd_milestone(root, name, force):
    name = name.strip()
    if not name:
        return EXIT_USAGE
    m = re.match(r"^(\d{3})-(.+)$", name)
    if m:
        idx, slug = int(m.group(1)), m.group(2)
    else:
        slug = name
        mdir = os.path.join(root, "milestones")
        if os.path.isdir(mdir):
            for n in sorted(os.listdir(mdir)):
                mm = re.match(r"^(\d{3})-(.+)$", n)
                if mm and mm.group(2) == slug and os.path.isdir(os.path.join(mdir, n)):
                    print("ERROR: milestone %r already exists (%s); use --force to rewrite"
                          % (slug, n))
                    return EXIT_CONFLICT
        idx = next_index(root)
    name = "%03d-%s" % (idx, slug)
    rel = "milestones/%s" % name
    base = os.path.join(root, "milestones", name)
    if not within(base, root):
        print("ERROR: milestone path escapes root")
        return EXIT_USAGE

    w = Writer(root, force)
    for fname, tpl in (("PLAN.md", "plan.md"), ("HANDOVER.md", "handover.md"),
                       ("TEST-REPORT.md", "test-report.md")):
        w.put("%s/%s" % (rel, fname),
              fill(read_tpl(tpl), NAME=name, DIR=base, STATUS="TODO"))
    w.finish()

    print("milestone: %s" % rel)
    print("created %d file(s), skipped %d" % (len(w.created), len(w.skipped)))
    if w.skipped:
        explain(w.skipped)
        return EXIT_CONFLICT
    return EXIT_OK


SECTIONS = (("phase", "Current Phase"), ("done", "Done"),
            ("next", "Next"), ("blockers", "Blockers"))


def parse_handover(path):
    out = dict((k, "Unknown") for k, _ in SECTIONS)
    if not os.path.isfile(path):
        return out
    with io.open(path, "r", encoding="utf-8", errors="replace") as f:
        lines = f.read().replace("\r\n", "\n").split("\n")
    cur, buf = None, []
    for line in lines:
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            if cur:
                out[cur] = " ".join(x.strip() for x in buf if x.strip()) or "Unknown"
            title = m.group(1)
            cur = next((k for k, t in SECTIONS if t.lower() == title.lower()), None)
            buf = []
        elif cur:
            buf.append(line)
    if cur:
        out[cur] = " ".join(x.strip() for x in buf if x.strip()) or "Unknown"
    for k in out:
        if out[k] != "Unknown":
            out[k] = out[k][:70]
    return out


def cmd_status(root):
    print("project: %s" % root)
    mdir = os.path.join(root, "milestones")
    names = []
    if os.path.isdir(mdir):
        names = sorted(n for n in os.listdir(mdir)
                       if re.match(r"^\d{3}-", n) and os.path.isdir(os.path.join(mdir, n)))
    print("\nmilestones: %d" % len(names))
    for n in names:
        d = os.path.join(mdir, n)
        h = parse_handover(os.path.join(d, "HANDOVER.md"))
        print("  %-24s phase=%-10s done=%-14s next=%-14s blockers=%s"
              % (n, h["phase"], h["done"], h["next"], h["blockers"]))
        for f in ("PLAN.md", "HANDOVER.md", "TEST-REPORT.md"):
            if not os.path.isfile(os.path.join(d, f)):
                print("    MISSING %s" % f)

    mod_dir = os.path.join(root, "mods")
    mods = []
    if os.path.isdir(mod_dir):
        mods = sorted(n for n in os.listdir(mod_dir) if os.path.isdir(os.path.join(mod_dir, n)))
    print("\nmodules: %d" % len(mods))
    for n in mods:
        d = os.path.join(mod_dir, n)
        have = [f for f in ("AGENTS.md",) if os.path.isfile(os.path.join(d, f))]
        mid = n.split("-")[0]
        doc = ["%s-%s.md" % (mid, k) for k in ("REQUIREMENTS", "IMPLEMENTATION", "TEST-REPORT", "HANDOVER")]
        have += [f for f in doc if os.path.isfile(os.path.join(d, f))]
        print("  %-24s %d/5 docs" % (n, len(have)))
        if len(have) < 5:
            print("    MISSING %s" % ", ".join(
                [f for f in ["AGENTS.md"] + doc if f not in have]))
    if not names and not mods:
        print("\n(no milestone-workstreams project detected under this root)")
    return EXIT_OK


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog="scaffold.py",
        description="milestone-workstreams scaffold v%s" % VERSION)
    ap.add_argument("--root", default=".", help="target project root (default: .)")
    ap.add_argument("--project-name", help="full init: project name")
    ap.add_argument("--modules", default="", help='full init: "M0|baseline|基线;M1|core|核心"')
    ap.add_argument("--upstream", default="", help="full init: upstream source path")
    ap.add_argument("--milestone", metavar="NAME", help="create a lightweight milestone")
    ap.add_argument("--status", action="store_true", help="show project status (read-only)")
    ap.add_argument("--list", action="store_true", help="alias of --status")
    ap.add_argument("--force", action="store_true", help="overwrite known template files only")
    ap.add_argument("--version", action="version", version=VERSION)
    args = ap.parse_args(argv)

    root = norm(args.root)
    if not os.path.isdir(root):
        os.makedirs(root)

    try:
        if args.status or args.list:
            return cmd_status(root)
        if args.milestone:
            return cmd_milestone(root, args.milestone, args.force)
        if args.project_name:
            return cmd_full(root, args.project_name, parse_modules(args.modules),
                            args.upstream, args.force)
    except ValueError as e:
        print("ERROR: %s" % e)
        return EXIT_USAGE
    except (OSError, IOError) as e:
        print("ERROR: %s" % e)
        return EXIT_PARTIAL

    ap.print_help()
    return EXIT_USAGE


if __name__ == "__main__":
    sys.exit(main())
