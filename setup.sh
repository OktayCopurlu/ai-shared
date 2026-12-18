#!/bin/zsh
# Bootstrap script for ai-shared symlinks
# Run: ~/.ai-shared/setup.sh

set -e

AI="$HOME/.ai-shared"

echo "Setting up ai-shared symlinks..."

# Create target directories
mkdir -p ~/.github ~/.copilot ~/.codex/skills ~/.config/opencode/commands ~/.config/opencode/references ~/.gemini/config ~/.gemini/antigravity-cli

# Remove legacy Antigravity CLI symlinks replaced by ~/.gemini/config and per-prompt skills
for legacy_agy in \
  "$HOME/.gemini/antigravity-cli/instructions.md" \
  "$HOME/.gemini/antigravity-cli/prompts" \
  "$HOME/.gemini/antigravity-cli/agents" \
  "$HOME/.gemini/antigravity-cli/references" \
  "$HOME/.gemini/antigravity-cli/skills"; do
  if [[ -L "$legacy_agy" && "$(readlink "$legacy_agy")" == "$AI"* ]]; then
    echo "  🧹 Removing legacy Antigravity CLI symlink: $legacy_agy"
    rm "$legacy_agy"
  fi
done
mkdir -p ~/.gemini/antigravity-cli/skills

# Helper: create symlink (safe — only removes existing symlinks, backs up real files)
link() {
  local src="$1" dest="$2"
  if [[ -L "$dest" ]]; then
    rm "$dest"
  elif [[ -e "$dest" ]]; then
    local backup="${dest}.bak.$(date +%s)"
    echo "  ⚠ $dest is not a symlink — backing up to $backup"
    mv "$dest" "$backup"
  fi
  ln -s "$src" "$dest"
  echo "  $dest -> $src"
}

# OpenCode local memory
mkdir -p ~/.config/opencode/plugins
link "$AI/plugins/opencode-memory/index.ts" ~/.config/opencode/plugins/memory.ts

# Global instructions
link "$AI/instructions.md" ~/.github/copilot-instructions.md
link "$AI/instructions.md" ~/.codex/instructions.md
link "$AI/instructions.md" ~/.config/opencode/AGENTS.md
link "$AI/instructions.md" ~/.gemini/config/AGENTS.md

# Directory symlinks
link "$AI/skills"           ~/.copilot/skills
link "$AI/prompts"          "$HOME/Library/Application Support/Code/User/prompts"
link "$AI/prompts"          ~/.codex/prompts
link "$AI/references"       ~/.copilot/references
link "$AI/skills"           ~/.config/opencode/skills
link "$AI/references"       ~/.config/opencode/references
link "$AI/skills"           ~/.gemini/config/skills
link "$AI/references"       ~/.gemini/config/references

if [[ -d "$AI/agents" ]]; then
  link "$AI/agents"         ~/.copilot/agents
  link "$AI/agents"         ~/.gemini/config/agents
  # agents/ not symlinked for OpenCode — incompatible frontmatter format
else
  for stale_agents in "$HOME/.copilot/agents" "$HOME/.gemini/config/agents"; do
    if [[ -L "$stale_agents" && "$(readlink "$stale_agents")" == "$AI/agents" ]]; then
      echo "  🧹 Removing stale agents symlink: $stale_agents"
      rm "$stale_agents"
    fi
  done
fi

# Codex per-skill symlinks (codex needs individual skill links)
# Clean up stale Codex skill symlinks first
for existing in "$HOME"/.codex/skills/*; do
  [[ -L "$existing" ]] || continue
  name=$(basename "$existing")
  if [[ ! -d "$AI/skills/$name" ]]; then
    echo "  🧹 Removing stale Codex symlink: ~/.codex/skills/$name"
    rm "$existing"
  fi
done

for skill in "$AI"/skills/*/; do
  name=$(basename "$skill")
  link "$AI/skills/$name" "$HOME/.codex/skills/$name"
done

# Codex references symlink
link "$AI/references" "$HOME/.codex/references"

