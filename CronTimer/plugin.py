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
from __future__ import print_function

import json
import os
import random
import shutil
import time

from enigma import (eTimer, eServiceReference, eConsoleAppContainer, getDesktop,
                    eListboxPythonMultiContent, gFont, RT_HALIGN_LEFT,
                    RT_HALIGN_RIGHT, RT_VALIGN_CENTER)
try:
    from enigma import RT_ELLIPSIS
except ImportError:
    RT_ELLIPSIS = 0
try:
    from enigma import BT_SCALE
except ImportError:
    BT_SCALE = 0
from Plugins.Plugin import PluginDescriptor
from Screens.Screen import Screen
from Screens.MessageBox import MessageBox
from Screens.ChoiceBox import ChoiceBox
from Screens.InputBox import InputBox
try:
    from Screens.VirtualKeyBoard import VirtualKeyBoard
except ImportError:                      # very old images
    VirtualKeyBoard = None
from Screens.Standby import Standby, TryQuitMainloop
from Screens import Standby as StandbyModule
from Components.ActionMap import ActionMap
from Components.MenuList import MenuList
from Components.Label import Label
from Components.Pixmap import Pixmap
from Components.Input import Input
from Components.ScrollLabel import ScrollLabel
from Components.ConfigList import ConfigListScreen
from Components.config import ConfigSelection, getConfigListEntry
from Components.MultiContent import MultiContentEntryText, MultiContentEntryPixmapAlphaBlend
from Tools.LoadPixmap import LoadPixmap
try:
    from skin import parseColor
except ImportError:
    parseColor = None

from .cronparser import bad_field, CronExpr, validate, describe, DAYNAMES, MONTHNAMES
from .translations import TR, translate, is_rtl, normalize
from . import updater
from .crontab import sync_crontab, import_crontab, has_state, CRONTAB_FILE

VERSION = "1.6.8"
AUTHOR = "shark79"
LICENSE_NAME = "GPL-2.0"
CONFIG_FILE = "/etc/enigma2/crontimer.json"
SETTINGS_FILE = "/etc/enigma2/crontimer_settings.json"
DEFAULTS = {"language": "auto", "font": 26, "script_dir": "/home/root", "scale": "auto"}
SCRIPT_EXTS = (".sh", ".py")
SET = dict(DEFAULTS)

ACTIONS = [
    ("zap", "Zap to channel"),
    ("standby", "Go to standby"),
    ("wakeup", "Wake up from standby"),
    ("deepstandby", "Deep standby (shutdown)"),
    ("restart", "Restart GUI"),
    ("reboot", "Restart receiver"),
    ("command", "Run shell command"),
    ("message", "Show message"),
]
ACTION_NAMES = dict(ACTIONS)
NEEDS_ARG = ("zap", "command", "message")
# What a timer does while a recording is running ("rec" in the timer, missing = run).
# Only for actions that can disturb a recording and that the plugin runs itself;
# lines in the system crontab are started by crond, which knows no recordings.
REC_ACTIONS = ("zap", "deepstandby", "restart", "reboot", "command")
POWER_ACTIONS = ("deepstandby", "restart", "reboot")
REC_MODES = [("run", "Always run"), ("skip", "Skip while recording"),
             ("wait", "Postpone while recording")]
REC_MARGIN = 20 * 60       # power actions also respect a recording that starts soon
REC_MAX_WAIT = 6 * 3600    # a postponed run is dropped after this time

LANG_CHOICES = [("auto", None), ("en", "English"), ("de", "Deutsch"),
                ("fr", "Français"), ("it", "Italiano"),
                ("ro", "Română"), ("hu", "Magyar"),
                ("ar", "العربية"), ("bg", "Български"), ("hr", "Hrvatski"),
                ("cs", "Čeština"), ("da", "Dansk"), ("nl", "Nederlands"),
                ("et", "Eesti"), ("fi", "Suomi"), ("el", "Ελληνικά"),
                ("ga", "Gaeilge"), ("is", "Íslenska"), ("lv", "Latviešu"),
                ("lt", "Lietuvių"), ("mk", "Македонски"), ("mt", "Malti"),
                ("no", "Norsk"), ("pl", "Polski"), ("pt", "Português"),
                ("ru", "Русский"), ("sr", "Srpski"), ("sk", "Slovenčina"),
                ("sl", "Slovenščina"), ("es", "Español"), ("sq", "Shqip"),
                ("sv", "Svenska"), ("tr", "Türkçe"), ("uk", "Українська")]
FONTS = [(22, "Normal"), (26, "Large"), (30, "Extra large"), (34, "Huge")]
SCALES = [("auto", None), ("1.0", "HD (1280x720)"), ("1.5", "Full HD (1920x1080)"),
          ("2.0", "WQHD (2560x1440)"), ("3.0", "4K UHD (3840x2160)")]
SHORTCUT_DIRS = ["/home/root", "/usr/script", "/usr/scripts", "/media/hdd",
                 "/media/usb", "/etc/enigma2", "/tmp"]

WAKE_SETTLE = 6            # seconds a zap waits after the receiver woke up
PY2 = str is bytes
LOG_FILE = "/tmp/crontimer.log"


def clog(msg):
    """Own log file: Enigma2's stdout is not saved on every image."""
    line = "%s  %s" % (time.strftime("%H:%M:%S"), msg)
    print("[CronTimer] " + msg)
    try:
        with open(LOG_FILE, "a") as f:
            f.write(line + "\n")
    except Exception:
        pass


def _native(o):
    if PY2:
        if isinstance(o, dict):
            return dict((_native(k), _native(v)) for k, v in o.items())
        if isinstance(o, list):
            return [_native(i) for i in o]
        if isinstance(o, unicode):  # noqa: F821
            return o.encode("utf-8")
    return o


# ------------------------------------------------------- settings / i18n
def load_settings():
    try:
        with open(SETTINGS_FILE, "r") as f:
            d = json.load(f)
        if isinstance(d, dict):
            SET.update(_native(d))
    except Exception:
        pass


def save_settings():
    tmp = SETTINGS_FILE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(SET, f, indent=2)
    os.rename(tmp, SETTINGS_FILE)


load_settings()


def current_lang():
    lang = SET.get("language", "auto")
    if lang == "auto":
        try:
            from Components.Language import language
            lang = language.getLanguage()[:2]
        except Exception:
            lang = "en"
    return lang


def _(s):
    return translate(current_lang(), s)


def rtl():
    return is_rtl(current_lang())


def lang_label(code):
    if code == "auto":
        return _("Automatic (box language)")
    return dict(LANG_CHOICES).get(code, code)


def scale_label(code):
    if code == "auto":
        return _("Automatic (%s)") % ("%dx%d" % screen_size())
    return dict(SCALES).get(code, code)


def font_label(size):
    best = min(FONTS, key=lambda f: abs(f[0] - size))
    return _(best[1])


# --------------------------------------------------------------- storage
def new_id():
    return "%x%04x" % (int(time.time() * 1000), random.randint(0, 0xffff))


def load_entries():
    try:
        with open(CONFIG_FILE, "r") as f:
            data = _native(json.load(f))
        if isinstance(data, list):
            for e in data:
                e.setdefault("id", new_id())
            return data
    except IOError:
        pass                                    # no file yet
    except Exception:
        try:                                    # unreadable: keep it for inspection
            shutil.copy2(CONFIG_FILE, CONFIG_FILE + ".bad")
        except Exception:
            pass
    return []


def crontab_sig():
    """Cheap fingerprint of the crontab file, to notice changes made elsewhere."""
    try:
        st = os.stat(CRONTAB_FILE)
        return (st.st_mtime, st.st_size)
    except OSError:
        return None


def save_entries(entries):
    tmp = CONFIG_FILE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(entries, f, indent=2)
        f.flush()
        os.fsync(f.fileno())
    os.rename(tmp, CONFIG_FILE)


# --------------------------------------------------------------- scripts
def list_scripts(folder):
    try:
        names = [n for n in os.listdir(folder)
                 if n.lower().endswith(SCRIPT_EXTS) and "'" not in n
                 and os.path.isfile(os.path.join(folder, n))]
    except OSError:
        names = []
    return sorted(names, key=lambda n: n.lower())


def script_command(path):
    """Command used for the on-screen test run (works without +x)."""
    q = "'%s'" % path
    if path.lower().endswith(".py"):
        return "$(command -v python3 || command -v python) " + q
    return "/bin/sh " + q


def python_bin():
    for p in ("/usr/bin/python3", "/usr/local/bin/python3", "/usr/bin/python"):
        if os.path.exists(p):
            return p
    return "python3"


