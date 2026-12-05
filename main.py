"""Entry point of Open3u."""

from __future__ import annotations

import sys


def main() -> int:
    try:
        import customtkinter  # noqa: F401
        from PIL import Image  # noqa: F401
    except ImportError as exc:
        print(f"Dipendenza mancante: {exc}\nInstalla i requisiti con: pip install -r requirements.txt")
        return 1

    from open3u.app import main as run_app

    try:
        run_app()
    except Exception as exc:  # a display-less session should not dump a traceback
        message = str(exc)
        if "display" in message.lower() or "DISPLAY" in message:
            print(
                "Impossibile aprire la finestra: nessun display grafico disponibile.\n"
                "Avvia Open3u dalla sessione desktop (X11 o Wayland) del sistema."
            )
            return 1
        raise
    return 0


if __name__ == "__main__":
    sys.exit(main())
