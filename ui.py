import tkinter as tk
from tkinter import messagebox
from gauss import gauss, check_residual
from results import open_results
from utils import parse_matrix

# ── Палітра ───────────────────────────────────────────────────────────────────
TEAL       = "#00897B"
TEAL_DARK  = "#00695C"
TEAL_LIGHT = "#B2DFDB"
TEAL_BG    = "#E0F2F1"
WHITE      = "#FFFFFF"
TEXT_DARK  = "#1A1A2E"

# Дані варіанту 1
DEFAULT_A = [
    [1,  1, 2],
    [2, -1, 2],
    [4,  1, 4],
]
DEFAULT_B = [-1, -4, -2]
N = 3


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Лабораторна робота 5 — Метод Гауса")
        self.configure(bg=WHITE)
        self.resizable(False, False)
        self._build()

    def _build(self):
        # ── Заголовок ─────────────────────────────────────────────────────────
        hdr = tk.Frame(self, bg=TEAL, pady=14)
        hdr.pack(fill="x")
        tk.Label(
            hdr,
            text="Метод Гауса з послідовним виключенням невідомих",
            font=("Courier", 13, "bold"),
            bg=TEAL, fg=WHITE
        ).pack()
        tk.Label(
            hdr,
            text="Лабораторна робота №5  •  Варіант 1",
            font=("Courier", 9),
            bg=TEAL, fg=TEAL_LIGHT
        ).pack()

        # ── Підказка ──────────────────────────────────────────────────────────
        info = tk.Frame(self, bg=TEAL_BG, pady=6)
        info.pack(fill="x", padx=20, pady=(12, 0))
        tk.Label(
            info,
            text="Введіть коефіцієнти матриці A та вільні члени b",
            font=("Courier", 10),
            bg=TEAL_BG, fg=TEAL_DARK
        ).pack()

        # ── Таблиця введення ──────────────────────────────────────────────────
        table_frame = tk.Frame(self, bg=WHITE, pady=10)
        table_frame.pack(padx=30)

        # Заголовки
        headers = ["a₁", "a₂", "a₃", "│", "b"]
        col_map  = [0, 1, 2, 3, 4]
        for col, h in zip(col_map, headers):
            fg = TEAL_DARK if h != "│" else TEAL
            font = ("Courier", 10, "bold")
            tk.Label(
                table_frame, text=f"  {h}  ",
                font=font, bg=WHITE, fg=fg
            ).grid(row=0, column=col, padx=4, pady=2)

        self.entries = []
        for i in range(N):
            row_entries = []
            row_bg = TEAL_BG if i % 2 == 0 else WHITE
            # Мітка рядка
            tk.Label(
                table_frame, text=f"R{i+1}",
                font=("Courier", 9, "bold"),
                bg=WHITE, fg=TEAL_DARK
            ).grid(row=i+1, column=5, padx=(8, 0))

            for j in range(N):
                e = tk.Entry(
                    table_frame, width=7,
                    font=("Courier", 11),
                    justify="center",
                    bg=row_bg, fg=TEXT_DARK,
                    relief="flat",
                    highlightthickness=1,
                    highlightcolor=TEAL,
                    highlightbackground=TEAL_LIGHT
                )
                e.insert(0, str(DEFAULT_A[i][j]))
                e.grid(row=i+1, column=j, padx=4, pady=4)
                row_entries.append(e)

            # Роздільник |
            tk.Label(
                table_frame, text=" │ ",
                font=("Courier", 12),
                bg=WHITE, fg=TEAL
            ).grid(row=i+1, column=3)

            # Вільний член b
            e_b = tk.Entry(
                table_frame, width=7,
                font=("Courier", 11),
                justify="center",
                bg="#FFF9C4", fg=TEAL_DARK,
                relief="flat",
                highlightthickness=1,
                highlightcolor=TEAL,
                highlightbackground=TEAL_LIGHT
            )
            e_b.insert(0, str(DEFAULT_B[i]))
            e_b.grid(row=i+1, column=4, padx=4, pady=4)
            row_entries.append(e_b)

            self.entries.append(row_entries)

        # ── Кнопки ────────────────────────────────────────────────────────────
        btn_frame = tk.Frame(self, bg=WHITE, pady=14)
        btn_frame.pack()

        tk.Button(
            btn_frame,
            text="▶  Розв'язати",
            command=self._solve,
            bg=TEAL, fg=WHITE,
            font=("Courier", 11, "bold"),
            relief="flat", padx=18, pady=8,
            cursor="hand2",
            activebackground=TEAL_DARK,
            activeforeground=WHITE
        ).pack(side="left", padx=8)

        tk.Button(
            btn_frame,
            text="✕  Очистити",
            command=self._clear,
            bg=WHITE, fg=TEAL_DARK,
            font=("Courier", 11),
            relief="flat", padx=18, pady=8,
            cursor="hand2",
            highlightthickness=1,
            highlightbackground=TEAL
        ).pack(side="left", padx=8)

        # ── Статусний рядок ───────────────────────────────────────────────────
        self.status_var = tk.StringVar(value="Готово до розв'язання")
        status_bar = tk.Frame(self, bg=TEAL_BG, pady=4)
        status_bar.pack(fill="x", side="bottom")
        tk.Label(
            status_bar,
            textvariable=self.status_var,
            font=("Courier", 9),
            bg=TEAL_BG, fg=TEAL_DARK
        ).pack(anchor="w", padx=14)

    def _solve(self):
        try:
            A, b = parse_matrix(self.entries, N)
        except ValueError:
            messagebox.showerror("Помилка", "Перевірте введені дані — всі поля мають містити числа")
            return

        A_orig = [row[:] for row in A]
        b_orig = b[:]

        x, steps, error = gauss(A, b)
        if error:
            messagebox.showerror("Помилка", error)
            return

        res = check_residual(A_orig, b_orig, x)
        self.status_var.set(
            f"Розв'язано: x1={x[0]:.4f}  x2={x[1]:.4f}  x3={x[2]:.4f}   "
            f"||Ax−b||∞ = {res:.2e}"
        )
        open_results(self, x, steps, A_orig, b_orig, res)

    def _clear(self):
        for i in range(N):
            for j in range(N + 1):
                self.entries[i][j].delete(0, tk.END)
        self.status_var.set("Готово до розв'язання")