def _quote(path):
    if all(ch.isalnum() or ch in "_./+@-" for ch in path):
        return path
    return "'%s'" % path


def cron_command(path):
    """Command stored in timers / crontab, same style as hand-written lines:
         /home/root/script.sh
         /usr/bin/python3 /home/root/script.py"""
    if path.lower().endswith(".py"):
        return "%s %s" % (python_bin(), _quote(path))
    return _quote(path)


def make_executable(path):
    """A shell script called directly by crond needs the x bit."""
    try:
        if not path.lower().endswith(".py") and not os.access(path, os.X_OK):
            os.chmod(path, (os.stat(path).st_mode & 0o7777) | 0o111)
    except OSError:
        pass


# ----------------------------------------------------------- cron service
SERVICE_OUT = "/tmp/crontimer_service.txt"


def initscript():
    for n in ("crond", "busybox-cron", "cron"):
        p = "/etc/init.d/" + n
        if os.path.exists(p):
            return p
    return "/etc/init.d/crond"


def service_command(kind):
    if kind == "status":
        return "crontab -l"
    return "%s %s" % (initscript(), kind)


def crond_pids():
    pids = []
    try:
        for d in os.listdir("/proc"):
            if d.isdigit():
                try:
                    with open("/proc/%s/cmdline" % d, "rb") as f:
                        argv0 = f.read().split(b"\0")[0].decode("utf-8", "replace")
                except (IOError, OSError):
                    continue
                if os.path.basename(argv0) in ("crond", "cron"):
                    pids.append(d)
    except OSError:
        pass
    return pids


def service_report(cmd, output):
    pids = crond_pids()
    state = (_("crond: running (PID %s)") % ",".join(pids)) if pids \
        else _("crond: not running")
    return "$ %s\n%s\n\n%s" % (cmd, output.strip() or _("(no output)"), state)


# ------------------------------------------------------------- scheduler
def rec_mode(entry):
    """"run", "skip" or "wait": what to do while a recording is running."""
    action = entry.get("action")
    if action not in REC_ACTIONS or (action == "command" and entry.get("crontab")):
        return "run"
    mode = entry.get("rec")
    return mode if mode in ("skip", "wait") else "run"


def recording_blocks(session, action):
    """True if a recording is running, or starts soon and the action would
    take the receiver or the GUI down."""
    nav = session.nav
    try:
        if nav.RecordTimer.isRecording():
            return True
    except Exception as err:
        print("[CronTimer] record timer check failed: %s" % err)
    try:
        if nav.getRecordings():             # instant recordings, streams
            return True
    except Exception as err:
        print("[CronTimer] recording check failed: %s" % err)
    if action in POWER_ACTIONS:
        try:
            left = nav.RecordTimer.getNextRecordingTime() - time.time()
            return 0 < left < REC_MARGIN    # -1 = no recording planned
        except Exception as err:
            print("[CronTimer] next recording check failed: %s" % err)
    return False


class CronScheduler(object):
    def __init__(self, session):
        self.session = session
        self.entries = []
        self.compiled = {}
        self.containers = []
        self.last_key = None
        self.wake_at = 0
        self.delayed = []
        self.pending = {}                       # timer id -> time it was due
        self.reload()
        self.timer = eTimer()
        try:
            self.timer.callback.append(self.tick)
        except AttributeError:
            self.timer_conn = self.timer.timeout.connect(self.tick)
        self.timer.start(10000, False)

    def reload(self):
        self.entries = load_entries()
        self.compiled = {}
        for i, e in enumerate(self.entries):
            try:
                self.compiled[i] = CronExpr(e.get("cron", ""))
            except Exception as err:
                print("[CronTimer] bad cron '%s': %s" % (e.get("cron"), err))

    def tick(self):
        now = time.localtime()
        if now.tm_year < 2015:
            return
        done = self.run_pending()
        key = (now.tm_year, now.tm_yday, now.tm_hour, now.tm_min)
        if key == self.last_key:
            return
        self.last_key = key
        for i, e in enumerate(self.entries):
            if e.get("action") == "command" and e.get("crontab"):
                continue                        # system crond runs these
            expr = self.compiled.get(i)
            if e.get("enabled", True) and expr and expr.matches(now) \
                    and e.get("id") not in done:
                self.run_due(e)

    def run_due(self, entry):
        """A scheduled run: respects the recording option of the timer."""
        mode = rec_mode(entry)
        if mode != "run" and recording_blocks(self.session, entry.get("action")):
            print("[CronTimer] recording: %s %s" % (mode, entry.get("name")))
            if mode == "wait":                  # several due runs become one
                self.pending.setdefault(entry.get("id"), time.time())
            return
        self.run(entry)

    def run_pending(self):
        """Run postponed timers once the recording is over; returns their ids."""
        done = []
        for eid, since in list(self.pending.items()):
            entry = None
            for e in self.entries:
                if e.get("id") == eid:
                    entry = e
            if entry is None or not entry.get("enabled", True) \
                    or rec_mode(entry) != "wait" \
                    or time.time() - since > REC_MAX_WAIT:
                del self.pending[eid]           # deleted, changed or too late
            elif not recording_blocks(self.session, entry.get("action")):
                del self.pending[eid]
                done.append(eid)
                self.run(entry)
        return done

    def run(self, entry):
        action = entry.get("action")
        arg = entry.get("arg", "")
        print("[CronTimer] run %s: %s %s" % (entry.get("name"), action, arg))
        try:
            if action == "zap":
                self.zap(arg)
            elif action == "standby":
                if not StandbyModule.inStandby:
                    self.session.open(Standby)
            elif action == "wakeup":
                if StandbyModule.inStandby and time.time() - self.wake_at > WAKE_SETTLE:
                    self.wake_at = time.time()
                    StandbyModule.inStandby.Power()
            elif action == "deepstandby":
                self.session.open(TryQuitMainloop, 1)
            elif action == "restart":
                self.session.open(TryQuitMainloop, 3)
            elif action == "reboot":
                self.session.open(TryQuitMainloop, 2)
            elif action == "command":
                c = eConsoleAppContainer()
                self.containers.append(c)
                try:
                    c.appClosed.append(lambda r, c=c: self._done(c))
                except AttributeError:
                    c.appClosed_conn = c.appClosed.connect(
                        lambda r, c=c: self._done(c))
                c.execute(arg)
            elif action == "message":
                self.session.open(MessageBox, arg or entry.get("name", ""),
                                  MessageBox.TYPE_INFO, timeout=15)
        except Exception as err:
            print("[CronTimer] action failed: %s" % err)

    def zap(self, ref):
        """Leaving standby restores the old channel, so a zap that runs at the
        same time as the wake-up (or in standby) waits until the box has settled."""
        delay = 0
        if StandbyModule.inStandby:
            if time.time() - self.wake_at > WAKE_SETTLE:
                self.wake_at = time.time()
                StandbyModule.inStandby.Power()
            delay = WAKE_SETTLE
        else:
            delay = WAKE_SETTLE - (time.time() - self.wake_at)
        if delay <= 0:
            self.session.nav.playService(eServiceReference(ref))
            return
        t = eTimer()

        def fire(t=t):
            if t in self.delayed:
                self.delayed.remove(t)
            try:
                self.session.nav.playService(eServiceReference(ref))
            except Exception as err:
                clog("delayed zap failed: %s" % err)
        try:
            t.callback.append(fire)
        except AttributeError:
            t.timeout_conn = t.timeout.connect(fire)
        self.delayed.append(t)
        t.start(int(delay * 1000) + 500, True)

    def _done(self, c):
        if c in self.containers:
            self.containers.remove(c)


scheduler = None


def sessionstart(reason, session=None, **kwargs):
    global scheduler
    if reason == 0 and session is not None and scheduler is None:
        scheduler = CronScheduler(session)


# ----------------------------------------------------------------- theme
BG, CARD, LINE = "#0b1430", "#101c40", "#1f2f5e"
ACCENT, SEL = "#3d63d8", "#3652b5"
TXT, SUB, DIM = "#e9eefc", "#9aa7e8", "#6b78ad"
HILITE = "#8fb2ff"
GREEN, RED, YELLOW, BLUE = "#34c98c", "#e0534e", "#e2b93b", "#4a78f0"
KEYCOL = {"red": RED, "green": GREEN, "yellow": YELLOW, "blue": BLUE}
TRANSPARENCY = 10          # percent, fixed (not a user setting)
W_HD, H_HD = 1180, 660
IMG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img")


def screen_size():
    try:
        sz = getDesktop(0).size()
        return int(sz.width()), int(sz.height())
    except Exception:
        return 1280, 720


