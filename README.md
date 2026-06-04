# Neon Snake 🐍✨

A premium, state-of-the-art desktop Snake game built in Python using **Pygame (Community Edition)**. Featuring vibrant neon visuals, butter-smooth 60 FPS graphics updates, physics-based particle systems, screen shakes, floating scores, and mathematical sound wave synthesis.

---

## 🌟 Key Features

### 1. Visual Excellence & Decoupled Architecture
* **60 FPS Graphics**: The visuals (ambient rising particles, eat/crash explosions, floating popups, and camera shake) update at a smooth 60 FPS.
* **Variable Physics Ticks**: The snake moves cell-by-cell at an interval decoupled from the frame rate, changing speed based on your selected difficulty.
* **Gradient Serpentine Tail**: Snake body segments dynamically fade in color from bright neon green (head) to glowing cyan-blue (tail).
* **Tapered Segments**: Body segments gradually shrink in size closer to the tail, creating a more organic, serpentine shape.
* **Dynamic Directional Eyes**: The eyes on the snake's head dynamically look in the active direction of movement.
* **Soft Halos & Glows**: Head segments and food items render layered circles with transparent alpha blends to simulate vibrant neon emissions.

### 2. Programmatic Sound Synthesizer (`sound.py`)
No external `.wav` files to download! Audio waveforms are generated dynamically in memory using mathematical sound curves:
* **Eat Sound**: Rapid pitch sweeps (300 to 750 Hz).
* **Golden Spawns**: Chord chime (C5, E5, G5) with exponential volume decays.
* **Crash/Death**: Low rumble sweeps mixed with white-noise decays.
* **Button Clicks & Hovers**: Responsive interface blips.
* *Fails gracefully (plays silently) if no audio device is found.*

### 3. Polish & Game Feel
* **Input Queueing**: Turn keystrokes are stored in a queue and processed frame-by-frame. This prevents self-collision bugs caused by rapid key presses in a single frame.
* **Screen Shake**: High-intensity shake on crash (game over), medium shake on golden food eating, and subtle shake on normal food eating.
* **Industrial Hazard Obstacles**: Steel obstacles spawn in Medium/Hard modes with custom hazard stripes and flashing alert blinks.
* **Local Scoreboard**: Saves and loads the top 5 scores (including date and difficulty level) to a local `high_scores.json` file.

---

## 🛠️ File Structure

The project is structured modularly:
* **`main.py`**: Handles Pygame setup, window loop, menu states, and ambient bubbles.
* **`game.py`**: Manages coordinates grid, collision, scores, camera shakes, and screen flash.
* **`snake.py`**: Tracks snake segments, direction queue, eyes, head glow, and tapering.
* **`food.py`**: Spawns normal food, pulsing gold items (with timers), and obstacle blocks.
* **`particle.py`**: Simulates particle physics (gravity, drag, velocity, alpha decay) for bursts.
* **`ui.py`**: Implements glowing text, animated buttons, difficulty sliders, and floating text.
* **`sound.py`**: Math-based raw PCM wave generator.
* **`database.py`**: High scores loader/saver.

---

## 🚀 Setup & Launch Instructions

### Prerequisites
Make sure Python (3.8+) is installed. Install the Pygame Community Edition library:
```bash
pip install pygame-ce
```

### Running the Game
Launch the game by executing `main.py`:
```bash
python main.py
```

---

## 🎮 Controls
* **Move**: `Arrow Keys` or `W, A, S, D`
* **Pause / Unpause**: `ESC`
* **Exit to Menu from Pause**: `Q`
