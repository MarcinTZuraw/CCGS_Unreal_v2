#!/usr/bin/env python3
"""PreToolUse guard (Bash|PowerShell|Read|Write|Edit|MultiEdit|Glob|Grep): twarde reguły bezpieczeństwa.
Blokuje (exit 2, komunikat na stderr):
  1. odwołania do chronionych lokalizacji (.claude/security/protected-paths.txt; domyślnie PUSTA lista) w ścieżkach i poleceniach,
     po normalizacji (\\ -> /, .., \\\\?\\, /mnt/<litera>, /<litera>/, %-zmienne nie są rozwijane);
  2. polecenia kasujące: Remove-Item/ri, del/erase, rd/rmdir, rimraf, Clear-RecycleBin, shell:RecycleBin, $Recycle.Bin,
     robocopy /MIR|/PURGE, git clean, git checkout -- ., git restore ., git branch -D, rm -r/-f (warianty).
Zamiast kasować: skill /safe-delete (przenosi do _DO_USUNIECIA/). Blokady logowane do production/session-state/security.log.
Tryb: CCGS_GUARD=off wyłącza (tylko dla testów). Awaria parsowania payloadu => exit 0 (fail-open), ale zapis w logu."""
import json, os, re, sys, time

ROOT = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
LOG = os.path.join(ROOT, "production", "session-state", "security.log")


def log(msg):
    try:
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write("%s %s\n" % (time.strftime("%Y-%m-%dT%H:%M:%S"), msg))
    except OSError:
        pass


def protected():
    out = []
    p = os.path.join(ROOT, ".claude", "security", "protected-paths.txt")
    try:
        for ln in open(p, encoding="utf-8"):
            ln = ln.strip()
            if ln and not ln.startswith("#"):
                out.append(ln.replace("\\", "/").lower().rstrip("/"))
    except OSError:
        out = []
    return out


def norm(s):
    s = s.replace("\\\\?\\", "").replace("\\", "/").lower()
    s = re.sub(r"%[0-9a-f]{2}", lambda m: chr(int(m.group(0)[1:], 16)), s)  # %5c %2f
    s = re.sub(r"/+", "/", s) if "://" not in s else s
    while re.search(r"/[^/ ]+/\.\./", s):
        s = re.sub(r"/[^/ ]+/\.\./", "/", s, count=1)
    return s


def hits_protected(text, plist):
    t = norm(text)
    for pr in plist:
        if re.fullmatch(r"[a-z]:", pr):
            d = pr[0]
            pats = [r"(?<![a-z0-9_])%s:(?:/|$|\"|'|\s*[&;|])" % d,
                    r"(?:^|[\s\"'=(;|&:])/%s(?:/|$|\s|\"|')" % d, r"/mnt/%s(?:/|$|\s|\"|')" % d, r"/cygdrive/%s(?:/|$|\s)" % d]
            if any(re.search(p, t) for p in pats):
                return pr
        elif pr and pr in t:
            return pr
    return None


DESTRUCTIVE = [
    (r"(^|[;&|(`{]|/c|\bxargs|-exec|\bdo|\bthen)\s*(remove-item|ri)(\s|$)", "Remove-Item"),
    (r"(^|[;&|(`{]|/c|\bxargs|-exec|\bdo|\bthen)\s*(del|erase)(\s|$)", "del/erase"),
    (r"(^|[;&|(`{]|/c|\bxargs|-exec|\bdo|\bthen)\s*(rd|rmdir)(\s|$)", "rd/rmdir"),
    (r"(^|[;&|(`{]|/c|\bxargs|-exec|\bdo|\bthen)\s*(rimraf)(\s|$)", "rimraf"),
    (r"(^|[\s;&|(])find\b[^;&|]*\s-delete\b", "find -delete"),
    (r"(-exec|\bxargs)\s+(sudo\s+)?(rm|del|rmdir)\b", "masowe rm (-exec/xargs)"),
    (r"clear-recyclebin", "Clear-RecycleBin"),
    (r"shell:recyclebin|\$recycle\.bin|recycler/", "Kosz"),
    (r"robocopy\b.*\s/(mir|purge)\b", "robocopy /MIR|/PURGE"),
    (r"\bgit\b[^;&|]*\bclean\b", "git clean"),
    (r"\bgit\b[^;&|]*\bcheckout\b[^;&|]*\s--\s+(\.|\*)", "git checkout -- ."),
    (r"\bgit\b[^;&|]*\brestore\b[^;&|]*\s(\.|\*)(\s|$)", "git restore ."),
    (r"\bgit\b[^;&|]*\breset\b[^;&|]*--hard", "git reset --hard"),
    (r"(^|[;&|(`{]|/c|\bxargs|-exec|\bdo|\bthen)\s*rm\s+(-[a-z]*r[a-z]*|--recursive)\b", "rm -r"),
    (r"(^|[;&|(`{]|/c|\bxargs|-exec|\bdo|\bthen)\s*rm\s+(-[a-z]*f[a-z]*|--force)\b", "rm -f"),
]


def main():
    if os.environ.get("CCGS_GUARD") == "off":
        return 0
    try:
        data = json.load(sys.stdin)
    except Exception as e:  # noqa
        log("PARSE-ERROR %s" % e)
        return 0
    ti = data.get("tool_input") or {}
    tool = data.get("tool_name", "?")
    texts = []
    for k in ("command", "file_path", "path", "notebook_path", "pattern", "glob"):
        if isinstance(ti.get(k), str):
            texts.append((k, ti[k]))
    plist = protected()
    for k, v in texts:
        base = v
        if k in ("file_path", "path", "notebook_path") and not re.match(r"^([a-z]:|/|\\\\)", v, re.I):
            base = os.path.join(ROOT, v)  # relatywna ścieżka: rozwiąż względem projektu
        h = hits_protected(base, plist) or hits_protected(v, plist)
        if h:
            msg = "ZABLOKOWANE (guard-paths): odwołanie do chronionej lokalizacji '%s' w %s. Zgoda użytkownika wymagana poza sesją agenta." % (h, k)
            log("BLOCK protected=%s tool=%s %s=%r" % (h, tool, k, v[:200]))
            print(msg, file=sys.stderr)
            return 2
    cmd = ti.get("command")
    if isinstance(cmd, str):
        if re.search(r"\bgit\b[^;&|]*\bbranch\b[^;&|]*\s(-[a-zA-Z]*D[a-zA-Z]*|-df|-fd|--delete\s+--force|--force\s+--delete|-d\s+-f|-f\s+-d)(\s|$)", cmd):
            log("BLOCK destructive=git branch -D tool=%s cmd=%r" % (tool, cmd[:200]))
            print("ZABLOKOWANE (guard-paths): git branch -D / wymuszone kasowanie gałęzi. Użyj `git branch -d` (bezpieczne) lub poproś użytkownika.", file=sys.stderr)
            return 2
        c = norm(cmd)
        for rx, name in DESTRUCTIVE:
            if re.search(rx, c):
                log("BLOCK destructive=%s tool=%s cmd=%r" % (name, tool, cmd[:200]))
                print("ZABLOKOWANE (guard-paths): polecenie kasujące/destrukcyjne (%s). Użyj /safe-delete (przeniesienie do _DO_USUNIECIA/); Kosz opróżnia wyłącznie użytkownik." % name, file=sys.stderr)
                return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
