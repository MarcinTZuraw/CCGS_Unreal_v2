#!/usr/bin/env python3
"""toolchain.py - registry of programs hooked up to asset creation (stdlib only).
Spec: docs/TEAM-SYSTEM-SPEC.md section 17. User doc (Polish): docs/TEAM-SYSTEM.md.

  init                                   create production/toolchain.json from the template (never overwrites)
  status                                 one-screen summary per category
  list [--category C] [--json]           list entries
  assign --category C --program P [--license L] [--agents a,b|--add a,b] [--id ID] [--path X] [--notes N]
                                         (producer) hook a program to a category; status -> assigned
  login-confirm --id ID | --category C [--program P]
                                         (producer) the producer logged in and confirms; sets login_confirmed + status ready
  login-reset --id ID | --category C     (producer) login expired: login_confirmed false, status login-required
  decline --category C|--id ID [--reason T]  (producer) consciously no program for the category
  require --agent A --category C [--notify]  exit 0 when ready for A, exit 3 otherwise (message in Polish)
  report [--json] [--strict]             what is still missing (categories, logins, blocked agents)
  brief                                  one short line for the SessionStart hook; silent when nothing is missing
  validate                               check production/toolchain.json (exit 1 on errors)

Exit codes: 0 ok / ready, 1 validate errors, 2 usage or I/O error, 3 not ready (require; report --strict).
No passwords or tokens are ever stored - only the boolean login_confirmed, set by the producer.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import locks as L  # noqa: E402
import team as T  # noqa: E402

ENC = "utf-8"
CATEGORIES = ("modeling", "texturing", "animation", "audio", "music", "vfx", "ui-art", "concept-art",
              "video", "version-control", "other")
LICENSES = ("free", "paid", "subscription", "unknown")
STATUSES = ("unassigned", "assigned", "login-required", "ready", "declined-by-producer")
NAME_RE = T.NAME_RE
PRODUCER_ROLES = ("producer", "user")
SECRET_KEY_RE = re.compile(r"pass|secret|token|has[lł]o|credential|api[_-]?key|pwd", re.I)
ENTRY_KEYS = ("id", "category", "program", "license", "status", "login_confirmed", "owner_agents",
              "path_or_launcher", "notes", "last_checked")
EXIT_NOT_READY = 3

CAT_PL = {"modeling": "modelowanie 3D", "texturing": "teksturowanie", "animation": "animacja", "audio": "dźwięk / SFX",
          "music": "muzyka", "vfx": "efekty wizualne (VFX)", "ui-art": "grafika UI", "concept-art": "concept art",
          "video": "wideo / trailery", "version-control": "kontrola wersji", "other": "inne"}


def today():
    return dt.date.today().isoformat()


def fp_of(root):
    return os.path.join(root, "production", "toolchain.json")


def template_data():
    return {"version": 1, "spec": "1.2",
            "note": "Rejestr podpięć programów do tworzenia zasobów. Edytuj przez tools/toolchain.py; nigdy nie wpisuj haseł.",
            "entries": [{"id": c, "category": c, "program": "", "license": "unknown", "status": "unassigned",
                         "login_confirmed": False, "owner_agents": [], "path_or_launcher": "", "notes": "",
                         "last_checked": ""} for c in CATEGORIES]}


def dumps(data):
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def load(root):
    """Returns data dict, or None when the file is missing. Raises ValueError on invalid JSON."""
    fp = fp_of(root)
    if not os.path.isfile(fp):
        return None
    txt = _read_text(fp)
    if txt is None:
        return None
    d = json.loads(txt)
    if not isinstance(d, dict) or not isinstance(d.get("entries"), list):
        raise ValueError("toolchain.json: brak listy 'entries'")
    return d


_RETRIES = 100          # ~5 s worst case; Windows sharing violations are normally gone in a few ms
_RETRY_SLEEP = 0.05


def _read_text(fp):
    """Read the file, retrying while Windows denies access (a concurrent os.replace / open holds it).
    Returns None if the file vanished. A genuine, persistent PermissionError is still raised."""
    import time
    for i in range(_RETRIES):
        try:
            with open(fp, "r", encoding=ENC) as f:  # strict: a non-UTF-8 file is reported, never rewritten with U+FFFD
                return f.read().lstrip("\ufeff")
        except FileNotFoundError:
            return None
        except PermissionError:
            if i == _RETRIES - 1:
                raise
            time.sleep(_RETRY_SLEEP)


def save(root, data):
    """Atomic write via team.wr: unique temp file (pid + random), flush+fsync, os.replace retried on PermissionError,
    temp file removed on every failure path (the old fixed '<file>.<pid>.tmp' name collided between threads and leaked on a write error)."""
    T.wr(fp_of(root), dumps(data), retries=_RETRIES, retry_sleep=_RETRY_SLEEP)


def mutate(root, fn):
    """Read-modify-write under the same O_EXCL guard-file mutex team.py uses (parallel safe)."""
    fp = fp_of(root)
    with T.mutex(fp, wait=30.0):
        data = load(root)
        if data is None:
            data = template_data()
        res = fn(data)
        save(root, data)
        return res


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:64] or "x"


def covers(entry, agent):
    oa = entry.get("owner_agents") or []
    return agent in oa or "*" in oa


def producer_only(by):
    by = by or os.environ.get("CCGS_AGENT") or "producer"
    if by not in PRODUCER_ROLES:
        raise PermissionError("Tę operację wykonuje tylko producent (lub użytkownik); '%s' nie może jej wykonać. "
                              "Wyślij producentowi wpis: python tools/team.py msg --from %s --to producer --subject \"Podpięcie programu\" --body \"...\"" % (by, by))
    return by


def paid_note(entry):
    if entry.get("license") in ("paid", "subscription"):
        return "Przypomnienie (nie blokada): program '%s' jest płatny/w subskrypcji - upewnij się, że licencja/płatność jest aktualna." % entry.get("program")
    return ""


# ---------------------------------------------------------------- require
def evaluate(data, agent, category):
    """Returns (ok, reason_code, entry). reason: ok|no_file|no_entry|unassigned|declined|not_owner|login."""
    if data is None:
        return False, "no_file", None
    es = [e for e in data["entries"] if isinstance(e, dict) and e.get("category") == category]
    if not es:
        return False, "no_entry", None
    for e in es:
        if e.get("status") == "ready" and e.get("login_confirmed") is True and covers(e, agent):
            return True, "ok", e
    for e in es:
        if e.get("status") in ("assigned", "login-required", "ready") and covers(e, agent):
            return False, "login", e
    for e in es:
        if e.get("status") in ("assigned", "login-required", "ready"):
            return False, "not_owner", e
    for e in es:
        if e.get("status") == "unassigned":
            return False, "unassigned", e
    return False, "declined", es[0]


def block_message(agent, category, reason, e):
    cp = CAT_PL.get(category, category)
    head = "BRAK PODPIĘCIA (kod 3): agent '%s' nie może podjąć pracy w kategorii '%s' (%s)." % (agent, category, cp)
    eid = (e or {}).get("id", category)
    prog = (e or {}).get("program") or "<program>"
    if reason == "no_file":
        why = "Nie ma pliku production/toolchain.json."
        todo = ["python tools/toolchain.py init   (tworzy szablon: wszystkie kategorie 'unassigned')",
                "uruchom /toolchain-setup i podpnij program dla kategorii '%s'" % category]
    elif reason == "no_entry":
        why = "W rejestrze nie ma wpisu dla tej kategorii."
        todo = ["python tools/toolchain.py assign --category %s --program <Program> --license free|paid|subscription --agents %s" % (category, agent),
                "zaloguj się w programie i potwierdź: python tools/toolchain.py login-confirm --category %s" % category]
    elif reason == "unassigned":
        why = "Producent nie podpiął jeszcze żadnego programu dla tej kategorii."
        todo = ["wybierz program (płatny lub darmowy - to bez znaczenia dla agentów; np. Blender, Krita, Audacity, Reaper, Substance, Maya)",
                "python tools/toolchain.py assign --category %s --program <Program> --license free|paid|subscription --agents %s" % (category, agent),
                "zaloguj się w programie i potwierdź: python tools/toolchain.py login-confirm --id %s" % eid,
                "albo wykonaj /toolchain-setup, które poprowadzi Cię krok po kroku"]
    elif reason == "declined":
        why = "Producent odrzucił podpięcie programu dla tej kategorii (declined-by-producer)."
        todo = ["jeśli zmienił zdanie: python tools/toolchain.py assign --category %s --program <Program> --agents %s" % (category, agent),
                "w przeciwnym razie zasoby tej kategorii muszą dostarczyć ludzie lub gotowe pliki - agent ich nie wytworzy"]
    elif reason == "not_owner":
        why = "Program '%s' jest podpięty, ale agent '%s' nie jest na liście owner_agents." % (prog, agent)
        todo = ["python tools/toolchain.py assign --id %s --add %s" % (eid, agent)]
    else:  # login
        why = "Program '%s' jest podpięty, ale producent nie potwierdził zalogowania (login_confirmed=false)." % prog
        todo = ["zaloguj się w programie '%s' na tym komputerze (hasła nigdzie nie zapisuj - ani w repozytorium, ani w czacie)" % prog,
                "potwierdź: python tools/toolchain.py login-confirm --id %s" % eid]
    out = [head, "Powód: " + why, "Co ma zrobić producent:"]
    out += ["  %d. %s" % (i, t) for i, t in enumerate(todo, 1)]
    pn = paid_note(e or {})
    if pn:
        out.append(pn)
    out.append("Agent: NIE podejmuj pracy, nie obchodź blokady i nie generuj zastępczo. Zapisz GAP i powiadom producenta "
               "(.claude/rules/toolchain-protocol.md): dodaj --notify do tego polecenia.")
    return "\n".join(out)


def cmd_require(a, root):
    T.check_name(a.agent)
    if a.category not in CATEGORIES:
        print("ERROR: nieznana kategoria %r (dozwolone: %s)" % (a.category, ", ".join(CATEGORIES)), file=sys.stderr)
        return 2
    data = load(root)
    ok, reason, e = evaluate(data, a.agent, a.category)
    if ok:
        if not a.quiet:
            print("OK: %s gotowy w kategorii %s (program %s, wpis %s)" % (a.agent, a.category, e["program"], e["id"]))
            pn = paid_note(e)
            if pn:
                print(pn)
        return 0
    print(block_message(a.agent, a.category, reason, e))
    if a.notify:
        title = "Brak podpiecia programu: %s (agent %s)" % (a.category, a.agent)
        need = ("Producent: podepnij program dla kategorii %s i zaloguj sie w nim: python tools/toolchain.py assign ... ; "
                "python tools/toolchain.py login-confirm ... (powod: %s). Szczegoly: /toolchain-setup" % (a.category, reason))
        gid = T.gap_add(root, "project", "producer", a.agent if a.agent in T.agent_names(root) else "user", title, need, quiet=True, dedupe=True)
        if gid:
            print("Zapisano GAP %s i powiadomiono producenta (inbox)." % gid)
            if a.agent in T.agent_names(root):
                T.send(root, a.agent, "producer", "Prosba o podpiecie programu: %s" % a.category,
                       "Agent %s zatrzymal prace: brak gotowego podpiecia kategorii %s (powod: %s). GAP: %s. "
                       "Prosze o /toolchain-setup (wybor programu i zalogowanie)." % (a.agent, a.category, reason, gid), kind="gap", ref=gid)
        else:
            print("GAP dla tej kategorii i agenta jest już otwarty (bez duplikatu).")
    return EXIT_NOT_READY


# ---------------------------------------------------------------- validation
def validate_data(data, root=None):
    err, warn = [], []
    if data is None:
        return ["production/toolchain.json nie istnieje (python tools/toolchain.py init)"], warn
    if data.get("version") != 1:
        err.append("version musi wynosić 1")
    names = None
    if root and os.path.isdir(os.path.join(root, ".claude", "agents")):
        names = set(T.agent_names(root))
    seen = set()
    for i, e in enumerate(data.get("entries", [])):
        p = "entries[%d]" % i
        if not isinstance(e, dict):
            err.append("%s: wpis musi być obiektem" % p)
            continue
        eid = e.get("id")
        if not isinstance(eid, str) or not NAME_RE.match(eid):
            err.append("%s: id %r niepoprawne (^[a-z0-9][a-z0-9-]{0,63}$)" % (p, eid))
        elif eid in seen:
            err.append("%s: duplikat id %s" % (p, eid))
        if isinstance(eid, str):  # a list/dict id is unhashable: it was reported above, it must not crash validate
            seen.add(eid)
        p = "entry %s" % (eid if isinstance(eid, str) else i)
        for k in e:
            if SECRET_KEY_RE.search(str(k)):
                err.append("%s: pole %r wygląda na sekret - haseł i tokenów NIE zapisujemy" % (p, k))
            elif k not in ENTRY_KEYS:
                warn.append("%s: nieznane pole %r" % (p, k))
        for k in ENTRY_KEYS:
            if k not in e:
                err.append("%s: brak pola %s" % (p, k))
        if e.get("category") not in CATEGORIES:
            err.append("%s: category %r spoza listy" % (p, e.get("category")))
        if e.get("license") not in LICENSES:
            err.append("%s: license %r spoza listy %s" % (p, e.get("license"), "|".join(LICENSES)))
        st = e.get("status")
        if st not in STATUSES:
            err.append("%s: status %r spoza listy" % (p, st))
        lc = e.get("login_confirmed")
        if not isinstance(lc, bool):
            err.append("%s: login_confirmed musi być bool" % p)
        oa = e.get("owner_agents")
        if not isinstance(oa, list):
            err.append("%s: owner_agents musi być listą" % p)
            oa = []
        for n in oa:
            if n != "*" and not (isinstance(n, str) and NAME_RE.match(n)):
                err.append("%s: nazwa agenta %r niepoprawna" % (p, n))
            elif names is not None and n != "*" and n not in names:
                warn.append("%s: agent %s nie ma pliku w .claude/agents" % (p, n))
        for k in ("program", "path_or_launcher", "notes", "last_checked"):
            if k in e and not isinstance(e[k], str):
                err.append("%s: %s musi być tekstem" % (p, k))
        lcd = e.get("last_checked")
        if isinstance(lcd, str) and lcd and not re.match(r"^\d{4}-\d{2}-\d{2}([T ][0-9:]+Z?)?$", lcd):
            err.append("%s: last_checked %r - użyj YYYY-MM-DD lub ISO" % (p, lcd))
        if st in ("assigned", "login-required", "ready") and not (e.get("program") or "").strip():
            err.append("%s: status %s wymaga niepustego program" % (p, st))
        if st == "ready":
            if lc is not True:
                err.append("%s: ready wymaga login_confirmed=true" % p)
            if not oa:
                err.append("%s: ready wymaga niepustej owner_agents" % p)
        elif lc is True:
            err.append("%s: login_confirmed=true tylko przy statusie ready (jest %s)" % (p, st))
        if st == "assigned" and not oa:
            warn.append("%s: assigned bez owner_agents - nikt nie może użyć programu" % p)
    present = {e.get("category") for e in data.get("entries", []) if isinstance(e, dict)}
    for c in CATEGORIES:
        if c not in present:
            warn.append("brak wpisu dla kategorii %s (python tools/toolchain.py init nie nadpisuje; dodaj przez assign)" % c)
    return err, warn


def cmd_validate(a, root):
    try:
        data = load(root)
    except (ValueError, OSError) as e:
        print("ERROR toolchain.json nie jest poprawnym JSON: %s" % e)
        print("validate: 1 error(s), 0 warning(s)")
        return 1
    err, warn = validate_data(data, root)
    for w in warn:
        print("WARN  " + w)
    for e in err:
        print("ERROR " + e)
    print("validate: %d error(s), %d warning(s)" % (len(err), len(warn)))
    return 1 if err else 0


# ---------------------------------------------------------------- summaries
def category_state(data, c):
    """pending | login | ready | declined  for one category (agent-independent)."""
    es = [e for e in (data or {"entries": []})["entries"] if isinstance(e, dict) and e.get("category") == c]
    if any(e.get("status") == "ready" and e.get("login_confirmed") is True for e in es):
        return "ready"
    if any(e.get("status") in ("assigned", "login-required", "ready") for e in es):
        return "login"
    if es and all(e.get("status") == "declined-by-producer" for e in es):
        return "declined"
    return "pending"


def load_error(root):
    """Text of the load error when production/toolchain.json exists but cannot be read/parsed, else None."""
    try:
        load(root)
        return None
    except (ValueError, OSError) as e:
        return str(e)


def summary(root):
    try:
        data = load(root)
    except (ValueError, OSError):
        data = None
    st = {c: category_state(data, c) for c in CATEGORIES}
    return data, st


CORRUPT = "Rejestr podpięć production/toolchain.json jest USZKODZONY (%s) - napraw go (python tools/toolchain.py validate); do tego czasu żaden agent nie jest gotowy."


def agent_needs(root):
    """Categories each agent needs per hierarchy.json 'tools' that are not ready for it."""
    data, _ = summary(root)
    res = {}
    for n, v in T.load_h(root).get("agents", {}).items():
        for c in v.get("tools", []) or []:
            if c in CATEGORIES:
                ok, reason, e = evaluate(data, n, c)
                if not ok:
                    res.setdefault(n, []).append((c, reason))
    return res


def cmd_status(a, root):
    data, st = summary(root)
    bad = load_error(root)
    if bad:
        print(CORRUPT % bad)
        return 2
    if data is None:
        print("Rejestr podpięć: BRAK pliku production/toolchain.json (python tools/toolchain.py init)")
        return 0
    lab = {"ready": "GOTOWE", "login": "czeka na logowanie", "pending": "NIEPODPIĘTE", "declined": "odrzucone przez producenta"}
    print("Podpięcia programów (%s)" % today())
    for c in CATEGORIES:
        es = [e for e in data["entries"] if isinstance(e, dict) and e.get("category") == c]
        progs = ", ".join("%s[%s,%s]" % (e.get("program") or "-", e.get("license"), e.get("status")) for e in es if e.get("program"))
        print("  %-16s %-26s %s" % (c, lab[st[c]], progs))
    print("Razem: gotowe %d, czeka na logowanie %d, niepodpięte %d, odrzucone %d" % tuple(
        sum(1 for v in st.values() if v == k) for k in ("ready", "login", "pending", "declined")))
    return 0


def cmd_list(a, root):
    data = load(root)
    es = [e for e in (data or {"entries": []})["entries"] if isinstance(e, dict) and (not a.category or e.get("category") == a.category)]
    if a.json:
        print(json.dumps(es, indent=2, ensure_ascii=False))
        return 0
    for e in es:
        print("%-22s %-16s %-14s %-12s login=%-5s agents=%s program=%s" % (
            e.get("id"), e.get("category"), e.get("status"), e.get("license"), str(e.get("login_confirmed")).lower(),
            ",".join(e.get("owner_agents") or []) or "-", e.get("program") or "-"))
    return 0


def cmd_report(a, root):
    data, st = summary(root)
    bad = load_error(root)
    miss = [c for c in CATEGORIES if st[c] == "pending"]
    login = [c for c in CATEGORIES if st[c] == "login"]
    needs = agent_needs(root)
    if a.json:
        print(json.dumps({"file_present": data is not None or bool(bad), "file_error": bad, "unassigned_categories": miss, "login_missing_categories": login,
                          "blocked_agents": {k: [{"category": c, "reason": r} for c, r in v] for k, v in needs.items()}},
                         indent=2, ensure_ascii=False))
    else:
        print("RAPORT PODPIĘĆ PROGRAMÓW")
        if bad:
            print("! " + CORRUPT % bad)
        elif data is None:
            print("! Brak production/toolchain.json - uruchom: python tools/toolchain.py init, potem /toolchain-setup")
        print("Niepodpięte kategorie (%d): %s" % (len(miss), ", ".join(miss) or "brak"))
        print("Podpięte, ale bez potwierdzonego logowania (%d): %s" % (len(login), ", ".join(login) or "brak"))
        if needs:
            print("Agenci, którzy wg hierarchy.json potrzebują programów, a nie mogą pracować:")
            for n, v in sorted(needs.items()):
                print("  %s: %s" % (n, ", ".join("%s (%s)" % x for x in v)))
        if miss or login:
            print("Co zrobić: /toolchain-setup (albo python tools/toolchain.py assign / login-confirm).")
        else:
            print("Wszystkie kategorie rozstrzygnięte.")
    return EXIT_NOT_READY if (a.strict and (bad or miss or login or needs)) else 0


def cmd_brief(a, root):
    if not os.path.isdir(os.path.join(root, "production")):
        return 0
    data, st = summary(root)
    bad = load_error(root)
    if bad:
        print(CORRUPT % bad)
        return 0
    if data is None:
        return 0
    n = sum(1 for v in st.values() if v == "pending")
    w = sum(1 for v in st.values() if v == "login")
    if n or w:
        print("Podpięcia programów: niepodpięte kategorie: %d, czeka na logowanie: %d. Producent: /toolchain-setup (podgląd: python tools/toolchain.py report)." % (n, w))
    return 0


# ---------------------------------------------------------------- mutations
def pick(data, a, prefer=None):
    """One entry by --id, or by --category [--program]; `prefer` narrows a category match to the entries the operation
    applies to (login-confirm: hooked up but not confirmed; login-reset: hooked up). Before, every operation preferred the
    not-ready entries, so login-reset --category picked an unassigned slot instead of the ready program."""
    ents = [e for e in data["entries"] if isinstance(e, dict)]
    if getattr(a, "id", None):
        hit = [e for e in ents if e.get("id") == a.id]
    else:
        hit = [e for e in ents if e.get("category") == a.category]
        if getattr(a, "program", None):
            hit = [e for e in hit if (e.get("program") or "").lower() == a.program.lower()] or hit
        if prefer:
            hit = [e for e in hit if prefer(e)] or hit
    if len(hit) != 1:
        raise ValueError("wskaż jednoznacznie wpis przez --id (dopasowano %d)" % len(hit))
    return hit[0]


def parse_agents(s):
    out = []
    for x in [t.strip() for t in (s or "").split(",") if t.strip()]:
        if x != "*":
            T.check_name(x)
        if x not in out:
            out.append(x)
    return out


def cmd_assign(a, root):
    by = producer_only(a.by)
    if a.category and a.category not in CATEGORIES:
        raise ValueError("nieznana kategoria %r (dozwolone: %s)" % (a.category, ", ".join(CATEGORIES)))
    if a.license and a.license not in LICENSES:
        raise ValueError("license musi być jedną z: %s" % ", ".join(LICENSES))
    agents = parse_agents(a.agents)
    add = parse_agents(a.add)
    out = {}

    def fn(data):
        ents = data["entries"]
        e = None
        if a.id:
            T.check_name(a.id, "id")
            e = next((x for x in ents if x.get("id") == a.id), None)
        else:
            if not a.category:
                raise ValueError("podaj --category albo --id")
            e = next((x for x in ents if x.get("id") == a.category and x.get("status") in ("unassigned", "declined-by-producer")), None)
            if e is None and a.program:
                e = next((x for x in ents if x.get("category") == a.category and (x.get("program") or "").lower() == a.program.lower()), None)
        if e is None:
            if not a.category or not a.program:
                raise ValueError("nowy wpis wymaga --category i --program")
            base = slugify("%s-%s" % (a.category, a.program))
            eid, k = (a.id or base), 2
            while any(x.get("id") == eid for x in ents):
                eid = "%s-%d" % (base[:60], k)
                k += 1
            e = {"id": eid, "category": a.category, "program": "", "license": "unknown", "status": "unassigned",
                 "login_confirmed": False, "owner_agents": [], "path_or_launcher": "", "notes": "", "last_checked": ""}
            ents.append(e)
        changed_program = bool(a.program) and a.program != e.get("program")
        if a.category:
            e["category"] = a.category
        if a.program:
            e["program"] = a.program
        if a.license:
            e["license"] = a.license
        if a.path is not None:
            e["path_or_launcher"] = a.path
        if a.notes is not None:
            e["notes"] = a.notes
        if agents:
            e["owner_agents"] = agents
        for x in add:
            if x not in e["owner_agents"]:
                e["owner_agents"].append(x)
        if not (e.get("program") or "").strip():
            raise ValueError("brak nazwy programu (--program)")
        if e.get("status") != "ready" or changed_program:
            e["status"] = "assigned"
            e["login_confirmed"] = False
        e["last_checked"] = today()
        out["e"] = dict(e)

    mutate(root, fn)
    e = out["e"]
    print("assign: %s -> %s (%s, %s), agenci: %s, status: %s" % (e["id"], e["program"], e["category"], e["license"],
                                                                   ",".join(e["owner_agents"]) or "-", e["status"]))
    if e["status"] != "ready":
        print("Następny krok producenta: zaloguj się w programie, potem: python tools/toolchain.py login-confirm --id %s" % e["id"])
    pn = paid_note(e)
    if pn:
        print(pn)
    return 0


HOOKED = ("assigned", "login-required", "ready")


def _set_state(a, root, label, apply, prefer=None):
    producer_only(a.by)
    out = {}

    def fn(data):
        e = pick(data, a, prefer)
        apply(e)
        e["last_checked"] = today()
        out["e"] = dict(e)
    mutate(root, fn)
    e = out["e"]
    print("%s: %s -> status %s, login_confirmed=%s" % (label, e["id"], e["status"], str(e["login_confirmed"]).lower()))
    return 0


def cmd_login_confirm(a, root):
    def ap(e):
        if e.get("status") not in ("assigned", "login-required", "ready"):
            raise ValueError("wpis %s ma status %s - najpierw assign" % (e.get("id"), e.get("status")))
        if not e.get("owner_agents"):
            raise ValueError("wpis %s nie ma owner_agents - najpierw assign --agents" % e.get("id"))
        e["login_confirmed"] = True
        e["status"] = "ready"
    return _set_state(a, root, "login-confirm", ap, prefer=lambda e: e.get("status") in HOOKED and not (e.get("status") == "ready" and e.get("login_confirmed") is True))


def cmd_login_reset(a, root):
    def ap(e):
        if e.get("status") in ("assigned", "login-required", "ready"):
            e["login_confirmed"] = False
            e["status"] = "login-required"
        else:
            raise ValueError("wpis %s nie jest podpięty" % e.get("id"))
    return _set_state(a, root, "login-reset", ap, prefer=lambda e: e.get("status") in HOOKED)


def cmd_decline(a, root):
    def ap(e):
        e["status"] = "declined-by-producer"
        e["login_confirmed"] = False
        if a.reason:
            e["notes"] = a.reason
    if not a.id and not a.category:
        raise ValueError("podaj --category albo --id")
    return _set_state(a, root, "decline", ap)


def cmd_init(a, root):
    fp = fp_of(root)
    if os.path.exists(fp):
        print("init: production/toolchain.json już istnieje (bez zmian)")
        return 0
    with T.mutex(fp, wait=30.0):
        if not os.path.exists(fp):
            save(root, template_data())
    print("init: utworzono production/toolchain.json (wszystkie kategorie unassigned)")
    return 0


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, OSError, ValueError):
            pass
    ap = argparse.ArgumentParser(prog="toolchain.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add(name, fn, *flags):
        s = sub.add_parser(name)
        for f, kw in flags:
            s.add_argument(f, **kw)
        s.set_defaults(fn=fn)
        return s
    S = {"action": "store_true"}
    add("init", cmd_init)
    add("status", cmd_status)
    add("list", cmd_list, ("--category", {}), ("--json", S))
    add("assign", cmd_assign, ("--category", {}), ("--program", {}), ("--license", {}), ("--agents", {}), ("--add", {}),
        ("--id", {}), ("--path", {}), ("--notes", {}), ("--by", {}))
    add("login-confirm", cmd_login_confirm, ("--id", {}), ("--category", {}), ("--program", {}), ("--by", {}))
    add("login-reset", cmd_login_reset, ("--id", {}), ("--category", {}), ("--program", {}), ("--by", {}))
    add("decline", cmd_decline, ("--id", {}), ("--category", {}), ("--reason", {}), ("--by", {}))
    add("require", cmd_require, ("--agent", {"required": True}), ("--category", {"required": True}), ("--notify", S), ("--quiet", S))
    add("report", cmd_report, ("--json", S), ("--strict", S))
    add("brief", cmd_brief)
    add("validate", cmd_validate)
    a = ap.parse_args(argv)
    try:
        root = L.find_root(a.root)
        return a.fn(a, root)
    except PermissionError as e:
        print("ERROR: %s" % e, file=sys.stderr)
        return 2
    except (OSError, ValueError) as e:
        print("ERROR: %s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
