#!/usr/bin/env python3
"""Inspect a candidate's public files without archiving or uploading them."""
import argparse
import json
from pathlib import Path

from validate import inventory


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--solution", required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(inventory(args.solution.resolve()), indent=2))


if __name__ == "__main__":
    main()
