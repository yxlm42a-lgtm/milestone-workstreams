#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compare two generated project trees after normalising BOM + CRLF/LF."""
import io
import os
import sys


def read(path):
    with io.open(path, "rb") as f:
        b = f.read()
    if b.startswith(b"\xef\xbb\xbf"):
        b = b[3:]
    return b.replace(b"\r\n", b"\n")


def tree(root):
    out = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        for name in sorted(filenames):
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, root).replace("\\", "/")
            if rel.startswith(".git/") or rel == ".mws-manifest.json":
                continue
            out[rel] = read(full)
    return out


def main(a_root, b_root):
    a, b = tree(a_root), tree(b_root)
    only_a = sorted(set(a) - set(b))
    only_b = sorted(set(b) - set(a))
    diff = sorted(k for k in set(a) & set(b) if a[k] != b[k])
    for k in only_a:
        print("ONLY-1x  %s" % k)
    for k in only_b:
        print("ONLY-2.0 %s" % k)
    for k in diff:
        print("DIFF     %s (%d vs %d bytes)" % (k, len(a[k]), len(b[k])))
        al, bl = a[k].decode("utf-8", "replace").split("\n"), b[k].decode("utf-8", "replace").split("\n")
        for i in range(min(len(al), len(bl))):
            if al[i] != bl[i]:
                print("   L%-4d 1.x: %r" % (i + 1, al[i]))
                print("        2.0: %r" % (bl[i],))
                break
    same = len(set(a) & set(b)) - len(diff)
    print("\nidentical=%d  differing=%d  only-1x=%d  only-2.0=%d"
          % (same, len(diff), len(only_a), len(only_b)))
    return 0 if not (only_a or only_b or diff) else 1


if __name__ == "__main__":
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8",
                                      errors="replace", line_buffering=True)
    except (AttributeError, ValueError):
        pass
    sys.exit(main(sys.argv[1], sys.argv[2]))
