"""Validation of local IPSW firmware files."""

from __future__ import annotations

import os
from dataclasses import dataclass

ZIP_MAGIC = b"PK\x03\x04"
MIN_REASONABLE_SIZE = 64 * 1024


def human_size(size: int) -> str:
    value = float(size)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if value < 1024 or unit == "TB":
            return f"{value:.0f} {unit}" if unit == "B" else f"{value:.1f} {unit}"
        value /= 1024
    return f"{value:.1f} TB"


@dataclass(frozen=True)
class IpswFile:
    path: str
    size: int

    @property
    def name(self) -> str:
        return os.path.basename(self.path)

    @property
    def size_label(self) -> str:
        return human_size(self.size)


def inspect(path: str) -> IpswFile:
    """Validate a local IPSW file; raises ValueError with a user facing message."""
    if not path or not os.path.isfile(path):
        raise ValueError("Il file selezionato non esiste.")
    if not path.lower().endswith(".ipsw"):
        raise ValueError("Il firmware deve avere estensione .ipsw.")
    size = os.path.getsize(path)
    if size < MIN_REASONABLE_SIZE:
        raise ValueError("Il file è troppo piccolo per essere un firmware iOS.")
    try:
        with open(path, "rb") as handle:
            header = handle.read(4)
    except OSError as exc:
        raise ValueError(f"Impossibile leggere il file: {exc}") from exc
    if header != ZIP_MAGIC:
        raise ValueError(
            "Il file non sembra un IPSW valido (archivio ZIP non riconosciuto)."
        )
    return IpswFile(path=os.path.abspath(path), size=size)
