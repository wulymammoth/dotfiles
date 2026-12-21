import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from audit_skills import audit, digest


class SkillAuditTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.src = self.home / ".agents/skills/example"
        self.src.mkdir(parents=True)
        (self.src / "SKILL.md").write_text("---\nname: example\n---\n")
        self.link = self.home / ".claude/skills/example"
        self.link.parent.mkdir(parents=True)
        self.link.symlink_to(self.src)
        self.repo = self.home / "dotfiles"
        self.repo.mkdir()
        self.expected = {"skills": {"example": {"copies": {"agents": digest(self.src),
                                                              "claude": "link:agents"}}}}

    def check(self, disabled=(), off=()):
        return audit(self.home, self.repo, self.expected, set(disabled), set(off), {})

    def test_link_and_nested_reference_change(self):
        self.assertEqual(self.check(), [])
        (self.src / "guide.md").write_text("edit")
        self.assertIn("changed", str(self.check()))

    def test_broken_and_redirected_link(self):
        self.link.unlink()
        self.link.symlink_to(self.home / "missing")
        self.assertIn("broken", str(self.check()))
        self.link.unlink()
        self.link.symlink_to(self.repo)
        self.assertIn("link", str(self.check()))

    def test_duplicate_and_legacy_exclusion(self):
        copy = self.home / ".codex/skills/other/SKILL.md"
        copy.parent.mkdir(parents=True)
        copy.write_bytes((self.src / "SKILL.md").read_bytes())
        self.assertIn("duplicate", str(self.check()))
        self.assertEqual(self.check([copy]), [])
        self.assertIn("disabled", str(self.check([self.src / "SKILL.md", copy])))

    def test_inventory_tracks_claude_override(self):
        self.assertIn("disabled", str(self.check(off=["example"])))
        self.expected["skills"]["example"]["claude_off"] = True
        self.assertEqual(self.check(off=["example"]), [])

    def test_release_pin_drift_with_unchanged_content(self):
        self.expected["skills"]["example"].update(lock_tree="same", release="v2")
        lock = {"example": {"skillFolderHash": "same", "ref": "v1"}}
        issues = audit(self.home, self.repo, self.expected, set(), set(), lock)
        self.assertIn("lock", str(issues))

    def test_classifier_uses_enabled_plugin_and_reviewed_version(self):
        import audit_skills
        managed = {"tool": {"marketplace": "m", "agents": ["claude"],
                            "version": "1", "revision": "abc"}}
        installed = {"tool@m": [{"version": "1", "gitCommitSha": "abc"}]}
        settings = {"enabledPlugins": {"tool@m": True}}
        self.assertEqual(audit_skills.plugin_checks(managed, {}, settings, installed), [])
        installed["tool@m"][0]["version"] = "2"
        self.assertTrue(audit_skills.plugin_checks(managed, {}, settings, installed))

    def test_lock_mismatch_and_unknown_copy(self):
        self.expected["skills"]["example"]["lock_tree"] = "unmatched"
        self.assertIn("lock", str(self.check()))
        link = self.home / ".claude/skills/unexpected"
        link.symlink_to(self.src)
        self.assertIn("unexpected", str(self.check()))

    def test_project_link_check(self):
        self.expected["links"] = {".claude/skills/example": ".agents/skills/example"}
        self.assertIn("link", str(self.check()))
        target = self.repo / ".claude/skills/example"
        target.parent.mkdir(parents=True)
        target.symlink_to(self.src)
        self.assertEqual(self.check(), [])


if __name__ == "__main__":
    unittest.main()
