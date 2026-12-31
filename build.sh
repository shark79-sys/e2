#!/bin/sh
# Build the .ipk:  ./build.sh            -> dist/enigma2-plugin-extensions-crontimer_<version>_all.ipk
# The version is read from CronTimer/plugin.py (VERSION = "x.y.z").
set -e
cd "$(dirname "$0")"
VERSION=$(sed -n 's/^VERSION = "\(.*\)"/\1/p' CronTimer/plugin.py)
PKG=enigma2-plugin-extensions-crontimer
DEST=usr/lib/enigma2/python/Plugins/Extensions/CronTimer
rm -rf build dist && mkdir -p build/data/$DEST build/control dist
cp -r CronTimer/. build/data/$DEST/
find build/data -name __pycache__ -prune -exec rm -rf {} \;
sed "s/@VERSION@/$VERSION/" packaging/control > build/control/control
cp packaging/postinst packaging/postrm build/control/
chmod 755 build/control/postinst build/control/postrm
echo "2.0" > build/debian-binary
( cd build/data    && tar --owner=0 --group=0 -czf ../data.tar.gz ./usr )
( cd build/control && tar --owner=0 --group=0 -czf ../control.tar.gz ./control ./postinst ./postrm )
OUT=dist/${PKG}_${VERSION}_all.ipk
rm -f "$OUT"
( cd build && ar r "../$OUT" debian-binary control.tar.gz data.tar.gz 2>/dev/null )
echo "built $OUT"
