"""Shared look-and-feel for tkinter / ttk (Tokyo Night–inspired dark theme)."""

from __future__ import annotations

from typing import Any

# Base palette
BG = "#16161e"
BG_ELEVATED = "#1a1b26"
BG_PANEL = "#24283b"
BG_INPUT = "#1f2335"
BG_HOVER = "#2f3549"
BORDER = "#3b4261"
FG = "#c0caf5"
FG_DIM = "#565f89"
FG_MUTED = "#a9b1d6"
ACCENT = "#7aa2f7"
ACCENT_SOFT = "#3d59a1"
ACCENT_ON = "#16161e"
SELECT = "#33467c"
SUCCESS = "#9ece6a"
WARN = "#e0af68"
ERROR = "#f7768e"
LOG_BG = "#0f0f14"

# Legacy aliases used across the project
BG_LOG = LOG_BG

_ui_font: str | None = None
_ui_font_mono: str | None = None


def pick_ui_font(root: Any) -> str:
    from tkinter import font as tkfont

    families = {f.lower(): f for f in tkfont.families(root)}
    for name in (
        "Inter",
        "Ubuntu",
        "Cantarell",
        "Noto Sans",
        "DejaVu Sans",
        "Liberation Sans",
        "Segoe UI",
        "TkDefaultFont",
    ):
        hit = families.get(name.lower())
        if hit:
            return hit
    return tkfont.nametofont("TkDefaultFont").actual()["family"]


def pick_mono_font(root: Any) -> str:
    from tkinter import font as tkfont

    families = {f.lower(): f for f in tkfont.families(root)}
    for name in (
        "JetBrains Mono",
        "Fira Code",
        "Ubuntu Mono",
        "DejaVu Sans Mono",
        "Liberation Mono",
        "Consolas",
        "Courier New",
    ):
        hit = families.get(name.lower())
        if hit:
            return hit
    return pick_ui_font(root)


def init_fonts(root: Any) -> None:
    global _ui_font, _ui_font_mono
    if _ui_font is None:
        _ui_font = pick_ui_font(root)
    if _ui_font_mono is None:
        _ui_font_mono = pick_mono_font(root)


def font(size: int = 10, *, bold: bool = False, mono: bool = False) -> tuple[str, int, str]:
    fam = (_ui_font_mono if mono else _ui_font) or "TkDefaultFont"
    if bold:
        return (fam, size, "bold")
    return (fam, size)


def configure_root_window(win: Any, *, title: str | None = None) -> None:
    init_fonts(win)
    win.configure(bg=BG)
    if title is not None:
        win.title(title)


def maximize_window(win: Any) -> bool:
    """Maximize the window, or size it to the screen if the WM has no zoomed state."""
    win.update_idletasks()
    for attempt in (
        lambda: win.state("zoomed"),
        lambda: win.wm_attributes("-zoomed", True),
        lambda: win.attributes("-zoomed", True),
    ):
        try:
            attempt()
            return True
        except Exception:
            continue
    sw = win.winfo_screenwidth()
    sh = win.winfo_screenheight()
    margin_y = 36 if sh > 600 else 0
    w = max(sw, 800)
    h = max(sh - margin_y, 560)
    win.geometry(f"{w}x{h}+0+0")
    return False


def apply_startup_window(
    win: Any,
    *,
    min_width: int = 900,
    min_height: int = 560,
    maximize: bool = True,
) -> None:
    """Size the main window to the display so headers and panes are not clipped."""
    win.minsize(min_width, min_height)
    if maximize:
        win.after(100, lambda: maximize_window(win))

    def toggle_fullscreen(_event: object | None = None) -> str:
        try:
            on = bool(win.attributes("-fullscreen"))
            win.attributes("-fullscreen", not on)
        except Exception:
            maximize_window(win)
        return "break"

    win.bind("<F11>", toggle_fullscreen)


def add_accent_strip(parent: Any, tk: Any, *, height: int = 3) -> Any:
    bar = tk.Frame(parent, bg=ACCENT, height=height, highlightthickness=0)
    bar.pack(fill=tk.X)
    return bar


def style_listbox(lb: Any) -> None:
    lb.configure(
        bg=BG_PANEL,
        fg=FG,
        selectbackground=SELECT,
        selectforeground=FG,
        highlightthickness=1,
        highlightbackground=BORDER,
        highlightcolor=ACCENT,
        borderwidth=0,
        activestyle="none",
        relief="flat",
        font=font(10),
    )


