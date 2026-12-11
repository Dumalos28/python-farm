import time
import json
import os

class FarmEngine:
    def __init__(self, size=10):
        self.size = size
        self.drone_x = 0
        self.drone_y = 0
        self.inventory = {"hay": 0, "seeds": 10, "water": 10}
        self.grid = [[1 for _ in range(size)] for _ in range(size)]
        self.running = False
        self.logs = []
        self.energy = 100
        self.day = 1
        self.money = 0

    def log(self, message):
        self.logs.append(message)
        if len(self.logs) > 10:
            self.logs.pop(0)

    def move(self, direction):
        if self.energy <= 0:
            self.log("No energy! Wait for next day.")
            return False
        moved = False
        if direction == "north" and self.drone_y < self.size - 1:
            self.drone_y += 1; moved = True
        elif direction == "south" and self.drone_y > 0:
            self.drone_y -= 1; moved = True
        elif direction == "east" and self.drone_x < self.size - 1:
            self.drone_x += 1; moved = True
        elif direction == "west" and self.drone_x > 0:
            self.drone_x -= 1; moved = True
        if moved:
            self.energy -= 1
            self.log(f"Moved {direction} to ({self.drone_x}, {self.drone_y}) | Energy: {self.energy}")
            time.sleep(0.05)
            return True
        return False

    def harvest(self):
        if self.energy <= 0:
            self.log("No energy!")
            return
        if self.grid[self.drone_x][self.drone_y] == 1:
            self.grid[self.drone_x][self.drone_y] = 0
            self.inventory["hay"] += 1
            self.energy -= 2
            self.log(f"Harvested hay! Total: {self.inventory['hay']} | Energy: {self.energy}")
        else:
            self.log("Nothing to harvest here.")
        time.sleep(0.05)

    def plant(self):
        if self.energy <= 0:
            self.log("No energy!")
            return
        if self.inventory["seeds"] <= 0:
            self.log("No seeds! Buy more.")
            return
        if self.grid[self.drone_x][self.drone_y] == 0:
            self.grid[self.drone_x][self.drone_y] = 1
            self.inventory["seeds"] -= 1
            self.energy -= 1
            self.log(f"Planted seed. Seeds left: {self.inventory['seeds']} | Energy: {self.energy}")
        else:
            self.log("Crop already growing here.")
        time.sleep(0.05)

    def water(self):
        if self.energy <= 0 or self.inventory["water"] <= 0:
            self.log("No water or energy!")
            return
        # Water makes crops grow instantly (simplified)
        if self.grid[self.drone_x][self.drone_y] == 0:
            self.grid[self.drone_x][self.drone_y] = 1
            self.inventory["water"] -= 1
            self.energy -= 1
            self.log(f"Watered! Water left: {self.inventory['water']}")
        time.sleep(0.05)

    def sell_hay(self, amount=1):
        if self.inventory["hay"] >= amount:
            self.inventory["hay"] -= amount
            self.money += amount * 5
            self.log(f"Sold {amount} hay for ${amount * 5}. Total: ${self.money}")
        else:
            self.log("Not enough hay to sell.")

    def buy_seeds(self, amount=1):
        cost = amount * 3
        if self.money >= cost:
            self.money -= cost
            self.inventory["seeds"] += amount
            self.log(f"Bought {amount} seeds for ${cost}.")
        else:
            self.log(f"Not enough money. Need ${cost}.")

    def buy_water(self, amount=1):
        cost = amount * 2
        if self.money >= cost:
            self.money -= cost
            self.inventory["water"] += amount
            self.log(f"Bought {amount} water for ${cost}.")
        else:
            self.log(f"Not enough money. Need ${cost}.")

    def next_day(self):
        self.day += 1
        self.energy = 100
        # Crops regrow randomly (simplified: 30% chance per empty tile)
        import random
        for x in range(self.size):
            for y in range(self.size):
                if self.grid[x][y] == 0 and random.random() < 0.3:
                    self.grid[x][y] = 1
        self.log(f"--- Day {self.day} --- Energy restored! Crops regrew.")

    def can_harvest(self):
        return self.grid[self.drone_x][self.drone_y] == 1

    def get_pos(self):
        return (self.drone_x, self.drone_y)

    def get_state(self):
        return {
            "size": self.size,
            "drone_x": self.drone_x,
            "drone_y": self.drone_y,
            "inventory": self.inventory,
            "grid": self.grid,
            "energy": self.energy,
            "day": self.day,
            "money": self.money
        }

    def load_state(self, state):
        self.size = state.get("size", 10)
        self.drone_x = state.get("drone_x", 0)
        self.drone_y = state.get("drone_y", 0)
        self.inventory = state.get("inventory", {"hay": 0, "seeds": 10, "water": 10})
        self.grid = state.get("grid", [[1 for _ in range(self.size)] for _ in range(self.size)])
        self.energy = state.get("energy", 100)
        self.day = state.get("day", 1)
        self.money = state.get("money", 0)
        self.log(f"Game loaded: Day {self.day}, ${self.money}, Energy: {self.energy}")


# --- Persistence for User Code ---
CODE_SAVE_PATH = "user_code.json"
GAME_SAVE_PATH = "farm_save.json"

def save_code(code_text):
    try:
        with open(CODE_SAVE_PATH, "w") as f:
            json.dump({"code": code_text}, f)
        return True
    except Exception as e:
        print(f"Save code error: {e}")
        return False

def load_code():
    try:
        if os.path.exists(CODE_SAVE_PATH):
            with open(CODE_SAVE_PATH, "r") as f:
                data = json.load(f)
                return data.get("code", "")
    except Exception as e:
        print(f"Load code error: {e}")
    return "def main():\n    harvest()\n    \nmain()"

def save_game(engine):
    try:
        with open(GAME_SAVE_PATH, "w") as f:
            json.dump(engine.get_state(), f)
        return True
    except Exception as e:
        print(f"Save game error: {e}")
        return False

def load_game(engine):
    try:
        if os.path.exists(GAME_SAVE_PATH):
            with open(GAME_SAVE_PATH, "r") as f:
                state = json.load(f)
                engine.load_state(state)
                return True
    except Exception as e:
        print(f"Load game error: {e}")
    return False