import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from affected import affected_sites, check_version, impact
from validate import ROOT, inventory, rfs_provider_mirror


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
        self.assertEqual(result["version"], self.data["metadata"]["version"])

    def test_rfs_provider_uses_pinned_package_and_checksums(self):
        source = "registry.terraform.io/huaweicloud/huaweicloud"
        address = "huawei.com/provider/huaweicloud"
        template = self.folder / "intl/demo-web_intl.tf"
        self.assertIn(f'source = "{address}"', template.read_text())
        package = self.root / source / "terraform-provider-huaweicloud_1.103.0_linux_amd64.zip"
        package.parent.mkdir(parents=True)
        package.write_bytes(b"fixture")
        lock = ROOT / ".ci/providers/.terraform.lock.hcl"
        target = self.root / "check"
        local = rfs_provider_mirror(self.root, target, lock)
        self.assertEqual((local / address / package.name).resolve(), package)
        self.assertEqual((target / ".terraform.lock.hcl").read_text(), lock.read_text().replace(source, address))
        self.assertIn(source, lock.read_text())

    def test_rfs_provider_refuses_missing_or_linked_packages(self):
        lock = ROOT / ".ci/providers/.terraform.lock.hcl"
        with self.assertRaises(ValueError):
            rfs_provider_mirror(self.root, self.root / "check", lock)
        package = self.root / "registry.terraform.io/huaweicloud/huaweicloud/terraform-provider-huaweicloud_x.zip"
        package.parent.mkdir(parents=True)
        package.symlink_to(self.manifest)
        with self.assertRaises(ValueError):
            rfs_provider_mirror(self.root, self.root / "check", lock)

    def test_inventory_uses_the_candidate_version(self):
        for version in ("1.0.1", "1.1.0", "2.0.0"):
            with self.subTest(version=version):
                self.data["metadata"]["version"] = version
                self.manifest.write_text(yaml.safe_dump(self.data))
                self.assertEqual(inventory(self.folder)["version"], version)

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

    def test_scope_across_solutions_and_sites(self):
        other = "solutions/application/another"
        target = self.root / other
        shutil.copytree(self.folder, target)
        (target / "manifest.yaml").write_text(self.manifest.read_text().replace("id: demo-web", "id: another")
                                               .replace("category: ai", "category: application"))
        changes = [self.name + "/intl/userdata/bootstrap.sh", other + "/docs/parameters.md"]
        self.assertEqual(impact(self.root, changes), {self.name: "deploy", other: "docs"})
        self.assertEqual(impact(self.root, changes + ["tools/validate.py"])[other], "static")
        manifest = {"files": {"intl/one.tf": "", "china/two.tf": ""}, "spec": self.data["spec"]}
        self.assertEqual(affected_sites(self.name, "deploy", changes + [self.name + "/manifest.yaml"],
                                        manifest, previous=self.data), ["intl"])
        self.assertEqual(affected_sites(other, "docs", changes, manifest), [])
        self.assertEqual(affected_sites(self.name, "shared", changes, manifest), ["china", "intl"])

    def test_single_version_increment_from_base(self):
        path = [self.name + "/intl/userdata/bootstrap.sh"]
        base = {"metadata": {"version": "1.2.3"}}
        for valid in ("1.2.4", "1.3.0", "2.0.0"):
            check_version(base, valid, path, self.name)
        for invalid in ("1.2.3", "1.2.5", "1.0.0", "3.0.0"):
            with self.assertRaises(ValueError):
                check_version(base, invalid, path, self.name)
        with self.assertRaises(ValueError):
            check_version(None, "0.1.0", path, self.name)
        check_version(base, "1.2.3", [self.name + "/README.md"], self.name)

    def test_unlisted_file_and_broken_doc_link_fail(self):
        extra = self.folder / "intl/userdata/leftover.txt"
        extra.write_text("private")
        with self.assertRaises(ValueError):
            inventory(self.folder)
        extra.unlink()
        (self.folder / "README.md").write_text("[broken](docs/missing.md)")
        with self.assertRaises(ValueError):
            inventory(self.folder)
