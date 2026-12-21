# dotfiles | dot-dot-dot

![](./shellshot.png)

Personal macOS dotfiles managed with GNU Stow and Homebrew. Most configs live in self-contained package directories so you can link only the pieces you actively use.

## Setup

1. Clone the repo to `~/dotfiles`.
2. Optionally run [`bootstrap.sh`](./bootstrap.sh) to create an SSH key and install Homebrew.
3. Install packages from [`homebrew/Brewfile`](./homebrew/Brewfile):

   ```sh
   brew bundle --file="$HOME/dotfiles/homebrew/Brewfile"
   ```

4. Preview the default Stow allow-list:

   ```sh
   cd ~/dotfiles
   make stow-preview
   ```

5. Apply those links when the preview looks correct:

   ```sh
   make stow-apply
   ```

If you want tighter control than the default allow-list in [`Makefile`](./Makefile), use Stow directly:

```sh
cd ~/dotfiles
stow -nv zsh git tmux nvim ghostty rex starship ssh ripgrep gdircolors
stow --no-folding -nv codex-config claude-config
stow -v zsh git tmux nvim ghostty rex starship ssh ripgrep gdircolors
stow --no-folding -v codex-config claude-config
```

Use `make stow-list` to inspect the current default package set.

## Package map

### Core packages

| Package | Target | Notes |
| --- | --- | --- |
| `zsh/` | `~/.zshrc`, `~/.zprofile`, `~/.zshenv`, helpers | Primary shell setup |
| `bash/` | `~/.bashrc`, `~/.bash_profile`, helpers | Secondary shell config |
| `git/` | `~/.gitconfig`, `~/.gitignore_global`, `~/.config/git/` | Git defaults and scripts |
| `ssh/` | `~/.ssh/config` | SSH host aliases and options |
| `tmux/` | `~/.tmux.conf`, `~/.tmux/` | Tmux config and plugins |
| `nvim/` | `~/.config/nvim/` | Neovim configuration |
| `ghostty/` | `~/.config/ghostty/config` | Primary terminal config |
| `rex/` | `~/.config/rex/init.lua` | Tmux-style keybindings for Rex |
| `starship/` | `~/.config/starship.toml` | Cross-shell prompt |
| `ripgrep/` | `~/.ripgreprc` | Shared ripgrep defaults |
| `gdircolors/` | `~/.dir_colors` | Shared directory color theme for shell tools |
| `asdf/` | `~/.asdfrc`, `~/.tool-versions` | Runtime version management |
| `bat/` | `~/.config/bat/` | `bat` theme/config |
| `codex-config/` | `~/.codex/AGENTS.md`, `~/.codex/policies/`, `~/.codex/parallel-work.config.toml`, `~/.codex/skills/orchestrating-parallel-worktrees/`, `~/.codex/hooks/compaction-context` | Global and progressive Codex policy plus the opt-in parallel-work profile, local orchestration skill, and the compaction hook shared with Claude Code; private runtime state remains local |
| `claude-config/` | `~/.claude/CLAUDE.md`, `~/.claude/skills/orchestrating-parallel-worktrees`, `~/.claude/skills/maestro-mobile-testing` | Claude Code port of the global Codex policy, routed to the shared `~/.codex/policies/`; requires `codex-config`; private runtime state remains local |
| `homebrew/` | Brew bundle files | Package bootstrap via Brewfile |

The installer manages the `~/.local/bin/ctx` binary and bundled agent skills.
Ctx v1 requires `~/.ctx/config.toml` to remain an owner-private regular file,
so neither its config nor its private mutable indexes are managed through Stow.
Tracked shell policy keeps automatic upgrades opt-in and semantic search off;
automatic lexical indexing remains ctx's default. Activate the optional
`opencode` package with `stow --no-folding opencode` so its skills root remains
a real local directory where ctx can safely manage its own bundled skill.

This machine's [macOS background indexing setup](docs/ctx-background-indexing.md)
uses one user LaunchAgent introduced for ctx 1.4.1's cold-start file limit and
retained through the signed 2.3.0 upgrade.
That runbook owns service restart, signed-update handoff, and freshness checks.

The `codex-config` package follows the same state-adjacent pattern. `~/.codex`
must remain a real local directory because it contains private, mutable runtime
state. Stowing `codex-config` with `--no-folding` links tracked policy, profile,
and skill files without replacing or folding the real runtime directory. The
parallel profile remains inactive unless Codex is launched with
`-p parallel-work`.

