# Selective maintenance on 21 December 2026

## Activated

- Updated the six shared HyperFrames skills from v0.9.104 to [v0.10.58](https://github.com/heygen-com/hyperframes/releases/tag/v0.10.58), commit `1d6a8392ec771cc74550b8f9c9b1359dc66b277e`. All six upstream directory hashes matched the release. Claude uses relative links to the shared copies. Codex disables the older `hyperframes`, `hyperframes-cli`, `hyperframes-registry` and `media-use` entry points. Keep their files because legacy workflows such as `general-video` reference sibling scripts and guides.
- Updated Vercel composition patterns from the October pin to `18e8440f8e9eebe072fe1617bf19af957e942a97`. The expanded rules moved from AGENTS.md to REFERENCE.md. The rules directory was unchanged.
- Updated find-skills to `fbf1a44bbc4ba991ba6efdba08580f82dbbb8c75`. [This patch](find-skills.patch) replaces only the find-skills portion of the December 10 patch. It retains the local quality and authorization checks.
- Reviewed Matt Pocock’s skills at `6634aff3416b6cd9cc6ac825ab68349096ff35eb`. [The local patch](personal-review.patch) applies to the pre-maintenance personal copies of grill-me and improve-codebase-architecture. It adds dependency-aware questioning, scope selection, change-history evidence and decision criteria. It retains one question at a time, existing glossary paths and local delegation rules. The two new helper skills were inspected only. The lock file retains the original upstream bases for these adaptations.
- Repaired the repository Claude grill-me link for the documented `~/dotfiles` layout. The link shares the user installation at `~/.agents/skills/grill-me`. The obsolete project lock entry for an absent project installation was retired. A checkout elsewhere may need a different relative link.

The global lock changed only for find-skills and the six HyperFrames folders. The other selected agents and the three Claude skill overrides were preserved. The paired manual review skills remain local.

## Evidence and scope

- Verified the private snapshot before activation. Compared the staged file trees with the activated folders and replayed both patches in temporary copies. All three patched entry points matched.
- All 53 HyperFrames launcher tests passed with a temporary home. No paid generation, rendering or usage beacon was invoked.
- Codex reported zero discovery errors, with one enabled entry for each of the ten updates. Claude reported exactly one of each of the nine intended commands. Both reported the two manual review skills. Both Stow checks and eight audit tests passed.
- The EGM manager refreshed its catalog to `3eeb6e990fce6b160e68811fb7534247c6a26a80` and returned `up_to_date` for 0.2.0. The installed plugin remains at `449cda076143fca87b6696bab59ca2c65d9f309a`. The newer source includes unpublished skill changes. Wait for a versioned manager update. Render remains at the official marketplace pin.
- [Superpowers upgrade handoff](superpowers-handoff.md) covers the separate maintained checkout and the proposed 7.1.0 upgrade.

## Recovery

The private snapshot is under `~/.local/state/skill-cleanup/20261221-0735-63rCOFRH/`. It includes verified pre-update copies, a hash manifest, original skill directories under `retired/`, and the exact appended Codex settings in `codex-suffix.txt`. Keep the snapshot private. It is outside Git.

For an approved rollback, compare the current files against [the inventory](../inventory.json) and save any intervening edits first. Restore only affected folders from `retired/`, replacing the six new Claude links with the corresponding original directories. Restore the seven changed lock entries from the saved lock. Remove only the matching settings suffix after checking for subsequent edits. Use the plugin manager for plugin recovery. Recheck discovery and reconcile the baseline after a rollback.
