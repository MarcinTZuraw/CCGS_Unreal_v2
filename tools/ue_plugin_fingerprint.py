#!/usr/bin/env python3
"""Fingerprint allowlisted UE plugins so a skill can be seen to lag its plugin.

.uplugin Version and VersionName are recorded and are not the drift signal: on the
installed 5.7.4 and 5.8.4 trees they match across pins while the source digest
does not. The digest is sha256 over the descriptor plus source files (C, C++,
C#, shader, Python) under the plugin, skipping Intermediate and Binaries.

A mismatch names the catalog skills whose plugin field is that plugin. Those
skills are stale until a person reviews them and restamps. This tool does not
rewrite skill text.

Usage:
  python tools/ue_plugin_fingerprint.py            # check, exit 1 on drift
  python tools/ue_plugin_fingerprint.py --write    # restamp after a review
"""
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import skill_index  # noqa: E402
import ue_desktop_hosts  # noqa: E402

STAMP = os.path.join(ROOT, "tools", "ue_plugin_fingerprints.json")
SKIP_DIRS = {"Intermediate", "Binaries", "node_modules", "Marketplace"}
SOURCE_EXT = {".h", ".hpp", ".cpp", ".c", ".cc", ".cxx", ".cs", ".inl", ".usf", ".ush", ".py"}


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def find_uplugins(engine_root, names):
    """One walk of Engine/Plugins. Marketplace, Intermediate and Binaries are not entered."""
    wanted = set(names)
    found = {}
    base = os.path.join(engine_root, "Engine", "Plugins")
    if not os.path.isdir(base):
        return found
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if not fn.endswith(".uplugin"):
                continue
            name = fn[:-len(".uplugin")]
            if name in wanted and name not in found:
                found[name] = os.path.join(dirpath, fn)
    return found


def fingerprint(uplugin):
    text = open(uplugin, encoding="utf-8", errors="replace").read()
    version = re.search(r'"Version"\s*:\s*(\d+)', text)
    version_name = re.search(r'"VersionName"\s*:\s*"([^"]*)"', text)
    h = hashlib.sha256()
    h.update(b"uplugin\0")
    h.update(_sha256(uplugin).encode("ascii"))
    files = []
    root = os.path.dirname(uplugin)
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if os.path.splitext(fn)[1].lower() not in SOURCE_EXT:
                continue
            files.append(os.path.join(dirpath, fn))
    for path in sorted(files, key=lambda p: os.path.relpath(p, root).replace("\\", "/").lower()):
        rel = os.path.relpath(path, root).replace("\\", "/")
        h.update(rel.encode("utf-8"))
        h.update(_sha256(path).encode("ascii"))
    return {
        "version": int(version.group(1)) if version else None,
        "version_name": version_name.group(1) if version_name else None,
        "source_files": len(files),
        "digest": h.hexdigest(),
    }


def skills_for(plugin, catalog=None):
    catalog = catalog if catalog is not None else skill_index.load()
    return sorted(name for name, entry in catalog.items() if entry.get("plugin") == plugin)


def collect(roots, names_for_pin):
    """roots: {pin hotfix: engine root}. names_for_pin(pin) -> allowlist names. pin is 5.7 or 5.8."""
    out = {}
    for hotfix, root in roots.items():
        pin = hotfix[:3]
        names = list(names_for_pin(pin))
        located = find_uplugins(root, names)
        plugins = {}
        missing = []
        for name in names:
            path = located.get(name)
            if not path:
                missing.append(name)
                continue
            plugins[name] = fingerprint(path)
        out[hotfix] = {"plugins": plugins, "missing": missing}
    return out


def compare(current, stamp, catalog=None):
    """List of {pin, plugin, kind, skills}. kind is missing, added, removed or changed."""
    catalog = catalog if catalog is not None else skill_index.load()
    drifts = []
    pins = sorted(set(current) | set(stamp))
    for pin in pins:
        cur_block = current.get(pin) or {}
        old_block = stamp.get(pin) or {}
        cur = cur_block.get("plugins") or {}
        old = old_block.get("plugins") or {}
        for name in cur_block.get("missing") or []:
            drifts.append({"pin": pin, "plugin": name, "kind": "missing", "skills": skills_for(name, catalog)})
        for name in sorted(set(cur) | set(old)):
            if name not in old:
                drifts.append({"pin": pin, "plugin": name, "kind": "added", "skills": skills_for(name, catalog)})
            elif name not in cur:
                drifts.append({"pin": pin, "plugin": name, "kind": "removed", "skills": skills_for(name, catalog)})
            elif cur[name]["digest"] != old[name]["digest"]:
                drifts.append({
                    "pin": pin, "plugin": name, "kind": "changed",
                    "was": old[name]["digest"], "now": cur[name]["digest"],
                    "skills": skills_for(name, catalog),
                })
    return drifts


def installed_stamp():
    config = os.path.join(ROOT, "project.yaml")

    def names_for(pin):
        return skill_index.engine_plugin_allowlist(config, pin)

    return collect(ue_desktop_hosts.installed_roots(), names_for)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    write = "--write" in argv
    current = installed_stamp()
    if not current:
        print("no installed 5.7.4 or 5.8.4 root")
        return 3
    if write:
        payload = {
            "note": "Digest of each allowlisted .uplugin plus its source files. "
                    "Version and VersionName match across the 5.7.4 and 5.8.4 installs and do not track the source. "
                    "A changed digest means the catalog skills for that plugin are stale until reviewed. "
                    "This file does not rewrite skills.",
            "pins": {pin: {"plugins": data["plugins"]} for pin, data in current.items()},
        }
        with open(STAMP, "w", encoding="utf-8", newline="\n") as f:
            json.dump(payload, f, indent=2, sort_keys=True)
            f.write("\n")
        missing = {pin: data["missing"] for pin, data in current.items() if data["missing"]}
        print("wrote %s" % STAMP)
        if missing:
            print("missing plugins: %s" % json.dumps(missing))
            return 1
        return 0
    if not os.path.isfile(STAMP):
        print("no stamp at %s ; run with --write after reviewing the plugins" % STAMP)
        return 1
    with open(STAMP, encoding="utf-8") as f:
        stamp = json.load(f).get("pins", {})
    drifts = compare(current, stamp)
    if drifts:
        print(json.dumps(drifts, indent=2))
        print("plugin drift: review the named skills, then restamp with --write")
        return 1
    print("plugin fingerprints match %s" % STAMP)
    return 0


if __name__ == "__main__":
    sys.exit(main())