def listbox_measure_width(lb: Any, *, min_chars: int = 18, pad_chars: int = 2) -> int:
    """Character width so the longest listbox row is not clipped (proportional font)."""
    from tkinter import font as tkfont

    if lb.size() == 0:
        return min_chars
    f = tkfont.Font(font=lb.cget("font"))
    char_w = max(f.measure("M"), f.measure("0"), 1)
    max_px = 0
    max_len = min_chars
    for i in range(lb.size()):
        text = lb.get(i)
        max_len = max(max_len, len(text))
        max_px = max(max_px, f.measure(text))
    from_chars = int(max_px / char_w) + pad_chars
    return max(min_chars, max_len, from_chars)


def listbox_pixel_width(lb: Any, *, extra_px: int = 36) -> int:
    """Pixel width for a paned pane that fits the widest listbox row."""
    from tkinter import font as tkfont

    if lb.size() == 0:
        return 200
    f = tkfont.Font(font=lb.cget("font"))
    max_px = max(f.measure(lb.get(i)) for i in range(lb.size()))
    return int(max_px) + extra_px


def style_text_widget(txt: Any, *, mono: bool = False) -> None:
    txt.configure(
        bg=BG_PANEL,
        fg=FG,
        insertbackground=ACCENT,
        selectbackground=SELECT,
        selectforeground=FG,
        relief="flat",
        highlightthickness=1,
        highlightbackground=BORDER,
        highlightcolor=ACCENT,
        padx=8,
        pady=6,
        font=font(10, mono=mono),
    )


def style_paned_window(pw: Any, tk: Any) -> None:
    pw.configure(
        bg=BG,
        sashwidth=6,
        sashrelief=tk.FLAT,
        opaqueresize=True,
        showhandle=False,
        bd=0,
    )


def apply_ttk_styles(style: Any, root: Any) -> None:
    """Apply theme to a ttk.Style bound to root."""
    init_fonts(root)
    try:
        style.theme_use("clam")
    except Exception:
        pass

    f10 = font(10)
    f10b = font(10, bold=True)
    f9 = font(9)
    f14b = font(14, bold=True)

    style.configure(".", background=BG, foreground=FG, font=f10, borderwidth=0)
    style.configure("TFrame", background=BG)
    style.configure("Card.TFrame", background=BG_PANEL, relief="flat")
    style.configure("Header.TFrame", background=BG_ELEVATED)
    style.configure("Status.TFrame", background=BG_ELEVATED)
    style.configure("Panel.TFrame", background=BG_PANEL)

    style.configure("TLabel", background=BG, foreground=FG, font=f10)
    style.configure("Card.TLabel", background=BG_PANEL, foreground=FG, font=f10)
    style.configure("Header.TLabel", background=BG_ELEVATED, foreground=ACCENT, font=f14b)
    style.configure("Title.TLabel", background=BG, foreground=FG, font=font(12, bold=True))
    style.configure("PanelTitle.TLabel", background=BG_PANEL, foreground=FG, font=font(11, bold=True))
    style.configure("Dim.TLabel", background=BG, foreground=FG_DIM, font=f9)
    style.configure("CardDim.TLabel", background=BG_PANEL, foreground=FG_DIM, font=f9)

    style.configure(
        "TButton",
        background=BG_HOVER,
        foreground=FG,
        bordercolor=BORDER,
        lightcolor=BG_HOVER,
        darkcolor=BG_HOVER,
        focuscolor=ACCENT,
        padding=(12, 7),
        font=f10,
    )
    style.map(
        "TButton",
        background=[("active", BORDER), ("pressed", SELECT), ("disabled", BG_PANEL)],
        foreground=[("disabled", FG_DIM)],
    )
    style.configure(
        "Accent.TButton",
        background=ACCENT,
        foreground=ACCENT_ON,
        bordercolor=ACCENT,
        lightcolor=ACCENT,
        darkcolor=ACCENT_SOFT,
        padding=(14, 8),
        font=f10b,
    )
    style.map(
        "Accent.TButton",
        background=[("active", ACCENT_SOFT), ("pressed", SELECT), ("disabled", BG_PANEL)],
        foreground=[("disabled", FG_DIM)],
    )

    style.configure(
        "TEntry",
        fieldbackground=BG_INPUT,
        foreground=FG,
        insertcolor=ACCENT,
        bordercolor=BORDER,
        lightcolor=BG_INPUT,
        darkcolor=BG_INPUT,
        padding=8,
        font=f10,
    )
    style.map(
        "TEntry",
        fieldbackground=[("focus", BG_PANEL)],
        bordercolor=[("focus", ACCENT)],
    )

    style.configure(
        "TCombobox",
        fieldbackground=BG_INPUT,
        background=BG_HOVER,
        foreground=FG,
        arrowcolor=FG,
        bordercolor=BORDER,
        padding=6,
        font=f10,
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", BG_INPUT)],
        selectbackground=[("readonly", SELECT)],
        bordercolor=[("focus", ACCENT)],
    )

    style.configure(
        "TCheckbutton",
        background=BG,
        foreground=FG,
        focuscolor=ACCENT,
        font=f10,
    )
    style.map("TCheckbutton", background=[("active", BG)])
    style.configure(
        "Card.TCheckbutton",
        background=BG_PANEL,
        foreground=FG,
    )
    style.map("Card.TCheckbutton", background=[("active", BG_PANEL)])

    style.configure(
        "TLabelframe",
        background=BG_PANEL,
        foreground=ACCENT,
        bordercolor=BORDER,
        relief="flat",
        borderwidth=1,
        font=f10b,
    )
    style.configure(
        "TLabelframe.Label",
        background=BG_PANEL,
        foreground=ACCENT,
        font=f10b,
    )

    style.configure(
        "TNotebook",
        background=BG,
        borderwidth=0,
        tabmargins=(2, 6, 2, 0),
    )
    style.configure(
        "TNotebook.Tab",
        background=BG_ELEVATED,
        foreground=FG_DIM,
        padding=(18, 10),
        font=f10,
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", BG_PANEL), ("active", BG_HOVER)],
        foreground=[("selected", ACCENT), ("active", FG)],
        expand=[("selected", (2, 2, 2, 0))],
    )

    style.configure(
        "Treeview",
        background=BG_PANEL,
        foreground=FG,
        fieldbackground=BG_PANEL,
        bordercolor=BORDER,
        rowheight=30,
        font=f10,
    )
    style.configure(
        "Treeview.Heading",
        background=BG_ELEVATED,
        foreground=ACCENT,
        relief="flat",
        borderwidth=0,
        font=f10b,
        padding=(8, 6),
    )
    style.map(
        "Treeview",
        background=[("selected", SELECT)],
        foreground=[("selected", FG)],
    )

    style.configure(
        "Vertical.TScrollbar",
        background=BG_ELEVATED,
        troughcolor=BG,
        bordercolor=BG,
        arrowcolor=FG_DIM,
        gripcount=0,
    )
    style.map(
        "Vertical.TScrollbar",
        background=[("active", BORDER), ("pressed", SELECT)],
    )
    style.configure("Horizontal.TScrollbar", background=BG_ELEVATED, troughcolor=BG)

    style.configure(
        "TProgressbar",
        background=ACCENT,
        troughcolor=BG_INPUT,
        bordercolor=BG,
        lightcolor=ACCENT,
        darkcolor=ACCENT,
        thickness=8,
    )

    style.configure("TSeparator", background=BORDER)

    # Pop-down list for combobox (clam)
    try:
        root.option_add("*TCombobox*Listbox.background", BG_PANEL)
        root.option_add("*TCombobox*Listbox.foreground", FG)
        root.option_add("*TCombobox*Listbox.selectBackground", SELECT)
        root.option_add("*TCombobox*Listbox.selectForeground", FG)
    except Exception:
        pass


