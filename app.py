"""
Spelling Corrector — Tkinter GUI
=================================
NLP Lab 4 | AI-23 | NUTECH
Run locally or via Docker (see README.md)
"""

import re
import heapq
import threading
import tkinter as tk
from tkinter import ttk, messagebox, font as tkfont
from collections import Counter

# ─────────────────────────────────────────────────────────────────────────────
#  NLP CORE — Norvig Probabilistic Spelling Corrector
# ─────────────────────────────────────────────────────────────────────────────

CORPUS_PATH = "big.txt"
LETTERS     = "abcdefghijklmnopqrstuvwxyz"


def words(text: str) -> list:
    return re.findall(r"\w+", text.lower())


def load_corpus(path: str) -> Counter:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return Counter(words(f.read()))
    except FileNotFoundError:
        return Counter()


def edits1(word: str) -> set:
    splits     = [(word[:i], word[i:]) for i in range(len(word) + 1)]
    deletes    = [L + R[1:]             for L, R in splits if R]
    transposes = [L + R[1] + R[0] + R[2:] for L, R in splits if len(R) > 1]
    replaces   = [L + c + R[1:]         for L, R in splits if R for c in LETTERS]
    inserts    = [L + c + R             for L, R in splits for c in LETTERS]
    return set(deletes + transposes + replaces + inserts)


def edits2(word: str) -> set:
    return set(e2 for e1 in edits1(word) for e2 in edits1(e1))


def known(word_list: list, word_freq: Counter) -> set:
    return set(w for w in word_list if w in word_freq)


def candidates(word: str, word_freq: Counter) -> set:
    return (
        known([word], word_freq)        or
        known(edits1(word), word_freq)  or
        known(edits2(word), word_freq)  or
        {word}
    )


def probability(word: str, word_freq: Counter, total: int) -> float:
    return word_freq[word] / total if total else 0.0


def top_n_corrections(word: str, word_freq: Counter, total: int, n: int = 3):
    cands = candidates(word, word_freq)
    top   = heapq.nlargest(n, cands, key=lambda w: probability(w, word_freq, total))
    return [(w, levenshtein(word, w), probability(w, word_freq, total)) for w in top]


def levenshtein(s1: str, s2: str) -> int:
    m, n = len(s1), len(s2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1): dp[i][0] = i
    for j in range(n + 1): dp[0][j] = j
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if s1[i - 1] == s2[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
            else:
                dp[i][j] = 1 + min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1])
    return dp[m][n]


# ─────────────────────────────────────────────────────────────────────────────
#  COLOUR & STYLE CONSTANTS
# ─────────────────────────────────────────────────────────────────────────────

BG          = "#1e1e2e"
SURFACE     = "#2a2a3e"
SURFACE2    = "#313147"
ACCENT      = "#7c6af7"
ACCENT2     = "#a78bfa"
GREEN       = "#4ade80"
RED         = "#f87171"
AMBER       = "#fbbf24"
TEXT        = "#e2e8f0"
TEXT_MUTED  = "#94a3b8"
BORDER      = "#3f3f5c"
WHITE       = "#ffffff"


# ─────────────────────────────────────────────────────────────────────────────
#  MAIN APPLICATION CLASS
# ─────────────────────────────────────────────────────────────────────────────

class SpellingCorrectorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("🔤 Spelling Corrector — NLP Lab 4")
        self.geometry("920x680")
        self.minsize(780, 560)
        self.configure(bg=BG)
        self.resizable(True, True)

        # State
        self.word_freq  : Counter = Counter()
        self.total      : int     = 0
        self.history    : list    = []
        self.corpus_name: str     = "Not loaded"

        # Build UI
        self._setup_fonts()
        self._build_ui()

        # Load corpus in background
        self._load_corpus_async()

    # ── Fonts ────────────────────────────────────────────────────────────────
    def _setup_fonts(self):
        self.f_title  = tkfont.Font(family="Segoe UI", size=18, weight="bold")
        self.f_sub    = tkfont.Font(family="Segoe UI", size=11)
        self.f_body   = tkfont.Font(family="Segoe UI", size=12)
        self.f_mono   = tkfont.Font(family="Consolas",  size=11)
        self.f_badge  = tkfont.Font(family="Segoe UI", size=10, weight="bold")
        self.f_big    = tkfont.Font(family="Segoe UI", size=28, weight="bold")

    # ── UI Construction ───────────────────────────────────────────────────────
    def _build_ui(self):
        self._build_header()
        self._build_input_panel()
        self._build_results_panel()
        self._build_history_panel()
        self._build_statusbar()

    def _build_header(self):
        hdr = tk.Frame(self, bg=SURFACE, pady=14)
        hdr.pack(fill="x")

        tk.Label(hdr, text="🔤  Spelling Corrector",
                 font=self.f_title, bg=SURFACE, fg=WHITE).pack(side="left", padx=20)

        self.corpus_badge = tk.Label(hdr,
            text="⏳ Loading corpus...",
            font=self.f_badge, bg=ACCENT, fg=WHITE,
            padx=10, pady=4, relief="flat")
        self.corpus_badge.pack(side="right", padx=20)

    def _build_input_panel(self):
        panel = tk.Frame(self, bg=BG, pady=16, padx=20)
        panel.pack(fill="x")

        # Row 1: label
        tk.Label(panel, text="Enter a word to check:",
                 font=self.f_body, bg=BG, fg=TEXT_MUTED).pack(anchor="w")

        # Row 2: entry + button
        row = tk.Frame(panel, bg=BG)
        row.pack(fill="x", pady=(6, 0))

        self.entry_var = tk.StringVar()
        self.entry = tk.Entry(row,
            textvariable=self.entry_var,
            font=tkfont.Font(family="Segoe UI", size=16),
            bg=SURFACE2, fg=TEXT, insertbackground=ACCENT2,
            relief="flat", bd=0,
            highlightthickness=2, highlightbackground=BORDER,
            highlightcolor=ACCENT)
        self.entry.pack(side="left", fill="x", expand=True, ipady=10, padx=(0, 12))
        self.entry.bind("<Return>", lambda e: self._check())
        self.entry.bind("<KeyRelease>", self._live_update)

        self.btn_check = tk.Button(row,
            text="  Check  ", font=self.f_body,
            bg=ACCENT, fg=WHITE, activebackground=ACCENT2,
            relief="flat", bd=0, cursor="hand2",
            command=self._check, padx=18, pady=10)
        self.btn_check.pack(side="left")

        btn_clear = tk.Button(row,
            text=" Clear ", font=self.f_body,
            bg=SURFACE2, fg=TEXT_MUTED, activebackground=BORDER,
            relief="flat", bd=0, cursor="hand2",
            command=self._clear, padx=14, pady=10)
        btn_clear.pack(side="left", padx=(8, 0))

        # Row 3: top-N slider
        slider_row = tk.Frame(panel, bg=BG)
        slider_row.pack(fill="x", pady=(10, 0))
        tk.Label(slider_row, text="Suggestions:", font=self.f_sub,
                 bg=BG, fg=TEXT_MUTED).pack(side="left")
        self.n_var = tk.IntVar(value=3)
        self.n_slider = tk.Scale(slider_row,
            from_=1, to=5, orient="horizontal",
            variable=self.n_var,
            bg=BG, fg=TEXT, troughcolor=SURFACE2,
            highlightthickness=0, sliderrelief="flat",
            length=140, showvalue=True)
        self.n_slider.pack(side="left", padx=8)

        # Live status dot
        self.live_label = tk.Label(panel, text="", font=self.f_sub, bg=BG, fg=GREEN)
        self.live_label.pack(anchor="w", pady=(4, 0))

    def _build_results_panel(self):
        panel = tk.Frame(self, bg=BG, padx=20)
        panel.pack(fill="both", expand=True)

        tk.Label(panel, text="Results", font=self.f_sub, bg=BG, fg=TEXT_MUTED).pack(anchor="w")

        # Treeview table
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Custom.Treeview",
            background=SURFACE, foreground=TEXT,
            fieldbackground=SURFACE, rowheight=36,
            borderwidth=0, font=("Segoe UI", 11))
        style.configure("Custom.Treeview.Heading",
            background=SURFACE2, foreground=ACCENT2,
            font=("Segoe UI", 10, "bold"), borderwidth=0)
        style.map("Custom.Treeview",
            background=[("selected", ACCENT)],
            foreground=[("selected", WHITE)])

        cols = ("rank", "suggestion", "edit_dist", "probability", "freq", "confidence")
        self.tree = ttk.Treeview(panel, columns=cols,
            show="headings", style="Custom.Treeview", height=6)

        headers = {
            "rank":        ("#",           60,  "center"),
            "suggestion":  ("Suggestion",  200, "w"),
            "edit_dist":   ("Edit Dist",   100, "center"),
            "probability": ("Probability", 130, "center"),
            "freq":        ("Corpus Freq", 120, "center"),
            "confidence":  ("Confidence",  110, "center"),
        }
        for col, (text, width, anchor) in headers.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor=anchor)

        # Alternating row tags
        self.tree.tag_configure("gold",   background="#2a2a1a", foreground="#fbbf24")
        self.tree.tag_configure("silver", background=SURFACE)
        self.tree.tag_configure("bronze", background=SURFACE)
        self.tree.tag_configure("other",  background=SURFACE2)
        self.tree.tag_configure("high",   foreground=GREEN)
        self.tree.tag_configure("low",    foreground=RED)

        sb = ttk.Scrollbar(panel, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True, pady=6)
        sb.pack(side="left", fill="y", pady=6)

        # Big best-word display
        right = tk.Frame(panel, bg=BG, padx=20)
        right.pack(side="left", fill="y")

        tk.Label(right, text="Best Match", font=self.f_sub, bg=BG, fg=TEXT_MUTED).pack(anchor="w")

        self.best_frame = tk.Frame(right, bg=SURFACE, bd=0,
            highlightthickness=1, highlightbackground=ACCENT)
        self.best_frame.pack(fill="both", expand=True, pady=6)

        self.best_word_lbl = tk.Label(self.best_frame,
            text="—", font=self.f_big,
            bg=SURFACE, fg=ACCENT2, wraplength=200)
        self.best_word_lbl.pack(expand=True)

        self.best_info_lbl = tk.Label(self.best_frame,
            text="", font=self.f_sub,
            bg=SURFACE, fg=TEXT_MUTED, justify="center")
        self.best_info_lbl.pack(pady=(0, 12))

    def _build_history_panel(self):
        panel = tk.Frame(self, bg=SURFACE, padx=20, pady=10)
        panel.pack(fill="x", side="bottom")

        tk.Label(panel, text="History:", font=self.f_sub, bg=SURFACE, fg=TEXT_MUTED).pack(side="left")
        self.history_lbl = tk.Label(panel, text="—", font=self.f_mono,
            bg=SURFACE, fg=ACCENT2, wraplength=700, justify="left")
        self.history_lbl.pack(side="left", padx=8)

    def _build_statusbar(self):
        self.status_var = tk.StringVar(value="Loading corpus...")
        bar = tk.Label(self, textvariable=self.status_var,
            font=self.f_sub, bg=SURFACE2, fg=TEXT_MUTED,
            anchor="w", padx=12, pady=4)
        bar.pack(fill="x", side="bottom")

    # ── Corpus Loading ────────────────────────────────────────────────────────
    def _load_corpus_async(self):
        def _load():
            import os, urllib.request
            path = "big.txt"
            if not os.path.exists(path):
                self._set_status("📥 Downloading big.txt corpus...")
                try:
                    urllib.request.urlretrieve("http://norvig.com/big.txt", path)
                except Exception as e:
                    self._set_status(f"❌ Download failed: {e}")
                    return
            self._set_status("🔄 Building word frequency model...")
            self.word_freq  = load_corpus(path)
            self.total      = sum(self.word_freq.values())
            self.corpus_name = "big.txt (Norvig)"
            self.after(0, self._corpus_ready)

        threading.Thread(target=_load, daemon=True).start()

    def _corpus_ready(self):
        self.corpus_badge.config(
            text=f"✅ {self.corpus_name} | {len(self.word_freq):,} words",
            bg=GREEN, fg="#1a2e1a")
        self._set_status(
            f"✅ Corpus loaded — {len(self.word_freq):,} unique words | {self.total:,} total tokens. Ready!")
        self.entry.focus()

    # ── Core Actions ──────────────────────────────────────────────────────────
    def _check(self):
        word = self.entry_var.get().strip().lower()
        if not word:
            return
        if not self.word_freq:
            messagebox.showwarning("Not ready", "Corpus is still loading. Please wait.")
            return

        self._populate_results(word)

    def _live_update(self, event=None):
        word = self.entry_var.get().strip().lower()
        if not word or not self.word_freq:
            self.live_label.config(text="")
            return
        if word in self.word_freq:
            self.live_label.config(text=f"✅ '{word}' is correct!", fg=GREEN)
        else:
            best = max(candidates(word, self.word_freq),
                       key=lambda w: probability(w, self.word_freq, self.total))
            self.live_label.config(text=f"💡 Did you mean: {best}?", fg=AMBER)

    def _populate_results(self, word: str):
        # Clear existing rows
        for row in self.tree.get_children():
            self.tree.delete(row)

        n       = self.n_var.get()
        results = top_n_corrections(word, self.word_freq, self.total, n)

        medals = ["🥇", "🥈", "🥉", "4", "5"]

        for rank, (suggestion, dist, prob) in enumerate(results, 1):
            conf = "High" if prob > 0.01 else ("Medium" if prob > 0.001 else "Low")
            tag  = ["gold", "silver", "bronze", "other", "other"][rank - 1]
            conf_tag = "high" if conf == "High" else ("low" if conf == "Low" else "")
            self.tree.insert("", "end", values=(
                medals[rank - 1],
                suggestion,
                f"{dist} edit{'s' if dist != 1 else ''}",
                f"{prob:.6f}",
                f"{self.word_freq[suggestion]:,}",
                conf
            ), tags=(tag, conf_tag))

        # Best word display
        if results:
            best, dist, prob = results[0]
            is_exact = word == best
            self.best_word_lbl.config(
                text=best,
                fg=GREEN if is_exact else ACCENT2)
            self.best_info_lbl.config(
                text=f"Edit distance: {dist}\nP = {prob:.6f}\n{'✅ Already correct' if is_exact else '🔧 Corrected'}")
            self._add_to_history(word, best)

        self._set_status(
            f"🔍 '{word}' → {len(results)} suggestion(s) | "
            f"Corpus: {len(self.word_freq):,} words")

    def _clear(self):
        self.entry_var.set("")
        self.live_label.config(text="")
        for row in self.tree.get_children():
            self.tree.delete(row)
        self.best_word_lbl.config(text="—")
        self.best_info_lbl.config(text="")
        self.entry.focus()

    def _add_to_history(self, word: str, correction: str):
        entry = f"{word}→{correction}"
        if not self.history or self.history[-1] != entry:
            self.history.append(entry)
        recent = self.history[-8:]
        self.history_lbl.config(text="  |  ".join(recent))

    def _set_status(self, msg: str):
        self.status_var.set(msg)


# ─────────────────────────────────────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app = SpellingCorrectorApp()
    app.mainloop()
