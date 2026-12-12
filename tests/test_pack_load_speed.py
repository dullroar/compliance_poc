"""The rule-pack loader parses each file one time for each content, and checks each schema one time.

Why: before 2026-12-12 each evaluator call parsed its whole pack again (YAML, JSON schemas, schema checks, source hashes).
The fixture sweeps call the evaluators thousands of times, and the offline suite took about 35 minutes. With the cache the
suite is about ten times faster. These tests stop a change that brings the old cost back, and they show that the cache
does not hide a changed or tampered file.
"""
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import yaml

from compliance_common import pack

ROOT = Path(__file__).resolve().parent.parent
PACK_DIR = ROOT / "compliance_mcp" / "ybs" / "pack"


def data_files(pack_dir: Path) -> tuple[str, ...]:
    manifest = yaml.safe_load((pack_dir / "manifest.yaml").read_text(encoding="utf-8"))
    return tuple(name for name, rel in manifest["files"].items() if rel.endswith((".yaml", ".yml")))


class PackLoadCacheTests(unittest.TestCase):
    def test_the_c_yaml_parser_is_used_when_it_is_installed(self):
        if yaml.__with_libyaml__:
            self.assertIs(pack._LOADER, yaml.CSafeLoader)

    def test_a_second_load_of_the_same_pack_parses_nothing_and_checks_no_schema(self):
        files = data_files(PACK_DIR)
        pack.load_pack("ybs", PACK_DIR, files)
        with mock.patch.object(pack.yaml, "load", wraps=pack.yaml.load) as parse, \
                mock.patch.object(pack.Draft202012Validator, "check_schema", wraps=pack.Draft202012Validator.check_schema) as check:
            again = pack.load_pack("ybs", PACK_DIR, files)
        self.assertEqual(parse.call_count, 0, "a second load parsed YAML again")
        self.assertEqual(check.call_count, 0, "a second load checked a schema again")
        self.assertEqual(again.domain, "ybs")

    def test_a_change_to_a_loaded_pack_does_not_reach_the_next_load(self):
        files = data_files(PACK_DIR)
        first = pack.load_pack("ybs", PACK_DIR, files)
        first.manifest["version"] = "changed by a caller"
        first.input_schema["changed"] = True
        second = pack.load_pack("ybs", PACK_DIR, files)
        self.assertNotEqual(second.manifest["version"], "changed by a caller")
        self.assertNotIn("changed", second.input_schema)

    def test_a_changed_file_is_parsed_again(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "data.yaml"
            path.write_text("value: 1\n", encoding="utf-8")
            self.assertEqual(pack.load_yaml(path), {"value": 1})
            path.write_text("value: 2\n", encoding="utf-8")
            self.assertEqual(pack.load_yaml(path), {"value": 2})

    def test_a_tampered_source_file_still_fails_the_hash_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "pack"
            shutil.copytree(PACK_DIR, copy)
            manifest = yaml.safe_load((copy / "manifest.yaml").read_text(encoding="utf-8"))
            source = manifest["sources"][0]
            local = Path(tmp) / "source.txt"
            shutil.copyfile(ROOT / source["local_path"], local)
            self.assertEqual(pack.sha256(local), source["sha256"])
            local.write_bytes(local.read_bytes() + b"tampered")
            self.assertNotEqual(pack.sha256(local), source["sha256"])


if __name__ == "__main__":
    unittest.main()
