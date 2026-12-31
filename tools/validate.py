#!/usr/bin/env python3
"""Validate the site layout and return the exact files eligible for public upload."""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT / "schemas/solution.schema.json").read_text())
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
VERSION = re.compile(r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)")
DENIED = re.compile(
    rb"-----BEGIN [^\n]*PRIVATE KEY-----|(?:github_pat_|gh[pousr]_|sk-)[a-z0-9_-]{18,}|"
    rb"(?:[?&](?:signature|x-amz-signature|accesskeyid)=)|"
    rb"\b(?:access[_-]?key|secret[_-]?key|api[_-]?key|password|token|ak|sk)\s*[:=]\s*[\"'][^$\s\"']{6,}",
    re.I,
)


def load(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def regular(root, relative):
    check(isinstance(relative, str) and re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_./-]*", relative),
          f"invalid relative path {relative!r}")
    path = root / relative
    check(all(p and not p.startswith(".") for p in relative.split("/")), "non-canonical asset path")
    check(path.resolve() == path and path.is_file() and not path.is_symlink(),
          f"missing or linked file {relative}")
    return path


def inventory(folder, *, fmt=False, site=None):
    """Read the trusted schema and check only files under the supplied checkout."""
    check(folder.resolve() == folder, "non-canonical solution path")
    manifest = load(regular(folder, "manifest.yaml"))
    errors = list(jsonschema.Draft202012Validator(SCHEMA).iter_errors(manifest))
    if errors:
        raise ValueError("schema mismatch at " + errors[0].json_path)
    meta, spec = manifest["metadata"], manifest["spec"]
    check(meta["id"] == folder.name and SLUG.fullmatch(folder.name), "directory does not match metadata.id")
    check(spec["category"] == folder.parent.name, "category mismatch")
    check(VERSION.fullmatch(meta["version"]), "use a stable semantic version")
    for doc in ("README.md", "CHANGELOG.md", "architecture.md"):
        text = regular(folder, doc).read_text()
        check(text.strip(), f"empty document {doc}")
        for ref in re.findall(r"\]\(([^)\s]+)\)", text):
            if not ref.startswith(("#", "http://", "https://", "mailto:")):
                regular(folder, ref.split("#", 1)[0].removeprefix("./"))
    assets, sites = {}, set()
    for v in spec["variants"]:
        code = v["id"]
        check(code in {"intl", "china"} and code not in sites, "invalid or duplicate site")
        sites.add(code)
        entry = v["entrypoint"]
        postfix = "_intl" if code == "intl" else ""
        check(re.fullmatch(f"{code}/[a-z0-9-]+{postfix}[.]tf", entry) and "-test." not in entry,
              f"invalid formal template {entry}")
        check(not any(p.is_symlink() for p in (folder / code).rglob("*")), "linked site assets")
        templates = [p for p in (folder / code).rglob("*.tf")]
        check(templates == [folder / entry], f"expected one template in {code}")
        check(not list((folder / code).rglob("*.tf.json")), "use HCL only")
        check(entry in v["assets"] and len(set(v["assets"])) == len(v["assets"]), "bad asset list")
        actual = {p.relative_to(folder).as_posix() for p in (folder / code).rglob("*") if p.is_file()}
        check(set(v["assets"]) == actual, "site tree must match the public asset list exactly")
        check(set(v["userdata"]).issubset(v["assets"]), "unlisted userdata")
        check(all(f.startswith(code + "/userdata/") for f in v["userdata"]), "bad userdata path")
        for name in v["assets"]:
            file = regular(folder, name)
            check(name == entry or name.startswith(code + "/userdata/"), "out-of-scope asset")
            check(file.suffix.lower() in {".tf", ".sh", ".py", ".yml", ".yaml", ".txt", ".json", ".conf"},
                  "unapproved public file type")
            check(0 < file.stat().st_size <= 2_000_000, "unexpected asset size")
            content = file.read_bytes()
            check(not DENIED.search(content) and b"\0" not in content, f"unsafe public file {name}")
            if site and site != code:
                continue
            if file.suffix == ".sh":
                subprocess.run(["bash", "-n", str(file)], check=True, timeout=20)
            if fmt and file.suffix == ".tf":
                subprocess.run(["terraform", "fmt", "-check", str(file)], check=True, timeout=30)
            assets[name] = hashlib.sha256(content).hexdigest()
    default_site = {"international": "intl", "china": "china"}[spec.get("defaultSite", "international")]
    check(default_site in sites and (not site or site in sites), "unavailable site")
    check(sites == {s for s in ("intl", "china") if (folder / s).exists()}, "unlisted site")
    return {"project": meta["id"], "category": spec["category"], "version": meta["version"],
            "files": dict(sorted(assets.items()))}


def rfs_provider_mirror(mirror, target, lock_file):
    """Expose the pinned package at RFS's provider address, leaving the HCL intact."""
    upstream = "registry.terraform.io/huaweicloud/huaweicloud"
    address = "huawei.com/provider/huaweicloud"
    lock = lock_file.read_text()
    if lock.count(f'provider "{upstream}"') != 1:
        raise ValueError("unexpected Huawei Cloud provider lock")
    packages = list((mirror / upstream).glob("terraform-provider-huaweicloud_*.zip"))
    if not packages or any(not p.is_file() or p.resolve() != p for p in packages):
        raise ValueError("missing or linked Huawei Cloud provider package")
    local = target / "mirror"
    (local / address).mkdir(parents=True)
    for package in packages:
        (local / address / package.name).symlink_to(package)
    (target / ".terraform.lock.hcl").write_text(lock.replace(upstream, address))
    return local


def terraform_check(folder, manifest, mirror, sites):
    """Use the pre-fetched, locked Provider. Validate an isolated copy without a backend."""
    mirror = Path(mirror).resolve(strict=True)
    for relative in manifest["files"]:
        if not relative.endswith(".tf") or relative.split("/")[0] not in sites:
            continue
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            shutil.copyfile(folder / relative, target / "main.tf")
            local = rfs_provider_mirror(mirror, target, ROOT / ".ci/providers/.terraform.lock.hcl")
            env = {"PATH": os.environ["PATH"], "HOME": tmp, "TF_IN_AUTOMATION": "1",
                   "CHECKPOINT_DISABLE": "1"}
            for args in (["init", "-lockfile=readonly", "-plugin-dir=" + str(local),
                          "-get=false", "-backend=false", "-input=false"], ["validate"]):
                subprocess.run(["terraform", *args, "-no-color"], env=env, cwd=target, check=True,
                               timeout=90, stdout=sys.stderr)


def validate_manifest(path):
    try:
        inventory(path.parent)
    except (ValueError, OSError, yaml.YAMLError, subprocess.SubprocessError) as exc:
        return [f"{path}: {exc}"]
    return []


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--solution")
    parser.add_argument("--site", choices=["china", "intl"])
    parser.add_argument("--fmt", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    try:
        if args.solution:
            parts = args.solution.split("/")
            check(len(parts) == 3 and parts[0] == "solutions" and all(SLUG.fullmatch(p) for p in parts),
                  "invalid solution path")
            folders = [root / args.solution]
        else:
            folders = sorted(p for p in (root / "solutions").glob("*/*") if p.is_dir())
            check(folders, "no solution manifests")
        results = [inventory(p, fmt=args.fmt, site=args.site) for p in folders]
        check(len({m["project"] for m in results}) == len(results), "duplicate solution ID")
        print(json.dumps(results, indent=2))
    except (ValueError, OSError, yaml.YAMLError, subprocess.SubprocessError) as exc:
        print(f"Validation failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
