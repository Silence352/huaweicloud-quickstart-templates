import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from affected import impact
from validate import ROOT, inventory


class SiteCITest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.name = "solutions/ai/demo-web"
        self.folder = self.root / self.name
        shutil.copytree(ROOT / self.name, self.folder)
        self.manifest = self.folder / "manifest.yaml"
        self.data = yaml.safe_load(self.manifest.read_text())

    def test_public_files_only(self):
        result = inventory(self.folder)
        self.assertEqual(set(result["files"]), {"intl/demo-web_intl.tf", "intl/userdata/bootstrap.sh"})
        self.assertEqual(result["version"], "1.0.0")

    def test_parent_path_and_internal_files_rejected(self):
        for path in ["README.md", "intl/userdata/../../README.md", "/etc/hosts"]:
            with self.subTest(path=path):
                self.data["spec"]["variants"][0]["assets"].append(path)
                self.manifest.write_text(yaml.safe_dump(self.data))
                with self.assertRaises(ValueError):
                    inventory(self.folder)
                self.data["spec"]["variants"][0]["assets"].pop()

    def test_version_and_site(self):
        self.data["metadata"]["version"] = "01.0.0"
        self.manifest.write_text(yaml.safe_dump(self.data))
        with self.assertRaises(ValueError):
            inventory(self.folder)
        self.data["metadata"]["version"] = "1.1.0"
        self.manifest.write_text(yaml.safe_dump(self.data))
        with self.assertRaises(ValueError):
            inventory(self.folder, site="china")

    def test_reject_extra_template_and_symlinks(self):
        other = self.folder / "intl/other.tf"
        other.touch()
        with self.assertRaises(ValueError):
            inventory(self.folder)
        other.unlink()
        other.symlink_to(self.manifest)
        with self.assertRaises(ValueError):
            inventory(self.folder)

    def test_syntax_error_rejected(self):
        script = self.folder / "intl/userdata/bootstrap.sh"
        script.write_text("if true; then\n")
        import subprocess
        with self.assertRaises(subprocess.CalledProcessError):
            inventory(self.folder)

    def test_scope_and_fallback(self):
        self.assertEqual(impact(self.root, [self.name + "/README.md"]), {self.name: "docs"})
        changes = [self.name + "/intl/userdata/bootstrap.sh", self.name + "/README.md"]
        self.assertEqual(impact(self.root, changes), {self.name: "deploy"})
        for path in ["schemas/solution.schema.json", "solutions/old/deleted/foo", "modules/other/main.tf"]:
            self.assertEqual(impact(self.root, [path]), {self.name: "static"})
        self.data["spec"]["modules"] = ["network"]
        self.manifest.write_text(yaml.safe_dump(self.data))
        self.assertEqual(impact(self.root, ["modules/network/main.tf"]), {self.name: "shared"})
