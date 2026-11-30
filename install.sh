#!/usr/bin/env bash
# install.sh — install milestone-workstreams into a skills directory (v2.0.0)
# Default: symlink (falls back to copy when the OS forbids symlinks).
# --copy: copy.  --force: back up an existing dir, then replace.
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
TARGET="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
MODE="link"
FORCE=0

usage() {
  cat <<EOF
Usage: ./install.sh [--target DIR] [--copy] [--force]

  --target DIR   install into DIR (default: \${CLAUDE_SKILLS_DIR:-\$HOME/.claude/skills})
  --copy         copy files instead of creating a symlink
  --force        replace an existing skill dir (backed up next to the target)
  -h, --help     show this help
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --target)   TARGET="${2:-}"; shift 2 ;;
    --target=*) TARGET="${1#*=}"; shift ;;
    --copy)     MODE="copy"; shift ;;
    --force)    FORCE=1; shift ;;
    -h|--help)  usage; exit 0 ;;
    *) echo "ERROR: unknown argument: $1" >&2; usage >&2; exit 2 ;;
  esac
done

fail() { echo "ERROR: $*" >&2; exit 2; }

# --- pre-flight checks -------------------------------------------------------
command -v python3 >/dev/null 2>&1 || fail "python3 not found in PATH"
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' \
  || fail "Python 3.8+ required"

[ -f "$SRC/SKILL.md" ] || fail "SKILL.md not found in $SRC"

# Validate frontmatter and take the skill name from it (not from the folder).
NAME="$(python3 - "$SRC/SKILL.md" <<'PY'
import io, re, sys
text = io.open(sys.argv[1], "r", encoding="utf-8").read()
m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
if not m:
    sys.exit(1)
fm = m.group(1)
name = re.search(r"^name:\s*(\S+)\s*$", fm, re.M)
desc = re.search(r"^description:\s*(.+)$", fm, re.M)
if not (name and desc and desc.group(1).strip(" \t\"'")):
    sys.exit(1)
print(name.group(1))
PY
)" || fail "invalid SKILL.md frontmatter (name/description)"

[ -n "$NAME" ] || fail "empty skill name in SKILL.md"
[ -n "$TARGET" ] || fail "empty --target"

# --- path guards -------------------------------------------------------------
ABS_SRC="$(cd "$SRC" && pwd -P)"
mkdir -p "$TARGET"
ABS_TARGET="$(cd "$TARGET" && pwd -P)"
case "$ABS_TARGET/" in
  "$ABS_SRC"/*) fail "target is inside the skill source ($ABS_SRC); choose another --target" ;;
esac

DEST="$ABS_TARGET/$NAME"

# --- idempotent re-install ---------------------------------------------------
if [ -L "$DEST" ]; then
  CUR="$(readlink "$DEST")"
  if [ "$CUR" = "$ABS_SRC" ]; then
    echo "already installed (symlink -> $ABS_SRC); nothing to do"
    exit 0
  fi
fi

if [ -e "$DEST" ]; then
  if [ "$FORCE" -ne 1 ]; then
    fail "$DEST already exists; use --force to replace (a backup will be kept)"
  fi
  BACKUP="$DEST.bak.$(date +%Y%m%d-%H%M%S)"
  mv "$DEST" "$BACKUP"
  echo "backed up: $BACKUP"
fi

# --- install -----------------------------------------------------------------
copy_in() {
  cp -R "$ABS_SRC/." "$DEST/"
  rm -rf "$DEST/.git"
}

if [ "$MODE" = "copy" ]; then
  copy_in
  echo "installed (copy): $DEST"
elif ln -s "$ABS_SRC" "$DEST" 2>/dev/null; then
  echo "installed (symlink): $DEST -> $ABS_SRC"
else
  echo "WARN: this system does not allow symlinks here; falling back to copy"
  copy_in
  echo "installed (copy): $DEST"
fi

echo "reopen DSH (or refresh the skill directory) to pick up $NAME"
