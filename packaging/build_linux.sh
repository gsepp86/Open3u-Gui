#!/usr/bin/env bash
#
# Build the Linux release artifacts of Open3u:
#   dist/Open3u                                   standalone executable
#   dist/Open3u-<version>-linux-<arch>.tar.gz     portable archive
#   dist/open3u_<version>_<arch>.deb              Debian/Ubuntu package
#
# Requirements: python3 with requirements.txt + pyinstaller, dpkg-deb (optional).

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PYTHON="${PYTHON:-python3}"
VERSION="$("$PYTHON" -c 'import open3u; print(open3u.__version__)')"
ARCH="${ARCH:-$(dpkg --print-architecture 2>/dev/null || uname -m)}"
NAME="Open3u-${VERSION}-linux-${ARCH}"

echo "==> Open3u $VERSION ($ARCH)"
rm -rf build/pyinstaller dist
"$PYTHON" -m PyInstaller --noconfirm --clean \
    --distpath dist --workpath build/pyinstaller open3u.spec

BINARY="dist/Open3u"
if [ ! -f "$BINARY" ]; then
    echo "!! eseguibile non trovato: $BINARY" >&2
    exit 1
fi

echo "==> Archivio portabile"
STAGE="build/stage/${NAME}"
rm -rf "$STAGE"
mkdir -p "$STAGE"
install -m 0755 "$BINARY" "$STAGE/Open3u"
install -m 0644 assets/icon.png "$STAGE/open3u.png"
install -m 0644 packaging/open3u.desktop "$STAGE/open3u.desktop"
cat > "$STAGE/LEGGIMI.txt" <<EOF
Open3u ${VERSION} — interfaccia grafica per idevicerestore, ideviceinfo e irecovery

Avvio:  ./Open3u

Richiede i tool libimobiledevice nel PATH (idevicerestore, ideviceinfo,
irecovery) e il servizio usbmuxd attivo. Su Debian/Ubuntu:

    sudo apt install usbmuxd libimobiledevice-utils

Per uscire dalla modalità Recovery serve irecovery; per il flash serve
idevicerestore, compilabile da https://github.com/libimobiledevice/idevicerestore

Installazione nel menu applicazioni (opzionale):
    install -m 0755 Open3u ~/.local/bin/Open3u
    install -m 0644 open3u.png ~/.local/share/icons/hicolor/512x512/apps/open3u.png
    install -m 0644 open3u.desktop ~/.local/share/applications/open3u.desktop
EOF
tar -C "build/stage" -czf "dist/${NAME}.tar.gz" "${NAME}"

echo "==> Pacchetto .deb"
if ! command -v dpkg-deb >/dev/null 2>&1; then
    echo "!! dpkg-deb non disponibile: il pacchetto .deb viene saltato"
    ls -lh dist
    exit 0
fi

DEB="build/deb"
rm -rf "$DEB"
mkdir -p "$DEB/DEBIAN" \
         "$DEB/usr/bin" \
         "$DEB/usr/share/applications" \
         "$DEB/usr/share/icons/hicolor/512x512/apps" \
         "$DEB/usr/share/doc/open3u"
install -m 0755 "$BINARY" "$DEB/usr/bin/Open3u"
install -m 0644 assets/icon.png "$DEB/usr/share/icons/hicolor/512x512/apps/open3u.png"
install -m 0644 packaging/open3u.desktop "$DEB/usr/share/applications/open3u.desktop"
install -m 0644 README.md "$DEB/usr/share/doc/open3u/README.md"

cat > "$DEB/DEBIAN/control" <<EOF
Package: open3u
Version: ${VERSION}
Section: utils
Priority: optional
Architecture: ${ARCH}
Maintainer: Open3u <open3u@users.noreply.github.com>
Depends: libc6, libxcb1, libx11-6, libxext6, libxrender1, libxft2, libfontconfig1
Recommends: usbmuxd, libimobiledevice-utils, idevicerestore
Description: Interfaccia grafica per idevicerestore, ideviceinfo e irecovery
 Open3u offre una finestra in stile 3uTools per aggiornare iOS mantenendo i dati,
 eseguire un flash pulito, ripristinare un file IPSW locale, leggere le
 informazioni del dispositivo e uscire dalla modalità Recovery.
EOF

dpkg-deb --root-owner-group --build "$DEB" "dist/open3u_${VERSION}_${ARCH}.deb"

echo "==> Fatto"
ls -lh dist
