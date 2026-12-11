# 🚜 Python Farm: Code & Harvest
**Learn Python by coding a farming drone!** Inspired by "The Farmer Was Replaced" — built for Android with Kivy.

## ✨ Features
- **Visual Farm Grid** — 10×10 tiles with crops, drone, day/night cycle
- **Custom Python Keyboard** — Tap `move(`, `north`, `harvest()`, `if`, `for`, `Tab↓` autocomplete
- **Full Game API** — `move()`, `harvest()`, `plant()`, `water()`, `sell_hay()`, `buy_seeds()`, `next_day()`
- **Tutorial System** — 6 built-in lessons (Basics → Loops → Shop → Tips)
- **Save/Load** — Code auto-saves on RUN; Game state persists across sessions
- **Console Log** — Color-coded output, errors in red
- **Inventory & Economy** — Hay, Seeds, Water, Money, Energy management

## 📱 Get the APK (No Linux Required)

### Option 1: GitHub Actions (Free, Easiest)
1. Create a GitHub account → New Repository → **Upload these 6 files**:
   ```
   engine.py
   editor.py
   main.py
   buildozer.spec
   .github/workflows/build.yml
   README.md
   ```
2. Go to **Actions** tab → "Build Android APK" → **Run workflow**
3. Wait ~10 minutes → **Artifacts** → Download `python-farm-apk.zip`
4. Extract → Install `pythonfarm-1.0.0-armeabi-v7a-debug.apk` on your phone

### Option 2: Local Build (Linux / WSL / VM)
```bash
# Ubuntu / Debian / WSL2
sudo apt update && sudo apt install -y \
  git zip unzip openjdk-17-jdk python3-pip \
  autoconf libtool pkg-config zlib1g-dev libncurses5-dev \
  libncursesw5-dev libtinfo5 cmake libffi-dev libssl-dev automake

pip3 install --user buildozer
export PATH=$PATH:~/.local/bin

# First run downloads ~1.5 GB SDK/NDK
buildozer -v android debug
```
**APK location:** `bin/pythonfarm-1.0.0-armeabi-v7a-debug.apk`

## 🎮 How to Play / Learn

| Key / Button | Action |
|--------------|--------|
| `move(`, `north`, `)` | Move drone one tile |
| `harvest()` | Collect hay (green tiles) |
| `plant()` | Plant seed (brown tiles) |
| `water()` | Instant grow |
| `for _ in range(5):` | Loop 5 times |
| `if can_harvest():` | Conditional |
| `Tab↓` | **Autocomplete suggestions!** |
| `RUN` | Execute code |
| `SAVE` / `LOAD` | Code slots |
| `💾 SAVE GAME` | Persist farm state |
| `🔄 NEW DAY` | Restore energy, regrow crops |
| `📖 TUTORIAL` | 6 interactive lessons |

### Starter Script (pre-loaded)
```python
def main():
    for _ in range(3):
        harvest()
        move(east)
    sell_hay(3)
    buy_seeds(2)
main()
```

## 🛠 Project Structure
```
python_farm/
├── main.py              # Kivy App entry point
├── engine.py            # Farm logic + persistence
├── editor.py            # Code editor + custom keyboard + autocomplete
├── buildozer.spec       # Android build config
├── .github/workflows/
│   └── build.yml        # GitHub Actions CI/CD
└── README.md
```

## 🔧 Customization Ideas
- Add new crops: `engine.py` → `grid` values 1,2,3...
- New commands: `def scan():` → return nearby tiles
- Upgrades: `buy_drone_speed()`, `buy_auto_harvest()`
- Visuals: Replace `FarmCell.draw_bg()` with sprites
- Multiplayer: Add `requests` to requirements + server

## ⚠️ Notes
- **Personal use only** — This is a learning clone, not the original game
- First build downloads Android SDK/NDK (~1.5 GB)
- Requires Android 5.0+ (API 21)
- Landscape orientation forced
- Code runs in `exec()` — only run your own code

## 📚 Learning Path
1. **Tutorial 1-2** → Movement & Harvest
2. **Tutorial 3** → Plant/Water loops
3. **Tutorial 4** → `while can_harvest():` automation
4. **Tutorial 5** → Economy & Day cycle
5. **Experiment** → Write your own `main()` strategies!

---

**Enjoy coding your farm!** 🌾🚁🐍