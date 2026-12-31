# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-2.0-only
# CronTimer - cron scheduler and script runner for Enigma2
# Copyright (C) 2026 shark79
#
# This program is free software; you can redistribute it and/or modify it
# under the terms of the GNU General Public License version 2 as published
# by the Free Software Foundation.  It is distributed in the hope that it
# will be useful, but WITHOUT ANY WARRANTY; without even the implied
# warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# file COPYING for details.
# Keeps timers in /etc/cron/crontabs/root in sync WITHOUT touching foreign lines.
# Lines are written in plain crontab style (no marker, no comment).  The exact
# text of every line we wrote (with its timer id) is remembered in STATE_FILE;
# only those exact lines are ever removed or rewritten, and a changed timer
# (on/off, new schedule) is rewritten IN PLACE.  Older versions appended
# "# crontimer:<id>"; such lines are migrated to the plain form automatically.
import json
import os
import random
import shutil
import time

from .cronparser import CronExpr

CRONTAB_FILE = "/etc/cron/crontabs/root"
BACKUP_FILE = "/etc/enigma2/crontab_root.crontimer.bak"
STATE_FILE = "/etc/enigma2/crontimer_lines.json"
MARK = "# crontimer:"


def managed_items(entries):
    """[(timer id, crontab line)] for every timer that lives in the crontab."""
    out = []
    for e in entries:
        if e.get("action") != "command" or not e.get("crontab") or not e.get("id"):
            continue
        cmd = (e.get("arg") or "").replace("\r", " ").replace("\n", " ").strip()
        if not cmd:
            continue
        cmd = cmd.replace("%", "\\%")          # % is special in crontab lines
        expr = CronExpr(e.get("cron", ""))
        sched = expr.normalized()
        raw = e.get("raw")
        if raw:                                 # imported line: keep its own spelling
            try:
                if CronExpr(raw).normalized() == sched:
                    sched = raw
            except Exception:
                pass
        line = "%s %s" % (sched, cmd)
        if not e.get("enabled", True):
            line = "#" + line
        out.append((e["id"], line))
    return out


def managed_lines(entries):
    return [l for _i, l in managed_items(entries)]


def _load_state(path):
    """[(id or None, line)]; understands the old format (plain list of lines)."""
    try:
        with open(path) as f:
            d = json.load(f)
    except Exception:
        return []
    out = []
    if isinstance(d, list):
        for x in d:
            if isinstance(x, (list, tuple)) and len(x) == 2:
                out.append((str(x[0]), str(x[1])))
            elif not isinstance(x, (list, tuple, dict)):
                out.append((None, str(x)))
    return out


def _save_state(path, items):
    tmp = path + ".tmp"
    try:
        with open(tmp, "w") as f:
            json.dump([list(i) for i in items], f, indent=1)
            f.flush()
            os.fsync(f.fileno())
        os.rename(tmp, path)
    except (IOError, OSError):
        pass


def _count(lines):
    c = {}
    for l in lines:
        c[l] = c.get(l, 0) + 1
    return c


def _strip_mark(line):
    i = line.find(MARK)
    if i < 0:
        return None
    return line[:i].rstrip()


def sync_crontab(entries, path=None, backup=None, state=None):
    """Return True if the crontab file was changed."""
    path = path or CRONTAB_FILE
    backup = backup or BACKUP_FILE
    state = state or STATE_FILE
    try:
        with open(path) as f:
            old_text = f.read()
        existed = True
    except (IOError, OSError):
        old_text, existed = "", False
    old_lines = old_text.splitlines()
    items = managed_items(entries)
    new_by_id = dict(items)
    tracked_ids = {}                            # line -> [ids] of our earlier lines
    for tid, tl in _load_state(state):
        tracked_ids.setdefault(tl, []).append(tid)
    legacy = any(MARK in l for l in old_lines)
    if not items and not tracked_ids and not legacy:
        return False                            # nothing of ours: don't touch
    want = _count([l for _i, l in items])
    placed = set()
    kept = []
    for l in old_lines:
        cand = _strip_mark(l)
        if cand is not None:                    # old marked line: migrate
            if want.get(cand, 0) > 0:
                want[cand] -= 1
                kept.append(cand)
            continue
        if want.get(l, 0) > 0:                  # already there: keep in place
            want[l] -= 1
            ids = tracked_ids.get(l)
            if ids:
                placed.add(ids.pop(0))
            kept.append(l)
            continue
        ids = tracked_ids.get(l)
        if ids:                                 # ours, but changed or removed
            tid = ids.pop(0)
            new = new_by_id.get(tid) if tid else None
            if new is not None and tid not in placed and want.get(new, 0) > 0:
                want[new] -= 1
                placed.add(tid)
                kept.append(new)                # rewrite where the old line stood
            continue
        kept.append(l)                          # foreign line: untouched
    for tid, l in items:
        if want.get(l, 0) > 0:
            want[l] -= 1
            kept.append(l)
    new_text = ("\n".join(kept) + "\n") if kept else ""
    if new_text == old_text:
        _save_state(state, items)
        return False
    if existed and not os.path.exists(backup):
        try:
            shutil.copy2(path, backup)
        except (IOError, OSError):
            pass
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    tmp = os.path.join(d, "." + os.path.basename(path) + ".crontimer.tmp")
    with open(tmp, "w") as f:
        f.write(new_text)
    try:
        st = os.stat(path)
        os.chmod(tmp, st.st_mode & 0o7777)
        os.chown(tmp, st.st_uid, st.st_gid)
    except OSError:
        try:
            os.chmod(tmp, 0o600)
        except OSError:
            pass
    os.rename(tmp, path)                        # rename bumps dir mtime -> crond reloads
    _save_state(state, items)
    try:
        os.utime(d, None)
    except OSError:
        pass
    return True


