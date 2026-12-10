# Selective skill update, 2026-12-10

`npx skills update -g -y` replaces every installed skill with its upstream copy,
discarding local edits, and links each updated skill into every agent in the
lock file's `lastSelectedAgents` (which includes `claude-code`). A full update
was run, reverted from a snapshot, and redone selectively.

## Taken from upstream, with local fixes reapplied

`accessibility`, `core-web-vitals`, `find-skills`, `ios-design-guidelines`,
`performance`, `seo` and `web-quality-audit` now run upstream at the lock
file's recorded commit,
plus [personal-skills.patch](personal-skills.patch) (apply with `patch -p1` in
`~/.agents/skills`). `mom-test` runs upstream unchanged.

Upstream had already removed the TTI metric (`performance`) and the invented
ranking weights (`seo`), so those hunks of the
[2026-09-06 patch](../2026-09-06/personal-skills-applied.patch) were dropped.
Upstream still calls 18px "large text"; the patch keeps the 18pt (24px)
correction. `ios-design-guidelines/references/swiftui-patterns.md` is local
only (consolidated from `mobile-ios-design`).

`web-quality-audit` takes upstream v2 (evidence-led workflow, DevTools MCP
routing, read-only `analyze.sh`) with three local changes: its security
bullets and reference link point at the local
`references/browser-security.md` instead of `best-practices` (consolidated
2026-09-06); touch targets use the WCAG 2.2 AA 24×24 CSS px minimum, matching
`accessibility`; the weekly/monthly checklist is removed.

## Kept local, not updated

- `postiz`: keeps the MCP-first rewrite. Upstream is a 913-line CLI-first guide
  that skills.sh audits flagged as critical risk (Snyk, Socket).
- `grill-me`, `grill-with-docs`, `improve-codebase-architecture`: upstream now
  delegates to new `grilling` and `domain-modeling` skills, which are not
  installed. Adopting it means installing those and moving the
  `.Codex-context.md` glossary rule into `domain-modeling`.
  `improve-codebase-architecture` also carries 2026-12-10 prompt-audit edits.

## Updating later

Update named skills only (`npx skills update -g -y <skill>...`), reapply the
patch above, then remove any links the update adds under `~/.claude/skills`
(`grill-with-docs`, `best-practices`, `mobile-ios-design` and standalone
`using-superpowers` stay unlinked). Snapshot `~/.agents/skills` and
`~/.agents/.skill-lock.json` first.