def RES():
    forced = SET.get("scale", "auto")
    if forced != "auto":
        try:
            return float(forced)
        except ValueError:
            pass
    w, h = screen_size()
    return max(0.5, min(w / 1280.0, h / 720.0))


def S(n):
    return int(round(n * RES()))


def fsize():
    try:
        f = int(SET.get("font", 26))
    except Exception:
        f = 26
    return max(18, min(34, f))


def rgb(c):
    return int(c.lstrip("#")[-6:], 16)


def tc(color):
    """Background colour with a fixed 10 % transparency (Enigma2 colours are
    #AARRGGBB, where 00 is opaque), like the EMC mod."""
    return "#%02x%s" % (int(round(255 * TRANSPARENCY / 100.0)), color[1:])


class SB(object):
    """Tiny skin builder: all coordinates in HD pixels, scaled by S()."""

    def __init__(self, W=W_HD, H=H_HD):
        self.W, self.H, self.p = W, H, []

    def bar(self, x, y, w, h, color):
        # zPosition -1: enigma2 creates eLabels AFTER named widgets, so without it
        # they are painted on top of lists / text boxes inside the cards.
        self.p.append('<eLabel position="%d,%d" size="%d,%d" backgroundColor="%s" zPosition="-1" />'
                      % (S(x), S(y), S(w), S(h), color))

    def card(self, x, y, w, h):
        self.bar(x, y, w, h, LINE)
        self.bar(x + 1, y + 1, w - 2, h - 2, tc(CARD))

    def w(self, name, x, y, w, h, font, color=TXT, extra=""):
        if rtl() and "halign" not in extra:
            extra += ' halign="right"'
        self.p.append('<widget name="%s" position="%d,%d" size="%d,%d" font="Regular;%d" '
                      'foregroundColor="%s" transparent="1" zPosition="1" %s />'
                      % (name, S(x), S(y), S(w), S(h), S(font), color, extra))

    def lst(self, name, x, y, w, h, extra=""):
        self.p.append('<widget name="%s" position="%d,%d" size="%d,%d" backgroundColor="%s" '
                      'foregroundColor="%s" backgroundColorSelected="%s" '
                      'foregroundColorSelected="#ffffff" scrollbarMode="showOnDemand" zPosition="1" %s />'
                      % (name, S(x), S(y), S(w), S(h), tc(CARD), TXT, SEL, extra))

    def xml(self, name):
        return ('<screen name="%s" position="center,center" size="%d,%d" backgroundColor="%s" '
                'flags="wfNoBorder" title=" ">%s</screen>'
                % (name, S(self.W), S(self.H), tc(BG), "".join(self.p)))


def frame(sb, f, chip=False):
    W, H = sb.W, sb.H
    sb.bar(0, 0, W, 2, ACCENT)
    sb.bar(0, 2, 1, H - 2, LINE)
    sb.bar(W - 1, 2, 1, H - 2, LINE)
    sb.bar(0, H - 1, W, 1, LINE)
    LW, LH = 21, 46                      # mini traffic light
    if rtl():
        tx = 360 if chip else 22
        sb.w("hdr_title", tx, 10, W - tx - 22, f + 20, f + 6, TXT, 'valign="center"')
        if chip:
            sb.p.append('<widget name="lamp" position="%d,%d" size="%d,%d" alphatest="blend" '
                        'scale="1" zPosition="1" />' % (S(22), S(10), S(LW), S(LH)))
            sb.w("crond", 22 + LW + 10, 14, 300, 36, f - 6, GREEN,
                 'halign="left" valign="center"')
    else:
        sb.w("hdr_title", 22, 10, W - (360 if chip else 44), f + 20, f + 6, TXT,
             'valign="center"')
        if chip:
            sb.p.append('<widget name="lamp" position="%d,%d" size="%d,%d" alphatest="blend" '
                        'scale="1" zPosition="1" />' % (S(W - 22 - LW), S(10), S(LW), S(LH)))
            sb.w("crond", W - 22 - LW - 10 - 300, 14, 300, 36, f - 6, GREEN,
                 'halign="right" valign="center"')
    sb.bar(14, 66, W - 28, 1, LINE)


def footer(sb, colors, f, status=True):
    W, H, m = sb.W, sb.H, 14
    y = H - 74
    # No valign="center" for the key labels: enigma2 centres the ink of each text,
    # so words with descenders (g, p) end up higher than their neighbours.
    # Top-aligned text shares one baseline; the middle of the capitals is about
    # 0.71 * font size below the top and is put on the middle of the colour key.
    kf = f - 6
    ky, kh = y + 19 - 0.71 * kf, 1.45 * kf
    sb.bar(m, y - 6, W - 2 * m, 1, LINE)
    slot = (W - 2 * m) // max(len(colors), 1)
    for i, c in enumerate(colors):
        if rtl():
            x = m + (len(colors) - 1 - i) * slot
            sb.bar(x + slot - 20, y + 12, 14, 14, KEYCOL[c])
            sb.w("key_" + c, x + 6, ky, slot - 34, kh, kf, "#cfd8fa")
        else:
            x = m + i * slot
            sb.bar(x + 6, y + 12, 14, 14, KEYCOL[c])
            sb.w("key_" + c, x + 28, ky, slot - 34, kh, kf, "#cfd8fa")
    if status:
        sb.w("status", m, y + 38, W - 2 * m, 32, f - 10, SUB, 'valign="center"')


def main_geom():
    m, gap, top = 14, 14, 76
    bottom = H_HD - 86
    lw = 690
    rw = W_HD - 2 * m - lw - gap
    if rtl():                                  # mirrored: details left, list right
        return dict(m=m, gap=gap, top=top, bottom=bottom, lw=lw,
                    lx=m + rw + gap, rx=m, rw=rw)
    return dict(m=m, gap=gap, top=top, bottom=bottom, lw=lw,
                lx=m, rx=m + lw + gap, rw=rw)


def main_skin():
    f = fsize()
    g = main_geom()
    sb = SB()
    frame(sb, f, chip=True)
    m, top, bottom, lw = g["m"], g["top"], g["bottom"], g["lw"]
    lx = g["lx"]
    sb.card(lx, top, lw, bottom - top)
    sb.lst("list", lx + 6, top + 6, lw - 12, bottom - top - 12)
    sb.card(g["rx"], top, g["rw"], bottom - top)
    x, w, y = g["rx"] + 18, g["rw"] - 36, top + 14
    sb.w("d_name", x, y, w, f + 10, f + 2, TXT, 'valign="center" wrap="1"')
    y += f + 20
    hf = f - 6                                  # small headings
    vf = f - 4 if f <= 30 else f - 6            # values (keeps "Huge" inside the card)
    hb = hf + 10
    sb.w("d_sched_h", x, y, w, hb, hf, SUB)
    y += hb + 2
    sb.w("d_cron", x, y, w, f + 6, f, HILITE)
    y += f + 8
    lh = vf + 6
    sb.w("d_desc", x, y, w, 2 * lh, vf, TXT, 'wrap="1"')
    y += 2 * lh + 10
    sb.w("d_next_h", x, y, w, hb, hf, SUB)
    y += hb + 2
    sb.w("d_next", x, y, w, 3 * lh + 4, vf, TXT)
    y += 3 * lh + 14
    sb.w("d_act_h", x, y, w, hb, hf, SUB)
    y += hb + 2
    sb.w("d_act", x, y, w, 2 * lh, vf, TXT, 'wrap="1"')
    footer(sb, ["red", "green", "yellow", "blue"], f)
    return sb.xml("CronTimerList")


def list_skin(name, colors):
    f = fsize()
    g = main_geom()
    sb = SB()
    frame(sb, f)
    m, top, bottom = g["m"], g["top"], g["bottom"]
    sb.card(m, top, W_HD - 2 * m, bottom - top)
    sb.lst("list", m + 6, top + 6, W_HD - 2 * m - 12, bottom - top - 12)
    footer(sb, colors, f)
    return sb.xml(name)


def output_skin():
    f = fsize()
    sb = SB()
    frame(sb, f)
    sb.card(14, 76, W_HD - 28, H_HD - 90)
    sb.w("text", 26, 88, W_HD - 52, H_HD - 114, f - 2, TXT)
    return sb.xml("ScriptOutput")


