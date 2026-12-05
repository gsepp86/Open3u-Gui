"""Graphical interface of Open3u."""

from __future__ import annotations

import queue
import threading
import tkinter as tk
import webbrowser
from tkinter import filedialog, messagebox
from typing import Optional

import customtkinter as ctk

from . import device as device_mod
from . import ipsw as ipsw_mod
from . import operations, theme, tools
from .runner import CommandRunner, format_command


class SetupScreen(ctk.CTkFrame):
    """First screen: verifies the tools and the usbmuxd daemon."""

    def __init__(self, master, on_continue, on_recheck):
        super().__init__(master, fg_color=theme.BG)
        self._on_continue = on_continue
        self._on_recheck = on_recheck
        self._build()

    def _build(self) -> None:
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        wrapper = ctk.CTkFrame(self, fg_color="transparent")
        wrapper.grid(row=0, column=0)
        wrapper.grid_columnconfigure(0, weight=1)

        logo = theme.icon_image(84)
        if logo is not None:
            ctk.CTkLabel(wrapper, text="", image=logo).grid(row=0, column=0, pady=(0, 12))

        ctk.CTkLabel(
            wrapper,
            text=theme.APP_NAME,
            font=theme.ui_font(30, "bold"),
            text_color=theme.TEXT,
        ).grid(row=1, column=0)
        ctk.CTkLabel(
            wrapper,
            text="Verifica degli strumenti di sistema",
            font=theme.ui_font(12),
            text_color=theme.TEXT_MUTED,
        ).grid(row=2, column=0, pady=(2, 18))

        card = ctk.CTkFrame(
            wrapper,
            fg_color=theme.SURFACE,
            corner_radius=18,
            border_width=1,
            border_color=theme.BORDER,
        )
        card.grid(row=3, column=0, sticky="ew")
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card,
            text="Ambiente",
            font=theme.ui_font(15, "bold"),
            text_color=theme.TEXT,
            anchor="w",
        ).grid(row=0, column=0, sticky="w", padx=22, pady=(18, 4))

        self.subtitle = ctk.CTkLabel(
            card,
            text="Verifica in corso…",
            font=theme.ui_font(11),
            text_color=theme.TEXT_MUTED,
            anchor="w",
            justify="left",
            wraplength=560,
        )
        self.subtitle.grid(row=1, column=0, sticky="w", padx=22)

        self.list_frame = ctk.CTkFrame(card, fg_color="transparent")
        self.list_frame.grid(row=2, column=0, sticky="ew", padx=22, pady=(14, 10))
        self.list_frame.grid_columnconfigure(0, weight=1)

        actions = ctk.CTkFrame(wrapper, fg_color="transparent")
        actions.grid(row=4, column=0, sticky="ew", pady=(14, 0))
        actions.grid_columnconfigure(1, weight=1)

        self.recheck_button = ctk.CTkButton(
            actions,
            text="Ripeti la verifica",
            width=170,
            height=42,
            corner_radius=11,
            font=theme.ui_font(12, "bold"),
            fg_color=theme.SURFACE,
            hover_color=theme.SURFACE_MUTED,
            text_color=theme.TEXT,
            border_width=1,
            border_color=theme.BORDER,
            command=self._recheck,
        )
        self.recheck_button.grid(row=0, column=0, sticky="w")

        self.continue_button = ctk.CTkButton(
            actions,
            text="Verifica in corso…",
            width=190,
            height=42,
            corner_radius=11,
            font=theme.ui_font(12, "bold"),
            fg_color=theme.ACCENT,
            hover_color=theme.ACCENT_HOVER,
            command=self._continue,
            state="disabled",
        )
        self.continue_button.grid(row=0, column=2, sticky="e")

        self.guide_link = self._link(
            actions, "Guida all'installazione", tools.INSTALL_GUIDE_URL
        )
        self.guide_link.grid(row=0, column=1, sticky="w", padx=(14, 10))

        ctk.CTkLabel(
            wrapper,
            text=f"v{theme.APP_VERSION} · idevicerestore · ideviceinfo · irecovery",
            font=theme.ui_font(10),
            text_color=theme.TEXT_MUTED,
        ).grid(row=5, column=0, pady=(14, 0))

    # ------------------------------------------------------------------ actions
    def _open_url(self, url: str) -> None:
        try:
            webbrowser.open(url)
        except Exception:
            pass

    def _link(self, parent, text: str, url: str, size: int = 10):
        label = ctk.CTkLabel(
            parent,
            text=text,
            font=theme.ui_font(size, "bold"),
            text_color=theme.ACCENT,
            cursor="hand2",
            anchor="w",
        )
        label.bind("<Button-1>", lambda _event: self._open_url(url))
        return label

    def _continue(self) -> None:
        self._on_continue()

    def _recheck(self) -> None:
        self._on_recheck()

    # ------------------------------------------------------------------- states
    def set_checking(self) -> None:
        self.subtitle.configure(text="Verifica degli strumenti di sistema in corso…")
        self.continue_button.configure(state="disabled", text="Verifica in corso…")
        for child in self.list_frame.winfo_children():
            child.destroy()
        ctk.CTkLabel(
            self.list_frame,
            text="Controllo di idevicerestore, ideviceinfo, irecovery e usbmuxd…",
            font=theme.ui_font(12),
            text_color=theme.TEXT_MUTED,
            anchor="w",
        ).grid(row=0, column=0, sticky="w", pady=8)

    def show_checks(self, checks: list[tools.Check]) -> None:
        for child in self.list_frame.winfo_children():
            child.destroy()
        for index, check in enumerate(checks):
            self._render_row(index, check)

        ready = tools.is_ready(checks)
        self.continue_button.configure(
            state="normal" if ready else "disabled",
            text="Apri Open3u" if ready else "Requisiti mancanti",
        )
        if ready:
            self.subtitle.configure(
                text="Tutti i requisiti sono soddisfatti. Puoi iniziare."
            )
        else:
            missing = ", ".join(
                check.label for check in checks if check.required and not check.ok
            )
            self.subtitle.configure(
                text=f"Requisiti mancanti: {missing}. Installa gli strumenti e ripeti la verifica."
            )

    def _render_row(self, index: int, check: tools.Check) -> None:
        row = ctk.CTkFrame(self.list_frame, fg_color="transparent")
        row.grid(row=index, column=0, sticky="ew", pady=(0, 10))
        row.grid_columnconfigure(1, weight=1)

        if check.ok:
            colour = theme.SUCCESS
        elif check.required:
            colour = theme.DANGER
        else:
            colour = theme.WARNING

        ctk.CTkLabel(
            row,
            text="●",
            font=theme.ui_font(11),
            text_color=colour,
        ).grid(row=0, column=0, sticky="nw", padx=(0, 10))

        ctk.CTkLabel(
            row,
            text=check.label,
            font=theme.ui_font(13, "bold"),
            text_color=theme.TEXT,
            anchor="w",
        ).grid(row=0, column=1, sticky="w")

        ctk.CTkLabel(
            row,
            text=check.detail,
            font=theme.ui_font(11),
            text_color=theme.TEXT_MUTED,
            anchor="w",
            justify="left",
            wraplength=520,
        ).grid(row=1, column=1, sticky="w")

        if not check.ok and check.hint:
            ctk.CTkLabel(
                row,
                text=check.hint,
                font=theme.ui_font(10),
                text_color=theme.WARNING,
                anchor="w",
                justify="left",
                wraplength=520,
            ).grid(row=2, column=1, sticky="w", pady=(2, 0))

        if not check.ok and check.url:
            self._link(row, f"{check.url_label} →", check.url).grid(
                row=3, column=1, sticky="w", pady=(4, 0)
            )


