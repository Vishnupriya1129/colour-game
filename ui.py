# ui.py
import tkinter as tk
from tkinter import ttk
from game_logic import GameState
from config import TIME_LIMIT

# Theme
ACCENT = "#2dd4bf"
BG = "#0f1724"
PANEL = "#0b1220"
TEXT = "#e6eef6"
MUTED = "#9fb3c8"
WRONG = "#ff6b6b"
GOOD = "#7ef0b6"

class ColorGameUI:
    def __init__(self, root):
        self.root = root
        self.state = GameState(TIME_LIMIT)

        root.title("ColorGame Pro")
        root.configure(bg=BG)
        root.geometry("820x420")
        root.resizable(False, False)

        container = tk.Frame(root, bg=BG)
        container.pack(fill="both", expand=True, padx=12, pady=12)

        game_frame = tk.Frame(container, bg=BG)
        game_frame.pack(side="left", fill="both", expand=True)

        side_frame = tk.Frame(container, bg=PANEL, width=260)
        side_frame.pack(side="right", fill="y", padx=(12,0))

        top = tk.Frame(game_frame, bg=BG)
        top.pack(fill="x", pady=(0,6))

        self.scoreLabel = tk.Label(top, text="Press Start", fg=TEXT, bg=BG,
                                   font=("Segoe UI", 12, "bold"))
        self.scoreLabel.pack(side="left")

        self.highscoreLabel = tk.Label(top, text=f"Top: {self._top_score_display()}", fg=MUTED, bg=BG,
                                       font=("Segoe UI", 10))
        self.highscoreLabel.pack(side="right")

        self.word_canvas = tk.Canvas(game_frame, width=520, height=220, bg="#071021", highlightthickness=0)
        self.word_canvas.pack(pady=(6,8))

        row = tk.Frame(game_frame, bg=BG)
        row.pack(fill="x", pady=(6,8))

        self.timeLabel = tk.Label(row, text=f"Time: {self.state.timeleft}s", fg=MUTED, bg=BG,
                                  font=("Segoe UI", 10))
        self.timeLabel.pack(side="left", padx=(6,0))

        self.modeLabel = tk.Label(row, text="Mode: Timed", fg=MUTED, bg=BG, font=("Segoe UI", 10))
        self.modeLabel.pack(side="left", padx=(12,0))

        self.progress = ttk.Progressbar(row, orient="horizontal", length=300, mode="determinate")
        self.progress.pack(side="right", padx=(0,6))
        self.progress["maximum"] = TIME_LIMIT
        self.progress["value"] = self.state.timeleft

        self.entry = tk.Entry(game_frame, font=("Segoe UI", 14), justify="center")
        self.entry.pack(fill="x", padx=60, pady=(0,8))
        self.entry.bind("<Return>", self._on_enter)
        self.entry.config(state="disabled")

        btn_row = tk.Frame(game_frame, bg=BG)
        btn_row.pack(fill="x", pady=(0,6))

        # Start / Resume button
        self.start_btn = tk.Button(btn_row, text="Start", bg=ACCENT, fg="#042027",
                                   font=("Segoe UI", 10, "bold"), relief="flat",
                                   command=self.start_game)
        self.start_btn.pack(side="left", padx=(60,8), ipadx=8, ipady=6)

        # Restart button
        self.restart_btn = tk.Button(btn_row, text="Restart", bg="#1f2937", fg=TEXT,
                                     font=("Segoe UI", 10), relief="flat",
                                     command=self.restart_game, state="disabled")
        self.restart_btn.pack(side="left", ipadx=8, ipady=6)

        # Stop / Pause button
        self.stop_btn = tk.Button(btn_row, text="Stop", bg="#374151", fg=TEXT,
                                  font=("Segoe UI", 10), relief="flat",
                                  command=self.stop_game, state="disabled")
        self.stop_btn.pack(side="left", padx=(8,0), ipadx=8, ipady=6)

        self.feedback = tk.Label(game_frame, text="", fg=ACCENT, bg=BG, font=("Segoe UI", 11, "bold"))
        self.feedback.pack(pady=(6,0))

        stats_frame = tk.Frame(side_frame, bg=PANEL)
        stats_frame.pack(fill="x", pady=(12,6), padx=12)

        tk.Label(stats_frame, text="Session Stats", fg=TEXT, bg=PANEL, font=("Segoe UI", 11, "bold")).pack(anchor="w")
        self.streakLabel = tk.Label(stats_frame, text="Streak: 0", fg=MUTED, bg=PANEL, font=("Segoe UI", 10))
        self.streakLabel.pack(anchor="w", pady=(6,0))
        self.accuracyLabel = tk.Label(stats_frame, text="Accuracy: 0.0%", fg=MUTED, bg=PANEL, font=("Segoe UI", 10))
        self.accuracyLabel.pack(anchor="w", pady=(4,0))
        self.attemptsLabel = tk.Label(stats_frame, text="Attempts: 0", fg=MUTED, bg=PANEL, font=("Segoe UI", 10))
        self.attemptsLabel.pack(anchor="w", pady=(4,0))

        lb_frame = tk.Frame(side_frame, bg=PANEL)
        lb_frame.pack(fill="both", expand=True, padx=12, pady=(12,6))
        tk.Label(lb_frame, text="Leaderboard", fg=TEXT, bg=PANEL, font=("Segoe UI", 11, "bold")).pack(anchor="w")
        self.lb_list = tk.Listbox(lb_frame, bg="#071021", fg=TEXT, bd=0, highlightthickness=0,
                                  font=("Segoe UI", 10), height=6)
        self.lb_list.pack(fill="both", pady=(6,0))
        self._refresh_leaderboard()

        ctl_frame = tk.Frame(side_frame, bg=PANEL)
        ctl_frame.pack(fill="x", padx=12, pady=(6,12))
        tk.Label(ctl_frame, text="Pro Controls", fg=MUTED, bg=PANEL, font=("Segoe UI", 9)).pack(anchor="w")

        # Endless toggle (no per-word timeout)
        self.endless_var = tk.BooleanVar(value=False)
        cb_endless = tk.Checkbutton(ctl_frame, text="Endless Mode until fail", variable=self.endless_var,
                                    fg=TEXT, bg=PANEL, selectcolor=PANEL, command=self._toggle_endless)
        cb_endless.pack(anchor="w", pady=(6,0))

        self.compact_var = tk.BooleanVar(value=False)
        cb = tk.Checkbutton(ctl_frame, text="Compact mode", variable=self.compact_var,
                            fg=TEXT, bg=PANEL, selectcolor=PANEL, command=self._toggle_compact)
        cb.pack(anchor="w", pady=(6,0))

        root.bind("<Control-r>", lambda e: self.restart_game())
        root.bind("<Control-s>", lambda e: self.start_game())
        root.bind("<Control-p>", lambda e: self.stop_game())  # Ctrl+P to stop/pause

        self._countdown_job = None
        self._tick_interval = 1000

        # paused flag
        self.stopped = False

        self._draw_word("READY", ACCENT)

    def _top_score_display(self):
        lb = self.state.get_leaderboard()
        if not lb:
            return "—"
        return str(lb[0]["score"])

    def _refresh_leaderboard(self):
        self.lb_list.delete(0, "end")
        lb = self.state.get_leaderboard()
        if not lb:
            self.lb_list.insert("end", "No scores yet")
            return
        for i, entry in enumerate(lb, start=1):
            self.lb_list.insert("end", f"{i}. {entry['score']}")

    def _draw_word(self, text, color):
        self.word_canvas.delete("word")
        cx = 260
        cy = 110
        size = 48 if not self.compact_var.get() else 36
        self.word_canvas.create_text(cx, cy, text=text, fill=color,
                                     font=("Segoe UI", size, "bold"), tags="word")
        if not self.compact_var.get():
            self.word_canvas.create_rectangle(cx-140, cy+36, cx+140, cy+40, fill=color, outline="", tags="word")

    def _flash_feedback(self, correct):
        orig = "#071021"
        flash = GOOD if correct else WRONG
        self.word_canvas.config(bg=flash)
        self.root.after(140, lambda: self.word_canvas.config(bg=orig))

    def _update_session_stats(self):
        self.streakLabel.config(text=f"Streak: {self.state.streak}")
        self.accuracyLabel.config(text=f"Accuracy: {self.state.accuracy()}%")
        self.attemptsLabel.config(text=f"Attempts: {self.state.attempts}")

    def start_game(self):
        # If paused, resume; otherwise start fresh (or resume after stop)
        if self.stopped:
            # resume session
            self.stopped = False
            self.entry.config(state="normal")
            self.entry.focus_set()
            self.start_btn.config(text="Start", state="disabled")
            self.stop_btn.config(state="normal")
            self.feedback.config(text="Resumed", fg=MUTED)
            if not self.endless_var.get():
                # resume timed countdown
                self._start_countdown()
            # in endless mode, just continue with current word
            return

        # Normal start (fresh session)
        self.entry.config(state="normal")
        self.entry.delete(0, "end")
        self.entry.focus_set()
        self.start_btn.config(state="disabled", text="Start")
        self.restart_btn.config(state="normal")
        self.stop_btn.config(state="normal")
        # reset state for fresh start
        self.state = GameState(TIME_LIMIT)
        self.scoreLabel.config(text="Score: 0")
        self.progress["value"] = self.state.timeleft
        self.timeLabel.config(text=f"Time: {self.state.timeleft}s")
        self._refresh_leaderboard()
        if self.endless_var.get():
            self.modeLabel.config(text="Mode: Endless")
            # present first word; no per-word timeout
            word, colour = self.state.next_colour()
            self._draw_word(word, colour)
        else:
            self.modeLabel.config(text="Mode: Timed")
            self._start_countdown()
            self.next_colour()

    def stop_game(self):
        # Pause the session without recording score; allow resume
        # Cancel timed countdown if running
        if self._countdown_job:
            try:
                self.root.after_cancel(self._countdown_job)
            except Exception:
                pass
            self._countdown_job = None
        # mark stopped and disable input
        self.stopped = True
        self.entry.config(state="disabled")
        # change start button to act as Resume
        self.start_btn.config(text="Resume", state="normal")
        # keep restart enabled so user can restart if desired
        self.stop_btn.config(state="disabled")
        self.feedback.config(text="Paused", fg=MUTED)

    def restart_game(self):
        # cancel any running countdown
        if self._countdown_job:
            try:
                self.root.after_cancel(self._countdown_job)
            except Exception:
                pass
            self._countdown_job = None
        # reset stopped flag and UI
        self.stopped = False
        self.start_btn.config(text="Start", state="disabled")
        self.stop_btn.config(state="normal")
        # start fresh
        self.state = GameState(TIME_LIMIT)
        self.scoreLabel.config(text="Score: 0")
        self.progress["value"] = self.state.timeleft
        self.timeLabel.config(text=f"Time: {self.state.timeleft}s")
        self.entry.config(state="normal")
        self.entry.delete(0, "end")
        self.entry.focus_set()
        self._refresh_leaderboard()
        if self.endless_var.get():
            self.modeLabel.config(text="Mode: Endless")
            word, colour = self.state.next_colour()
            self._draw_word(word, colour)
        else:
            self.modeLabel.config(text="Mode: Timed")
            self._start_countdown()
            self.next_colour()

    def _on_enter(self, event):
        self.next_colour()

    def next_colour(self):
        if self.endless_var.get():
            # Endless Mode: evaluate answer; only wrong answer ends the session
            answer = self.entry.get().strip()
            correct, points = self.state.check_answer(answer)
            if answer != "":
                if correct:
                    self.feedback.config(text=f"+{points}  (x{self.state.multiplier})", fg=GOOD)
                    self._flash_feedback(True)
                else:
                    self.feedback.config(text="Wrong", fg=WRONG)
                    self._flash_feedback(False)
                    # end session immediately on wrong answer
                    self._end_endless_game()
                    return
            else:
                self.feedback.config(text="")
            self.entry.delete(0, "end")
            # show next word and continue; no timeout scheduled
            word, colour = self.state.next_colour()
            self._draw_word(word, colour)
            self.scoreLabel.config(text=f"Score: {self.state.score}")
            self._update_session_stats()
        else:
            # Timed mode behavior unchanged
            if self.state.timeleft <= 0:
                return
            answer = self.entry.get().strip()
            correct, points = self.state.check_answer(answer)
            if answer != "":
                if correct:
                    self.feedback.config(text=f"+{points}  (x{self.state.multiplier})", fg=GOOD)
                    self._flash_feedback(True)
                else:
                    self.feedback.config(text="Wrong", fg=WRONG)
                    self._flash_feedback(False)
            else:
                self.feedback.config(text="")
            self.entry.delete(0, "end")
            word, colour = self.state.next_colour()
            self._draw_word(word, colour)
            self.scoreLabel.config(text=f"Score: {self.state.score}")
            self.progress["value"] = self.state.timeleft
            self._update_session_stats()

    def _end_endless_game(self):
        # record score and show final state
        self.entry.config(state="disabled")
        self.start_btn.config(state="normal", text="Start")
        self.stop_btn.config(state="disabled")
        self.restart_btn.config(state="normal")
        self.state.record_score()
        self._refresh_leaderboard()
        self.highscoreLabel.config(text=f"Top: {self._top_score_display()}")
        self._draw_word("GAME OVER", WRONG)
        self.feedback.config(text=f"Final Score: {self.state.score}", fg=TEXT)
        self._update_session_stats()

    def _toggle_endless(self):
        if self.endless_var.get():
            self.modeLabel.config(text="Mode: Endless")
        else:
            self.modeLabel.config(text="Mode: Timed")

    def _toggle_compact(self):
        current = self.state.current_word or "READY"
        colour = self.state.current_colour or ACCENT
        self._draw_word(current, colour)

    def _start_countdown(self):
        if self._countdown_job:
            try:
                self.root.after_cancel(self._countdown_job)
            except Exception:
                pass
            self._countdown_job = None
        self._count_tick()

    def _count_tick(self):
        if self.state.timeleft > 0:
            self.state.timeleft -= 1
            self.timeLabel.config(text=f"Time: {self.state.timeleft}s")
            self.progress["value"] = self.state.timeleft
            if self.state.score < 10:
                interval = 1000
            elif self.state.score < 20:
                interval = 900
            elif self.state.score < 30:
                interval = 800
            else:
                interval = 700
            self._countdown_job = self.root.after(interval, self._count_tick)
        else:
            self._end_game()

    def _end_game(self):
        self.entry.config(state="disabled")
        self.start_btn.config(state="normal", text="Start")
        self.stop_btn.config(state="disabled")
        self.restart_btn.config(state="normal")
        self.state.record_score()
        self._refresh_leaderboard()
        self.highscoreLabel.config(text=f"Top: {self._top_score_display()}")
        self._draw_word("GAME OVER", WRONG)
        self.feedback.config(text=f"Final Score: {self.state.score}", fg=TEXT)
        self._update_session_stats()
