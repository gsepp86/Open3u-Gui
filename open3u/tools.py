"""Discovery of the libimobiledevice tools and of the usbmuxd daemon."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from functools import lru_cache
from typing import Optional, Sequence


@dataclass(frozen=True)
class ToolSpec:
    name: str
    label: str
    purpose: str
    required: bool


TOOLS: tuple[ToolSpec, ...] = (
    ToolSpec(
        "idevicerestore",
        "idevicerestore",
        "Flash, upgrade e ripristino del firmware",
        True,
    ),
    ToolSpec(
        "ideviceinfo",
        "ideviceinfo",
        "Lettura delle informazioni del dispositivo",
        False,
    ),
    ToolSpec(
        "irecovery",
        "irecovery",
        "Uscita dalla modalità Recovery e DFU",
        False,
    ),
)


@dataclass
class Check:
    key: str
    label: str
    detail: str
    ok: bool
    required: bool
    hint: str = ""
    url: str = ""
    url_label: str = "Scarica e installa"


_INSTALL_HINTS = {
    "Linux": (
        "sudo apt install usbmuxd libimobiledevice-utils\n"
        "idevicerestore va compilato da https://github.com/libimobiledevice/idevicerestore"
    ),
    "macOS": "brew install libimobiledevice idevicerestore usbmuxd",
    "Windows": (
        "Installa libimobiledevice per Windows, aggiungi la cartella al PATH e avvia il "
        "servizio Apple Mobile Device (iTunes o Apple Devices)."
    ),
}

# Pagine ufficiali da aprire quando un pacchetto non è installato.
INSTALL_GUIDE_URL = (
    "https://github.com/gsepp86/Open3u-Gui#requisiti-di-sistema-dipendenze-esterne"
)

_DOWNLOAD_URLS = {
    "Linux": {
        "idevicerestore": "https://github.com/libimobiledevice/idevicerestore",
        "ideviceinfo": "https://github.com/libimobiledevice/libimobiledevice",
        "irecovery": "https://github.com/libimobiledevice/libirecovery",
        "usbmuxd": "https://github.com/libimobiledevice/usbmuxd",
    },
    "macOS": {
        "idevicerestore": "https://github.com/libimobiledevice/idevicerestore",
        "ideviceinfo": "https://github.com/libimobiledevice/libimobiledevice",
        "irecovery": "https://github.com/libimobiledevice/libirecovery",
        "usbmuxd": "https://github.com/libimobiledevice/usbmuxd",
    },
    "Windows": {
        "idevicerestore": "https://github.com/jrjr/libimobiledevice-windows/releases",
        "ideviceinfo": "https://github.com/jrjr/libimobiledevice-windows/releases",
        "irecovery": "https://github.com/jrjr/libimobiledevice-windows/releases",
        "usbmuxd": "https://support.apple.com/it-it/downloads",
    },
}


def download_url(key: str) -> str:
    """Download page for a missing tool, falling back to the install guide."""
    return _DOWNLOAD_URLS.get(platform_name(), {}).get(key, INSTALL_GUIDE_URL)


def platform_name() -> str:
    if sys.platform == "darwin":
        return "macOS"
    if os.name == "nt":
        return "Windows"
    return "Linux"


def _no_window() -> dict:
    if os.name == "nt":
        return {"creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0)}
    return {}


def _run(argv: Sequence[str], timeout: float = 8.0) -> subprocess.CompletedProcess:
    return subprocess.run(
        list(argv), capture_output=True, text=True, timeout=timeout, **_no_window()
    )


@lru_cache(maxsize=None)
def executable(name: str) -> Optional[str]:
    """Absolute path of a tool, looked up in PATH and in the usual install folders."""
    candidates = [name + ".exe", name] if os.name == "nt" else [name]
    for candidate in candidates:
        found = shutil.which(candidate)
        if found:
            return found
    if os.name == "nt":
        folders = [
            os.environ.get("LIBIMOBILEDEVICE_PATH", ""),
            r"C:\Program Files\libimobiledevice",
            r"C:\Program Files (x86)\libimobiledevice",
        ]
        for folder in folders:
            if not folder:
                continue
            for candidate in candidates:
                path = os.path.join(folder, candidate)
                if os.path.isfile(path):
                    return path
    return None


def version_of(path: str) -> str:
    """First non empty line of ``tool --version``."""
    try:
        result = _run([path, "--version"], timeout=6)
    except (OSError, subprocess.SubprocessError):
        return "versione non disponibile"
    for line in ((result.stdout or "") + (result.stderr or "")).splitlines():
        if line.strip():
            return line.strip()
    return "versione non disponibile"


@lru_cache(maxsize=None)
def supports_flag(tool: str, flag: str) -> bool:
    """Whether the installed tool advertises ``flag`` in its help output."""
    path = executable(tool)
    if not path:
        return False
    try:
        result = _run([path, "--help"], timeout=8)
    except (OSError, subprocess.SubprocessError):
        return False
    text = (result.stdout or "") + (result.stderr or "")
    return flag in text


def reset_cache() -> None:
    """Forget cached lookups, so a newly installed tool is picked up."""
    executable.cache_clear()
    supports_flag.cache_clear()


def _process_running(name: str) -> bool:
    pgrep = executable("pgrep")
    if pgrep:
        try:
            result = _run([pgrep, "-x", name], timeout=5)
            return result.returncode == 0
        except (OSError, subprocess.SubprocessError):
            pass
    if os.path.isdir("/proc"):
        for entry in os.listdir("/proc"):
            if not entry.isdigit():
                continue
            try:
                with open(f"/proc/{entry}/comm", encoding="utf-8", errors="replace") as handle:
                    if handle.read().strip() == name:
                        return True
            except OSError:
                continue
    return False


def usbmuxd_status() -> tuple[bool, str]:
    """Return ``(active, description)`` for the usbmuxd daemon of this platform."""
    if os.name == "nt":
        try:
            result = _run(["sc", "query", "AppleMobileDeviceService"], timeout=8)
        except (OSError, subprocess.SubprocessError):
            return False, "Servizio Apple Mobile Device non raggiungibile"
        if "RUNNING" in (result.stdout or "").upper():
            return True, "Servizio Apple Mobile Device (usbmuxd) in esecuzione"
        return False, "Il servizio Apple Mobile Device non è in esecuzione"

    if sys.platform.startswith("linux"):
        systemctl = executable("systemctl")
        if systemctl:
            try:
                result = _run([systemctl, "is-active", "usbmuxd"], timeout=6)
                if (result.stdout or "").strip() == "active":
                    return True, "Servizio systemd usbmuxd attivo"
            except (OSError, subprocess.SubprocessError):
                pass

    if _process_running("usbmuxd"):
        return True, "Processo usbmuxd in esecuzione"
    return False, "Il servizio usbmuxd non risulta attivo"


def environment_check() -> list[Check]:
    """Validate the tools and the daemon, ready to be shown on the setup screen."""
    hints = _INSTALL_HINTS.get(platform_name(), "")
    checks: list[Check] = []
    for spec in TOOLS:
        path = executable(spec.name)
        if path:
            checks.append(
                Check(
                    key=spec.name,
                    label=spec.label,
                    detail=f"{spec.purpose} · {path} · {version_of(path)}",
                    ok=True,
                    required=spec.required,
                )
            )
        else:
            checks.append(
                Check(
                    key=spec.name,
                    label=spec.label,
                    detail=f"{spec.purpose} · non trovato nel PATH",
                    ok=False,
                    required=spec.required,
                    hint=hints,
                    url=download_url(spec.name),
                )
            )

    active, detail = usbmuxd_status()
    checks.append(
        Check(
            key="usbmuxd",
            label="usbmuxd",
            detail=detail,
            ok=active,
            required=True,
            hint="" if active else hints,
            url="" if active else download_url("usbmuxd"),
            url_label=(
                "Scarica iTunes o Apple Devices"
                if platform_name() == "Windows"
                else "Scarica e installa"
            ),
        )
    )
    return checks


def is_ready(checks: Sequence[Check]) -> bool:
    """True when every required check passed."""
    return all(check.ok for check in checks if check.required)
