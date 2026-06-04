import json
import os
from datetime import datetime

class Database:
    """
    Manages loading and saving high scores in a local JSON database.
    Retains the top 5 scores, formatted with date and difficulty.
    """
    def __init__(self, filename="high_scores.json"):
        # Save in the same directory as the game script
        self.filepath = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
        self.high_scores = self.load_scores()

    def load_scores(self):
        """Loads and returns high scores sorted descending by score."""
        if not os.path.exists(self.filepath):
            return []
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    # Robust type validation and sorting
                    valid_scores = [s for s in data if isinstance(s, dict) and "score" in s]
                    return sorted(valid_scores, key=lambda x: x.get("score", 0), reverse=True)
                return []
        except Exception as e:
            print(f"Error loading high scores: {e}")
            return []

    def save_score(self, score, difficulty):
        """Adds a score, sorts, prunes to top 5, and writes to disk."""
        if score <= 0:
            return False
            
        new_entry = {
            "score": int(score),
            "difficulty": str(difficulty),
            "date": datetime.now().strftime("%Y-%m-%d %H:%M")
        }
        
        self.high_scores.append(new_entry)
        # Sort and limit to top 5
        self.high_scores = sorted(self.high_scores, key=lambda x: x["score"], reverse=True)[:5]
        
        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump(self.high_scores, f, indent=4)
            return True
        except Exception as e:
            print(f"Error saving high score: {e}")
            return False

    def is_new_high_score(self, score):
        """Returns True if the score qualifies for the top 5 list."""
        if score <= 0:
            return False
        if len(self.high_scores) < 5:
            return True
        return score > self.high_scores[-1]["score"]
