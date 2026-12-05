"""Device detection and information parsing for ideviceinfo / irecovery."""

from __future__ import annotations

import os
import subprocess
from dataclasses import dataclass, field

from . import tools

MODE_LABELS = {
    "normal": "Normale",
    "recovery": "Recovery",
    "dfu": "DFU",
    "unknown": "Sconosciuto",
}

MARKETING_NAMES = {
    "iPhone8,1": "iPhone 6s",
    "iPhone8,2": "iPhone 6s Plus",
    "iPhone8,4": "iPhone SE (1ª gen)",
    "iPhone9,1": "iPhone 7",
    "iPhone9,2": "iPhone 7 Plus",
    "iPhone9,3": "iPhone 7",
    "iPhone9,4": "iPhone 7 Plus",
    "iPhone10,1": "iPhone 8",
    "iPhone10,2": "iPhone 8 Plus",
    "iPhone10,3": "iPhone X",
    "iPhone10,4": "iPhone 8",
    "iPhone10,5": "iPhone 8 Plus",
    "iPhone10,6": "iPhone X",
    "iPhone11,2": "iPhone XS",
    "iPhone11,4": "iPhone XS Max",
    "iPhone11,6": "iPhone XS Max",
    "iPhone11,8": "iPhone XR",
    "iPhone12,1": "iPhone 11",
    "iPhone12,3": "iPhone 11 Pro",
    "iPhone12,5": "iPhone 11 Pro Max",
    "iPhone12,8": "iPhone SE (2ª gen)",
    "iPhone13,1": "iPhone 12 mini",
    "iPhone13,2": "iPhone 12",
    "iPhone13,3": "iPhone 12 Pro",
    "iPhone13,4": "iPhone 12 Pro Max",
    "iPhone14,2": "iPhone 13 Pro",
    "iPhone14,3": "iPhone 13 Pro Max",
    "iPhone14,4": "iPhone 13 mini",
    "iPhone14,5": "iPhone 13",
    "iPhone14,6": "iPhone SE (3ª gen)",
    "iPhone14,7": "iPhone 14",
    "iPhone14,8": "iPhone 14 Plus",
    "iPhone15,2": "iPhone 14 Pro",
    "iPhone15,3": "iPhone 14 Pro Max",
    "iPhone15,4": "iPhone 15",
    "iPhone15,5": "iPhone 15 Plus",
    "iPhone16,1": "iPhone 15 Pro",
    "iPhone16,2": "iPhone 15 Pro Max",
    "iPhone17,1": "iPhone 16 Pro",
    "iPhone17,2": "iPhone 16 Pro Max",
    "iPhone17,3": "iPhone 16",
    "iPhone17,4": "iPhone 16 Plus",
    "iPhone17,5": "iPhone 16e",
    "iPod9,1": "iPod touch (7ª gen)",
    "iPad7,11": "iPad (7ª gen)",
    "iPad7,12": "iPad (7ª gen)",
    "iPad11,6": "iPad (8ª gen)",
    "iPad11,7": "iPad (8ª gen)",
    "iPad12,1": "iPad (9ª gen)",
    "iPad12,2": "iPad (9ª gen)",
    "iPad13,18": "iPad (10ª gen)",
    "iPad13,19": "iPad (10ª gen)",
    "iPad13,1": "iPad Air (4ª gen)",
    "iPad13,2": "iPad Air (4ª gen)",
    "iPad13,16": "iPad Air (5ª gen)",
    "iPad13,17": "iPad Air (5ª gen)",
    "iPad14,8": "iPad Air 11\" (M2)",
    "iPad14,9": "iPad Air 13\" (M2)",
    "iPad14,1": "iPad mini (6ª gen)",
    "iPad14,2": "iPad mini (6ª gen)",
    "iPad8,9": "iPad Pro 11\" (2ª gen)",
    "iPad8,10": "iPad Pro 11\" (2ª gen)",
    "iPad8,11": "iPad Pro 12.9\" (4ª gen)",
    "iPad8,12": "iPad Pro 12.9\" (4ª gen)",
    "iPad13,4": "iPad Pro 11\" (3ª gen)",
    "iPad13,5": "iPad Pro 11\" (3ª gen)",
    "iPad13,8": "iPad Pro 12.9\" (5ª gen)",
    "iPad13,9": "iPad Pro 12.9\" (5ª gen)",
    "iPad14,3": "iPad Pro 11\" (4ª gen)",
    "iPad14,4": "iPad Pro 11\" (4ª gen)",
    "iPad14,5": "iPad Pro 12.9\" (6ª gen)",
    "iPad14,6": "iPad Pro 12.9\" (6ª gen)",
    "iPad16,3": "iPad Pro 11\" (M4)",
    "iPad16,4": "iPad Pro 11\" (M4)",
    "iPad16,5": "iPad Pro 13\" (M4)",
    "iPad16,6": "iPad Pro 13\" (M4)",
}


