"""Definition of the firmware operations exposed by the interface."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from . import tools

NON_INTERACTIVE = "-y"
PLAIN_PROGRESS = "-P"


@dataclass(frozen=True)
class Operation:
    key: str
    title: str
    danger: bool = False
    confirm: str = ""


OPERATIONS: dict[str, Operation] = {
    "upgrade": Operation("upgrade", "Aggiorna iOS"),
    "erase": Operation(
        "erase",
        "Flash pulito",
        danger=True,
        confirm=(
            "Il flash pulito cancella definitivamente tutti i dati del dispositivo.\n\n"
            "Procedere?"
        ),
    ),
    "ipsw": Operation(
        "ipsw",
        "Flash da IPSW",
        confirm=(
            "Il dispositivo verrà ripristinato con il firmware selezionato.\n\n"
            "Procedere?"
        ),
    ),
    "recovery": Operation("recovery", "Esci da Recovery"),
}


def _restore_tool() -> tuple[str, str]:
    path = tools.executable("idevicerestore")
    if not path:
        return "", (
            "idevicerestore non è stato trovato.\n"
            "Installalo e riavvia Open3u (puoi ripetere la verifica dall'ambiente)."
        )
    return path, ""


def _progress_flag(tool: str) -> list[str]:
    """Add ``-P`` only when the installed tool supports plain progress output."""
    return [PLAIN_PROGRESS] if tools.supports_flag(tool, "--plain-progress") else []


def build(
    key: str, ipsw_path: Optional[str] = None, erase: bool = False
) -> tuple[list[str], str]:
    """Return ``(argv, error)``; ``error`` is empty when the command can run."""
    if key == "recovery":
        path = tools.executable("irecovery")
        if not path:
            return [], (
                "irecovery non è stato trovato.\n"
                "Installalo per uscire dalla modalità Recovery o DFU."
            )
        return [path, "-n"], ""

    tool, error = _restore_tool()
    if error:
        return [], error

    progress = _progress_flag(tool)
    if key == "upgrade":
        # --latest keeps the user data: the default restore is an update restore.
        return [tool, "--latest", NON_INTERACTIVE, *progress], ""
    if key == "erase":
        return [tool, "--latest", "--erase", NON_INTERACTIVE, *progress], ""
    if key == "ipsw":
        if not ipsw_path:
            return [], "Seleziona prima un file IPSW."
        argv = [tool, ipsw_path, NON_INTERACTIVE, *progress]
        if erase:
            argv.append("--erase")
        return argv, ""
    return [], f"Operazione sconosciuta: {key}"
