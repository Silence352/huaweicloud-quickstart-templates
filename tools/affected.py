"""Calculate static CI scope from a Git diff. No cloud operations."""
import argparse
import json
import re
import subprocess

from validate import ROOT, load, inventory


def impact(root, paths):
    folders = sorted(d for d in (root / "solutions").glob("*/*") if d.is_dir())
    known = {d.relative_to(root).as_posix(): d for d in folders}
    selected = {}
    full = False
    for path in paths:
        parts = path.split("/")
        solution = "/".join(parts[:3])
        if parts[0] == "solutions" and solution in known:
            mode = "docs" if path.endswith(".md") and len(parts) == 4 else "deploy"
            if mode == "deploy" or solution not in selected:
                selected[solution] = mode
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
            selected.setdefault(name, "static")
    return dict(sorted(selected.items()))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", required=True)
    args = parser.parse_args()
    if not re.fullmatch("[0-9a-f]{40}", args.base):
        parser.error("expected full base SHA")
    if args.base == "0" * 40:
        paths = ["tools/"]
    else:
        paths = subprocess.check_output(["git", "diff", "--name-only", "-z", "--no-renames",
                                         args.base + "...HEAD", "--"], cwd=ROOT).decode().split("\0")[:-1]
    scope = impact(ROOT, paths)
    report = []
    for name, reason in scope.items():
        report.append({"solution": name, "scope": reason, **inventory(ROOT / name, fmt=reason != "docs")})
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
