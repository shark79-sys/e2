# -*- coding: utf-8 -*-
"""Update helpers: find the newest GitHub release and build the shell commands.

Kept free of Enigma2 imports so it can be unit-tested on a PC."""
from __future__ import print_function

import json
import re

REPO = "shark79-sys/e2"
API_URL = "https://api.github.com/repos/%s/releases/latest" % REPO
RELEASE_JSON = "/tmp/crontimer_release.json"
IPK_FILE = "/tmp/crontimer_update.ipk"
INSTALL_OUT = "/tmp/crontimer_update.log"


def version_tuple(v):
    """'v1.6.7' -> (1, 6, 7); anything unparsable -> ()."""
    parts = re.findall(r"\d+", str(v or ""))
    return tuple(int(p) for p in parts[:4])


def is_newer(latest, current):
    a, b = version_tuple(latest), version_tuple(current)
    return bool(a) and a > b


def parse_release(text):
    """Return (version, ipk_url) from the GitHub 'latest release' JSON.
    ipk_url is None when the release has no .ipk file attached."""
    data = json.loads(text)
    tag = str(data.get("tag_name") or data.get("name") or "")
    url = None
    for asset in data.get("assets") or []:
        name = str(asset.get("name") or "")
        if name.lower().endswith(".ipk") and "crontimer" in name.lower():
            url = asset.get("browser_download_url")
            break
    return tag.lstrip("vV"), url


def download_command(url, out):
    """curl if present, otherwise wget; both with a timeout and a user agent."""
    return ("( curl -fsSL -m 60 -A CronTimer -o '%(o)s' '%(u)s' 2>/dev/null"
            " || wget -q -T 60 -U CronTimer -O '%(o)s' '%(u)s' )" % {"o": out, "u": url})


def install_command(path=IPK_FILE, log=INSTALL_OUT):
    return "( opkg install --force-reinstall '%s' ) > '%s' 2>&1" % (path, log)