def editor_skin():
    f = fsize()
    g = main_geom()
    sb = SB()
    frame(sb, f)
    m, top, bottom = g["m"], g["top"], g["bottom"]
    cw = 640
    sb.card(m, top, cw, bottom - top)
    sb.lst("config", m + 6, top + 6, cw - 12, bottom - top - 12,
           'font="Regular;%d" secondfont="Regular;%d" itemHeight="%d"'
           % (S(f), S(f), S(f + 16)))
    rx = m + cw + 14
    rw = W_HD - 2 * m - cw - 14
    sb.card(rx, top, rw, bottom - top)
    x, w, y = rx + 18, rw - 36, top + 16
    sb.w("pv_cron", x, y, w, f + 10, f + 2, HILITE, 'valign="center"')
    y += f + 18
    lh = f - 6 + 6
    sb.w("pv_desc", x, y, w, 3 * lh, f - 6, TXT, 'wrap="1"')
    y += 3 * lh + 12
    sb.w("pv_next", x, y, w, 4 * lh + 8, f - 6, SUB)
    footer(sb, ["red", "green", "yellow"], f)
    return sb.xml("CronEditor")


# ------------------------------------------------------------------ rows
_pix = {}


def pix(name):
    if name not in _pix:
        try:
            _pix[name] = LoadPixmap(os.path.join(IMG_DIR, name + ".png"))
        except Exception:
            _pix[name] = None
    return _pix[name]


def timer_row_height(f):
    return f * 2 + 16


def simple_row_height(f):
    return f + 22


def _txt(x, y, w, h, font, text, color, flags):
    return MultiContentEntryText(pos=(S(x), S(y)), size=(S(w), S(h)), font=font,
                                 flags=flags, text=text, color=rgb(color),
                                 color_sel=0xffffff)


ACTION_CODE = {"zap": "ZAP", "standby": "STANDBY", "wakeup": "WAKE",
               "deepstandby": "SHUTDOWN", "restart": "GUI", "reboot": "REBOOT", "command": "CMD",
               "message": "MSG"}


