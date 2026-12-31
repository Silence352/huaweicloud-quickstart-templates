"""Calculate static CI scope from a Git diff. No cloud operations."""
import argparse
import json
import re
import subprocess

import yaml

from validate import ROOT, inventory, load, terraform_check


def impact(root, paths):
    folders = sorted(d for d in (root / "solutions").glob("*/*") if d.is_dir())
    known = {d.relative_to(root).as_posix(): d for d in folders}
    selected = {}
    full = False
    for path in paths:
        parts = path.split("/")
        solution = "/".join(parts[:3])
        if parts[0] == "solutions" and solution in known:
            if path.endswith(".md") and parts[3] not in {"intl", "china"}:
                selected.setdefault(solution, "docs")
            elif selected.get(solution) != "shared":
                selected[solution] = "deploy"
        elif parts[0] == "modules" and len(parts) > 2:
            dependents = [name for name, directory in known.items()
                          if parts[1] in load(directory / "manifest.yaml")["spec"].get("modules", [])]
            for name in dependents:
                selected[name] = "shared"
            full |= not dependents
        elif not (len(parts) == 1 and path.endswith(".md")):
            full = True
    if full:
        for name in known:
            if selected.get(name) in (None, "docs"):
                selected[name] = "static"
    return dict(sorted(selected.items()))


def affected_sites(name, reason, paths, manifest, *, previous=None):
    available = {f.split("/")[0] for f in manifest["files"]}
    if reason == "docs":
        return []
    if reason in {"static", "shared"} or previous is None:
        return sorted(available)
    selections = set()
    for path in paths:
        if not path.startswith(name + "/"):
            continue
        first = path.split("/")[3]
        if first in available:
            selections.add(first)
        elif first == "manifest.yaml":
            # A version-only update must not widen an otherwise single-site change.
            former = previous["spec"]
            current = manifest.get("spec")
            if current is None or current != former:
                return sorted(available)
        elif not path.endswith(".md"):
            return sorted(available)
    return sorted(selections or available)


def check_version(previous, current, paths, name):
    version = tuple(map(int, current.split(".")))
    if previous is None:
        if version != (1, 0, 0):
            raise ValueError(f"{name} must start at 1.0.0")
        return
    before = tuple(map(int, previous["metadata"]["version"].split(".")))
    if len(before) != 3:
        raise ValueError("invalid base version")
    major, minor, patch = before
    allowed = {(major + 1, 0, 0), (major, minor + 1, 0), (major, minor, patch + 1)}
    deployed = any(p.startswith((name + "/intl/", name + "/china/")) for p in paths)
    if (deployed or version != before) and version not in allowed:
        raise ValueError(f"{name} must advance one semantic version from the target branch")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", required=True)
    parser.add_argument("--event", choices=["push", "pull_request"], default="pull_request")
    parser.add_argument("--provider-mirror")
    args = parser.parse_args()
    if not re.fullmatch("[0-9a-f]{40}", args.base):
        parser.error("expected full base SHA")
    base = None if args.base == "0" * 40 else args.base
    if base and args.event == "pull_request":
        base = subprocess.check_output(["git", "merge-base", base, "HEAD"], cwd=ROOT, text=True).strip()
    paths = ["tools/"] if not base else subprocess.check_output(
        ["git", "diff", "--name-only", "-z", "--no-renames", base, "HEAD", "--"], cwd=ROOT,
    ).decode().split("\0")[:-1]
    scope = impact(ROOT, paths)
    report = []
    for name, reason in scope.items():
        folder = ROOT / name
        current = inventory(folder, fmt=reason != "docs")
        previous = None
        if base:
            old = subprocess.run(["git", "show", base + ":" + name + "/manifest.yaml"], cwd=ROOT,
                                 capture_output=True, text=True)
            if old.returncode == 0:
                previous = yaml.safe_load(old.stdout)
            if reason in {"deploy", "shared"} and args.event == "pull_request":
                check_version(previous, current["version"], paths, name)
        spec = load(folder / "manifest.yaml")["spec"]
        sites = affected_sites(name, reason, paths, dict(current, spec=spec), previous=previous)
        if args.provider_mirror and sites:
            terraform_check(folder, current, args.provider_mirror, sites)
        report.append({"solution": name, "scope": reason, "sites": sites, **current})
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