def style_toplevel(win: Any, tk: Any, ttk: Any) -> None:
    """Theme a dialog window and return style for further tweaks."""
    configure_root_window(win)
    style = ttk.Style(win)
    apply_ttk_styles(style, win)
    return style


class ToolTip:
    """Hover tooltip for tk/ttk widgets."""

    def __init__(self, widget: Any, text: str, *, tk_mod: Any) -> None:
        self.widget = widget
        self.text = text
        self._tk = tk_mod
        self._tip: Any = None
        widget.bind("<Enter>", self._show, add="+")
        widget.bind("<Leave>", self._hide, add="+")

    def _show(self, _event: object = None) -> None:
        if not self.text or self._tip:
            return
        x = self.widget.winfo_rootx() + 12
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 4
        self._tip = tw = self._tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        lbl = self._tk.Label(
            tw,
            text=self.text,
            bg=BG_PANEL,
            fg=FG,
            relief="solid",
            borderwidth=1,
            font=font(9),
            justify=self._tk.LEFT,
            wraplength=340,
            padx=8,
            pady=6,
        )
        lbl.pack()

    def _hide(self, _event: object = None) -> None:
        if self._tip:
            self._tip.destroy()
            self._tip = None


def add_tooltip(widget: Any, text: str, tk: Any) -> ToolTip | None:
    if not text:
        return None
    return ToolTip(widget, text, tk_mod=tk)


def tk_label(
    parent: Any,
    tk: Any,
    text: str = "",
    *,
    dim: bool = False,
    warn: bool = False,
    wraplength: int | None = None,
    bg: str | None = None,
) -> Any:
    if warn:
        fg_color = WARN
    elif dim:
        fg_color = FG_DIM
    else:
        fg_color = FG_MUTED
    kw: dict[str, Any] = {
        "text": text,
        "bg": bg or BG,
        "fg": fg_color,
        "font": font(9),
        "justify": tk.LEFT,
    }
    if wraplength:
        kw["wraplength"] = wraplength
    return tk.Label(parent, **kw)
