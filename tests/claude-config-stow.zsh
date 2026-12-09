#!/usr/bin/env zsh

emulate -LR zsh
setopt errexit nounset pipefail

repo_root="${0:A:h:h}"
test_root="$(mktemp -d /tmp/claude-config-stow-test.XXXXXX)"
trap 'rm -rf "$test_root"' EXIT

fail() {
  print -u2 -- "FAIL: $*"
  exit 1
}

claude_md="$repo_root/claude-config/.claude/CLAUDE.md"
codex_agents="$repo_root/codex-config/.codex/AGENTS.md"

[[ -f "$claude_md" ]] || fail "global CLAUDE.md is missing"
[[ -f "$codex_agents" ]] || fail "codex-config AGENTS.md is missing"

# Claude's global policy is a port of Codex's: every section must stay in step.
codex_headings="$(rg '^##+ ' "$codex_agents")"
claude_headings="$(rg '^##+ ' "$claude_md")"
[[ "$codex_headings" == "$claude_headings" ]] \
  || fail "CLAUDE.md section headings diverge from codex-config AGENTS.md:
$(diff <(print -r -- "$codex_headings") <(print -r -- "$claude_headings") || true)"

# Shared policies are routed, not copied, and must exist in codex-config.
for policy_name in engram-writes github-media architecture bounded-autonomy elixir-phoenix; do
  rg --fixed-strings --quiet "~/.codex/policies/$policy_name.md" "$claude_md" \
    || fail "CLAUDE.md is missing a shared policy route: $policy_name"
  [[ -f "$repo_root/codex-config/.codex/policies/$policy_name.md" ]] \
    || fail "routed policy is missing from codex-config: $policy_name"
done
[[ ! -e "$repo_root/claude-config/.claude/policies" ]] \
  || fail "claude-config must route to codex-config policies instead of copying them"

for required_policy in \
  '$CLAUDE_CODE_SESSION_ID' \
  "Engram runs MCP-only" \
  "Disabled shell" \
  "startup checkout is the only checkout it may" \
  "Ordinary single-task work" \
  "explicit integration owner" \
  "local.ctx-history" \
  '`compaction-context` hook' \
  '`status` (read-only)' \
  '`path` (tied to `PATH`)'
do
  rg --fixed-strings --quiet "$required_policy" "$claude_md" \
    || fail "CLAUDE.md is missing required policy: $required_policy"
done

if rg --fixed-strings --quiet "mem_current_project" "$claude_md"; then
  fail "ordinary global policy must not require mem_current_project"
fi

# Stow alongside existing runtime state without replacing ~/.claude.
mkdir -p "$test_root/.claude/skills"
print -r -- "sentinel runtime state" >"$test_root/.claude/settings.json"
ln -s ../../.agents/skills/third-party "$test_root/.claude/skills/third-party"

stow --no-folding \
  --dir "$repo_root" \
  --target "$test_root" \
  claude-config

[[ -d "$test_root/.claude" && ! -L "$test_root/.claude" ]] \
  || fail ".claude must remain a real directory"
[[ -d "$test_root/.claude/skills" && ! -L "$test_root/.claude/skills" ]] \
  || fail ".claude/skills must remain a real directory"

claude_link="$test_root/.claude/CLAUDE.md"
[[ -L "$claude_link" && "${claude_link:A}" == "$claude_md" ]] \
  || fail "CLAUDE.md must resolve to the claude-config package"

for skill_name in orchestrating-parallel-worktrees maestro-mobile-testing; do
  skill_link="$test_root/.claude/skills/$skill_name"
  skill_source="$repo_root/codex-config/.codex/skills/$skill_name"
  [[ -L "$skill_link" ]] || fail "$skill_name must be a symlink"
  [[ "${skill_link:A}" == "$skill_source" ]] \
    || fail "$skill_name must resolve to the codex-config skill"
  [[ -f "$skill_link/SKILL.md" ]] || fail "$skill_name SKILL.md is unreachable"
done

[[ "$(<"$test_root/.claude/settings.json")" == "sentinel runtime state" ]] \
  || fail "existing Claude runtime state changed"
[[ "$(readlink "$test_root/.claude/skills/third-party")" == "../../.agents/skills/third-party" ]] \
  || fail "unmanaged skill links must be left alone"

apply_recipe="$(make -s -n -C "$repo_root" stow-apply)"
[[ "$apply_recipe" == *'stow --no-folding -v codex-config claude-config'* ]] \
  || fail "claude-config must use the state-adjacent no-folding Stow command after codex-config"
[[ "$(make -s -C "$repo_root" stow-list)" == *$'\nclaude-config'* ]] \
  || fail "claude-config must appear in the default Stow package list"

print -- "PASS: Claude global policy Stow package"