def has_state(state=None):
    return bool(_load_state(state or STATE_FILE))


# ------------------------------------------------------------------ import
def _entry_name(cmd):
    toks = cmd.replace("'", " ").replace('"', " ").split()
    pick = None
    for t in reversed(toks):
        if t.lower().endswith((".sh", ".py")):
            pick = t
            break
    if pick is None and toks:
        pick = toks[0]
    return (os.path.basename(pick) if pick else cmd)[:40] or cmd[:40]


def _parse_line(line):
    """'sched command' -> (sched_text, command) or None for anything else."""
    if line.startswith("@"):
        parts = line.split(None, 1)
        if len(parts) < 2:
            return None
        sched, cmd = parts[0], parts[1].strip()
    else:
        parts = line.split(None, 5)
        if len(parts) < 6:
            return None
        sched, cmd = " ".join(parts[:5]), parts[5].strip()
    if sched.lower() == "@reboot" or not cmd:
        return None
    try:
        CronExpr(sched)
    except Exception:
        return None
    return sched, cmd


def _new_entry(sched, cmd, enabled, tid=None):
    return {"id": tid or "%x%04x" % (int(time.time() * 1000), random.randint(0, 0xffff)),
            "name": _entry_name(cmd), "cron": CronExpr(sched).text,
            "raw": sched, "action": "command", "arg": cmd.replace("\\%", "%"),
            "enabled": enabled, "crontab": True, "imported": True}


def import_crontab(entries, path=None, state=None, adopt=False):
    """Make the entry list follow the crontab file (file = truth).
    - valid foreign lines become new timers (line stays untouched in place)
    - timers we synced earlier whose line was commented/uncommented by hand
      are switched; ones whose line vanished are dropped
    - adopt=True: the timer list was lost, so lines we wrote earlier (known from
      the state file) are turned back into timers instead of being deleted
    Returns True if `entries` changed."""
    path = path or CRONTAB_FILE
    state = state or STATE_FILE
    try:
        with open(path) as f:
            lines = f.read().splitlines()
    except (IOError, OSError):
        return False
    tracked_ids = {}
    for tid, tl in _load_state(state):
        tracked_ids.setdefault(tl, []).append(tid)
    tracked = dict((k, len(v)) for k, v in tracked_ids.items())
    present = []
    for l in lines:
        cand = _strip_mark(l)
        present.append(l if cand is None else cand)
    have = _count(present)
    changed = False
    claimed = {}
    # 1) existing timers that live in the crontab
    for e in list(entries):
        if e.get("action") != "command" or not e.get("crontab"):
            continue
        ml = managed_lines([dict(e, enabled=True)])
        if not ml:
            continue
        on = ml[0]
        off = "#" + on
        if have.get(on, 0) - claimed.get(on, 0) > 0:
            claimed[on] = claimed.get(on, 0) + 1
            if not e.get("enabled", True):
                e["enabled"] = True
                changed = True
        elif have.get(off, 0) - claimed.get(off, 0) > 0:
            claimed[off] = claimed.get(off, 0) + 1
            if e.get("enabled", True):
                e["enabled"] = False
                changed = True
        elif tracked.get(on, 0) or tracked.get(off, 0):
            entries.remove(e)                   # was synced before, now gone
            changed = True
    # 2) lines that are not timers yet
    for l in present:
        if claimed.get(l, 0) > 0:
            claimed[l] -= 1
            continue
        if not l.strip():
            continue
        enabled, body = True, l
        if l.lstrip().startswith("#"):
            if not (adopt and tracked.get(l, 0) > 0):
                continue                        # a comment (or someone's disabled line)
            enabled, body = False, l.lstrip()[1:]
        elif tracked.get(l, 0) > 0 and not adopt:
            continue                            # ours, handled by the sync
        p = _parse_line(body)
        if not p:
            continue
        tid = None
        if tracked_ids.get(l):
            tid = tracked_ids[l].pop(0)
        e = _new_entry(p[0], p[1], enabled, tid)
        if managed_lines([dict(e, enabled=True)]) != [body]:
            continue                            # odd spacing etc.: leave alone
        entries.append(e)
        changed = True
    return changed