# OpenCode per-command symlinks (rename *.prompt.md → *.md so command names are clean)
# Clean up stale OpenCode command symlinks first
for existing in "$HOME"/.config/opencode/commands/*; do
  [[ -L "$existing" ]] || continue
  name=$(basename "$existing" .md)
  if [[ ! -f "$AI/prompts/${name}.prompt.md" ]]; then
    echo "  🧹 Removing stale OpenCode command symlink: ~/.config/opencode/commands/$(basename "$existing")"
    rm "$existing"
  fi
done

for prompt in "$AI"/prompts/*.prompt.md; do
  name=$(basename "$prompt" .prompt.md)
  link "$prompt" "$HOME/.config/opencode/commands/${name}.md"
done

# Antigravity CLI per-prompt skill symlinks (prompts become /<name> slash commands via <name>/SKILL.md)
agy_skip_prompts=(grill-me opencode-monthly-cost-report)

for existing_dir in "$HOME"/.gemini/antigravity-cli/skills/*(N/); do
  name=$(basename "$existing_dir")
  existing_skill="$existing_dir/SKILL.md"
  [[ -L "$existing_skill" && "$(readlink "$existing_skill")" == "$AI/prompts/"* ]] || continue
  if [[ ! -f "$AI/prompts/${name}.prompt.md" ]] || (( ${agy_skip_prompts[(Ie)$name]} )); then
    echo "  🧹 Removing stale Antigravity CLI prompt skill: $existing_dir"
    rm "$existing_skill"
    rmdir "$existing_dir" 2>/dev/null || true
  fi
done

for prompt in "$AI"/prompts/*.prompt.md; do
  name=$(basename "$prompt" .prompt.md)
  if (( ${agy_skip_prompts[(Ie)$name]} )); then
    continue
  fi
  mkdir -p "$HOME/.gemini/antigravity-cli/skills/$name"
  link "$prompt" "$HOME/.gemini/antigravity-cli/skills/$name/SKILL.md"
done

# ─── Self-evolution jobs (launchd plists) ─────────────────────────────
AGENTS_DIR="$HOME/Library/LaunchAgents"
mkdir -p "$AGENTS_DIR"

if [[ -d "$AI/self-evolution/jobs" ]]; then
  echo ""
  echo "Setting up self-evolution jobs..."

  for job_dir in "$AI"/self-evolution/jobs/*/; do
    [[ -d "$job_dir" ]] || continue
    job_name=$(basename "$job_dir")
    job_file="$job_dir/job.json"
    [[ -f "$job_file" ]] || continue

    label=$(jq -r '.label' "$job_file")
    if [[ "$(jq -r 'if has("enabled") then .enabled else true end' "$job_file")" == "false" ]]; then
      launchctl unload "$AGENTS_DIR/${label}.plist" 2>/dev/null || true
      rm -f "$AGENTS_DIR/${label}.plist"
      echo "  Disabled: $job_name"
      continue
    fi

    target_dir=$(jq -r '.target_dir' "$job_file" | sed "s|~|$HOME|")

    echo "  Job: $job_name (label: $label)"
    mkdir -p "$job_dir/logs"

    # Build schedule XML
    schedule_xml=""
    while IFS= read -r entry; do
      hour=$(echo "$entry" | jq -r '.hour')
      minute=$(echo "$entry" | jq -r '.minute')
      weekday=$(echo "$entry" | jq -r '.weekday // empty')

      weekday_xml=""
      if [[ -n "$weekday" ]]; then
        weekday_xml="
            <key>Weekday</key>
            <integer>$weekday</integer>"
      fi

      schedule_xml+="
        <dict>
            <key>Hour</key>
            <integer>$hour</integer>
            <key>Minute</key>
            <integer>$minute</integer>$weekday_xml
        </dict>"
    done < <(jq -c '.schedule[]' "$job_file")

    plist_file="$AGENTS_DIR/${label}.plist"
    cat > "$plist_file" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>$label</string>

    <key>ProgramArguments</key>
    <array>
        <string>/bin/bash</string>
        <string>$AI/self-evolution/runner.sh</string>
        <string>$job_name</string>
    </array>

    <key>StartCalendarInterval</key>
    <array>$schedule_xml
    </array>

    <key>EnvironmentVariables</key>
    <dict>
        <key>HOME</key>
        <string>$HOME</string>
        <key>PATH</key>
        <string>/opt/homebrew/bin:/usr/local/bin:$HOME/.nvm/versions/node/v22.17.0/bin:/usr/bin:/bin:/usr/sbin:/sbin</string>
    </dict>

    <key>StandardOutPath</key>
    <string>${job_dir}logs/launchd-stdout.log</string>

    <key>StandardErrorPath</key>
    <string>${job_dir}logs/launchd-stderr.log</string>

    <key>WorkingDirectory</key>
    <string>$target_dir</string>

    <key>Nice</key>
    <integer>10</integer>
</dict>
</plist>
PLIST

    launchctl unload "$plist_file" 2>/dev/null || true
    launchctl load "$plist_file"
    echo "  Loaded: $label"
  done
fi

echo ""
echo "Done. $(find ~ -maxdepth 4 -type l -exec readlink {} \; 2>/dev/null | grep -c ai-shared) symlinks active."
