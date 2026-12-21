# Superpowers 7.1.0 upgrade handoff

## Start here

Start the writer in `~/Desktop/lab/superpowers` with that checkout's instructions. The dotfiles session was permitted to inspect this repository only. Reconcile ownership, checkout, clean state, branch and current stable release before editing. See the fork's `notes/main--2026-11-11.md` for the prior activation and verification.

On 21 December the maintained fork's main was `ad977adb7ca6f6a69fe84db04cc20be9d2028a6d`. Both active plugin skill trees matched the fork at 7.0.2. Upstream [v7.1.0](https://github.com/obra/superpowers/releases/tag/v7.1.0) was `522986dabe61efd8bee711a6ffe30df679cf6195`. The previous vendor base was `22f0b463e7a5e579904dd6211a520321035526f7`. No merge, fork edit, commit, publication or cache replacement was performed.

## Integration risks

The [vendor comparison](https://github.com/obra/superpowers/compare/v7.0.2...v7.1.0) listed 96 changed files. Nine overlap the fork. Three-way file previews used the fork, old vendor base and verified new vendor blobs with stdout-only `git merge-file -p`.

| File | Conflicting sections | Review focus |
|---|---:|---|
| skills/brainstorming/SKILL.md | 3 | Apply the shorter path for small changes while preserving existing approvals, Design Lock prerequisites and final human visual acceptance. |
| skills/finishing-a-development-branch/SKILL.md | 2 | Keep worktree ownership, dirty-state protection and separate delivery authorization. |
| skills/using-superpowers/references/codex-tools.md | 1 | Preserve available tool mappings and current execution defaults. |

Six overlapping files merged cleanly in the text preview. Review release notes, the visual companion, executing-plans, subagent-driven-development, using-git-worktrees and writing-plans for semantic conflicts. Check the upstream branch-creation behavior against startup-checkout rules. Preserve the fork’s Chrome handoff and separate visual artifact references. A text preview cannot establish a clean repository merge or successful runtime behavior.

## Verification and activation

Follow the fork's stable integration process with the required authorization for merging. Reuse its Design Lock cases, small-change and approval scenarios, skill size/layout, hook, helper, companion, plugin packaging and marketplace checks. Confirm both host manifests and actual skill discovery after approved activation. Keep the local marketplace pointing to the maintained fork. Record the resulting source and cache fingerprints in the dotfiles inventory through its owner.
