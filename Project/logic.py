# logic.py
import random
import csv
import os
from datetime import datetime

class Card:
    def __init__(self, suit, rank):
        self.suit = suit
        self.rank = rank
        self.color = "Red" if suit in ['Hearts', 'Diamonds'] else "Black"
        
        # Values for math calculations
        if rank in ['J', 'Q', 'K']:
            self.value = 10
        elif rank == 'A':
            self.value = 1
        else:
            self.value = int(rank)

    def __repr__(self):
        return f"{self.rank}{self.suit[0]}"

class Deck:
    def __init__(self):
        suits = ['Hearts', 'Diamonds', 'Clubs', 'Spades']
        ranks = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
        self.cards = [Card(s, r) for s in suits for r in ranks]
        random.shuffle(self.cards)

    def draw(self, num=4):
        return [self.cards.pop(0) for _ in range(num) if self.cards]

class ArtDealer:
    def __init__(self, tier, custom_pattern=None):
        self.tier = tier
        self.history = []
        
        self.tier_patterns = self._setup_tier_patterns()
        self.available_patterns = self.tier_patterns[self.tier]
        
        if custom_pattern and custom_pattern in self.available_patterns:
            self.pattern_name = custom_pattern
            self.rule = self.available_patterns[custom_pattern]
        else:
            self._set_random_pattern()

    def _setup_tier_patterns(self):
        k2 = {
            "All Red": lambda cards: [c.color == "Red" for c in cards],
            "All Black": lambda cards: [c.color == "Black" for c in cards],
            "All Hearts": lambda cards: [c.suit == 'Hearts' for c in cards],
            "All Queens": lambda cards: [c.rank == 'Q' for c in cards],
            "All Face Cards": lambda cards: [c.rank in ['J', 'Q', 'K'] for c in cards],
            "Even Numbers": lambda cards: [c.value % 2 == 0 for c in cards]
        }
        g35 = {
            **k2,
            "Prime Numbers": lambda cards: [c.value in [2, 3, 5, 7] for c in cards],
            "Sum > 20 (Group)": lambda cards: [True]*len(cards) if sum(c.value for c in cards) > 20 else [False]*len(cards)
        }
        g68 = {
            **g35,
            "Has a Pair (Group)": lambda cards: [True]*len(cards) if len(set(c.rank for c in cards)) < len(cards) else [False]*len(cards)
        }
        return {"K-2": k2, "3-5": g35, "6-8": g68, "PvP (Extra Credit)": g68}

    def _set_random_pattern(self):
        self.pattern_name, self.rule = random.choice(list(self.available_patterns.items()))

    def evaluate_cards(self, cards):
        if not cards: return []
        bought_list = self.rule(cards) 
        self.history.append({"cards": cards, "bought": bought_list})
        return bought_list

class TeacherAnalytics:
    def __init__(self):
        self.filename = "teacher_log.csv"
        # Create file with headers if it doesn't exist
        if not os.path.exists(self.filename):
            with open(self.filename, mode='w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(["Timestamp", "Tier", "Pattern", "Guesses Taken", "Success"])

    def log_game(self, tier, pattern, guesses, success):
        with open(self.filename, mode='a', newline='') as file:
            writer = csv.writer(file)
            writer.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"), tier, pattern, guesses, success])

    def get_summary_stats(self):
        """Reads the CSV and returns structured stats for the UI."""
        stats = {
            "K-2": {"played": 0, "won": 0},
            "3-5": {"played": 0, "won": 0},
            "6-8": {"played": 0, "won": 0},
            "PvP (Extra Credit)": {"played": 0, "won": 0}
        }
        
        if not os.path.exists(self.filename):
            return stats
            
        with open(self.filename, mode='r') as file:
            reader = csv.DictReader(file)
            for row in reader:
                tier = row.get("Tier")
                success = row.get("Success") == "True"
                
                if tier in stats:
                    stats[tier]["played"] += 1
                    if success:
                        stats[tier]["won"] += 1
        return stats