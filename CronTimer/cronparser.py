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
# Minimal, dependency-free cron expression parser (5 fields + @aliases).
#   minute hour day-of-month month day-of-week
# Supports: *  a,b,c  a-b  */n  a-b/n  month/day names (jan, mon, ...)

import re

MONTHS = dict((m, i + 1) for i, m in enumerate(
    "jan feb mar apr may jun jul aug sep oct nov dec".split()))
DAYS = dict((d, i) for i, d in enumerate(
    "sun mon tue wed thu fri sat".split()))

ALIASES = {
    "@yearly": "0 0 1 1 *", "@annually": "0 0 1 1 *",
    "@monthly": "0 0 1 * *", "@weekly": "0 0 * * 0",
    "@daily": "0 0 * * *", "@midnight": "0 0 * * *",
    "@hourly": "0 * * * *",
}

RANGES = [(0, 59, None), (0, 23, None), (1, 31, None),
          (1, 12, MONTHS), (0, 7, DAYS)]


def _val(token, names):
    token = token.strip().lower()
    if names and token in names:
        return names[token]
    return int(token)


def _parse_field(text, lo, hi, names):
    result = set()
    for part in text.split(","):
        part = part.strip().lower()
        if not part:
            raise ValueError("empty field")
        step, has_step = 1, False
        if "/" in part:
            part, s = part.split("/", 1)
            step, has_step = int(s), True
            if step < 1:
                raise ValueError("bad step")
        if part in ("*", "?"):
            start, end = lo, hi
        elif "-" in part:
            a, b = part.split("-", 1)
            start, end = _val(a, names), _val(b, names)
        else:
            start = _val(part, names)
            end = hi if has_step else start
        if start < lo or end > hi or start > end:
            raise ValueError("value out of range")
        result.update(range(start, end + 1, step))
    return result


class CronExpr(object):
    def __init__(self, text):
        text = (text or "").strip()
        text = ALIASES.get(text.lower(), text)
        parts = text.split()
        if len(parts) != 5:
            raise ValueError("need 5 fields: min hour dom mon dow")
        sets = [_parse_field(p, lo, hi, n)
                for p, (lo, hi, n) in zip(parts, RANGES)]
        sets[4] = set(d % 7 for d in sets[4])  # 7 == Sunday == 0
        (self.minutes, self.hours, self.doms,
         self.months, self.dows) = sets
        self.dom_star = parts[2][0] in "*?"
        self.dow_star = parts[4][0] in "*?"
        self.text = text

    def matches(self, tm):
        """tm: time.struct_time (local)."""
        if tm.tm_min not in self.minutes or tm.tm_hour not in self.hours:
            return False
        if tm.tm_mon not in self.months:
            return False
        dom_ok = tm.tm_mday in self.doms
        dow_ok = ((tm.tm_wday + 1) % 7) in self.dows
        # Vixie cron: if both day fields are restricted, either may match
        if not self.dom_star and not self.dow_star:
            return dom_ok or dow_ok
        return dom_ok and dow_ok


def _next_runs(self, count=3, start=None):
    """Next `count` matching datetimes after `start` (default: now)."""
    import datetime
    now = start or datetime.datetime.now()
    out = []
    day = now.replace(hour=0, minute=0, second=0, microsecond=0)
    mins, hrs = sorted(self.minutes), sorted(self.hours)
    for _i in range(800):
        if day.month in self.months:
            dom_ok = day.day in self.doms
            dow_ok = ((day.weekday() + 1) % 7) in self.dows
            if not self.dom_star and not self.dow_star:
                ok = dom_ok or dow_ok
            else:
                ok = dom_ok and dow_ok
            if ok:
                for h in hrs:
                    for m in mins:
                        c = day.replace(hour=h, minute=m)
                        if c > now:
                            out.append(c)
                            if len(out) >= count:
                                return out
        day += datetime.timedelta(days=1)
    return out


CronExpr.next_runs = _next_runs


def _normalized(self):
    """Plain numeric 5-field form that any crond understands."""
    sets = [self.minutes, self.hours, self.doms, self.months, self.dows]
    out = []
    for raw, vals in zip(self.text.split(), sets):
        if raw in ("*", "?"):
            out.append("*")
        elif re.match(r"^\*/\d+$", raw):
            out.append(raw)
        else:
            out.append(",".join(str(n) for n in sorted(vals)))
    return " ".join(out)


CronExpr.normalized = _normalized

DAYNAMES = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
MONTHNAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def _nums(f):
    return all(p.isdigit() for p in f.split(","))


def describe(text, tr=None):
    """Short human-readable description; tr() translates phrases."""
    t = tr or (lambda s: s)
    try:
        e = CronExpr(text)
    except Exception:
        return t("Invalid expression")
    mf, hf, df, mof, wf = e.text.split()
    if mf == "*" and hf == "*":
        when = t("Every minute")
    elif mf.startswith("*/") and hf == "*":
        when = t("Every %s minutes") % mf[2:]
    elif _nums(mf) and hf == "*":
        when = t("Every hour at minute %s") % mf
    elif _nums(mf) and hf.startswith("*/"):
        when = t("Every %s hours at minute %s") % (hf[2:], mf)
    elif _nums(mf) and _nums(hf):
        times = ["%02d:%02d" % (h, m)
                 for h in sorted(e.hours) for m in sorted(e.minutes)]
        when = t("At %s") % (", ".join(times[:6]) + (" ..." if len(times) > 6 else ""))
    else:
        when = t("Minute %s, hour %s") % (mf, hf)
    parts = []
    if wf != "*":
        d = sorted(e.dows)
        if d == [1, 2, 3, 4, 5]:
            parts.append(t("Mon-Fri"))
        else:
            parts.append(", ".join(t(DAYNAMES[i]) for i in d))
    if df != "*":
        parts.append(t("day %s of the month") % df)
    if mof != "*":
        parts.append(t("in %s") % ", ".join(t(MONTHNAMES[i - 1]) for i in sorted(e.months)))
    if not parts:
        parts.append(t("every day"))
    joiner = (" %s " % t("or")) if (wf != "*" and df != "*") else ", "
    return when + ", " + joiner.join(parts)


def validate(text):
    """Return None if valid, else an error string."""
    try:
        CronExpr(text)
        return None
    except Exception as e:
        return str(e)


def bad_field(text):
    """None if `text` is valid; -1 if it has the wrong number of fields;
    else the index (0-4: minute, hour, day, month, weekday) of the first bad field."""
    text = (text or "").strip()
    text = ALIASES.get(text.lower(), text)
    parts = text.split()
    if len(parts) != 5:
        return -1
    for i, (p, (lo, hi, n)) in enumerate(zip(parts, RANGES)):
        try:
            _parse_field(p, lo, hi, n)
        except Exception:
            return i
    return None
