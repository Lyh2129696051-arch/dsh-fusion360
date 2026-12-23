#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Install the Fusion DSH Bridge add-in into Fusion 360's user AddIns folder on macOS.

The source of truth stays fusion_addin/ in this checkout; re-run this after
editing it.  The script only copies files and rewrites the manifest; it never
touches Fusion documents.

    python3 tools/install_addin_mac.py
    python3 tools/install_addin_mac.py --dry-run
    python3 tools/install_addin_mac.py --no-autostart
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SOURCE = REPO_ROOT / "fusion_addin"
DEFAULT_TARGET = (
    Path.home()
    / "Library"
    / "Application Support"
    / "Autodesk"
    / "Autodesk Fusion 360"
    / "API"
    / "AddIns"
    / "FusionDSHBridge"
)

FILES = ("FusionDSHBridge.py", "FusionDSHBridge.manifest", "bridge_config.json")


def manifest_text(source_manifest: Path, autostart: bool) -> str:
    """Return a BOM-free, valid manifest with runOnStartup set as requested."""
    raw = source_manifest.read_text(encoding="utf-8-sig")
    manifest = json.loads(raw)
    manifest["runOnStartup"] = bool(autostart)
    text = json.dumps(manifest, ensure_ascii=False, indent=4) + "\n"
    # Validate the exact text Fusion will read.
    json.loads(text)
    if text.startswith("\ufeff"):
        raise ValueError("manifest must not start with a BOM")
    return text


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default=str(DEFAULT_SOURCE))
    parser.add_argument("--target", default=str(DEFAULT_TARGET))
    parser.add_argument("--no-autostart", action="store_true",
                        help="write runOnStartup=false (start the add-in manually in Fusion)")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    source = Path(args.source).expanduser().resolve()
    target = Path(args.target).expanduser().resolve()
    autostart = not args.no_autostart

    missing = [name for name in FILES if not (source / name).is_file()]
    if missing:
        print("FAIL: missing source file(s): %s" % ", ".join(missing), file=sys.stderr)
        return 1

    manifest = manifest_text(source / "FusionDSHBridge.manifest", autostart)
    parsed = json.loads(manifest)

    print("source : %s" % source)
    print("target : %s" % target)
    print("runOnStartup: %s" % autostart)
    if args.dry_run:
        print("DRY RUN - nothing written")
        return 0

    target.mkdir(parents=True, exist_ok=True)
    for name in ("FusionDSHBridge.py", "bridge_config.json"):
        shutil.copy2(source / name, target / name)
        print("  copied %s" % name)
    (target / "FusionDSHBridge.manifest").write_text(manifest, encoding="utf-8")
    print("  wrote FusionDSHBridge.manifest (runOnStartup=%s)" % autostart)

    # Stale bytecode can shadow patched sources; Fusion recreates it on load.
    pycache = target / "__pycache__"
    if pycache.exists():
        shutil.rmtree(pycache)

    installed = sorted(p.name for p in target.iterdir() if p.is_file())
    print("installed: %s" % ", ".join(installed))
    print("manifest checks: type=%s id=%s version=%s supportedOS=%s" % (
        parsed.get("type"), parsed.get("id"), parsed.get("version"),
        parsed.get("supportedOS"),
    ))
    if autostart:
        print("next: launch Fusion (runOnStartup is enabled for the next launch).")
    else:
        print("next: launch Fusion, then use Utilities > Add-Ins > FusionDSHBridge > Run.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
