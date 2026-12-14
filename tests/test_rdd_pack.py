"""Checks for release projections and source integrity."""
import hashlib
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import yaml

from compliance_common.pack import EvaluatorValidationError, load_pack, sha256
from compliance_common.suite_data import historical_source
from scripts.project_rdd import projection

ROOT = Path(__file__).resolve().parents[1]


class SourceIntegrityTests(unittest.TestCase):
    def test_same_size_change_with_preserved_mtime_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "source"
            path.write_bytes(b"original")
            previous = path.stat()
            first = sha256(path)
            path.write_bytes(b"modified")
            os.utime(path, ns=(previous.st_atime_ns, previous.st_mtime_ns))
            self.assertEqual(path.stat().st_mtime_ns, previous.st_mtime_ns)
            self.assertEqual(sha256(path), hashlib.sha256(b"modified").hexdigest())
            self.assertNotEqual(sha256(path), first)

    def test_faq_page_update_is_not_labeled_as_issue_date(self):
        manifest = yaml.safe_load((ROOT / "compliance_mcp/ybs/pack/manifest.yaml").read_text())
        source = next(s for s in manifest["sources"] if s["id"] == "fca-ybs-faq")
        raw = (ROOT / source["local_path"]).read_bytes()
        self.assertIn(b"Page updated:  March 22, 2026", raw)
        self.assertEqual(hashlib.sha256(raw).hexdigest(), source["sha256"])
        self.assertNotIn("issue_date", source)
        self.assertNotIn("PDF dated", source["citation"])
        self.assertEqual(manifest["status"], "draft_engineering_review")

    def test_historical_source_is_scoped_to_pack_and_exact_digest(self):
        manifest_path = "compliance_mcp/ybs/pack/manifest.yaml"
        manifest = yaml.safe_load((ROOT / manifest_path).read_text())
        source = manifest["sources"][0]
        resolved = historical_source(ROOT, manifest_path, source)
        self.assertEqual(sha256(resolved), source["sha256"])
        with self.assertRaisesRegex(ValueError, "alias mismatch"):
            historical_source(ROOT, "compliance_mcp/elig/pack/manifest.yaml", source)
        with self.assertRaisesRegex(ValueError, "alias mismatch"):
            historical_source(ROOT, manifest_path, {**source, "id": "other"})
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            objects = root / "suite_data/authorities/objects"
            objects.mkdir(parents=True)
            shutil.copyfile(ROOT / "suite.lock.json", root / "suite.lock.json")
            shutil.copyfile(ROOT / "suite_data/authorities/index.json", objects.parent / "index.json")
            (objects / source["sha256"]).write_bytes(b"corrupt")
            with self.assertRaisesRegex(ValueError, "object digest mismatch"):
                historical_source(root, manifest_path, source)

    def test_projections_repeat_and_all_packs_verify(self):
        self.assertEqual(projection(ROOT), projection(ROOT))
        manifests = sorted((ROOT / "compliance_mcp").glob("*/pack/manifest.yaml"))
        self.assertEqual(len(manifests), 19)
        for path in manifests:
            with self.subTest(pack=path.parent.parent.name):
                manifest = yaml.safe_load(path.read_bytes())
                files = tuple(k for k, v in manifest["files"].items() if v.endswith((".yaml", ".yml")))
                self.assertEqual(load_pack(manifest["id"], path.parent, files).domain, manifest["id"])

    def test_builder_cannot_refresh_or_apply_the_installed_release(self):
        from builders import build
        with mock.patch.object(build, "LiveFetcher", side_effect=AssertionError("network attempted")):
            self.assertEqual(build.main(["lock"]), 1)
            self.assertEqual(build.main(["run", "--apply"]), 1)

    def test_installed_builder_reads_offline_and_rejects_selector_change(self):
        from builders import build
        from builders.sourcing import FrozenFetcher, load_registry
        fetcher = FrozenFetcher(ROOT)
        source = load_registry()["domains"]["ybs"]["sources"][0]
        result = fetcher.fetch(source)
        self.assertEqual(sha256(ROOT / "suite_data/authorities/objects" / hashlib.sha256(result.raw).hexdigest()),
                         hashlib.sha256(result.raw).hexdigest())
        with self.assertRaisesRegex(ValueError, "normalization differs"):
            fetcher.fetch({**source, "select_regex": "changed"})
        original = fetcher.entries[source["id"]]
        fetcher.entries[source["id"]] = {**original, "normalized_sha256": "0" * 64}
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            fetcher.fetch(source)
        fetcher.entries[source["id"]] = original
        with self.assertRaisesRegex(ValueError, "provenance mismatch"):
            fetcher.fetch({**source, "kind": "url", "url": result.url})
        with self.assertRaisesRegex(ValueError, "provenance mismatch"):
            fetcher.fetch({**source, "kind": "manual"})
        locked = fetcher.lock[source["id"]]
        fetcher.lock[source["id"]] = {**locked, "url": "https://invalid.example/"}
        with self.assertRaisesRegex(ValueError, "provenance mismatch"):
            fetcher.fetch(source)
        fetcher.lock[source["id"]] = locked
        faq = next(s for s in load_registry()["domains"]["ybs"]["sources"] if s["id"] == "fca-ybs-faq")
        with self.assertRaisesRegex(ValueError, "provenance mismatch"):
            fetcher.fetch({**faq, "url": "https://invalid.example/"})
        with mock.patch.object(build, "LiveFetcher", side_effect=AssertionError("network attempted")):
            self.assertEqual(build.main(["check", "--domain", "ybs"]), 0)
            with mock.patch.object(build, "run_backend", return_value=object()), \
                    mock.patch.object(build, "run_builds", return_value=[]) as run:
                self.assertEqual(build.main(["run", "--domain", "ybs"]), 0)
                self.assertIsInstance(run.call_args.args[2], FrozenFetcher)
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(build, "REPO", Path(tmp)), \
                mock.patch.object(build, "LiveFetcher") as live, \
                mock.patch.object(build, "check", return_value=[]):
            self.assertEqual(build.main(["check", "--domain", "ybs"]), 0)
            live.assert_called_once()

    def test_runtime_quote_and_narrative_reject_bad_alias(self):
        from compliance_common import regulations, suite_data
        from scripts import check_regime_spec
        path = ROOT / "compliance_mcp/ybs/pack"
        manifest = yaml.safe_load((path / "manifest.yaml").read_bytes())
        files = tuple(k for k, v in manifest["files"].items() if v.endswith((".yaml", ".yml")))
        with mock.patch.object(suite_data, "historical_source", side_effect=ValueError("alias mismatch")):
            with self.assertRaisesRegex(EvaluatorValidationError, "Unverified source"):
                load_pack("ybs", path, files)
            self.assertTrue(any("unverified alias" in error for error in check_regime_spec.check("ybs")))
        with mock.patch.object(regulations, "historical_source", side_effect=ValueError("alias mismatch")):
            with self.assertRaisesRegex(ValueError, "alias mismatch"):
                regulations.regulation_text("ybs")

    def test_stale_projection_fails_and_write_restores_it(self):
        from scripts import project_rdd
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "values.yaml"
            target.write_bytes(b"stale")
            with mock.patch.object(project_rdd, "ROOT", root), \
                    mock.patch.object(project_rdd, "projection", return_value={"values.yaml": b"expected"}), \
                    mock.patch("sys.argv", ["project_rdd.py", "--check"]):
                self.assertEqual(project_rdd.main(), 1)
                self.assertEqual(target.read_bytes(), b"stale")
            with mock.patch.object(project_rdd, "ROOT", root), \
                    mock.patch.object(project_rdd, "projection", return_value={"values.yaml": b"expected"}), \
                    mock.patch("sys.argv", ["project_rdd.py", "--write"]):
                self.assertEqual(project_rdd.main(), 0)
                self.assertEqual(target.read_bytes(), b"expected")

    def test_write_refuses_symlinked_parent(self):
        from scripts import project_rdd
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "real").mkdir()
            (root / "link").symlink_to(root / "real", target_is_directory=True)
            with mock.patch.object(project_rdd, "ROOT", root), \
                    mock.patch.object(project_rdd, "projection", return_value={"link/value.yaml": b"expected"}), \
                    mock.patch("sys.argv", ["project_rdd.py", "--write"]):
                self.assertEqual(project_rdd.main(), 1)
            self.assertFalse((root / "real/value.yaml").exists())
