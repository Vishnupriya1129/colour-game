# game_logic.py
import random
import json
import os
from config import COLOURS, POINTS_PER_CORRECT

HIGHSCORES_FILE = "highscores.json"
MAX_LEADERBOARD = 5

class GameState:
    def __init__(self, time_limit):
        self.score = 0
        self.timeleft = time_limit
        self.current_word = ""
        self.current_colour = ""
        self.correct_count = 0
        self.attempts = 0
        self.streak = 0
        self.multiplier = 1
        self.highscores = self._load_highscores()

    def _load_highscores(self):
        if not os.path.exists(HIGHSCORES_FILE):
            return []
        try:
            with open(HIGHSCORES_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
        except Exception:
            pass
        return []

    def _save_highscores(self):
        try:
            with open(HIGHSCORES_FILE, "w", encoding="utf-8") as f:
                json.dump(self.highscores[:MAX_LEADERBOARD], f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def record_score(self):
        entry = {"score": self.score}
        self.highscores.append(entry)
        self.highscores = sorted(self.highscores, key=lambda x: x["score"], reverse=True)
        self.highscores = self.highscores[:MAX_LEADERBOARD]
        self._save_highscores()

    def get_leaderboard(self):
        return self.highscores

    def check_answer(self, answer):
        """Return tuple (correct:bool, points_awarded:int)"""
        self.attempts += 1
        if answer.lower() == self.current_colour.lower():
            self.correct_count += 1
            self.streak += 1
            self.multiplier = 1 + (self.streak // 5)
            points = POINTS_PER_CORRECT * self.multiplier
            self.score += points
            return True, points
        else:
            self.streak = 0
            self.multiplier = 1
            return False, 0

    def next_colour(self):
        random.shuffle(COLOURS)
        self.current_word = COLOURS[0]
        self.current_colour = COLOURS[1]
        return self.current_word, self.current_colour

    def accuracy(self):
        if self.attempts == 0:
            return 0.0
        return round((self.correct_count / self.attempts) * 100, 1)
