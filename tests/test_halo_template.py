import base64
from pathlib import Path
import os
import subprocess
import tempfile
import textwrap
import unittest

import yaml


HALO = Path(__file__).resolve().parents[1] / "solutions/application/halo"
FORMAL = HALO / "deploy/minimal"
TEST = HALO / "deploy/minimal-test"
BOOTSTRAP = HALO / "userdata/bootstrap.sh"
FIXTURE_URL = "https://example.invalid/bootstrap.sh?Signature=never-log-this"


class HaloTemplateTest(unittest.TestCase):
    def test_deployment_variants_differ_only_in_script_placeholder(self):
        files = {"main.tf", "outputs.tf", "variables.tf"}
        self.assertEqual({item.name for item in FORMAL.glob("*.tf")}, files)
        self.assertEqual({item.name for item in TEST.glob("*.tf")}, files)
        formal_variables = (FORMAL / "variables.tf").read_text(encoding="utf-8")
        self.assertEqual(formal_variables.count("{{bootstrap.sh}}"), 1)
        self.assertEqual(
            formal_variables.replace("{{bootstrap.sh}}", "{{userdata_url}}"),
            (TEST / "variables.tf").read_text(encoding="utf-8"),
        )
        for filename in files - {"variables.tf"}:
            self.assertEqual((FORMAL / filename).read_bytes(), (TEST / filename).read_bytes())

    def test_manifest_references_exist(self):
        manifest = yaml.safe_load((HALO / "manifest.yaml").read_text(encoding="utf-8"))
        self.assertEqual(manifest["spec"]["defaultSite"], "international")
        for variant in manifest["spec"]["variants"]:
            for asset in [variant["entrypoint"], *variant["userdata"], *variant["assets"]]:
                self.assertTrue((HALO / asset).is_file(), asset)

    def run_bootstrap(self, download_mode):
        with tempfile.TemporaryDirectory() as run:
            run = Path(run)
            bindir = run / "bin"
            bindir.mkdir()
            tempdir = run / "tmp"
            tempdir.mkdir()
            called = run / "called"

            wget_stub = bindir / "wget"
            wget_stub.write_text(
                """#!/bin/bash
set -eu
for arg; do
    case "$arg" in --output-document=*) output=${arg#--output-document=} ;; esac
done
IFS= read -r url || test -n "$url"
test "$url" = "$HALO_FIXTURE_URL"
case "$HALO_DOWNLOAD_MODE" in
    failure) exit 1 ;;
    changed) printf 'different bytes' > "$output" ;;
    valid) cp -- "$HALO_FIXTURE" "$output" ;;
esac
""",
                encoding="utf-8",
            )
            wget_stub.chmod(0o700)
            bash_stub = bindir / "bash"
            bash_stub.write_text('#!/bin/bash\nset -eu\ntest -s "$1"\ntouch -- "$HALO_CALLED"\n', encoding="utf-8")
            bash_stub.chmod(0o700)

            main = (TEST / "main.tf").read_text(encoding="utf-8")
            userdata = textwrap.dedent(main.split("<<-USERDATA\n", 1)[1].split("\n  USERDATA", 1)[0])
            encoded_url = base64.b64encode(FIXTURE_URL.encode()).decode()
            out = subprocess.run(
                ["/bin/bash", "-c", userdata.replace("${base64encode(var.bootstrap_url)}", encoded_url)],
                env={
                    **os.environ,
                    "PATH": f"{bindir}{os.pathsep}{os.environ['PATH']}",
                    "TMPDIR": str(tempdir),
                    "HALO_DOWNLOAD_MODE": download_mode,
                    "HALO_FIXTURE_URL": FIXTURE_URL,
                    "HALO_FIXTURE": str(BOOTSTRAP),
                    "HALO_CALLED": str(called),
                },
                capture_output=True,
                text=True,
                timeout=10,
            )
            self.assertEqual(list(tempdir.iterdir()), [])
            self.assertNotIn("never-log-this", out.stdout + out.stderr)
            return out, called.exists()

    def test_user_data_checks_download_before_launching_bootstrap(self):
        for mode, message in (
            ("valid", ""),
            ("changed", "初始化脚本校验失败"),
            ("failure", "下载初始化脚本失败"),
        ):
            with self.subTest(mode=mode):
                out, bootstrap_called = self.run_bootstrap(mode)
                self.assertEqual(out.returncode, 0 if mode == "valid" else 1, out.stderr)
                self.assertEqual(bootstrap_called, mode == "valid")
                self.assertIn(message, out.stderr)


if __name__ == "__main__":
    unittest.main()
