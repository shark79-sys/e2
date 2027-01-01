# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-2.0-only
# Runs without Enigma2: tests the parser, the crontab sync/import and translations.
import json
import os
import re
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from CronTimer import translations as T
from CronTimer.cronparser import CronExpr, validate, describe
from CronTimer.crontab import sync_crontab, import_crontab


def entry(i, cron, arg, enabled=True):
    return {"id": i, "action": "command", "crontab": True, "cron": cron,
            "arg": arg, "enabled": enabled}


class Parser(unittest.TestCase):
    def test_valid(self):
        for expr in ("* * * * *", "*/5 * * * *", "30 8 * * 1-5", "0 3 1 * *", "@daily"):
            self.assertFalse(validate(expr), expr)

    def test_invalid(self):
        for expr in ("", "60 * * * *", "* * * *", "a b c d e"):
            self.assertTrue(validate(expr), expr)

    def test_normalized(self):
        self.assertEqual(CronExpr("@daily").normalized(), "0 0 * * *")
        self.assertEqual(CronExpr("*/5 * * * *").normalized(), "*/5 * * * *")


class Crontab(unittest.TestCase):
    def setUp(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d)
        self.p, self.b, self.s = d + "/root", d + "/bak", d + "/state.json"

    def sync(self, e):
        return sync_crontab(e, self.p, self.b, self.s)

    def read(self):
        return open(self.p).read()

    def test_foreign_lines_untouched_and_idempotent(self):
        orig = "*/5 * * * * /home/root/a.sh\n0 3 * * * /usr/bin/softcam.sh # keep\n"
        open(self.p, "w").write(orig)
        e = [entry("1", "0 9 * * *", "/home/root/b.sh")]
        self.assertTrue(self.sync(e))
        self.assertEqual(self.read(), orig + "0 9 * * * /home/root/b.sh\n")
        self.assertFalse(self.sync(e))
        e[0]["enabled"] = False
        self.sync(e)
        self.assertIn("#0 9 * * * /home/root/b.sh", self.read())
        self.sync([])
        self.assertEqual(self.read(), orig)

    def test_toggle_keeps_position(self):
        orig = "MAILTO=me\n0 1 * * * /home/root/a.sh\nSHELL=/bin/sh\n"
        open(self.p, "w").write(orig)
        e = [entry("1", "0 9 * * *", "/home/root/b.sh"), entry("2", "0 5 * * *", "/home/root/c.sh")]
        self.sync(e)
        e[0]["enabled"] = False
        self.sync(e)
        self.assertEqual(self.read().splitlines()[3:],
                         ["#0 9 * * * /home/root/b.sh", "0 5 * * * /home/root/c.sh"])
        e[0]["cron"] = "15 9 * * *"
        e[0]["enabled"] = True
        self.sync(e)
        self.assertEqual(self.read().splitlines()[3], "15 9 * * * /home/root/b.sh")
        self.assertEqual(self.read().splitlines()[:3], orig.splitlines())

    def test_lost_timer_list_is_adopted_not_deleted(self):
        open(self.p, "w").write("*/5 * * * * /home/root/a.sh\n")
        e = []
        import_crontab(e, self.p, self.s)
        self.sync(e)                                    # the plugin always syncs after import
        e[0]["enabled"] = False
        self.sync(e)                                    # line is now "#..."
        e2 = []                                         # timer list lost
        self.assertTrue(import_crontab(e2, self.p, self.s, adopt=True))
        self.assertEqual(len(e2), 1)
        self.assertFalse(e2[0]["enabled"])
        self.assertEqual(e2[0]["id"], e[0]["id"])
        self.sync(e2)
        self.assertIn("#*/5 * * * * /home/root/a.sh", self.read())

    def test_legacy_marker_migration(self):
        open(self.p, "w").write("0 9 * * * /home/root/b.sh # crontimer:abc\n")
        self.sync([entry("1", "0 9 * * *", "/home/root/b.sh")])
        self.assertEqual(self.read(), "0 9 * * * /home/root/b.sh\n")

    def test_no_duplicates_when_state_lost(self):
        e = [entry("1", "0 9 * * *", "/home/root/b.sh")]
        self.sync(e)
        os.remove(self.s)
        self.sync(e)
        self.assertEqual(self.read().count("b.sh"), 1)

    def test_import(self):
        open(self.p, "w").write(
            "SHELL=/bin/sh\n*/5 * * * * /home/root/a.sh\n@daily /home/root/x.sh\n"
            "# note\n@reboot /home/root/boot.sh\n")
        e = []
        self.assertTrue(import_crontab(e, self.p, self.s))
        self.assertEqual(sorted(x["name"] for x in e), ["a.sh", "x.sh"])
        self.sync(e)
        self.assertEqual(self.read().count("x.sh"), 1)
        self.assertFalse(import_crontab(e, self.p, self.s))

    def test_hand_edits_followed(self):
        e = []
        open(self.p, "w").write("30 8 * * * /home/root/g.py\n")
        import_crontab(e, self.p, self.s)
        self.sync(e)
        open(self.p, "w").write("45 8 * * * /home/root/g.py\n")
        import_crontab(e, self.p, self.s)
        self.assertEqual([x["cron"] for x in e], ["45 8 * * *"])


