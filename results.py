import tkinter as tk
from tkinter import ttk
from utils import fmt

# ── Кольорова палітра ──────────────────────────────────────────────────────────
TEAL       = "#00897B"
TEAL_DARK  = "#00695C"
TEAL_LIGHT = "#B2DFDB"
TEAL_BG    = "#E0F2F1"
WHITE      = "#FFFFFF"
TEXT_DARK  = "#1A1A2E"
PIVOT_CLR  = "#FFE082"   # підсвічування провідного рядка
TARGET_CLR = "#B2EBF2"   # підсвічування рядка що змінився
GREY_LINE  = "#CFD8DC"


def open_results(parent, x, steps, A_orig, b_orig, residual):
    win = tk.Toplevel(parent)
    win.title("Результати — Метод Гауса")
    win.configure(bg=WHITE)
    win.resizable(True, True)
    win.geometry("760x680")

    # ── Заголовок ────────────────────────────────────────────────────────────
    hdr = tk.Frame(win, bg=TEAL, pady=10)
    hdr.pack(fill="x")
    tk.Label(
        hdr, text="Метод Гауса — покроковий розв'язок",
        font=("Courier", 14, "bold"), bg=TEAL, fg=WHITE
    ).pack()

    # ── Прокрутна область ────────────────────────────────────────────────────
    canvas = tk.Canvas(win, bg=WHITE, highlightthickness=0)
    scrollbar = ttk.Scrollbar(win, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)

    frame = tk.Frame(canvas, bg=WHITE)
    canvas_window = canvas.create_window((0, 0), window=frame, anchor="nw")

    def on_configure(event):
        canvas.configure(scrollregion=canvas.bbox("all"))
        canvas.itemconfig(canvas_window, width=event.width)

    frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.bind("<Configure>", on_configure)
    canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(-1*(e.delta//120), "units"))

    n = len(x)

    # ── Секція: кроки ─────────────────────────────────────────────────────────
    _section(frame, "Покрокове виконання алгоритму")

    for idx, step in enumerate(steps):
        # Опис кроку
        step_frame = tk.Frame(frame, bg=WHITE, pady=2)
        step_frame.pack(fill="x", padx=20)

        badge_color = TEAL if step["type"] == "eliminate" else (
            "#FF8A65" if step["type"] == "swap" else TEAL_DARK
        )
        tk.Label(
            step_frame,
            text=f" Крок {idx+1} ",
            font=("Courier", 9, "bold"),
            bg=badge_color, fg=WHITE,
            padx=4, pady=1
        ).pack(side="left")
        tk.Label(
            step_frame,
            text=f"  {step['desc']}",
            font=("Courier", 10),
            bg=WHITE, fg=TEXT_DARK
        ).pack(side="left")

        # Матриця після кроку
        _draw_matrix(frame, step["matrix"], n,
                     pivot=step.get("pivot", -1),
                     target=step.get("target_row", -1))

        # Якщо є часткові x
        if "x" in step:
            xrow = tk.Frame(frame, bg=TEAL_BG, pady=4, padx=20)
            xrow.pack(fill="x", padx=20, pady=(0, 4))
            vals = "   ".join(
                f"x{i+1} = {step['x'][i]:.4f}" if step['x'][i] != 0 else f"x{i+1} = ?"
                for i in range(n)
            )
            tk.Label(xrow, text=vals, font=("Courier", 10),
                     bg=TEAL_BG, fg=TEAL_DARK).pack(anchor="w")

        # Роздільник
        tk.Frame(frame, bg=GREY_LINE, height=1).pack(fill="x", padx=20, pady=2)

    # ── Секція: результат ─────────────────────────────────────────────────────
    _section(frame, "Розв'язок системи")

    res_frame = tk.Frame(frame, bg=TEAL_BG, padx=20, pady=12)
    res_frame.pack(fill="x", padx=20, pady=4)
    for i, xi in enumerate(x):
        tk.Label(
            res_frame,
            text=f"  x{i+1} = {xi:.6f}",
            font=("Courier", 13, "bold"),
            bg=TEAL_BG, fg=TEAL_DARK
        ).pack(anchor="w")

    # ── Секція: перевірка ─────────────────────────────────────────────────────
    _section(frame, "Перевірка (нев'язка)")

    chk_frame = tk.Frame(frame, bg=WHITE, padx=20, pady=6)
    chk_frame.pack(fill="x", padx=20)

    for i in range(n):
        lhs = sum(A_orig[i][j] * x[j] for j in range(n))
        row_res = abs(lhs - b_orig[i])
        line = (
            "  " +
            " + ".join(f"({A_orig[i][j]:.4f})·x{j+1}" for j in range(n)) +
            f" = {lhs:.6f}  (має бути {b_orig[i]:.4f})"
        )
        color = TEAL_DARK if row_res < 1e-8 else "#C62828"
        tk.Label(chk_frame, text=line, font=("Courier", 9),
                 bg=WHITE, fg=color).pack(anchor="w")

    err_frame = tk.Frame(frame, bg=TEAL, padx=20, pady=8)
    err_frame.pack(fill="x", padx=20, pady=(6, 2))
    tk.Label(
        err_frame,
        text=f"  Максимальна нев'язка  ||Ax − b||∞ = {residual:.2e}",
        font=("Courier", 11, "bold"),
        bg=TEAL, fg=WHITE
    ).pack(anchor="w")

    # ── Кнопка закрити ───────────────────────────────────────────────────────
    tk.Button(
        frame, text="Закрити", command=win.destroy,
        bg=TEAL_DARK, fg=WHITE, font=("Courier", 10, "bold"),
        relief="flat", padx=16, pady=6, cursor="hand2"
    ).pack(pady=14)


# ── Допоміжні функції ─────────────────────────────────────────────────────────

def _section(parent, title):
    f = tk.Frame(parent, bg=TEAL_DARK, pady=5)
    f.pack(fill="x", padx=0, pady=(10, 2))
    tk.Label(f, text=f"  {title}", font=("Courier", 11, "bold"),
             bg=TEAL_DARK, fg=WHITE).pack(anchor="w", padx=8)


def _draw_matrix(parent, M, n, pivot=-1, target=-1):
    """Малює розширену матрицю [A|b] з підсвічуванням рядків."""
    mf = tk.Frame(parent, bg=WHITE, padx=30, pady=4)
    mf.pack(anchor="w")

    # Заголовок колонок
    hrow = tk.Frame(mf, bg=WHITE)
    hrow.pack(anchor="w")
    tk.Label(hrow, text="    ", bg=WHITE, width=3).pack(side="left")
    for j in range(n):
        tk.Label(hrow, text=f"  a{j+1} ", font=("Courier", 8),
                 bg=WHITE, fg=TEAL_DARK, width=9).pack(side="left")
    tk.Label(hrow, text="  |  b", font=("Courier", 8),
             bg=WHITE, fg=TEAL_DARK, width=9).pack(side="left")

    for i, row in enumerate(M):
        if i == pivot:
            row_bg = PIVOT_CLR
        elif i == target:
            row_bg = TARGET_CLR
        else:
            row_bg = TEAL_BG if i % 2 == 0 else WHITE

        rf = tk.Frame(mf, bg=row_bg)
        rf.pack(anchor="w")
        tk.Label(rf, text=f"R{i+1} ", font=("Courier", 9, "bold"),
                 bg=row_bg, fg=TEAL_DARK, width=3).pack(side="left")
        for j, val in enumerate(row[:-1]):
            tk.Label(rf, text=fmt(val), font=("Courier", 10),
                     bg=row_bg, fg=TEXT_DARK, width=9).pack(side="left")
        # Роздільник |
        tk.Label(rf, text=" │ ", font=("Courier", 10),
                 bg=row_bg, fg=TEAL).pack(side="left")
        tk.Label(rf, text=fmt(row[-1]), font=("Courier", 10),
                 bg=row_bg, fg=TEAL_DARK, width=9).pack(side="left")