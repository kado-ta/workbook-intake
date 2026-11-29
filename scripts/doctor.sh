#!/bin/bash
# Checks the requirements of the workbook-intake plugin and prints one line per item:
#   ok <item>  or  missing <item>
# Exit code 1 if anything is missing. Runs only when the analyze skill starts it.

missing=0

report() {
  # $1 = item, $2 = 0 when satisfied
  if [ "$2" -eq 0 ]; then
    echo "ok $1"
  else
    echo "missing $1"
    missing=1
  fi
}

# Same rule as intake_dir() in hooks/intake_common.py: env value if set and non-empty,
# else ~/workbook-intake; a leading "~" is expanded; trailing slashes are dropped.
intake="${WORKBOOK_INTAKE_DIR:-$HOME/workbook-intake}"
case "$intake" in
  \~) intake="$HOME" ;;
  \~/*) intake="$HOME/${intake#??}" ;;
esac
while [ "${#intake}" -gt 1 ] && [ "${intake%/}" != "$intake" ]; do
  intake="${intake%/}"
done

if [ "$(uname -s)" = "Darwin" ]; then report macos 0; else report macos 1; fi

if command -v uvx >/dev/null 2>&1; then report uvx 0; else report uvx 1; fi

clt="$(/usr/bin/xcode-select -p 2>/dev/null)"
# The hooks run this python3, so it and its installation must belong to root.
if [ -n "$clt" ] && [ -x "$clt/usr/bin/python3" ] \
    && "$clt/usr/bin/python3" -I -c 'import os,sys; sys.exit(os.stat(os.path.realpath(sys.base_prefix)).st_uid != 0)' >/dev/null 2>&1; then
  report python3 0
else
  report python3 1
fi

if [ -x /usr/bin/sandbox-exec ]; then report sandbox_exec 0; else report sandbox_exec 1; fi

# Same rule as the folder check in resolve_in_intake() in hooks/intake_common.py, which makes
# the hooks refuse every file with intake_dir_invalid. One difference: Python expands
# "~user/...", this script does not, so such a value stops here as not absolute.
# realpath is called by its full path, like ls below: one found first on PATH could answer
# differently, and the folder line at the end uses this value too.
real_intake="$(/bin/realpath "$intake" 2>/dev/null)"
case "$intake" in
  *:*) report intake_dir_valid 1 ;;  # xlide splits --root on ":"
  /*)
    if [ "$intake" != "/" ] && [ ! -L "$intake" ] && [ -d "$intake" ] \
        && [ -n "$real_intake" ] && [ "$real_intake" != "/" ]; then
      report intake_dir_valid 0
    else
      report intake_dir_valid 1
    fi
    ;;
  *) report intake_dir_valid 1 ;;
esac

# Bash runs inside a Seatbelt sandbox only if sandbox-exec cannot apply another profile:
# Seatbelt does not nest, and sandbox_apply then fails with exactly this line. Any Seatbelt
# sandbox passes, not only Claude Code's.
if sb_err="$(LC_ALL=C /usr/bin/sandbox-exec -p '(version 1)(allow default)' /usr/bin/true 2>&1 >/dev/null)"; then
  sandboxed=1
elif [ "$sb_err" = "sandbox-exec: sandbox_apply: Operation not permitted" ]; then
  sandboxed=0
else
  sandboxed=1
fi
if [ "$sandboxed" -eq 0 ]; then report bash_sandboxed 0; else report bash_sandboxed 1; fi

# Under the required settings the sandbox refuses Bash's read of the intake folder with
# "Operation not permitted". Only the whole line "ls: <path>: Operation not permitted" counts:
# ls prints the path, so a substring match would accept a folder whose name has the phrase.
# Listing it, or failing for another reason (mode bits, a missing folder), means the sandbox
# is not what stops Bash. The hooks outside the sandbox check that
# the folder exists. The line is the one the BSD ls of macOS prints, so /bin/ls is called by
# its full path: an ls found first on PATH (GNU coreutils, say) words it differently, and
# could print the line without the sandbox refusing anything.
# macOS privacy protection (the Documents folder and the like) refuses a listing with the same
# line, so the line counts only when Bash runs in a sandbox. Inside one, a folder that privacy
# protection guards still passes without a denyRead rule; README says so.
if [ "$sandboxed" -ne 0 ]; then
  report intake_dir_protected 1
elif ls_err="$(LC_ALL=C /bin/ls -A "$intake" 2>&1 >/dev/null)"; then
  report intake_dir_protected 1
elif [ "$ls_err" = "ls: $intake: Operation not permitted" ]; then
  report intake_dir_protected 0
else
  report intake_dir_protected 1
fi

# The real path of the intake folder, for the skill to build file paths from. Only
# metadata is needed, so this works under the recommended sandbox settings.
if [ -d "$intake" ] && [ -n "$real_intake" ]; then
  echo "folder $real_intake"
fi

if [ "$missing" -ne 0 ]; then
  echo "See README: Requirements"
  exit 1
fi
exit 0
