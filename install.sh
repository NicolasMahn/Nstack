#!/bin/sh
# Links this repo into the places Claude Code, Codex and Antigravity look, so
# all three read the same files. Safe to run again: existing links are
# refreshed, and a real file in the way is kept as <name>.bak-<date> rather
# than overwritten.
set -eu

repo=$(cd "$(dirname "$0")" && pwd)

link() {
  target=$1 path=$2
  mkdir -p "$(dirname "$path")"
  if [ -e "$path" ] && [ ! -L "$path" ]; then
    mv "$path" "$path.bak-$(date +%F)"
    echo "kept old $path as $path.bak-$(date +%F)"
  fi
  ln -sfn "$target" "$path"
}

link "$repo/AGENTS.md" "$HOME/.claude/CLAUDE.md"
link "$repo/AGENTS.md" "$HOME/.codex/AGENTS.md"
# Antigravity and T3 Code's Antigravity bridge both read ~/.gemini/GEMINI.md.
link "$repo/AGENTS.md" "$HOME/.gemini/GEMINI.md"

for skill in "$repo"/skills/*/; do
  name=$(basename "$skill")
  link "$repo/skills/$name" "$HOME/.claude/skills/$name"
  # Codex and Cursor both read ~/.agents/skills.
  link "$repo/skills/$name" "$HOME/.agents/skills/$name"
  # Antigravity App, CLI, IDE and ACP share ~/.gemini/config/skills.
  link "$repo/skills/$name" "$HOME/.gemini/config/skills/$name"
done

# A skill deleted from this repo leaves a dead link behind. Remove only links
# that point into this repo, so skills installed from elsewhere stay untouched.
for path in "$HOME"/.claude/skills/* "$HOME"/.agents/skills/* "$HOME"/.gemini/config/skills/*; do
  if [ -L "$path" ] && [ ! -e "$path" ]; then
    case $(readlink "$path") in
      "$repo"/skills/*) rm "$path"; echo "removed dead link $path" ;;
    esac
  fi
done

# The repo is public. Its pre-commit hook keeps private values out of commits.
git -C "$repo" config core.hooksPath hooks

for tool in "$repo"/bin/*; do
  link "$tool" "$HOME/.local/bin/$(basename "$tool")"
done

# Agent shells do not load the Android SDK's PATH, and a missing `adb` looked
# like a missing phone, so sessions started emulators instead.
if [ -x "$HOME/Android/Sdk/platform-tools/adb" ]; then
  link "$HOME/Android/Sdk/platform-tools/adb" "$HOME/.local/bin/adb"
fi

# Rules in system/ need root, so they are only checked here.
for rule in "$repo"/system/*.rules; do
  installed=/etc/udev/rules.d/$(basename "$rule")
  if ! cmp -s "$rule" "$installed"; then
    echo "not installed: sudo install -m644 $rule $installed, then restart"
  fi
done

# User services run tools from bin/, so they come after the tools.
for unit in "$repo"/systemd/*.service; do
  link "$unit" "$HOME/.config/systemd/user/$(basename "$unit")"
done
systemctl --user daemon-reload
for unit in "$repo"/systemd/*.service; do
  systemctl --user enable --now "$(basename "$unit")"
done
