# PixelPetition 📟

> *The retro bulletin board where democracy meets chaos — one ASCII petition at a time.*

---

## 📖 Description

PixelPetition is a retro BBS-inspired web app where users post ASCII art petitions for gloriously absurd causes and rally support from the internet's finest minds. Votes are tallied with animated ASCII progress bars, petitions are ranked on a live-updating leaderboard, and every submission earns a snarky AI-style rebuttal — all rendered in classic terminal green-on-black glory. It captures the chaotic charm of early internet culture while being backed by real data persistence and a fully functional Flask backend.

---

## ✨ Features

- 🖥️ **Retro Terminal Aesthetic** — Full green-on-black CRT-style UI that screams 1994 in the best possible way
- 📜 **Post Absurd Petitions** — Submit your most unhinged causes complete with ASCII art and a rallying description
- 🗳️ **Live Vote Tallying** — Cast your vote and watch animated ASCII progress bars fill up in real time
- 🏆 **Dynamic Leaderboard** — Petitions ranked by support so the people's (questionable) will always rises to the top
- 🤖 **Snarky AI-Style Rebuttals** — Every petition gets an auto-generated sardonic counter-argument straight from a digital bureaucrat
- 💾 **Persistent Data** — SQLite-backed storage means your petition for nap rights survives a server restart
- 🌱 **Seed Data Included** — Pre-loaded with classic petitions like *"Make Pizza a Vegetable"* so the board is never empty
- ⏱️ **Server Uptime Tracker** — Because knowing how long this chaos has been running feels important

---

## 🚀 Installation & Running

```bash
# 1. Clone the repository
git clone https://github.com/sami-23/PixelPetition.git
cd PixelPetition

# 2. (Optional but recommended) Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the server
python server.py
```

Then open your browser and navigate to:

```
http://localhost:5000
```

> 💡 The SQLite database (`petitions.db`) is created automatically on first run — no setup required.

---

## 🛠️ Tech Stack

| Technology | Role |
|---|---|
| **Python 3** | Core language |
| **Flask 3.0.3** | Web framework & routing |
| **SQLite3** | Lightweight data persistence |
| **datetime** | Server uptime tracking & timestamps |
| **random** | Snarky rebuttal generation |
| **HTML/CSS** | Retro terminal-style frontend |

---

## 📸 Screenshot

![Screenshot](screenshot.png)

---

## 🙌 Credits

Built by **Sami Malik** using **Claude** (Anthropic) + **GPT-4o** (OpenAI) via [Project Factory](https://github.com/sami-23)