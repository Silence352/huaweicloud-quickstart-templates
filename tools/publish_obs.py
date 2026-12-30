"""Compatibility notice for callers of the retired manual release script."""

if __name__ == "__main__":
    raise SystemExit("Release moved to n8n WF-05. Use tools/package.py --solution PATH to inspect public files.")