class MainScreen(ctk.CTkFrame):
    """Device summary, firmware actions and the live output console."""

    def __init__(self, master, controller: "App"):
        super().__init__(master, fg_color=theme.BG)
        self.controller = controller
        self._busy = False
        self._known_progress = False
        self._pulse_value = 0.05
        self._pulse_job: Optional[str] = None
        self._action_buttons: list[ctk.CTkButton] = []
        self.erase_var = tk.StringVar(value="off")
        self._build()

    # -------------------------------------------------------------------- build
    def _build(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self._build_header()

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.grid(row=1, column=0, sticky="nsew", padx=20, pady=16)
        body.grid_columnconfigure(0, weight=0, minsize=340)
        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(0, weight=0)
        body.grid_rowconfigure(1, weight=1)

        self._build_device_card(body)
        self._build_actions(body)
        self._build_console(body)
        self.log("Open3u pronto. Collega un dispositivo e avvia un'operazione.")

    def _build_header(self) -> None:
        header = ctk.CTkFrame(self, fg_color=theme.SURFACE, corner_radius=0, height=72)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)
        header.grid_columnconfigure(1, weight=1)

        logo = theme.icon_image(40)
        if logo is not None:
            ctk.CTkLabel(header, text="", image=logo).grid(
                row=0, column=0, padx=(20, 12), pady=16
            )

        titles = ctk.CTkFrame(header, fg_color="transparent")
        titles.grid(row=0, column=1, sticky="w")
        ctk.CTkLabel(
            titles,
            text=theme.APP_NAME,
            font=theme.ui_font(17, "bold"),
            text_color=theme.TEXT,
            anchor="w",
        ).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(
            titles,
            text=theme.APP_TAGLINE,
            font=theme.ui_font(11),
            text_color=theme.TEXT_MUTED,
            anchor="w",
        ).grid(row=1, column=0, sticky="w")

        self.env_chip = ctk.CTkLabel(
            header,
            text="Ambiente OK",
            font=theme.ui_font(10, "bold"),
            text_color=theme.SUCCESS,
            fg_color=theme.SUCCESS_SOFT,
            corner_radius=9,
            height=26,
            padx=10,
        )
        self.env_chip.grid(row=0, column=2, padx=(0, 10))

        ctk.CTkButton(
            header,
            text="Verifica ambiente",
            width=140,
            height=30,
            corner_radius=9,
            font=theme.ui_font(11, "bold"),
            fg_color=theme.SURFACE_MUTED,
            hover_color="#E6EBF4",
            text_color=theme.TEXT,
            command=self.controller.show_setup,
        ).grid(row=0, column=3, padx=(0, 20))

    def _build_device_card(self, parent) -> None:
        card = ctk.CTkFrame(
            parent,
            fg_color=theme.SURFACE,
            corner_radius=18,
            border_width=1,
            border_color=theme.BORDER,
        )
        card.grid(row=0, column=0, rowspan=2, sticky="nsew", padx=(0, 16))
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(1, weight=1)

        head = ctk.CTkFrame(card, fg_color="transparent")
        head.grid(row=0, column=0, sticky="ew", padx=18, pady=(16, 4))
        head.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            head,
            text="Dispositivo",
            font=theme.ui_font(15, "bold"),
            text_color=theme.TEXT,
            anchor="w",
        ).grid(row=0, column=0, sticky="w")

        self.status_pill = ctk.CTkLabel(
            head,
            text="Verifica…",
            font=theme.ui_font(10, "bold"),
            corner_radius=9,
            fg_color=theme.SURFACE_MUTED,
            text_color=theme.TEXT_MUTED,
            height=22,
            padx=8,
        )
        self.status_pill.grid(row=0, column=1, sticky="e")

        ctk.CTkButton(
            head,
            text="↻",
            width=28,
            height=28,
            corner_radius=8,
            font=theme.ui_font(13, "bold"),
            fg_color=theme.SURFACE_MUTED,
            hover_color=theme.ACCENT_SOFT,
            text_color=theme.ACCENT,
            command=self.controller.refresh_device,
        ).grid(row=0, column=2, sticky="e", padx=(8, 0))

        self.rows_frame = ctk.CTkFrame(card, fg_color="transparent")
        self.rows_frame.grid(row=1, column=0, sticky="nsew", padx=18, pady=(10, 6))
        self.rows_frame.grid_columnconfigure(1, weight=1)

        self.info_button = ctk.CTkButton(
            card,
            text="Leggi le informazioni",
            height=38,
            corner_radius=10,
            font=theme.ui_font(12, "bold"),
            fg_color=theme.ACCENT,
            hover_color=theme.ACCENT_HOVER,
            command=self.controller.refresh_device,
        )
        self.info_button.grid(row=2, column=0, sticky="ew", padx=18, pady=(6, 16))

    def _build_actions(self, parent) -> None:
        holder = ctk.CTkFrame(parent, fg_color="transparent")
        holder.grid(row=0, column=1, sticky="ew")
        for column in range(2):
            holder.grid_columnconfigure(column, weight=1, uniform="tile")

        tiles = (
            (
                "upgrade",
                "↑",
                "Aggiorna iOS",
                "Scarica l'ultimo firmware firmato e aggiorna mantenendo i dati.",
                "Aggiorna",
                False,
            ),
            (
                "erase",
                "⌦",
                "Flash pulito",
                "Ripristino completo: cancella tutti i dati del dispositivo.",
                "Ripristina",
                True,
            ),
            (
                "ipsw",
                "↓",
                "Flash da IPSW",
                "Scegli un file .ipsw locale e ripristina il dispositivo.",
                "Scegli file…",
                False,
            ),
            (
                "recovery",
                "↺",
                "Esci da Recovery",
                "Riavvia il dispositivo da Recovery o DFU alla modalità normale.",
                "Riavvia",
                False,
            ),
        )

        for index, (key, glyph, title, description, action, danger) in enumerate(tiles):
            tile = self._make_tile(
                holder, key, glyph, title, description, action, danger
            )
            tile.grid(
                row=index // 2,
                column=index % 2,
                sticky="nsew",
                padx=5,
                pady=5,
            )

    def _make_tile(
        self, parent, key, glyph, title, description, action, danger
    ) -> ctk.CTkFrame:
        tile = ctk.CTkFrame(
            parent,
            fg_color=theme.SURFACE,
            corner_radius=16,
            border_width=1,
            border_color=theme.BORDER,
        )
        tile.grid_columnconfigure(1, weight=1)

        badge_colour = theme.DANGER if danger else theme.ACCENT
        badge_background = theme.DANGER_SOFT if danger else theme.ACCENT_SOFT

        ctk.CTkLabel(
            tile,
            text=glyph,
            font=theme.ui_font(14, "bold"),
            text_color=badge_colour,
            fg_color=badge_background,
            corner_radius=9,
            width=30,
            height=30,
        ).grid(row=0, column=0, rowspan=2, padx=(14, 10), pady=(14, 0), sticky="nw")

        ctk.CTkLabel(
            tile,
            text=title,
            font=theme.ui_font(13, "bold"),
            text_color=theme.TEXT,
            anchor="w",
        ).grid(row=0, column=1, sticky="w", padx=(0, 14), pady=(14, 0))

        ctk.CTkLabel(
            tile,
            text=description,
            font=theme.ui_font(10),
            text_color=theme.TEXT_MUTED,
            anchor="w",
            justify="left",
            wraplength=230,
        ).grid(row=1, column=1, sticky="w", padx=(0, 14))

        if key == "ipsw":
            ctk.CTkCheckBox(
                tile,
                text="Cancella i dati (--erase)",
                variable=self.erase_var,
                onvalue="on",
                offvalue="off",
                font=theme.ui_font(10),
                text_color=theme.TEXT_MUTED,
                checkbox_width=16,
                checkbox_height=16,
                corner_radius=4,
                border_width=2,
                fg_color=theme.ACCENT,
                hover_color=theme.ACCENT,
            ).grid(row=2, column=1, sticky="w", padx=(0, 14), pady=(6, 0))

        button = ctk.CTkButton(
            tile,
            text=action,
            height=32,
            corner_radius=9,
            font=theme.ui_font(11, "bold"),
            fg_color=theme.DANGER if danger else theme.ACCENT,
            hover_color=theme.DANGER_HOVER if danger else theme.ACCENT_HOVER,
            command=lambda: self._activate(key),
        )
        button.grid(row=3, column=1, sticky="w", padx=(0, 14), pady=(10, 14))
        self._action_buttons.append(button)
        return tile

    def _build_console(self, parent) -> None:
        card = ctk.CTkFrame(
            parent,
            fg_color=theme.SURFACE,
            corner_radius=18,
            border_width=1,
            border_color=theme.BORDER,
        )
        card.grid(row=1, column=1, sticky="nsew", pady=(12, 0))
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(2, weight=1)

        head = ctk.CTkFrame(card, fg_color="transparent")
        head.grid(row=0, column=0, sticky="ew", padx=18, pady=(14, 6))
        head.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            head,
            text="Attività",
            font=theme.ui_font(15, "bold"),
            text_color=theme.TEXT,
            anchor="w",
        ).grid(row=0, column=0, sticky="w")

        self.status_label = ctk.CTkLabel(
            head,
            text="Pronto",
            font=theme.ui_font(10),
            text_color=theme.TEXT_MUTED,
            anchor="e",
        )
        self.status_label.grid(row=0, column=1, sticky="e", padx=(10, 0))

        self.stop_button = ctk.CTkButton(
            head,
            text="Interrompi",
            width=96,
            height=26,
            corner_radius=8,
            font=theme.ui_font(10, "bold"),
            fg_color=theme.SURFACE_MUTED,
            hover_color="#E6EBF4",
            text_color=theme.DANGER,
            command=self.controller.cancel_current,
            state="disabled",
        )
        self.stop_button.grid(row=0, column=2, sticky="e", padx=(10, 0))

        bar_row = ctk.CTkFrame(card, fg_color="transparent")
        bar_row.grid(row=1, column=0, sticky="ew", padx=18, pady=(0, 6))
        bar_row.grid_columnconfigure(0, weight=1)

        self.progress = ctk.CTkProgressBar(
            bar_row,
            height=8,
            corner_radius=4,
            progress_color=theme.ACCENT,
            fg_color="#E6EBF3",
        )
        self.progress.grid(row=0, column=0, sticky="ew")
        self.progress.set(0)

        self.percent_label = ctk.CTkLabel(
            bar_row,
            text="0%",
            font=theme.ui_font(10, "bold"),
            text_color=theme.TEXT_MUTED,
            width=42,
        )
        self.percent_label.grid(row=0, column=1, sticky="e", padx=(10, 0))

        self.console = ctk.CTkTextbox(
            card,
            fg_color=theme.CONSOLE_BG,
            text_color=theme.CONSOLE_FG,
            corner_radius=12,
            border_width=0,
            font=theme.mono_font(11),
            wrap="none",
            height=200,
        )
        self.console.grid(row=2, column=0, sticky="nsew", padx=18, pady=(4, 16))
        self.console.configure(state="disabled")

    # ------------------------------------------------------------------ actions
    def _activate(self, key: str) -> None:
        if key != "ipsw":
            self.controller.start_operation(key)
            return

        path = filedialog.askopenfilename(
            parent=self,
            title="Seleziona un firmware IPSW",
            filetypes=[("Firmware IPSW", "*.ipsw"), ("Tutti i file", "*.*")],
        )
        if not path:
            return
        try:
            firmware = ipsw_mod.inspect(path)
        except ValueError as exc:
            messagebox.showerror("File non valido", str(exc), parent=self)
            return
        self.log(f"Firmware selezionato: {firmware.name} ({firmware.size_label})")
        self.controller.start_operation(
            "ipsw", ipsw_path=firmware.path, erase=self.erase_var.get() == "on"
        )

    # ------------------------------------------------------------------- states
    def set_busy(self, busy: bool) -> None:
        self._busy = busy
        state = "disabled" if busy else "normal"
        for button in self._action_buttons:
            button.configure(state=state)
        self.info_button.configure(state=state)
        self.stop_button.configure(state="normal" if busy else "disabled")

        if busy:
            self._known_progress = False
            self._pulse_value = 0.05
            self.progress.set(0.05)
            self.percent_label.configure(text="…")
            self._pulse()
        else:
            self._cancel_pulse()

    def _pulse(self) -> None:
        if not self._busy or self._known_progress:
            return
        self._pulse_value += 0.015
        if self._pulse_value > 1.0:
            self._pulse_value = 0.05
        self.progress.set(self._pulse_value)
        self._pulse_job = self.after(70, self._pulse)

    def _cancel_pulse(self) -> None:
        if self._pulse_job is not None:
            try:
                self.after_cancel(self._pulse_job)
            except Exception:
                pass
            self._pulse_job = None

    def set_progress(self, value: int) -> None:
        value = max(0, min(100, int(value)))
        self._known_progress = True
        self._cancel_pulse()
        self.progress.set(value / 100)
        self.percent_label.configure(text=f"{value}%")

    def set_status(self, text: str) -> None:
        self.status_label.configure(text=text)

    def set_environment_state(self, ready: bool) -> None:
        if ready:
            self.env_chip.configure(
                text="Ambiente OK",
                text_color=theme.SUCCESS,
                fg_color=theme.SUCCESS_SOFT,
            )
        else:
            self.env_chip.configure(
                text="Requisiti mancanti",
                text_color=theme.DANGER,
                fg_color=theme.DANGER_SOFT,
            )

    def show_device(self, device: device_mod.Device) -> None:
        for child in self.rows_frame.winfo_children():
            child.destroy()

        if device is None or not device.connected:
            self.status_pill.configure(
                text="Nessun dispositivo",
                fg_color=theme.DANGER_SOFT,
                text_color=theme.DANGER,
            )
            ctk.CTkLabel(
                self.rows_frame,
                text=(
                    "Collega un iPhone o un iPad via USB e premi «Leggi le informazioni».\n\n"
                    "Se il dispositivo è in Recovery o DFU, Open3u lo rileva automaticamente."
                ),
                font=theme.ui_font(11),
                text_color=theme.TEXT_MUTED,
                anchor="w",
                justify="left",
                wraplength=270,
            ).grid(row=0, column=0, columnspan=2, sticky="w", pady=8)
            self.set_status("Nessun dispositivo collegato")
            return

        if device.mode == "normal":
            self.status_pill.configure(
                text="Connesso",
                fg_color=theme.SUCCESS_SOFT,
                text_color=theme.SUCCESS,
            )
        else:
            self.status_pill.configure(
                text=device.mode_label,
                fg_color=theme.WARNING_SOFT,
                text_color=theme.WARNING,
            )

        for index, (label, value) in enumerate(device_mod.summary_rows(device)):
            ctk.CTkLabel(
                self.rows_frame,
                text=label,
                font=theme.ui_font(10),
                text_color=theme.TEXT_MUTED,
                anchor="w",
            ).grid(row=index, column=0, sticky="nw", pady=3)
            ctk.CTkLabel(
                self.rows_frame,
                text=value,
                font=theme.ui_font(11, "bold"),
                text_color=theme.TEXT,
                anchor="w",
                justify="left",
                wraplength=200,
            ).grid(row=index, column=1, sticky="w", padx=(10, 0), pady=3)

        self.set_status(f"Dispositivo in modalità {device.mode_label.lower()}")

    def log(self, text: str) -> None:
        self.console.configure(state="normal")
        self.console.insert("end", text + "\n")
        last_line = int(self.console.index("end-1c").split(".")[0])
        if last_line > 4000:
            self.console.delete("1.0", "1200.0")
        self.console.see("end")
        self.console.configure(state="disabled")


