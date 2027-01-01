# Changelog

## 1.6.9 (unreleased)
* Colour key labels in the footer share one baseline (words with g or p no longer sit higher).
* New action "Restart receiver": a full restart that lets Enigma2 shut down cleanly and save its settings.
* New option "If a recording is running" for zap, deep standby, GUI/receiver restart and shell commands: always run, skip, or postpone until the recording is over (at most 6 hours).
  Restarts and deep standby also respect a recording that starts within 20 minutes.
  Not available for lines in the system crontab, because crond runs those. Existing timers keep their behaviour.
* New texts translated in all 33 languages.

## 1.6.8
* Larger text in the details panel on the right (headings 20, values 22; still fits "Huge").

## 1.6.7
* The dark navy design is 10 % transparent (like the EMC mod); text, selection and keys stay opaque.
* Menu -> "Update plugin": checks the latest GitHub release and installs its `.ipk` with opkg (asks first, offers a GUI restart).
* Mini traffic light in the header: green = crond running, yellow = running but no active timer, red = stopped.
* New texts translated in all 33 languages.

## 1.6.6
* A zap that runs together with a wake-up waits a few seconds, so the box does not return to the old channel.
* EXIT closes the schedule screen.
* A lost or damaged timer file no longer makes the plugin remove its crontab lines: the timers are rebuilt from the crontab.
* The crontab is re-read before each action, so changes made elsewhere are not undone or duplicated.
* Switching a timer on/off or editing it rewrites its line in place (keeps `MAILTO=` / `SHELL=` order).
* `postrm` removes the plugin only on remove/purge, not on an update.
* Values in the schedule screen use the larger font (`secondfont`).
* Invalid schedules name the faulty field in the plugin language.

## 1.6.5
* Text entry (name, command, schedule text) uses the on-screen keyboard; the stock multi-tap box accepted only one character on some images.

## 1.6.4
* Removed the diagnostic key logging; only real errors are logged to `/tmp/crontimer.log`.

## 1.6.3
* Own question dialog (title, Yes/No and hint in the plugin language), smaller, "No" preselected for delete.

## 1.6.2 - 1.6.1
* Automatic import of the lines in `/etc/cron/crontabs/root`.
* Question dialogs and error messages in the plugin language.

## 1.6.0
* 33 languages including Arabic (right-to-left), About page, GPL-2.0 headers.
* Clean crontab lines without markers; old `# crontimer:` lines are migrated.
* Yellow edits only the schedule, Green saves directly.

## 1.5.x
* Modern switch list, schedule editor with presets, script browser (`.sh`, `.py`),
  crond control, automatic scaling, plugin icon, list navigation fixes.
