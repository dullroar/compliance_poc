"""Offline release installation and failure boundaries."""

import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from compliance_common import suite_data as suite


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fixture(root, revision, content):
    payload = root / "suite_data"
    files = {"config/lending.yaml": content, "authorities/index.json": b"{}\n", "schemas/lending.schema.json": b"{}\n", "projections/compliance.json": b"{}\n"}
    entries = []
    for name, data in sorted(files.items()):
        path = payload / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        entries.append({"path": name, "bytes": len(data), "sha256": digest(data)})
    core = {"format_version": "1", "foundation_revision": revision, "contract_version": "1.0", "native_pins": {}, "files": entries}
    bundle_id = digest(suite._canonical(core))
    manifest = suite._canonical({"core": core, "bundle_id": bundle_id})
    (payload / "manifest.json").write_bytes(manifest)
    lock = {"format_version": "1", "foundation_revision": revision, "bundle_id": bundle_id, "manifest_sha256": digest(manifest), "config_sha256": digest(content), "authority_sha256": digest(files["authorities/index.json"]), "schema_sha256": digest(files["schemas/lending.schema.json"]), "contract_version": "1.0"}
    raw = suite._canonical(lock)
    (root / "suite.lock.json").write_bytes(raw)
    return digest(raw)


class ImportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.dest = self.base / "consumer"
        self.dest.mkdir()
        self.first = self.base / "first"
        self.second = self.base / "second"
        self.first.mkdir()
        self.second.mkdir()
        self.a, self.b = "a" * 40, "b" * 40
        self.hash_a = fixture(self.first, self.a, b"one\n")
        self.hash_b = fixture(self.second, self.b, b"two\n")
        self.schema = patch.object(suite, "SCHEMA_SHA256", digest(b"{}\n"))
        self.schema.start()
        self.addCleanup(self.schema.stop)

    def install_a(self):
        suite.install_release(self.dest, self.first, self.a, self.hash_a)

    def test_manifest_and_lock_contract_versions_must_match(self):
        manifest_path = self.first / "suite_data/manifest.json"
        lock_path = self.first / "suite.lock.json"
        manifest = json.loads(manifest_path.read_bytes())
        manifest["core"]["contract_version"] = "1.1"
        manifest["bundle_id"] = digest(suite._canonical(manifest["core"]))
        raw_manifest = suite._canonical(manifest)
        manifest_path.write_bytes(raw_manifest)
        lock = json.loads(lock_path.read_bytes())
        lock.update(bundle_id=manifest["bundle_id"], manifest_sha256=digest(raw_manifest))
        lock_path.write_bytes(suite._canonical(lock))
        with self.assertRaisesRegex(ValueError, "manifest identity mismatch"):
            suite.verify_release(self.first)
        lock["contract_version"] = "1.1"
        lock_path.write_bytes(suite._canonical(lock))
        self.assertEqual(suite.verify_release(self.first)["contract_version"], "1.1")

    def test_install_idempotence_and_historical_selection(self):
        self.install_a()
        self.install_a()
        suite.install_release(self.dest, self.second, self.b, self.hash_b)
        self.assertEqual(suite.verify_release(self.dest)["foundation_revision"], self.b)
        self.install_a()
        self.assertEqual(suite.verify_release(self.dest)["foundation_revision"], self.a)
        self.assertEqual((self.dest / "suite.lock.json").read_bytes(), (self.first / "suite.lock.json").read_bytes())

    def test_bad_pins_and_changed_bundle_leave_installed_release(self):
        self.install_a()
        for revision, lock_hash in ((self.b, self.hash_a), (self.a, "0" * 64)):
            with self.subTest(revision=revision), self.assertRaises(ValueError):
                suite.install_release(self.dest, self.first, revision, lock_hash)
        (self.second / "suite_data/projections/compliance.json").write_text("dirty")
        with self.assertRaises(ValueError):
            suite.install_release(self.dest, self.second, self.b, self.hash_b)
        self.assertEqual(suite.verify_release(self.dest)["foundation_revision"], self.a)

    def test_dirty_installed_release_is_not_replaced(self):
        self.install_a()
        (self.dest / "suite_data/projections/compliance.json").write_text("dirty")
        with self.assertRaises(ValueError):
            suite.install_release(self.dest, self.second, self.b, self.hash_b)
        self.assertEqual((self.dest / "suite_data/projections/compliance.json").read_text(), "dirty")

    def test_extra_files_and_symlink_rejected(self):
        (self.first / "suite_data/extra").write_text("extra")
        with self.assertRaises(ValueError):
            suite.verify_release(self.first)
        (self.first / "suite_data/extra").unlink()
        (self.first / "suite_data/extra").symlink_to("manifest.json")
        with self.assertRaises(ValueError):
            suite.verify_release(self.first)

    def test_interrupted_staging_preserves_current_release(self):
        self.install_a()
        with patch.object(suite.shutil, "copytree", side_effect=OSError("interrupted")):
            with self.assertRaises(OSError):
                suite.install_release(self.dest, self.second, self.b, self.hash_b)
        self.assertEqual(suite.verify_release(self.dest)["foundation_revision"], self.a)

    def test_publication_failure_restores_current_release(self):
        self.install_a()
        replace = os.replace
        def fail_new_lock(src, dst):
            if Path(src).name == "suite.lock.json" and Path(dst) == self.dest / "suite.lock.json":
                raise OSError("publication failure")
            return replace(src, dst)
        with patch.object(suite.os, "replace", side_effect=fail_new_lock):
            with self.assertRaises(OSError):
                suite.install_release(self.dest, self.second, self.b, self.hash_b)
        self.assertEqual(suite.verify_release(self.dest)["foundation_revision"], self.a)

    def test_concurrent_install_is_excluded_during_staging(self):
        self.install_a()
        copytree = suite.shutil.copytree

        def compete(*args, **kwargs):
            with self.assertRaisesRegex(ValueError, "active or needs recovery"):
                self.install_a()
            self.assertEqual(suite.verify_release(self.dest)["foundation_revision"], self.a)
            return copytree(*args, **kwargs)

        with patch.object(suite.shutil, "copytree", side_effect=compete):
            suite.install_release(self.dest, self.second, self.b, self.hash_b)
        self.assertEqual(suite.verify_release(self.dest)["foundation_revision"], self.b)
        self.assertFalse((self.dest / ".rdd-install.lock").exists())

    def test_failed_rollback_preserves_backup_and_blocks_install(self):
        self.install_a()
        replace = os.replace

        def fail_publication_and_restore(src, dst):
            if Path(dst) == self.dest / "suite.lock.json":
                raise OSError("injected failure")
            return replace(src, dst)

        with patch.object(suite.os, "replace", side_effect=fail_publication_and_restore):
            with self.assertRaises(suite.RollbackError):
                suite.install_release(self.dest, self.second, self.b, self.hash_b)
        stages = list(self.dest.glob(".rdd-stage-*"))
        self.assertEqual(len(stages), 1)
        self.assertEqual((stages[0] / "old-suite.lock.json").read_bytes(),
                         (self.first / "suite.lock.json").read_bytes())
        self.assertTrue((self.dest / ".rdd-install.lock").is_dir())
        with self.assertRaises(ValueError):
            suite.verify_release(self.dest)
        with self.assertRaisesRegex(ValueError, "active or needs recovery"):
            self.install_a()

    def test_unsupported_version_and_unsafe_manifest_path(self):
        lock_path = self.first / "suite.lock.json"
        lock = json.loads(lock_path.read_bytes())
        lock["format_version"] = "2"
        lock_path.write_bytes(suite._canonical(lock))
        with self.assertRaises(ValueError):
            suite.verify_release(self.first)
        for name in ("../escape", "/absolute", "a//b", "a\\b", "a/./b", "a/\nname"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                suite._path(name)


if __name__ == "__main__":
    unittest.main()
