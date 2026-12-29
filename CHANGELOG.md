# Changelog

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