@dataclass
class Device:
    mode: str = "unknown"
    info: dict[str, str] = field(default_factory=dict)
    udid: str = ""

    @property
    def connected(self) -> bool:
        return self.mode != "unknown"

    @property
    def mode_label(self) -> str:
        return MODE_LABELS.get(self.mode, self.mode)


def marketing_name(product_type: str | None) -> str:
    if not product_type:
        return "Sconosciuto"
    return MARKETING_NAMES.get(product_type, product_type)


def _run(argv: list[str], timeout: float = 12.0) -> subprocess.CompletedProcess:
    kwargs = {}
    if os.name == "nt":
        kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    return subprocess.run(
        argv, capture_output=True, text=True, timeout=timeout, **kwargs
    )


def _key_values(argv: list[str]) -> dict[str, str]:
    try:
        result = _run(argv)
    except (OSError, subprocess.SubprocessError):
        return {}
    if result.returncode != 0:
        return {}
    values: dict[str, str] = {}
    for line in (result.stdout or "").splitlines():
        if ":" not in line:
            continue
        key, _, value = line.partition(":")
        key, value = key.strip(), value.strip()
        if key and value:
            values[key] = value
    return values


def _recovery_mode(info: dict[str, str]) -> str:
    for key, value in info.items():
        if key.upper() in {"MODE", "DEVICE_MODE", "MODE_NAME"}:
            upper = value.upper()
            if "DFU" in upper:
                return "dfu"
            if "RECOVERY" in upper:
                return "recovery"
    return "recovery" if info else "unknown"


def read_device() -> Device:
    """Detect the attached device, either in normal mode or in recovery/DFU."""
    info_tool = tools.executable("ideviceinfo")
    if info_tool:
        normal = _key_values([info_tool])
        if normal:
            return Device(
                mode="normal",
                info=normal,
                udid=normal.get("UniqueDeviceID", ""),
            )

    recovery_tool = tools.executable("irecovery")
    if recovery_tool:
        recovery = _key_values([recovery_tool, "-q"])
        if recovery:
            mode = _recovery_mode(recovery)
            udid = (
                recovery.get("UDID")
                or recovery.get("UniqueDeviceID")
                or recovery.get("ECID", "")
            )
            return Device(mode=mode, info=recovery, udid=udid)

    return Device()


def summary_rows(device: Device) -> list[tuple[str, str]]:
    """Label/value pairs shown in the device card."""
    rows: list[tuple[str, str]] = [("Modalità", device.mode_label)]
    info = device.info

    if device.mode == "normal":
        product = info.get("ProductType")
        name = info.get("DeviceName") or marketing_name(product)
        rows.append(("Nome", name))
        model = marketing_name(product)
        rows.append(("Modello", f"{model} ({product})" if product else model))

        version = info.get("ProductVersion")
        build = info.get("BuildVersion")
        if version and build:
            rows.append(("iOS", f"{version} ({build})"))
        elif version:
            rows.append(("iOS", version))

        for key, label in (
            ("SerialNumber", "Numero di serie"),
            ("UniqueDeviceID", "UDID"),
            ("ModelNumber", "Codice modello"),
            ("IMEI", "IMEI"),
            ("PhoneNumber", "Numero"),
            ("WiFiAddress", "Wi-Fi MAC"),
        ):
            value = info.get(key)
            if value:
                rows.append((label, value))
        return rows

    product = info.get("PRODUCT") or info.get("ProductType")
    if product:
        model = marketing_name(product)
        rows.append(("Modello", f"{model} ({product})" if model != product else product))
    if info.get("ECID"):
        rows.append(("ECID", info["ECID"]))
    if info.get("SRTG"):
        rows.append(("iBoot", info["SRTG"]))
    if info.get("CPID"):
        rows.append(("CPID", info["CPID"]))
    return rows