The `claude-config` package applies the same pattern to `~/.claude`, which
holds Claude Code's private runtime state, settings, and transcripts. Its
`CLAUDE.md` ports the global Codex policy section for section and routes to the
shared `~/.codex/policies/` files rather than copying them, so stow it with
`codex-config`. `tests/claude-config-stow.zsh` fails when the two policies'
section headings diverge. The package also links the two dotfiles-owned skills
from `codex-config`. Skills installed under `~/.agents/skills` from other
sources stay local links, as they are for Codex. `~/.claude/settings.json` and
`~/.claude.json` stay untracked because Claude Code rewrites them. As in
Codex, Engram runs MCP-only there: keep the user-scope `engram` MCP server
enabled and the `engram@engram` plugin disabled
(`claude plugin disable engram@engram --scope user`).

### Compaction recovery

Agents lose track of in-flight work when a compaction summary drops it. The
stdlib-only `~/.codex/hooks/compaction-context` hook (tests:
`tests/test_compaction_context.py`) re-grounds both agents from verbatim
sources instead of the summary:

- `post-compact` reads the hook input's `transcript_path` and prints the user's
  last five typed requests verbatim, with injected instructions, tool output,
  and command wrappers removed. It also prints the working directory's live Git
  state, and states that these outrank the summary. It always exits 0.
- `pre-compact` prints a checklist of what a summary must preserve. Claude Code
  uses `PreCompact` stdout as summary instructions.

Observed Codex compactions on this machine are remote: `compacted` rollout
records carry an empty message and an opaque `replacement_history`, and Codex
0.174 has remote compaction v2 paths. A local compact-prompt override is not
expected to steer that summary, so the memory-policy script still removes
`experimental_compact_prompt_file` and Codex relies on the post-compaction
replay. ctx is not used for this recovery: indexing lags by minutes, and forked
Claude sessions were not indexed.

Hook registration lives in untracked runtime configuration. In
`~/.claude/settings.json`:

```json
"hooks": {
  "PreCompact": [{"hooks": [{"type": "command", "command": "~/.codex/hooks/compaction-context pre-compact", "timeout": 10}]}],
  "SessionStart": [{"matcher": "compact", "hooks": [{"type": "command", "command": "~/.codex/hooks/compaction-context post-compact", "timeout": 10}]}]
}
```

In `~/.codex/hooks.json`, add a `SessionStart` entry with `"matcher": "compact"`
running the hook by absolute path with `post-compact`, then trust it when Codex
asks.

For ordinary isolated task work, create the worktree before starting Codex, then
make that worktree the session's startup checkout:

```sh
git worktree add /path/to/repository/.worktrees/task-slug -b task-branch main
cd /path/to/repository/.worktrees/task-slug
codex -p parallel-work
```

That sole owner does not need a session descriptor, claim, or per-task memory
project. The task profile inherits model and reasoning settings from the base
Codex configuration, preserves its tracked service-tier override, disables the
Engram shell plugin and its bulk hooks, and keeps the Engram MCP
server available for ADR-centric decision memory. Codex transcript/resume, live
Git, and committed task-local plans or notes carry the working context and
remain authoritative for the current task.

Use the orchestration helper only when two or more writer sessions will work in
parallel, or when an existing `.superpowers/parallel/session.conf` already
selects the protocol. The coordinator names file ownership, dependencies, the
integration owner, and reconciliation order before preparing and launching each
writer:

```sh
session_helper="${CODEX_HOME:-$HOME/.codex}/skills/orchestrating-parallel-worktrees/scripts/worktree-session"
task_root="/path/to/repository/.worktrees/task-slug"

"$session_helper" guard
CODEX_THREAD_ID="coordinator-thread" "$session_helper" prepare \
  --worktree "$task_root" \
  --task-id "TASK-123" \
  --task-slug "task-slug" \
  --plan "docs/plans/task-plan.md" \
  --base-ref "main" \
  --base-sha "0123456789abcdef0123456789abcdef01234567" \
  --target-branch "main" \
  --integration-owner "integration-coordinator"
"$session_helper" launch --worktree "$task_root"
```

From a repository's primary checkout, `guard` reports `COORDINATOR_ONLY`.
That state permits only explicit coordination and the narrow creation of an
approved plan and descriptor in a new, unclaimed linked worktree. It never
permits implementation in another checkout through `workdir`, `git -C`, or
absolute paths. Prepared workers run `guard` and `claim` before writing and
repeat both plus live-state reconciliation after compaction or resume.

