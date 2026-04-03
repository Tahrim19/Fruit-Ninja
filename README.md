# 🥷 AI Fruit Ninja

[![Python](https://img.shields.io/badge/Python-blue)](https://python.org)
[![OpenCV](https://img.shields.io/badge/OpenCV-green)](https://opencv.org)
[![MediaPipe](https://img.shields.io/badge/MediaPipe-Hands-orange)](https://mediapipe.dev)

## Overview
A real-time hand-tracking Fruit Ninja clone built with Python, OpenCV, and MediaPipe. Slice fruits with your finger — avoid the bombs! <br>
Dont forget to star the repo!

## ✨ Features
- 🖐️ **Hand Tracking** — Index finger tip detection via MediaPipe
- 🍉 **3 Fruit Types** — Pear, Lime, Orange (circular = best slicing)
- 💥 **CV-Based Slicing** — Fruits split dynamically using OpenCV masks
- 💣 **Bomb Penalty** — Hit 3 bombs = Game Over
- ⚡ **Progressive Difficulty** — Fruits get faster as time passes
- 🎯 **Miss Penalty** — Let 5 fruits fall = Game Over
- ⏱️ **60 Second Rounds** — Race against the clock

## 🎮 How to Play
| Action | Result |
|--------|--------|
| Move index finger | Pink trail follows your tip |
| Slash through fruit | Splits in half, +10 points |
| Hit bomb | Red flash, +1 bomb strike |
| Miss fruit (let it fall) | +1 miss counter |
| 3 bombs OR 5 misses | **GAME OVER** |

## 🚀 Quick Start

### 1. Clone & Setup
```bash
git clone https://github.com/Tahrim19/Fruit-Ninja.git
```
### 2. Install Dependencies
```bash
pip install -r requirements.txt
```
### 3. Run the Game
```bash
python game.py
```

## Project Structure
```
📦fruit-ninja
 ┣ 📂assets
 ┃ ┣ 📜bomb.png
 ┃ ┗ 📜fruits.png
 ┣ 📂mp-model
 ┃ ┗ 📜hand_landmarker.task
 ┣ 📂tests
 ┃ ┣ 📜test_renderer.py
 ┃ ┗ 📜test_slice.py
 ┣ 📜.gitignore
 ┣ 📜fruit.py
 ┣ 📜game.py
 ┣ 📜hand_tracker.py
 ┣ 📜README.md
 ┣ 📜renderer.py
 ┗ 📜requirements.txt
 ```

 ## 🤝 Contributing
This is a personal learning project. Feel free to fork and experiment!