class Translations(unittest.TestCase):
    def test_all_languages_complete(self):
        n = len(T.TABLE)
        for lang in T.EXTRA_LANGS:
            T.load_extra(lang)
            self.assertEqual(len(T.TR[lang]), n, lang)
            for key, txt in T.TR[lang].items():
                self.assertEqual(re.findall(r"%[sd]", key), re.findall(r"%[sd]", txt),
                                 "%s: %r" % (lang, key))

    def test_builtin_rows(self):
        for row in T.TABLE:
            self.assertEqual(len(row), len(T.LANGS))

class Footer(unittest.TestCase):
    def test_key_labels_level(self):
        """Labels share one top edge, are not ink-centred and match the key square."""
        src = open(os.path.join(os.path.dirname(os.path.abspath(T.__file__)), "plugin.py"),
                   encoding="utf-8").read()
        code = src[src.index("class SB(object)"):src.index("def main_geom")]
        cols = ["red", "green", "yellow", "blue"]
        for res in (1.0, 1.5, 3.0):
            for is_rtl in (False, True):
                for f in range(18, 35):
                    ns = dict.fromkeys(("ACCENT", "LINE", "CARD", "BG", "TXT", "SUB", "SEL", "GREEN"), "#0")
                    ns.update(W_HD=1180, H_HD=660, KEYCOL=dict.fromkeys(cols, "#1"),
                              S=lambda n: int(round(n * res)), rtl=lambda: is_rtl)
                    exec(code, ns)
                    sb = ns["SB"]()
                    ns["footer"](sb, cols, f)
                    keys = [p for p in sb.p if 'name="key_' in p]
                    self.assertEqual(len(keys), 4)
                    self.assertFalse([p for p in keys if "valign" in p])
                    box = set(tuple(map(int, re.search(
                        r'position="\d+,(\d+)" size="\d+,(\d+)" font="Regular;(\d+)"', p).groups()))
                        for p in keys)
                    self.assertEqual(len(box), 1)
                    top, height, font = box.pop()
                    self.assertGreaterEqual(height, int(1.36 * font))
                    self.assertLessEqual(abs(top + 0.71 * font - (660 - 74 + 19) * res), 1.0)


class UpdaterTests(unittest.TestCase):
    def test_versions(self):
        from CronTimer import updater as u
        self.assertTrue(u.is_newer("v1.6.7", "1.6.6"))
        self.assertTrue(u.is_newer("1.10.0", "1.9.9"))
        self.assertFalse(u.is_newer("1.6.6", "1.6.6"))
        self.assertFalse(u.is_newer("", "1.6.6"))

    def test_parse_release(self):
        from CronTimer import updater as u
        js = ('{"tag_name":"v1.7.0","assets":[{"name":"notes.txt","browser_download_url":"x"},'
              '{"name":"enigma2-plugin-extensions-crontimer_1.7.0_all.ipk",'
              '"browser_download_url":"https://example/a.ipk"}]}')
        self.assertEqual(u.parse_release(js), ("1.7.0", "https://example/a.ipk"))
        self.assertEqual(u.parse_release('{"tag_name":"v1.7.0","assets":[]}'), ("1.7.0", None))


def load_plugin():
    """Import plugin.py with empty stand-ins for the Enigma2 modules."""
    import importlib
    import types

    class Stub(types.ModuleType):
        __path__ = []

        def __getattr__(self, name):
            if name.startswith("__"):
                raise AttributeError(name)
            value = type(name, (object,), {})
            setattr(self, name, value)
            return value
    for name in ("enigma", "Plugins", "Plugins.Plugin", "Screens", "Screens.Screen",
                 "Screens.MessageBox", "Screens.ChoiceBox", "Screens.InputBox",
                 "Screens.VirtualKeyBoard", "Screens.Standby", "Components",
                 "Components.ActionMap", "Components.MenuList", "Components.Label",
                 "Components.Pixmap", "Components.Input", "Components.ScrollLabel",
                 "Components.ConfigList", "Components.config", "Components.MultiContent",
                 "Tools", "Tools.LoadPixmap", "skin"):
        sys.modules.setdefault(name, Stub(name))
    return importlib.import_module("CronTimer.plugin")