def timer_row(e, f, width):
    rh = timer_row_height(f)
    sw_h = int(f * 1.15)
    sw_w = sw_h * 2
    on = e.get("enabled", True)
    x0 = 12
    tx = x0 + sw_w + 18
    rcol = 130
    # first element = key tuple. A None here makes enigma2 treat the row as
    # NOT selectable, so the cursor can never leave the first row.
    res = [(str(e.get("id") or e.get("name") or "timer"),)]
    png = pix("switch_on" if on else "switch_off")
    name_w = width - tx - rcol - 14
    fl = RT_HALIGN_LEFT | RT_VALIGN_CENTER | RT_ELLIPSIS
    fr = RT_HALIGN_RIGHT | RT_VALIGN_CENTER | RT_ELLIPSIS
    ax = width - rcol - 10                    # x of the action tag column
    if rtl():                                 # mirror the row
        x0 = width - 12 - sw_w
        tx = rcol + 24
        ax = 10
        fl, fr = fr, fl
    if png is not None:
        res.append(MultiContentEntryPixmapAlphaBlend(
            pos=(S(x0), S((rh - sw_h) // 2)), size=(S(sw_w), S(sw_h)),
            png=png, flags=BT_SCALE))
    res.append(_txt(tx, 6, name_w, f + 8, 0, e.get("name", "?"), TXT if on else DIM, fl))
    res.append(_txt(tx, 8 + f + 6, name_w, f - 6, 1, e.get("cron", ""),
                    "#aab6ee" if on else DIM, fl))
    code = ACTION_CODE.get(e.get("action"), "")
    res.append(_txt(ax, 6, rcol, f + 8, 1, code, "#aab6ee" if on else DIM, fr))
    if e.get("crontab") and e.get("action") == "command":
        res.append(_txt(ax, 8 + f + 6, rcol, f - 6, 1, "crontab", GREEN, fr))
    return res


def simple_row(width, rh, left, right="", right_color=HILITE, left_color=TXT):
    """rh = row height in HD px; text boxes must be exactly as tall as the row,
    otherwise vertically centred text lands outside the visible row."""
    res = [(str(left),)]                      # key tuple, never None (see timer_row)
    if rtl():
        res.append(_txt(width - 16 - (width - 230), 0, width - 230, rh, 0, left, left_color,
                        RT_HALIGN_RIGHT | RT_VALIGN_CENTER | RT_ELLIPSIS))
        if right:
            res.append(_txt(16, 0, 384, rh, 1, right, right_color,
                            RT_HALIGN_LEFT | RT_VALIGN_CENTER | RT_ELLIPSIS))
        return res
    res.append(_txt(16, 0, width - 230, rh, 0, left, left_color,
                    RT_HALIGN_LEFT | RT_VALIGN_CENTER | RT_ELLIPSIS))
    if right:
        res.append(_txt(width - 400, 0, 384, rh, 1, right, right_color,
                        RT_HALIGN_RIGHT | RT_VALIGN_CENTER | RT_ELLIPSIS))
    return res


class RowList(MenuList):
    def __init__(self, rh, f1, f2):
        MenuList.__init__(self, [], False, eListboxPythonMultiContent)
        self.l.setFont(0, gFont("Regular", S(f1)))
        self.l.setFont(1, gFont("Regular", S(f2)))
        self.l.setItemHeight(S(rh))


def set_header(screen, text):
    screen.setTitle(text)
    screen["hdr_title"].setText(text)


def list_width(pad=12 + 20):
    return W_HD - 2 * 14 - pad


# ------------------------------------------------------------ script UI
def ask_text(session, callback, title, text="", maxsize=250):
    """Text entry. The on-screen keyboard works on every remote; the stock
    InputBox (multi-tap) only accepted one character on some images."""
    if VirtualKeyBoard is not None:
        session.openWithCallback(callback, VirtualKeyBoard, title=title, text=text)
    else:
        session.openWithCallback(callback, InputBox, title=title, text=text,
                                 maxSize=maxsize, type=Input.TEXT)


def cron_problem(text):
    """Translated, short reason why a cron text is invalid ('' if it is valid)."""
    idx = bad_field(text)
    if idx is None:
        return ""
    if idx < 0:
        return _("Cron: min hour dom mon dow")
    return [_("Minute"), _("Hour"), _("Day of month"), _("Month"), _("Weekday")][idx]


def about_text():
    return "\n".join([
        "%s   %s %s" % (_("Cron Timer"), _("Version"), VERSION),
        _("Cron scheduler and script runner for Enigma2"),
        "",
        "%s:" % _("Idea, design and testing"),
        "    " + AUTHOR,
        "",
        _("Code written with Claude"),
        "",
        "%s: %s" % (_("License"), LICENSE_NAME),
        _("Free software, provided without any warranty."),
        "",
        "/usr/lib/enigma2/python/Plugins/Extensions/CronTimer/COPYING",
    ])


class ConfirmBox(Screen):
    """Own Yes/No (or OK) dialog: stock MessageBox shows its title and buttons in
    the box language, not in the plugin language."""

    def __init__(self, session, title, text, yes_no=True, default_yes=False):
        f = fsize() - 2
        nrow = 2 if yes_no else 1
        rh = f + 16
        lh = nrow * rh + 12
        W = 720
        H = 200 + lh + (46 if yes_no else 14)
        sb = SB(W=W, H=H)
        frame(sb, f)
        sb.card(14, 76, W - 28, 112)
        sb.w("msg", 28, 82, W - 56, 100, f - 4, TXT, 'wrap="1" valign="center"')
        sb.card(14, 198, W - 28, lh)
        sb.lst("list", 20, 204, W - 40, nrow * rh)
        if yes_no:
            sb.w("status", 20, H - 40, W - 40, 32, f - 8, SUB, 'valign="center"')
        self.skin = sb.xml("ConfirmBox")
        Screen.__init__(self, session)
        self.yes_no = yes_no
        self.start_idx = 0 if (default_yes or not yes_no) else 1
        self["hdr_title"] = Label("")
        set_header(self, title)
        self["msg"] = Label(text)
        self["status"] = Label(_("OK: select   EXIT: cancel") if yes_no else "")
        self["list"] = RowList(rh, f, f - 6)
        rows = [simple_row(W - 64, rh, _("Yes") if yes_no else "OK")]
        if yes_no:
            rows.append(simple_row(W - 64, rh, _("No")))
        self["list"].setList(rows)
        self["list"].moveToIndex(self.start_idx)
        self.onLayoutFinish.append(self.preselect)     # list has no instance before
        self["actions"] = ActionMap(
            ["OkCancelActions", "DirectionActions"], {
                "ok": self.ok, "cancel": self.cancel,
                "up": self["list"].up, "down": self["list"].down,
                "left": self["list"].up, "right": self["list"].down,
            }, -1)

    def preselect(self):
        try:
            self["list"].moveToIndex(self.start_idx)
        except Exception:
            pass

    def ok(self):
        if self.yes_no:
            self.close(self["list"].getSelectionIndex() == 0)
        else:
            self.close(True)

    def cancel(self):
        self.close(False if self.yes_no else True)


class ScriptOutput(Screen):
    def __init__(self, session, title, text):
        self.skin = output_skin()
        Screen.__init__(self, session)
        self["hdr_title"] = Label("")
        set_header(self, title)
        self["text"] = ScrollLabel(text)
        self["actions"] = ActionMap(
            ["OkCancelActions", "DirectionActions"], {
                "ok": self.close, "cancel": self.close,
                "up": self["text"].pageUp, "down": self["text"].pageDown,
            }, -1)


class ListNav(object):
    """Up/Down/page keys for the screen's ["list"]."""

    def _nav(self, how):
        lst = self["list"]
        try:
            getattr(lst, {"up": "up", "down": "down", "pgup": "pageUp", "pgdn": "pageDown"}[how])()
        except Exception as err:
            inst = getattr(lst, "instance", None)
            if inst is not None:
                inst.moveSelection({"up": inst.moveUp, "down": inst.moveDown,
                                    "pgup": inst.pageUp, "pgdn": inst.pageDown}[how])
            else:
                clog("list navigation failed: %s" % err)

    def nav_up(self):
        self._nav("up")

    def nav_down(self):
        self._nav("down")

    def nav_pgup(self):
        self._nav("pgup")

    def nav_pgdn(self):
        self._nav("pgdn")


class DirPicker(ListNav, Screen):
    def __init__(self, session, start="/"):
        f = fsize()
        self.skin = list_skin("DirPicker", ["red", "green", "yellow"])
        Screen.__init__(self, session)
        self.path = start if os.path.isdir(start) else "/"
        self.names = []
        self["hdr_title"] = Label("")
        self["list"] = RowList(simple_row_height(f), f, f - 8)
        self["status"] = Label("")
        self["key_red"] = Label(_("Cancel"))
        self["key_green"] = Label(_("Select this folder"))
        self["key_yellow"] = Label(_("Shortcuts"))
        self["actions"] = ActionMap(
            ["OkCancelActions", "ColorActions", "DirectionActions"], {
                "up": self.nav_up,
                "down": self.nav_down,
                "left": self.nav_pgup,
                "right": self.nav_pgdn,
                "ok": self.enter,
                "cancel": self.close,
                "red": self.close,
                "green": self.select,
                "yellow": self.shortcuts,
            }, -1)
        self.fill()

    def fill(self):
        try:
            names = sorted(n for n in os.listdir(self.path)
                           if not n.startswith(".")
                           and os.path.isdir(os.path.join(self.path, n)))
        except OSError:
            names = []
        self.names = ([".."] if self.path != "/" else []) + names
        w, rh = list_width(), simple_row_height(fsize())
        self["list"].setList([
            simple_row(w, rh, n + "/" if n != ".." else "..",
                       left_color=SUB if n == ".." else TXT) for n in self.names])
        self["status"].setText(_("Folder: %s") % self.path)
        set_header(self, _("Select folder"))

    def enter(self):
        if not self.names:
            return
        n = self.names[self["list"].getSelectionIndex()]
        if n == "..":
            target = os.path.dirname(self.path.rstrip("/")) or "/"
        else:
            target = os.path.join(self.path, n)
        if os.path.isdir(target) and os.access(target, os.R_OK):
            self.path = target
            self.fill()

    def select(self):
        self.close(self.path)

    def shortcuts(self):
        items = [(p, p) for p in SHORTCUT_DIRS if os.path.isdir(p)]
        self.session.openWithCallback(self.jump, ChoiceBox,
                                      title=_("Shortcuts"), list=items)

    def jump(self, choice=None):
        if choice:
            self.path = choice[1]
            self.fill()


class ScriptList(ListNav, Screen):
    def __init__(self, session):
        f = fsize()
        self.skin = list_skin("ScriptList", ["red", "green", "yellow"])
        Screen.__init__(self, session)
        self.dir = SET.get("script_dir", "/home/root")
        self.names = []
        self.container = None
        self.output = ""
        self.running = None
        self["hdr_title"] = Label("")
        self["list"] = RowList(simple_row_height(f), f, f - 8)
        self["status"] = Label("")
        self["key_red"] = Label(_("Close"))
        self["key_green"] = Label(_("Use in timer"))
        self["key_yellow"] = Label(_("Folder"))
        self["actions"] = ActionMap(
            ["OkCancelActions", "ColorActions", "DirectionActions"], {
                "up": self.nav_up,
                "down": self.nav_down,
                "left": self.nav_pgup,
                "right": self.nav_pgdn,
                "ok": self.test,
                "cancel": self.cancel,
                "red": self.cancel,
                "green": self.use_in_timer,
                "yellow": self.pick_folder,
            }, -1)
        self.refresh()

    def refresh(self):
        self.names = list_scripts(self.dir)
        w, rh = list_width(), simple_row_height(fsize())
        self["list"].setList([
            simple_row(w, rh, n, n[n.rfind("."):].lower(),
                       GREEN if n.lower().endswith(".sh") else YELLOW)
            for n in self.names])
        self["status"].setText(_("OK: test-run script   (%d found)") % len(self.names))
        set_header(self, _("Scripts in %s") % self.dir)

    def selected(self):
        if not self.names:
            return None
        return self.names[self["list"].getSelectionIndex()]

    def test(self):
        name = self.selected()
        if not name or self.running:
            return
        self.session.openWithCallback(
            lambda ok: ok and self.start(name), ConfirmBox,
            _("Scripts"), _("Run %s now?") % name, True, False)

    def start(self, name):
        self.running, self.output = name, ""
        self["status"].setText(_("Running %s ... (EXIT to abort)") % name)
        c = self.container = eConsoleAppContainer()
        try:
            c.dataAvail.append(self.got_data)
            c.appClosed.append(self.finished)
        except AttributeError:
            c.dataAvail_conn = c.dataAvail.connect(self.got_data)
            c.appClosed_conn = c.appClosed.connect(self.finished)
        c.execute(script_command(os.path.join(self.dir, name)) + " 2>&1")

    def got_data(self, data):
        if isinstance(data, bytes) and not PY2:
            data = data.decode("utf-8", "replace")
        self.output += data
        if len(self.output) > 20000:
            self.output = self.output[-20000:]

    def finished(self, retval):
        name, self.running, self.container = self.running, None, None
        self.refresh()
        text = self.output.strip() or _("(no output)")
        self.session.open(ScriptOutput, _("%s  [exit %s]") % (name, retval), text)

    def use_in_timer(self):
        name = self.selected()
        if name:
            self.close(os.path.join(self.dir, name))

    def pick_folder(self):
        if self.running:
            return
        self.session.openWithCallback(self.folder_picked, DirPicker, self.dir)

    def folder_picked(self, path=None):
        if path:
            SET["script_dir"] = path
            try:
                save_settings()
            except Exception:
                pass
            self.dir = path
            self.refresh()

    def cancel(self):
        if self.container:
            self.container.kill()
            return
        self.close(None)


# -------------------------------------------------------------- settings
class SettingsScreen(ListNav, Screen):
    def __init__(self, session):
        f = fsize()
        self.skin = list_skin("SettingsScreen", ["red"])
        Screen.__init__(self, session)
        self.changed = False
        self["hdr_title"] = Label("")
        self["list"] = RowList(simple_row_height(f) + 8, f, f - 8)
        self["status"] = Label("")
        self["key_red"] = Label(_("Close"))
        self["actions"] = ActionMap(
            ["OkCancelActions", "ColorActions", "DirectionActions"], {
                "up": self.nav_up,
                "down": self.nav_down,
                "left": self.nav_pgup,
                "right": self.nav_pgdn,
                "ok": self.ok,
                "cancel": self.leave,
                "red": self.leave,
            }, -1)
        self.refresh()

    def refresh(self):
        set_header(self, _("Settings"))
        self["key_red"].setText(_("Close"))
        self["status"].setText(_("OK: change setting"))
        w, rh = list_width(), simple_row_height(fsize()) + 8
        rows = [
            simple_row(w, rh, _("Language"), lang_label(SET.get("language", "auto"))),
            simple_row(w, rh, _("Font size"), font_label(fsize())),
            simple_row(w, rh, _("Script folder"), SET.get("script_dir", "/home/root")),
            simple_row(w, rh, _("Screen size"), scale_label(SET.get("scale", "auto"))),
        ]
        try:
            idx = self["list"].getSelectionIndex()
        except Exception:
            idx = 0
        self["list"].setList(rows)
        self["list"].moveToIndex(idx)

    def store(self, key, value):
        SET[key] = value
        self.changed = True
        try:
            save_settings()
        except Exception as err:
            self.session.open(ConfirmBox, _("Cron Timer"), _("Save failed: %s") % err, False)
        self.refresh()

    def ok(self):
        i = self["list"].getSelectionIndex()
        if i == 0:
            items = [(lang_label(c), c) for c, _n in LANG_CHOICES]
            self.session.openWithCallback(
                lambda ch: ch and self.store("language", ch[1]),
                ChoiceBox, title=_("Language"), list=items)
        elif i == 1:
            items = [(_(label), size) for size, label in FONTS]
            self.session.openWithCallback(
                lambda ch: ch and self.store("font", ch[1]),
                ChoiceBox, title=_("Font size"), list=items)
        elif i == 2:
            self.session.openWithCallback(
                lambda p: p and self.store("script_dir", p),
                DirPicker, SET.get("script_dir", "/home/root"))
        elif i == 3:
            items = [(scale_label(c), c) for c, _n in SCALES]
            self.session.openWithCallback(
                lambda ch: ch and self.store("scale", ch[1]),
                ChoiceBox, title=_("Screen size"), list=items)

    def leave(self):
        self.close(self.changed)


# ------------------------------------------------------------ cron editor
PRESETS = [
    ("custom", "Custom (use the fields below)", None),
    ("every_min", "Every minute", ("*", "*", "*", "*", "*")),
    ("hourly", "Hourly (at :00)", ("0", "*", "*", "*", "*")),
    ("daily", "Daily at 03:00", ("0", "3", "*", "*", "*")),
    ("workdays", "Mon-Fri at 07:30", ("30", "7", "*", "*", "1-5")),
    ("weekly", "Weekly, Monday 03:00", ("0", "3", "*", "*", "1")),
    ("monthly", "Monthly, 1st at 03:00", ("0", "3", "1", "*", "*")),
]
PRESET_MAP = dict((k, v) for k, _l, v in PRESETS if v)
LONG_DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday",
             "Thursday", "Friday", "Saturday"]


def minute_choices():
    c = [("*", _("Every minute"))]
    c += [("*/%d" % n, _("Every %s minutes") % n) for n in (2, 5, 10, 15, 20, 30)]
    c += [(str(n), _("At minute %s") % ("%02d" % n)) for n in range(60)]
    return c


def hour_choices():
    c = [("*", _("Every hour"))]
    c += [("*/%d" % n, _("Every %s hours") % n) for n in (2, 3, 4, 6, 8, 12)]
    c += [(str(n), _("At %s:xx") % ("%02d" % n)) for n in range(24)]
    return c


def dom_choices():
    return [("*", _("Every day of the month"))] + \
           [(str(n), _("Day %s") % n) for n in range(1, 32)]


def month_choices():
    return [("*", _("Every month"))] + \
           [(str(i + 1), _(n)) for i, n in enumerate(MONTHNAMES)]


def dow_choices():
    c = [("*", _("Every day of the week")), ("1-5", _("Monday to Friday")),
         ("0,6", _("Weekend (Sat, Sun)"))]
    c += [(str(i), _(LONG_DAYS[i])) for i in (1, 2, 3, 4, 5, 6, 0)]
    return c


FIELD_SPECS = [
    ("Minute", minute_choices),
    ("Hour", hour_choices),
    ("Day of month", dom_choices),
    ("Month", month_choices),
    ("Day of week", dow_choices),
]


def fmt_dt(dt):
    return "%s %s" % (_(DAYNAMES[(dt.weekday() + 1) % 7]),
                      dt.strftime("%d.%m.%Y  %H:%M"))


class CronEditor(Screen, ConfigListScreen):
    def __init__(self, session, cron="*/5 * * * *"):
        self.skin = editor_skin()
        Screen.__init__(self, session)
        self["hdr_title"] = Label("")
        set_header(self, _("Schedule"))
        if validate(cron):
            cron = "*/5 * * * *"
        self.rows = []
        ConfigListScreen.__init__(self, [], session=session)
        self["pv_cron"] = Label("")
        self["pv_desc"] = Label("")
        self["pv_next"] = Label("")
        self["status"] = Label(_("LEFT/RIGHT: change   OK: pick from list"))
        self["key_red"] = Label(_("Cancel"))
        self["key_green"] = Label(_("Save"))
        self["key_yellow"] = Label(_("Type cron text"))
        self["editor_actions"] = ActionMap(
            ["ColorActions", "OkCancelActions"], {
                "green": self.save,
                "red": self.cancel_editor,
                "yellow": self.raw_edit,
                "cancel": self.cancel_editor,
            }, -2)
        self.build(cron)

    def build(self, text):
        parts = CronExpr(text).text.split()
        self.rows = []
        match = "custom"
        for key, _label, vals in PRESETS:
            if vals and list(vals) == parts:
                match = key
        self.last_preset = match
        pchoices = [(k, _(l)) for k, l, _v in PRESETS]
        self.preset = ConfigSelection(choices=pchoices, default=match)
        self.rows.append((_("Preset"), self.preset, pchoices))
        self.fields = []
        for (label, fn), val in zip(FIELD_SPECS, parts):
            choices = fn()
            if val not in [k for k, _d in choices]:
                choices.insert(0, (val, _("Custom: %s") % val))
            cfg = ConfigSelection(choices=choices, default=val)
            self.fields.append(cfg)
            self.rows.append((_(label), cfg, choices))
        self.list = [getConfigListEntry(l, c) for l, c, _ch in self.rows]
        self["config"].setList(self.list)
        self.update(refresh=False)

    def current_text(self):
        return " ".join(f.value for f in self.fields)

    def refresh_list(self):
        idx = self["config"].getCurrentIndex()
        self["config"].setList(self.list)
        try:
            self["config"].setCurrentIndex(idx)
        except AttributeError:
            self["config"].instance.moveSelectionTo(idx)

    def update(self, refresh=True):
        p = self.preset.value
        redraw = False
        if p != self.last_preset:
            self.last_preset = p
            if p in PRESET_MAP:
                for cfg, val in zip(self.fields, PRESET_MAP[p]):
                    cfg.value = val
                redraw = True
        elif p in PRESET_MAP and self.current_text() != " ".join(PRESET_MAP[p]):
            self.preset.value = self.last_preset = "custom"
            redraw = True
        if redraw and refresh:
            self.refresh_list()
        self.show_preview()

    def show_preview(self):
        text = self.current_text()
        err = validate(text)
        self["pv_cron"].setText(text)
        if err:
            self["pv_desc"].setText(_("Invalid: %s") % cron_problem(text))
            self["pv_next"].setText("")
            return
        runs = CronExpr(text).next_runs(3)
        nxt = "\n".join(fmt_dt(r) for r in runs) if runs else _("never")
        self["pv_desc"].setText(describe(text, _))
        self["pv_next"].setText("%s\n%s" % (_("Next runs:"), nxt))

    def keyLeft(self):
        ConfigListScreen.keyLeft(self)
        self.update()

    def keyRight(self):
        ConfigListScreen.keyRight(self)
        self.update()

    def keyNumberGlobal(self, number):
        ConfigListScreen.keyNumberGlobal(self, number)
        self.update()

    def keyOK(self):
        idx = self["config"].getCurrentIndex()
        label, cfg, choices = self.rows[idx]
        keys = [k for k, _d in choices]
        sel = keys.index(cfg.value) if cfg.value in keys else 0
        items = [(d, k) for k, d in choices]

        def picked(choice, cfg=cfg):
            if choice is not None:
                cfg.value = choice[1]
                self.update()
                self.refresh_list()
        try:
            self.session.openWithCallback(
                picked, ChoiceBox, title=label, list=items, selection=sel)
        except TypeError:
            self.session.openWithCallback(
                picked, ChoiceBox, title=label, list=items)

    def keyCancel(self):
        self.close(None)

    def cancel_editor(self):
        self.close(None)

    def save(self):
        text = self.current_text()
        if validate(text):
            return
        self.close(text)

    def raw_edit(self):
        ask_text(self.session, self.got_raw, _("Cron: min hour dom mon dow"),
                 self.current_text(), 60)

    def got_raw(self, value=None):
        if value is None:
            return
        err = validate(value)
        if err:
            self.session.open(ConfirmBox, _("Cron Timer"), _("Invalid cron expression: %s") % cron_problem(value), False)
            return
        self.build(value.strip())


# -------------------------------------------------------------- main list
class CronTimerList(ListNav, Screen):
    def __init__(self, session):
        f = fsize()
        self.skin = main_skin()
        Screen.__init__(self, session)
        self.entries = load_entries()
        self.cron_sig = None
        self.auto_import()
        self.svc = None
        self.row_w = main_geom()["lw"] - 12 - 22
        self["hdr_title"] = Label("")
        set_header(self, "%s  v%s" % (_("Cron Timer"), VERSION))
        self["crond"] = Label("")
        self["lamp"] = Pixmap()
        self["list"] = RowList(timer_row_height(f), f, f - 6)
        self["d_name"] = Label("")
        self["d_sched_h"] = Label(_("Schedule"))
        self["d_cron"] = Label("")
        self["d_desc"] = Label("")
        self["d_next_h"] = Label(_("Next runs:"))
        self["d_next"] = Label("")
        self["d_act_h"] = Label(_("Action"))
        self["d_act"] = Label("")
        self["status"] = Label(_("OK: on/off   MENU: crond/settings   INFO: run now   BLUE: scripts"))
        self["key_red"] = Label(_("Delete"))
        self["key_green"] = Label(_("Add"))
        self["key_yellow"] = Label(_("Edit"))
        self["key_blue"] = Label(_("Scripts"))
        self["actions"] = ActionMap(
            ["OkCancelActions", "ColorActions", "MenuActions",
             "InfobarEPGActions", "DirectionActions"], {
                "up": self.nav_up,
                "down": self.nav_down,
                "left": self.nav_pgup,
                "right": self.nav_pgdn,
                "ok": self.toggle,
                "cancel": self.close,
                "red": self.delete,
                "green": self.add,
                "yellow": self.edit,
                "menu": self.open_menu,
                "blue": self.open_scripts,
                "showEventInfo": self.run_now,
            }, -1)
        sel = getattr(self["list"], "onSelectionChanged", None)
        if sel is not None:
            sel.append(self.update_details)
        self.onLayoutFinish.append(self.update_crond)
        self.refresh()

    def update_crond(self):
        pids = crond_pids()
        active = any(e.get("enabled", True) for e in self.entries)
        if not pids:
            state, color, text = "red", RED, "crond  %s" % _("stopped")
        elif not active:            # running, but nothing would ever fire
            state, color, text = "yellow", YELLOW, "crond: %s" % _("no active timers")
        else:
            state, color, text = "green", GREEN, "crond  %s" % _("running")
        self["crond"].setText(text)
        try:
            self["crond"].instance.setForegroundColor(parseColor(color))
        except Exception:
            pass
        try:
            self["lamp"].instance.setPixmap(pix("lamp_" + state))
        except Exception:
            pass

    def update_details(self):
        i = self.current()
        if i is None:
            for k in ("d_name", "d_cron", "d_next", "d_act"):
                self[k].setText("")
            self["d_desc"].setText(_("No timers yet. Press GREEN to add one."))
            return
        e = self.entries[i]
        cron = e.get("cron", "")
        bad = validate(cron)
        self["d_name"].setText(e.get("name", ""))
        self["d_cron"].setText(cron)
        self["d_desc"].setText(_("Invalid expression") if bad else describe(cron, _))
        if bad:
            nxt = _("never")
        elif not e.get("enabled", True):
            nxt = _("Disabled")
        else:
            runs = CronExpr(cron).next_runs(3)
            nxt = "\n".join(fmt_dt(r) for r in runs) if runs else _("never")
        self["d_next"].setText(nxt)
        what = _(ACTION_NAMES.get(e.get("action"), e.get("action")))
        if e.get("arg"):
            what += ": " + e["arg"]
        if e.get("crontab") and e.get("action") == "command":
            what += "   [crontab]"
        mode = rec_mode(e)
        if mode != "run":                       # two lines: option and command/channel
            what = "%s\n%s" % (e.get("arg") or what, _(dict(REC_MODES)[mode]))
        self["d_act"].setText(what)

    def refresh(self, keep=0):
        f = fsize()
        self["list"].setList([timer_row(e, f, self.row_w) for e in self.entries])
        if self.entries:
            self["list"].moveToIndex(min(keep, len(self.entries) - 1))
        self.update_details()
        self.update_crond()

    def current(self):
        if not self.entries:
            return None
        return self["list"].getSelectionIndex()

    def auto_import(self):
        """The crontab file is the truth: pick up lines added / changed by hand."""
        try:
            # empty list but we remember lines we wrote: the timer file was lost or
            # damaged. Rebuild the timers from the crontab instead of deleting lines.
            adopt = not self.entries and has_state()
            if import_crontab(self.entries, adopt=adopt):
                save_entries(self.entries)
                if scheduler:
                    scheduler.reload()
            sync_crontab(self.entries)          # also records which lines are ours
        except Exception as err:
            clog("crontab import failed: %s" % err)
        self.cron_sig = crontab_sig()

    def fresh(self):
        """True if it is safe to act on the selected timer. If the crontab was
        changed elsewhere meanwhile (web page, telnet), re-read it first; False when
        the selected timer no longer exists."""
        if crontab_sig() == self.cron_sig:
            return True
        i = self.current()
        eid = self.entries[i].get("id") if i is not None else None
        self.auto_import()
        keep, ok = 0, True
        if eid is not None:
            ids = [e.get("id") for e in self.entries]
            if eid in ids:
                keep = ids.index(eid)
            else:
                ok = False
        self.refresh(keep)
        return ok

    def persist(self, keep=0):
        try:
            save_entries(self.entries)
        except Exception as err:
            self.session.open(ConfirmBox, _("Cron Timer"), _("Save failed: %s") % err, False)
            return
        if scheduler:
            scheduler.reload()
        try:
            sync_crontab(self.entries)
        except Exception as err:
            self.session.open(ConfirmBox, _("Cron Timer"), _("Crontab update failed: %s") % err, False)
        self.cron_sig = crontab_sig()
        self.refresh(keep)

    def toggle(self):
        if not self.fresh():
            return
        i = self.current()
        if i is None:
            return
        self.entries[i]["enabled"] = not self.entries[i].get("enabled", True)
        self.persist(i)

    def delete(self):
        if not self.fresh():
            return
        i = self.current()
        if i is None:
            return
        self.session.openWithCallback(
            lambda ok: ok and self._do_delete(i),
            ConfirmBox, _("Delete"),
            _("Delete '%s'?") % self.entries[i].get("name")
            + (("\n" + CRONTAB_FILE) if self.entries[i].get("crontab") else ""),
            True, False)                                  # "No" is preselected

    def _do_delete(self, i):
        del self.entries[i]
        self.persist(i)

    def run_now(self):
        i = self.current()
        if i is not None and scheduler:
            scheduler.run(self.entries[i])

    def open_menu(self):
        items = []
        if self.entries:
            items.append((_("Edit name and action"), "editfull"))
        items += [(_("Start crond"), "start"), (_("Stop crond"), "stop"),
                  (_("Status (crontab -l)"), "status"), (_("Settings"), "settings"),
                  (_("Update plugin"), "update"), (_("About"), "about")]
        self.session.openWithCallback(self.menu_choice, ChoiceBox,
                                      title=_("Cron service"), list=items)

    def menu_choice(self, choice=None):
        if choice is None:
            return
        if choice[1] == "editfull":
            self.edit_full()
        elif choice[1] == "settings":
            self.open_settings()
        elif choice[1] == "about":
            self.session.open(ScriptOutput, _("About"), about_text())
        elif choice[1] == "update":
            self.update_check()
        else:
            self.run_service(choice[1])

    # ---- update from GitHub (Menu -> Update plugin)
    def update_run(self, cmd, done):
        """Run a shell command in the background; call done(retval) when finished."""
        c = self.upd_c = eConsoleAppContainer()
        self.upd_done = done
        try:
            c.appClosed.append(self.update_closed)
        except AttributeError:
            c.appClosed_conn = c.appClosed.connect(self.update_closed)
        c.execute(cmd)

    def update_closed(self, retval=0):
        done, self.upd_done, self.upd_c = self.upd_done, None, None
        if done:
            done(retval)

    def update_wait(self, text=None):
        """Show (text) or remove (None) a small 'please wait' box."""
        box, self.upd_box = getattr(self, "upd_box", None), None
        if box is not None:
            try:
                box.close(True)
            except Exception:
                pass
        if text:
            self.upd_box = self.session.open(ConfirmBox, _("Update plugin"), text, False)

    def update_message(self, text):
        self.session.open(ConfirmBox, _("Update plugin"), text, False)

    def update_check(self):
        if getattr(self, "upd_c", None):
            return
        self.update_wait(_("Checking for updates ..."))
        try:
            os.remove(updater.RELEASE_JSON)
        except OSError:
            pass
        self.update_run(updater.download_command(updater.API_URL, updater.RELEASE_JSON),
                        self.update_checked)

    def update_checked(self, retval):
        self.update_wait(None)
        try:
            with open(updater.RELEASE_JSON, "rb") as f:
                version, url = updater.parse_release(f.read().decode("utf-8", "replace"))
        except Exception:
            self.update_message(_("Update check failed. Is the receiver online?"))
            return
        if not updater.is_newer(version, VERSION):
            self.update_message(_("The plugin is up to date (version %s).") % VERSION)
        elif not url:
            self.update_message(_("No installable .ipk was found in the release."))
        else:
            self.upd_url, self.upd_ver = url, version
            self.session.openWithCallback(
                self.update_confirmed, ConfirmBox, _("Update plugin"),
                _("Installed: %s   Available: %s\n\nInstall the update now?") % (VERSION, version),
                True, True)

    def update_confirmed(self, ok=False):
        if not ok:
            return
        self.update_wait(_("Checking for updates ..."))
        try:
            os.remove(updater.IPK_FILE)
        except OSError:
            pass
        self.update_run(updater.download_command(self.upd_url, updater.IPK_FILE),
                        self.update_downloaded)

    def update_downloaded(self, retval):
        if retval != 0 or not os.path.exists(updater.IPK_FILE) \
                or os.path.getsize(updater.IPK_FILE) < 1024:
            self.update_wait(None)
            self.update_message(_("Update check failed. Is the receiver online?"))
            return
        self.update_run(updater.install_command(), self.update_installed)

    def update_installed(self, retval):
        self.update_wait(None)
        if retval != 0:
            try:
                with open(updater.INSTALL_OUT, "rb") as f:
                    out = f.read().decode("utf-8", "replace")
            except (IOError, OSError):
                out = ""
            self.session.open(ScriptOutput, _("Update failed. See the output for details."),
                              out.strip() or "opkg: exit %s" % retval)
            return
        self.session.openWithCallback(
            lambda yes: yes and self.session.open(TryQuitMainloop, 3),
            ConfirmBox, _("Update plugin"),
            _("Update installed. Restart the GUI now?"), True, True)

    def open_settings(self):
        self.session.openWithCallback(self.settings_done, SettingsScreen)

    def run_service(self, kind):
        if getattr(self, "svc", None):
            return
        self.svc_cmd = service_command(kind)
        pause = "" if kind == "status" else "; sleep 1"
        shell = "( %s ) > %s 2>&1 < /dev/null%s" % (self.svc_cmd, SERVICE_OUT, pause)
        c = self.svc = eConsoleAppContainer()
        try:
            c.appClosed.append(self.service_done)
        except AttributeError:
            c.appClosed_conn = c.appClosed.connect(self.service_done)
        c.execute(shell)

    def service_done(self, retval=0):
        self.svc = None
        try:
            with open(SERVICE_OUT, "rb") as f:
                out = f.read().decode("utf-8", "replace")
        except (IOError, OSError):
            out = ""
        text = service_report(self.svc_cmd, out)
        try:                                    # so it can be read in telnet too
            with open(SERVICE_OUT, "w") as f:
                f.write(text + "\n")
        except (IOError, OSError):
            pass
        self.update_crond()
        self.session.open(ScriptOutput, "$ " + self.svc_cmd, text)

    def settings_done(self, changed=False):
        if changed:
            self.close("reload")

    def open_scripts(self):
        self.session.openWithCallback(self.script_chosen, ScriptList)

    def script_chosen(self, path=None):
        if path:
            make_executable(path)
            self.start_wizard({"name": os.path.basename(path), "cron": "0 3 * * *",
                               "action": "command", "arg": cron_command(path),
                               "enabled": True, "crontab": True, "fixed": True},
                              None)

    # ---- add / edit wizard
    def add(self):
        if not self.fresh():
            return
        self.start_wizard({"name": "", "cron": "*/5 * * * *",
                           "action": "message", "arg": "", "enabled": True,
                           "crontab": False}, None)

    def edit(self):
        """Yellow: change only the schedule; Save returns straight to the list."""
        if not self.fresh():
            return
        i = self.current()
        if i is not None:
            self.start_wizard(dict(self.entries[i]), i, only_schedule=True)

    def edit_full(self):
        """Menu entry: name, schedule, action, command, crontab question."""
        if not self.fresh():
            return
        i = self.current()
        if i is not None:
            self.start_wizard(dict(self.entries[i]), i)

    def start_wizard(self, work, index, only_schedule=False):
        self.work, self.index = work, index
        self.only_schedule = only_schedule
        if only_schedule:
            self.ask_cron()                 # existing timer: just the schedule
        else:
            self.ask_name()

    def ask_name(self):
        ask_text(self.session, self.got_name, _("Name"),
                 self.work.get("name", ""), 40)

    def got_name(self, value=None):
        if value is None:
            return
        self.work["name"] = value.strip() or _("Timer")
        self.ask_cron()

    def ask_cron(self):
        self.session.openWithCallback(
            self.got_cron, CronEditor, self.work.get("cron", "*/5 * * * *"))

    def got_cron(self, value=None):
        if value is None or validate(value):
            return
        self.work["cron"] = value.strip()
        if getattr(self, "only_schedule", False):
            self.finish()
            return
        if self.work.pop("fixed", False):
            self.ask_crontab()
            return
        keys = [k for k, _l in ACTIONS]
        sel = keys.index(self.work["action"]) if self.work.get("action") in keys else 0
        items = [(_(label), key) for key, label in ACTIONS]
        self.choose(self.got_action, _("Action"), items, sel)

    def choose(self, callback, title, items, sel):
        try:
            self.session.openWithCallback(callback, ChoiceBox,
                                          title=title, list=items, selection=sel)
        except TypeError:
            self.session.openWithCallback(callback, ChoiceBox, title=title, list=items)

    def got_action(self, choice=None):
        if choice is None:
            return
        self.work["action"] = choice[1]
        if choice[1] in NEEDS_ARG:
            default = self.work.get("arg", "")
            if choice[1] == "zap" and not default:
                ref = self.session.nav.getCurrentlyPlayingServiceReference()
                default = ref.toString() if ref else ""
            title = {"zap": _("Service reference"),
                     "command": _("Shell command"),
                     "message": _("Message text")}[choice[1]]
            ask_text(self.session, self.got_arg, title, default, 250)
        else:
            self.work["arg"] = ""
            self.work["crontab"] = False
            self.ask_rec()

    def got_arg(self, value=None):
        if value is None:
            return
        self.work["arg"] = value.strip()
        if self.work["action"] == "command":
            self.ask_crontab()
        else:
            self.work["crontab"] = False
            self.ask_rec()

    def ask_crontab(self):
        self.session.openWithCallback(
            self.got_crontab, ConfirmBox, _("Cron Timer"),
            _("Also save in system crontab?") + "\n" + CRONTAB_FILE,
            True, bool(self.work.get("crontab", True)))

    def got_crontab(self, answer=False):
        self.work["crontab"] = bool(answer)
        self.ask_rec()

    def ask_rec(self):
        """Ask what to do while recording, where the plugin can act on it."""
        action = self.work.get("action")
        if action not in REC_ACTIONS or self.work.get("crontab"):
            self.work.pop("rec", None)
            self.finish()
            return
        keys = [k for k, _l in REC_MODES]
        mode = self.work.get("rec")
        if mode not in keys:                    # new timer, or one from before 1.6.9
            new = self.index is None or self.entries[self.index].get("action") != action
            mode = "wait" if new and action in POWER_ACTIONS else "run"
        self.choose(self.got_rec, _("If a recording is running"),
                    [(_(label), key) for key, label in REC_MODES], keys.index(mode))

    def got_rec(self, choice=None):
        if choice is None:
            return
        self.work["rec"] = choice[1]
        self.finish()

    def finish(self):
        self.work.pop("fixed", None)
        self.work.setdefault("id", new_id())
        if self.index is None:
            self.entries.append(self.work)
            self.index = len(self.entries) - 1
        else:
            self.entries[self.index] = self.work
        self.persist(self.index)


def main(session, **kwargs):
    def again(result=None):
        if result == "reload":
            session.openWithCallback(again, CronTimerList)
    session.openWithCallback(again, CronTimerList)


def Plugins(**kwargs):
    return [
        PluginDescriptor(where=PluginDescriptor.WHERE_SESSIONSTART,
                         fnc=sessionstart),
        PluginDescriptor(name="CronTimer", icon="plugin.png",
                         description=_("Schedule actions with cron expressions, test scripts"),
                         where=[PluginDescriptor.WHERE_PLUGINMENU,
                                PluginDescriptor.WHERE_EXTENSIONSMENU],
                         fnc=main),
    ]
