import io
import subprocess
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import momonga_rpm_feed as feed
from curated_packages import RECIPE_TARGETS, VERSION_CHECKS, _github_release


class InventoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.inventory = (
            "# Momonga RPM feed package inventory\n\n"
            "This file records all 2 RPM package outputs in release "
            "`momonga-rpm-feed-2026.01.01-1`.\n\n"
            "## RPM package outputs\n\n"
            "| Package | Version-release |\n"
            "| --- | --- |\n"
            "| bash | 5.2-r1 |\n"
            "| bat | 0.27-r1 |\n"
        )

    def test_parse_inventory_reads_release_and_exact_package_versions(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / feed.INVENTORY_NAME
            path.write_text(self.inventory, encoding="utf-8")

            release, packages = feed.parse_inventory(path)

        self.assertEqual(release, "momonga-rpm-feed-2026.01.01-1")
        self.assertEqual(packages, {"bash": "5.2-r1", "bat": "0.27-r1"})

    def test_inventory_update_replaces_rows_and_records_release_delta(self) -> None:
        updated = feed._inventory_text(
            self.inventory,
            "momonga-rpm-feed-2026.01.02-1",
            {"bash": "5.2-r1", "bat": "0.27-r1"},
            {"bash": "5.2-r1", "bat": "0.28-r1", "ncdu": "1.22-r0"},
        )

        self.assertIn("all 3 RPM package outputs", updated)
        self.assertIn("| ncdu | 1.22-r0 |", updated)
        self.assertIn("`bat` 0.27-r1 -> 0.28-r1", updated)
        self.assertNotIn("| bat | 0.27-r1 |", updated)

    def test_unpublished_build_is_distinguished_from_published_inventory(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / feed.INVENTORY_NAME
            path.write_text(self.inventory, encoding="utf-8")
            feed.record_unpublished_build(
                path,
                "momonga-rpm-feed-2026.01.01-1",
                {"bash": "5.2-r1", "bat": "0.27-r1"},
                {
                    "retired_packages": ["bat"],
                    "outputs": [
                        {"package": "bat", "evr": "0.28-r1"},
                        {"package": "bat-dbg", "evr": "0.28-r1"},
                    ],
                },
            )

            recorded = path.read_text(encoding="utf-8")
            release, packages = feed.parse_inventory(path)
            published = feed._inventory_text(
                recorded,
                "momonga-rpm-feed-2026.01.02-1",
                packages,
                {"bash": "5.2-r1", "bat": "0.28-r1", "bat-dbg": "0.28-r1"},
            )

        self.assertIn("not in the latest published release", recorded)
        self.assertEqual(release, "momonga-rpm-feed-2026.01.01-1")
        self.assertEqual(packages, {"bash": "5.2-r1", "bat": "0.27-r1"})
        self.assertNotIn("Local/unpublished build outputs", published)
        self.assertIn("| bat-dbg | 0.28-r1 |", published)

    def test_only_generated_unpublished_inventory_change_is_publishable(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            path = repo / feed.INVENTORY_NAME
            path.write_text(self.inventory, encoding="utf-8")
            subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
            subprocess.run(
                ["git", "config", "user.email", "test@example.invalid"],
                cwd=repo,
                check=True,
            )
            subprocess.run(
                ["git", "config", "user.name", "Test"],
                cwd=repo,
                check=True,
            )
            subprocess.run(["git", "add", path.name], cwd=repo, check=True)
            subprocess.run(
                ["git", "commit", "-qm", "inventory baseline"], cwd=repo, check=True
            )
            feed.record_unpublished_build(
                path,
                "momonga-rpm-feed-2026.01.01-1",
                {"bash": "5.2-r1", "bat": "0.27-r1"},
                {
                    "retired_packages": [],
                    "outputs": [{"package": "bat", "evr": "0.28-r1"}],
                },
            )

            self.assertTrue(feed._only_unpublished_inventory_change(repo))
            path.write_text(path.read_text(encoding="utf-8") + "unrelated edit\n", encoding="utf-8")

            self.assertFalse(feed._only_unpublished_inventory_change(repo))


class PackagePlanningTests(unittest.TestCase):
    @patch(
        "scripts.momonga_rpm_feed._run_pkgdata",
        return_value=[
            'bat 0.27.0-r1.0 bat 0.27.0-r1 7222213 "0.27.0" "r1.0"'
        ],
    )
    def test_pkgdata_info_uses_package_version_and_release(self, _) -> None:
        records = feed._package_info(Path("packages.txt"))

        self.assertEqual(records["bat"], {"recipe": "bat", "evr": "0.27.0-r1.0"})

    def test_final_package_set_replaces_only_curated_recipe_outputs(self) -> None:
        previous = {
            "bash": "5.2-r1",
            "bash-locale-es": "5.2-r1",
            "ncdu": "1.22-r0",
        }
        result = {
            "retired_packages": ["bash", "bash-locale-es"],
            "outputs": [
                {"package": "bash", "evr": "5.2-r2"},
                {"package": "bash-dbg", "evr": "5.2-r2"},
            ],
        }

        final = feed._final_package_set(previous, result)

        self.assertEqual(
            final,
            {
                "ncdu": "1.22-r0",
                "bash": "5.2-r2",
                "bash-dbg": "5.2-r2",
            },
        )

    def test_candidate_archive_rejects_paths_outside_the_stage(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            archive_path = Path(temporary) / "candidate.tar.gz"
            with tarfile.open(archive_path, "w:gz") as archive:
                member = tarfile.TarInfo("../outside.rpm")
                member.size = 1
                archive.addfile(member, io.BytesIO(b"x"))

            with self.assertRaises(feed.FeedError):
                feed._extract_candidates(str(archive_path), Path(temporary))


class VersionCatalogTests(unittest.TestCase):
    def test_registered_checks_are_curated_and_unique(self) -> None:
        self.assertTrue(VERSION_CHECKS)
        self.assertLessEqual(set(VERSION_CHECKS), set(RECIPE_TARGETS))
        self.assertEqual(len(VERSION_CHECKS), len(set(VERSION_CHECKS)))

    @patch("curated_packages._read_json")
    def test_node_checker_ignores_other_majors_and_prereleases(self, read_json) -> None:
        read_json.return_value = [
            {"version": "v24.10.0"},
            {"version": "v25.1.0"},
            {"version": "v24.11.0-rc.1"},
            {"version": "v24.9.0"},
        ]

        latest = VERSION_CHECKS["nodejs24"].fetch_latest()

        self.assertEqual(latest, "24.10.0")

    @patch("curated_packages._read_json", return_value={"tag_name": "v1.2.3"})
    def test_github_release_checker_normalizes_v_prefix(self, _) -> None:
        self.assertEqual(_github_release("example/project"), "1.2.3")


if __name__ == "__main__":
    unittest.main()