class Recording(unittest.TestCase):
    """Recording option of the scheduler, with a simulated receiver."""
    def setUp(self):
        self.P = P = load_plugin()
        self.now, self.rec, self.next_rec, self.opened = 1800000000, False, -1, []
        test = self

        class RecordTimer(object):
            def isRecording(self):
                return test.rec

            def getNextRecordingTime(self):
                return test.next_rec

        class Nav(object):
            pass
        self.session = Nav()
        self.session.nav = Nav()
        self.session.nav.RecordTimer = RecordTimer()
        self.session.nav.getRecordings = lambda: []
        self.session.open = lambda *a: self.opened.append(a[1:])
        real = P.time

        class Clock(object):
            time = staticmethod(lambda: test.now)
            localtime = staticmethod(lambda *a: real.localtime(*(a or (test.now,))))
        P.time = Clock
        self.addCleanup(setattr, P, "time", real)

    def sched(self, **kw):
        e = dict({"id": "1", "name": "x", "cron": "* * * * *", "action": "reboot",
                  "rec": "wait", "enabled": True}, **kw)
        s = self.P.CronScheduler.__new__(self.P.CronScheduler)
        s.session, s.entries, s.pending, s.last_key = self.session, [e], {}, None
        s.compiled = {0: CronExpr(e["cron"])}
        return s

    def step(self, s, seconds=60):
        self.now += seconds
        s.tick()
        return len(self.opened)

    def test_reboot_is_clean_full_restart(self):
        self.step(self.sched())
        self.assertEqual(self.opened, [(2,)])

    def test_wait_runs_once_after_recording(self):
        s = self.sched()
        self.rec = True
        for _i in range(5):
            self.assertEqual(self.step(s), 0)
        self.rec = False
        self.assertEqual(self.step(s), 1)       # due and postponed: only one run
        self.assertEqual(s.pending, {})

    def test_wait_ends_between_minutes(self):
        s = self.sched(cron="0 0 1 1 *")
        s.pending = {"1": self.now}
        self.rec = True
        self.assertEqual(self.step(s, 10), 0)
        self.rec = False
        self.assertEqual(self.step(s, 10), 1)
        self.assertEqual(self.step(s, 10), 1)

    def test_skip_and_always(self):
        self.rec = True
        s = self.sched(rec="skip")
        self.step(s)
        self.assertEqual((self.opened, s.pending), ([], {}))
        old = self.sched()
        del old.entries[0]["rec"]               # timer from an older version
        self.assertEqual(self.step(old), 1)

    def test_recording_starts_soon(self):
        self.next_rec = self.now + 15 * 60
        self.assertEqual(self.step(self.sched(rec="skip")), 0)
        self.next_rec = self.now + 60 * 60
        self.assertEqual(self.step(self.sched(rec="skip")), 1)
        self.next_rec = self.now + 15 * 60
        self.assertFalse(self.P.recording_blocks(self.session, "zap"))

    def test_pending_dropped_when_changed_or_too_old(self):
        for change in ({"enabled": False}, {"rec": "run"}, {"id": "2"}):
            s = self.sched(cron="0 0 1 1 *")
            s.pending = {"1": self.now}
            s.entries[0].update(change)
            self.assertEqual(self.step(s), 0)
            self.assertEqual(s.pending, {})
        s = self.sched(cron="0 0 1 1 *")
        s.pending = {"1": self.now}
        self.assertEqual(self.step(s, self.P.REC_MAX_WAIT + 1), 0)
        self.assertEqual(s.pending, {})

    def test_crontab_lines_are_not_affected(self):
        self.assertEqual(self.P.rec_mode({"action": "command", "crontab": True, "rec": "skip"}), "run")
        self.assertEqual(self.P.rec_mode({"action": "command", "rec": "skip"}), "skip")

    def test_wizard(self):
        P = self.P
        for action, entry_rec, shown in (("reboot", None, 2), ("zap", None, 0),
                                         ("zap", "skip", 1), ("message", None, None)):
            w = P.CronTimerList.__new__(P.CronTimerList)
            w.work, w.index, w.entries, calls = {"action": action}, None, [], []
            if entry_rec:
                w.work["rec"] = entry_rec
            w.finish = lambda: calls.append("finish")
            w.choose = lambda cb, title, items, sel: calls.append(sel)
            w.ask_rec()
            self.assertEqual(calls, ["finish" if shown is None else shown])


if __name__ == "__main__":
    unittest.main()