class App(ctk.CTk):
    """Main window: switches between the setup screen and the working screen."""

    def __init__(self):
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        super().__init__(fg_color=theme.BG)

        self.title(f"{theme.APP_NAME} — {theme.APP_TAGLINE}")
        self.geometry("1180x800")
        self.minsize(1060, 740)
        theme.apply_window_icon(self)

        self.events: "queue.Queue[tuple[str, object]]" = queue.Queue()
        self.runner: Optional[CommandRunner] = None
        self._busy = False

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.setup_screen = SetupScreen(
            self, on_continue=self.show_main, on_recheck=self.refresh_checks
        )
        self.main_screen = MainScreen(self, controller=self)

        self.show_setup()
        self.refresh_checks()
        self.after(70, self._pump)
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # ------------------------------------------------------------------ screens
    def show_setup(self) -> None:
        self.main_screen.grid_remove()
        self.setup_screen.grid(row=0, column=0, sticky="nsew")
        self.setup_screen.tkraise()

    def show_main(self) -> None:
        self.setup_screen.grid_remove()
        self.main_screen.grid(row=0, column=0, sticky="nsew")
        self.main_screen.tkraise()
        self.refresh_device()

    # ------------------------------------------------------------------ workers
    def post(self, kind: str, payload: object) -> None:
        self.events.put((kind, payload))

    def refresh_checks(self) -> None:
        tools.reset_cache()
        self.setup_screen.set_checking()

        def worker() -> None:
            self.post("checks", tools.environment_check())

        threading.Thread(target=worker, daemon=True).start()

    def refresh_device(self) -> None:
        self.main_screen.set_status("Lettura del dispositivo…")

        def worker() -> None:
            try:
                device = device_mod.read_device()
            except Exception:
                device = device_mod.Device()
            self.post("device", device)

        threading.Thread(target=worker, daemon=True).start()

    def start_operation(
        self, key: str, ipsw_path: Optional[str] = None, erase: bool = False
    ) -> None:
        if self._busy:
            return

        operation = operations.OPERATIONS[key]
        argv, error = operations.build(key, ipsw_path=ipsw_path, erase=erase)
        if error:
            messagebox.showerror("Impossibile avviare", error, parent=self)
            return
        if operation.confirm and not messagebox.askyesno(
            operation.title, operation.confirm, icon="warning", parent=self
        ):
            return

        self._busy = True
        self.runner = CommandRunner(argv)
        self.post("busy", True)
        self.post("status", f"{operation.title} in corso…")
        self.post("line", f"$ {format_command(argv)}")
        self.post("line", "")

        runner = self.runner

        def on_line(text: str) -> None:
            self.post("line", text)

        def on_progress(value: int) -> None:
            self.post("progress", value)

        def worker() -> None:
            code = runner.run(on_line, on_progress)
            self.post("done", (code, operation.title))

        threading.Thread(target=worker, daemon=True).start()

    def cancel_current(self) -> None:
        if self.runner is not None and self._busy:
            self.runner.cancel()
            self.main_screen.log("Interruzione richiesta…")
            self.main_screen.set_status("Interruzione…")

    # ------------------------------------------------------------------- events
    def _pump(self) -> None:
        try:
            while True:
                kind, payload = self.events.get_nowait()
                self._dispatch(kind, payload)
        except queue.Empty:
            pass
        self.after(70, self._pump)

    def _dispatch(self, kind: str, payload: object) -> None:
        if kind == "line":
            self.main_screen.log(str(payload))
        elif kind == "progress":
            self.main_screen.set_progress(int(payload))
        elif kind == "status":
            self.main_screen.set_status(str(payload))
        elif kind == "busy":
            self._busy = bool(payload)
            self.main_screen.set_busy(bool(payload))
        elif kind == "device":
            self.main_screen.show_device(payload)
        elif kind == "checks":
            self.setup_screen.show_checks(payload)
            self.main_screen.set_environment_state(tools.is_ready(payload))
        elif kind == "done":
            code, title = payload
            self._busy = False
            self.main_screen.set_busy(False)
            succeeded = code == 0
            self.main_screen.log("")
            if succeeded:
                self.main_screen.log(f"— {title}: completato —")
                self.main_screen.set_status(f"{title}: completato")
                self.main_screen.set_progress(100)
            else:
                self.main_screen.log(f"— {title}: terminato con codice {code} —")
                self.main_screen.set_status(f"{title}: errore ({code})")
            self.refresh_device()

    def _on_close(self) -> None:
        if self._busy and self.runner is not None:
            if not messagebox.askyesno(
                "Operazione in corso",
                "Un'operazione è ancora in corso.\nInterromperla e uscire?",
                icon="warning",
                parent=self,
            ):
                return
            self.runner.cancel()
        self.destroy()


def main() -> None:
    app = App()
    app.mainloop()
