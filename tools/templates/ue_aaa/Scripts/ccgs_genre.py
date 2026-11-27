#!/usr/bin/env python3
"""__N__ - default genre switch (one config value). Python 3 from the engine or the system, stdlib only.

  python Scripts/ccgs_genre.py show            default genre and the state of every Genre* plugin
  python Scripts/ccgs_genre.py set <genre_id>  write DefaultGenre in Config/DefaultGame.ini, then sync
  python Scripts/ccgs_genre.py sync            BuiltInInitialFeatureState: Active for DefaultGenre and the active
                                               modifiers, Registered for the others
  python Scripts/ccgs_genre.py mod add <id>    activate a modifier (Mod* plugin: open world, online, co-op, ...)
  python Scripts/ccgs_genre.py mod remove <id>

DefaultGenre lives in [/Script/__N__.__N__Settings] of Config/DefaultGame.ini. 01_kompiluj_build.bat and
`ue_run build` run `sync` before compiling, so the .uplugin files always follow the config value.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INI = ROOT / "Config" / "DefaultGame.ini"
SECTION = "[/Script/__N__.__N__Settings]"


def read_ini():
    return INI.read_text(encoding="utf-8")


def genres(text):
    """[(id, plugin)] from the +Genres= lines."""
    return re.findall(r'^\+Genres=\(Id="([a-z_0-9]+)".*?Plugin="([A-Za-z0-9]+)"', text, re.M)


def modifiers(text):
    """[(id, plugin)] from the +Modifiers= lines."""
    return re.findall(r'^\+Modifiers=\(Id="([a-z_0-9]+)".*?Plugin="([A-Za-z0-9]+)"', text, re.M)


def active_modifiers(text):
    sec = text.split(SECTION, 1)
    return re.findall(r"^\+ActiveModifiers=([a-z_0-9]+)\s*$", sec[1].split("\n[", 1)[0], re.M) if len(sec) > 1 else []


def other_genres(text):
    sec = text.split(SECTION, 1)
    return re.findall(r"^\+OtherGenres=([a-z_0-9]+)\s*$", sec[1].split("\n[", 1)[0], re.M) if len(sec) > 1 else []


def default_genre(text):
    sec = text.split(SECTION, 1)
    if len(sec) < 2:
        return None
    m = re.search(r"^DefaultGenre=([a-z_0-9]+)\s*$", sec[1].split("\n[", 1)[0], re.M)
    return m.group(1) if m else None


def uplugin(plugin):
    return ROOT / "Plugins" / "GameFeatures" / plugin / (plugin + ".uplugin")


def sync():
    text = read_ini()
    dg = default_genre(text)
    gs = genres(text)
    if dg not in [g for g, _ in gs]:
        print("CCGS_GENRE ERROR DefaultGenre=%s is not one of %s" % (dg, ", ".join(g for g, _ in gs)))
        return 2
    changed = []
    act = active_modifiers(text)
    oth = other_genres(text)
    for g, plugin, on in [(g, p, g == dg or g in oth) for g, p in gs] + [(m, p, m in act) for m, p in modifiers(text)]:
        p = uplugin(plugin)
        if not p.is_file():
            print("CCGS_GENRE ERROR missing %s" % p.relative_to(ROOT))
            return 2
        raw = p.read_bytes().decode("utf-8")
        data = json.loads(raw)
        want = "Active" if on else "Registered"
        if data.get("BuiltInInitialFeatureState") != want:
            data["BuiltInInitialFeatureState"] = want
            nl = "\r\n" if "\r\n" in raw else "\n"
            p.write_bytes((json.dumps(data, indent="\t").replace("\n", nl) + nl).encode("utf-8"))
            changed.append(plugin)
    print("CCGS_GENRE OK default=%s modifiers=%s changed=%s" % (dg, ",".join(act) or "-", ",".join(changed) or "-"))
    return 0


def set_genre(gid):
    text = read_ini()
    if gid not in [g for g, _ in genres(text)]:
        print("CCGS_GENRE ERROR unknown genre %s (one of %s)" % (gid, ", ".join(g for g, _ in genres(text))))
        return 2
    head, tail = text.split(SECTION, 1)
    body, sep, rest = tail.partition("\n[")
    if re.search(r"^DefaultGenre=", body, re.M):
        body = re.sub(r"^DefaultGenre=[^\r\n]*", "DefaultGenre=" + gid, body, count=1, flags=re.M)
    else:
        body = "\nDefaultGenre=" + gid + body
    INI.write_text(head + SECTION + body + sep + rest, encoding="utf-8", newline="")
    return sync()


def set_mod(op, mid):
    text = read_ini()
    known = [m for m, _ in modifiers(text)]
    if mid not in known:
        print("CCGS_GENRE ERROR unknown modifier %s (one of %s)" % (mid, ", ".join(known) or "-"))
        return 2
    head, tail = text.split(SECTION, 1)
    body, sep, rest = tail.partition("\n[")
    cr = "\r" if "\r\n" in text else ""
    line = "+ActiveModifiers=" + mid
    lines = [l for l in body.split("\n") if l.strip() != line]
    if op == "add":
        lines.insert(len(lines) - (1 if lines and lines[-1].strip() == "" else 0), line + cr)
    INI.write_text(head + SECTION + "\n".join(lines) + sep + rest, encoding="utf-8", newline="")
    return sync()


def show():
    text = read_ini()
    print("DefaultGenre=%s" % default_genre(text))
    for g, plugin in genres(text):
        state = json.loads(uplugin(plugin).read_text(encoding="utf-8")).get("BuiltInInitialFeatureState") if uplugin(plugin).is_file() else "missing"
        print("  %-18s %-22s %s" % (g, plugin, state))
    act = active_modifiers(text)
    for m, plugin in modifiers(text):
        state = json.loads(uplugin(plugin).read_text(encoding="utf-8")).get("BuiltInInitialFeatureState") if uplugin(plugin).is_file() else "missing"
        print("  mod %-14s %-22s %s%s" % (m, plugin, state, " (active)" if m in act else ""))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["sync"]:
        sys.exit(sync())
    if a[:1] == ["set"] and len(a) == 2:
        sys.exit(set_genre(a[1]))
    if a[:1] == ["mod"] and len(a) == 3 and a[1] in ("add", "remove"):
        sys.exit(set_mod(a[1], a[2]))
    if a[:1] == ["show"]:
        sys.exit(show())
    print(__doc__)
    sys.exit(2)
