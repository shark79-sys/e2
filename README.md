# CronTimer for Enigma2

Cron scheduler and script runner for Enigma2 receivers, in one plugin.

* Switch list: every timer is a red/green switch (OK = on/off)
* Schedule editor with presets (every minute, hourly, daily, Mon-Fri, weekly, monthly)
  and separate rows for minute, hour, day of month, month and weekday, with a live
  preview and the next runs
* Script browser: any folder, `.sh` and `.py` files, test-run with OK, output on screen
* Writes plain lines to `/etc/cron/crontabs/root` and imports the lines already there
* Menu: start / stop / status of crond (`/etc/init.d/crond`, `crontab -l`)
* Actions: zap, standby, wake up, deep standby, restart GUI, restart receiver, shell command, message
* Recording protection per timer: always run, skip, or postpone while a recording is running
  (not for lines in the system crontab, crond runs those)
* 33 languages including Arabic (right-to-left layout), automatic from the box language
* Scales automatically for HD, Full HD, WQHD and 4K (or forced in Settings)

Idea, design and testing: shark79. Code written with Claude. License: GPL-2.0.

Source and releases: https://github.com/shark79-sys/e2

## Presentation

An 11-slide overview of what the plugin does: [docs/CronTimer-presentation.pdf](docs/CronTimer-presentation.pdf)

## Install

```
opkg install enigma2-plugin-extensions-crontimer_<version>_all.ipk
```

Restart the GUI, then open *CronTimer* from the plugin or extensions menu.
Or copy the `CronTimer` folder to `/usr/lib/enigma2/python/Plugins/Extensions/`.

## Build the .ipk

```
./build.sh          # or: make ipk
```

The result is `dist/enigma2-plugin-extensions-crontimer_<version>_all.ipk`
(architecture `all`, pure Python). The version comes from `VERSION` in
`CronTimer/plugin.py`. Package metadata and install scripts are in `packaging/`.
Image builders can use the `CronTimer` folder directly as the package contents.

## Tests

```
make test           # python3 -m unittest discover -s tests
```

The tests run without Enigma2 and cover the cron parser, the crontab sync and
import, and the completeness of all translations.

## Layout

| Path | Purpose |
|------|---------|
| `CronTimer/plugin.py` | screens, skin builder, scheduler, entry point |
| `CronTimer/cronparser.py` | cron expression parser, descriptions, next runs |
| `CronTimer/crontab.py` | crontab sync and import (never touches foreign lines) |
| `CronTimer/translations.py` | base table (en, de, fr, it, ro, hu) and locale loader |
| `CronTimer/locale.txt` | other languages, one `[xx]` section each |
| `CronTimer/img`, `plugin.png` | switch images and plugin icon |
| `packaging/` | `control`, `postinst`, `postrm` |

## How the crontab handling works

* Lines are written as `<schedule> <command>`, without markers or comments.
* The exact text of every line the plugin wrote is remembered in
  `/etc/enigma2/crontimer_lines.json`; only those exact lines are ever removed
  or rewritten. All other lines are kept byte for byte.
* A disabled timer is a commented line (`#<schedule> <command>`).
* When the plugin opens, valid lines in root that it does not know are added as
  timers, and hand edits (comment/uncomment, changed schedule) are followed.
* Lines with `@reboot`, environment lines and unusual spacing are left alone.
* A backup of the original file is saved once to
  `/etc/enigma2/crontab_root.crontimer.bak`.
* Settings: `/etc/enigma2/crontimer_settings.json`; timers: `/etc/enigma2/crontimer.json`.

## Adding or fixing a translation

The English texts are the keys in `CronTimer/translations.py` (`TABLE`, in order).
`CronTimer/locale.txt` holds the other languages: a `[xx]` header, then one
`N|text` line per entry, where `N` is the 1-based position in `TABLE`.
Keep `%s` / `%d` placeholders and their order. `make test` fails if a language is
incomplete or a placeholder differs. New language codes go into `EXTRA_LANGS`
in `translations.py` and `LANG_CHOICES` in `plugin.py`; use `RTL_LANGS` for
right-to-left languages.

## Status and known limits

* Developed and tested on a Vu+ Duo 4K SE (HD Satelit skin, Python 3).
  Other images and skins are untested; reports are welcome.
* Arabic needs a skin font with Arabic glyphs.
* The skins are generated in code (`SB` in `plugin.py`) and scaled from a
  1280x720 grid, so they follow the screen size, not the image skin.