New descriptors use schema v2 and contain no memory fields. Existing schema-v1
descriptors remain readable through their current lifecycle so prepared work is
not stranded, but launch and resume do not inject their legacy Engram values.
The deprecated `verify --memory-project` command exists only for schema-v1
compatibility; schema v2 rejects it with migration guidance.

Task-project injection was not a complete session-isolation boundary: explicit
session and project parameters provide attribution, not ownership, topic
isolation, or a security boundary. Engram remains supplementary ADR/decision
memory, while ctx supplies original discussions, commands, rejected approaches,
and source-session provenance. MCP initialization may advertise proactive saves
and summaries even with shell-plugin hooks disabled; use the explicit
session/project protocol in [the memory policy](docs/codex-memory-policy.md)
rather than describing MCP as manual-only or instruction-free. Preserve existing
history, and do not delete or blindly merge it.

Stow activation and provider-backed canary execution remain separate approval
gates; installing these tracked files does not prove live multi-worker behavior.

GSD is retired from this machine's Codex agent and hook discovery. Shared GSD
skills remain disabled in Codex and available to other installations. Superpowers
and Visual Companion/Design Lock remain the normal design workflow; see the
[cleanup and restore record](docs/skill-maintenance/2026-09-10/README.md).

See [skill maintenance](docs/skill-maintenance/README.md) for the reviewed
Codex and Claude Code inventory, local audit, update channels and recovery.

Architecture work uses `codebase-design`, `improve-codebase-architecture`, and
`vercel-composition-patterns` selectively through the global
[architecture policy](codex-config/.codex/policies/architecture.md).
The global dependency-cruiser CLI supports bounded JS/TS import analysis;
repository CI still needs repository-owned rules and a pinned development
dependency. See the [installation and verification record](docs/skill-maintenance/2026-10-31/README.md).

[`scripts/codex-memory-policy.py`](scripts/codex-memory-policy.py) remains an
on-demand repair utility for four Engram settings. It is not a startup step or a
parallel-work prerequisite. Ordinary profile and Stow checks do not run repairs;
the [dedicated maintenance suite](docs/codex-memory-policy.md) covers that workflow.

### Optional or machine-specific packages

These packages are kept in the repo for selective use and are not part of the default `make stow-*` allow-list:

`maestro/` provides the pinned mobile UI test CLI in `~/.local/bin`. Use
`make maestro-install`, `make maestro-preview`, `make maestro-activate`, then
`make maestro-doctor`. Its release pin, checksum, setup/check commands, and Codex
guidance are version-controlled; binaries, credentials, and runtime state are
not. See [shared Maestro setup](docs/maestro.md). App-specific flows and simulator
ownership remain project-owned; this setup does not create regression coverage.

`alacritty/`, `cursor/`, `fastfetch/`, `iterm2/`, `opencode/`, `wezterm/`, `wtf/`

## Tooling

The [Brewfile](./homebrew/Brewfile) lists the tools and apps to install on a
fresh Mac. Homebrew resolves their dependencies. Review any proposed removals
before running `brew bundle cleanup` because optional tools may be installed separately.

- **Shell and prompt** — `bash`, `starship`, `asdf`, `direnv`, `coreutils`, `zsh-autosuggestions`
- **Terminal and editor** — `tmux`, `neovim`, `ghostty`
- **Search and navigation** — `ripgrep`, `fd`, `fzf`, `zoxide`, `bat`, `eza`
- **Git and development** — `git`, `gh`, `git-delta`, `lazygit`, `pre-commit`

### Zsh and Rex

Open a new interactive Zsh shell and type the start of a previous command.
Press Right Arrow or Ctrl-E at the end of the line to accept the suggestion
without running it.

The Brewfile installs JetBrains Mono Nerd Font. In Rex settings, select
**JetBrainsMono Nerd Font** at **14 pt**. Rex saves this preference locally.
Stow links the [Rex keybindings](./rex/.config/rex/init.lua).

### Linters

Use project dependencies or Neovim's Mason for linters. The
[`make test-maestro` target](./Makefile) looks for ShellCheck on `PATH` first,
then in Mason's `bin` directory. If needed, run `:MasonInstall shellcheck`
in Neovim before running the tests.
