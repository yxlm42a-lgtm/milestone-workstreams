#!/usr/bin/env bash
# Manual harness for install.sh. Run from the repo root:  bash tests/install_test.sh
# The target lives OUTSIDE the repo so the "copy into itself" guard is not tripped.
set -u
TARGET="../mws_inst/skills"
rm -rf ../mws_inst
mkdir -p "$TARGET"
fail=0
chk() { if [ "$1" -eq "$2" ]; then echo "  ok ($3)"; else echo "  FAIL expected exit $2 got $1 ($3)"; fail=1; fi; }

echo "--- 1) default install ---"
./install.sh --target "$TARGET"; chk $? 0 "install"
ls -l "$TARGET"

echo "--- 2) repeat install ---"
if [ -L "$TARGET/milestone-workstreams" ]; then
  out=$(./install.sh --target "$TARGET" 2>&1); rc=$?; echo "$out"
  chk "$rc" 0 "repeat symlink is idempotent"
  echo "$out" | grep -q "already installed" || { echo "  FAIL no idempotent message"; fail=1; }
else
  # Copied install: a real directory exists, so a plain re-run must refuse.
  ./install.sh --target "$TARGET" >/dev/null 2>&1; rc=$?
  chk "$rc" 2 "repeat copy refuses without --force"
fi

echo "--- 3) existing plain dir without --force ---"
rm -rf "$TARGET"/*; mkdir -p "$TARGET/milestone-workstreams"
./install.sh --target "$TARGET" --copy; chk $? 2 "refuse without --force"

echo "--- 4) --force creates backup ---"
./install.sh --target "$TARGET" --force --copy; chk $? 0 "force"
ls -1 "$TARGET"
ls -1 "$TARGET" | grep -q "milestone-workstreams.bak." || { echo "  FAIL no backup dir"; fail=1; }

echo "--- 5) --copy install ---"
rm -rf "$TARGET"/*; ./install.sh --target "$TARGET" --copy; chk $? 0 "copy"
[ -f "$TARGET/milestone-workstreams/SKILL.md" ] || { echo "  FAIL SKILL.md missing"; fail=1; }

echo "--- 6) --help ---"
./install.sh --help >/dev/null; chk $? 0 "help"

echo "--- 7) target inside source is rejected ---"
./install.sh --target "./_inside"; chk $? 2 "guard"

rm -rf ../mws_inst ./_inside
echo "RESULT: $([ $fail -eq 0 ] && echo PASS || echo FAIL)"
exit $fail
