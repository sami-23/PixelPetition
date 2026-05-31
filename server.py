from flask import Flask, request, jsonify, render_template_string
import sqlite3
import os
import random
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__, template_folder=os.path.join(BASE_DIR, 'templates'),
                      static_folder=os.path.join(BASE_DIR, 'static'))
DB_PATH = os.path.join(BASE_DIR, "petitions.db")
START_TIME = datetime.now()

SEED_PETITIONS = [
    {"title": "Make Pizza a Vegetable", "description": "Tomato sauce counts. This is not negotiable. We have charts.", "author": "SauceLord99", "goal": 500, "vote_count": 312},
    {"title": "Rename Monday to 'Optional Monday'", "description": "Studies show 100% of workers hate Mondays. Make attendance advisory.", "author": "GrumpyCat2049", "goal": 1000, "vote_count": 887},
    {"title": "Declare Naps a Human Right", "description": "Article 24 of the UN charter mentions rest. 20-minute naps are inalienable.", "author": "ZzzMaster", "goal": 200, "vote_count": 199},
    {"title": "Legally Recognize 'Spicy' as a Sixth Taste", "description": "Sweet, sour, salty, bitter, umami... and SPICY. Science demands recognition.", "author": "ChiliPeppa", "goal": 300, "vote_count": 145},
    {"title": "Ban Software Updates on Fridays", "description": "Nothing good has ever come from a Friday deploy. Protect the weekend.", "author": "DevOpsDan", "goal": 750, "vote_count": 612},
    {"title": "Replace All Elevator Music with Chiptunes", "description": "8-bit ambiance is objectively superior. Riding floors should feel epic.", "author": "BitWizard", "goal": 400, "vote_count": 278},
    {"title": "Mandate Cats as Office Coworkers", "description": "Productivity increases by 47% with feline supervision. We checked.", "author": "MeowCorp", "goal": 600, "vote_count": 423},
    {"title": "Make ASCII Art a Recognized Olympic Sport", "description": "Hand-crafted text mosaics deserve gold medals and a podium.", "author": "ANSI_Picasso", "goal": 250, "vote_count": 87},
    {"title": "Outlaw Auto-Playing Video Ads", "description": "An attack on the senses. Punishable by exile to dialup speeds.", "author": "QuietBrowser", "goal": 800, "vote_count": 731},
    {"title": "Require Floppy Disk Save Icons Forever", "description": "Children must learn the ancient symbol. Tradition demands it.", "author": "Diskette42", "goal": 350, "vote_count": 201},
]

REBUTTAL_TEMPLATES = [
    "Our advanced AI neural networks have processed your petition and concluded: {snark}",
    "ANALYSIS COMPLETE >> {snark}",
    "After 0.003 seconds of deep thought, the mainframe responds: {snark}",
    "ERROR 418: I'm a teapot. Also: {snark}",
    "The Committee of Imaginary Experts has ruled: {snark}",
    "PROCESSING... PROCESSING... VERDICT: {snark}",
]

SNARK_BANK = [
    "Nice try. This was attempted 47 times since 1987. We suggest therapy instead.",
    "Have you considered that maybe — just maybe — this is a terrible idea?",
    "The blockchain has spoken, and it laughed in your general direction.",
    "Bold of you to assume anyone reads these. But hey, points for ambition.",
    "Statistically, 9 out of 10 cats agree this petition is mid at best.",
    "We ran your idea through 14 supercomputers. They all rebooted in protest.",
    "Counterargument: have you tried touching grass?",
    "This is the kind of petition that gets a politely-worded form letter rejection.",
    "Our legal team is laughing. Our PR team is crying. Our intern signed it though.",
    "We crunched the numbers. The numbers crunched back. Permission denied.",
    "While philosophically interesting, this petition violates the laws of physics, taste, and HR policy.",
    "The 1990s called. They want their bad idea back.",
]

CELEBRATIONS = [
    ">>> VOTE REGISTERED! THE BBS APPLAUDS YOU <<<",
    "*** SIGNATURE FILED IN THE GREAT LEDGER ***",
    "[+] DEMOCRACY INTENSIFIES",
    "~~ YOUR VOICE ECHOES THROUGH THE MODEM ~~",
    ">> THE PEOPLE HAVE SPOKEN (well, you have) <<",
    "*** ASCII APPROVES THIS ACTION ***",
]


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def generate_rebuttal():
    return random.choice(REBUTTAL_TEMPLATES).format(snark=random.choice(SNARK_BANK))


def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS petitions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL UNIQUE,
        description TEXT NOT NULL,
        author TEXT NOT NULL,
        goal INTEGER NOT NULL DEFAULT 100,
        vote_count INTEGER NOT NULL DEFAULT 0,
        rebuttal TEXT NOT NULL,
        created_at TEXT NOT NULL
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS votes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        petition_id INTEGER NOT NULL,
        voter_ip TEXT NOT NULL,
        voted_at TEXT NOT NULL,
        UNIQUE(petition_id, voter_ip)
    )""")
    c.execute("SELECT COUNT(*) AS n FROM petitions")
    if c.fetchone()["n"] == 0:
        for p in SEED_PETITIONS:
            c.execute(
                "INSERT INTO petitions (title, description, author, goal, vote_count, rebuttal, created_at) VALUES (?,?,?,?,?,?,?)",
                (p["title"], p["description"], p["author"], p["goal"], p["vote_count"], generate_rebuttal(), datetime.now().isoformat(timespec="seconds")),
            )
    conn.commit()
    conn.close()


def petition_to_dict(row, rank=None):
    pct = min(100.0, (row["vote_count"] / row["goal"]) * 100) if row["goal"] else 0
    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "author": row["author"],
        "goal": row["goal"],
        "vote_count": row["vote_count"],
        "rebuttal": row["rebuttal"],
        "created_at": row["created_at"],
        "percent": round(pct, 1),
        "rank": rank if rank is not None else 0,
    }


@app.route("/api/petitions", methods=["GET"])
def list_petitions():
    sort = request.args.get("sort", "votes")
    order = {"votes": "vote_count DESC", "date": "created_at DESC", "rank": "vote_count DESC"}.get(sort, "vote_count DESC")
    conn = get_db()
    rows = conn.execute(f"SELECT * FROM petitions ORDER BY {order}").fetchall()
    conn.close()
    petitions = [petition_to_dict(r, rank=i + 1) for i, r in enumerate(rows)]
    return jsonify({"petitions": petitions, "total": len(petitions)})


@app.route("/api/petitions", methods=["POST"])
def create_petition():
    data = request.get_json(force=True, silent=True) or {}
    title = (data.get("title") or "").strip()[:80]
    desc = (data.get("description") or "").strip()[:300]
    author = (data.get("author") or "").strip()[:30]
    goal = int(data.get("goal") or 100)
    goal = max(10, min(10000, goal))
    if not title or not desc or not author:
        return jsonify({"error": "title, description, and author are required"}), 400
    conn = get_db()
    existing = conn.execute("SELECT id FROM petitions WHERE title=?", (title,)).fetchone()
    if existing:
        conn.close()
        return jsonify({"error": "A petition with that title already exists"}), 400
    now = datetime.now().isoformat(timespec="seconds")
    rebuttal = generate_rebuttal()
    cur = conn.execute(
        "INSERT INTO petitions (title, description, author, goal, vote_count, rebuttal, created_at) VALUES (?,?,?,?,?,?,?)",
        (title, desc, author, goal, 0, rebuttal, now),
    )
    pid = cur.lastrowid
    conn.commit()
    row = conn.execute("SELECT * FROM petitions WHERE id=?", (pid,)).fetchone()
    conn.close()
    return jsonify({"petition": petition_to_dict(row), "status": "created"})


@app.route("/api/petitions/<int:pid>", methods=["GET"])
def get_petition(pid):
    conn = get_db()
    row = conn.execute("SELECT * FROM petitions WHERE id=?", (pid,)).fetchone()
    conn.close()
    if not row:
        return jsonify({"error": "not found"}), 404
    return jsonify({"petition": petition_to_dict(row)})


@app.route("/api/petitions/<int:pid>/vote", methods=["POST"])
def vote_petition(pid):
    ip = request.headers.get("X-Forwarded-For", request.remote_addr or "0.0.0.0").split(",")[0].strip()
    conn = get_db()
    row = conn.execute("SELECT * FROM petitions WHERE id=?", (pid,)).fetchone()
    if not row:
        conn.close()
        return jsonify({"error": "not found"}), 404
    try:
        conn.execute("INSERT INTO votes (petition_id, voter_ip, voted_at) VALUES (?,?,?)",
                     (pid, ip, datetime.now().isoformat(timespec="seconds")))
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({"error": "You already voted on this petition"}), 429
    conn.execute("UPDATE petitions SET vote_count = vote_count + 1 WHERE id=?", (pid,))
    conn.commit()
    row = conn.execute("SELECT * FROM petitions WHERE id=?", (pid,)).fetchone()
    all_rows = conn.execute("SELECT id FROM petitions ORDER BY vote_count DESC").fetchall()
    rank = next((i + 1 for i, r in enumerate(all_rows) if r["id"] == pid), 0)
    conn.close()
    pct = min(100.0, (row["vote_count"] / row["goal"]) * 100) if row["goal"] else 0
    return jsonify({"new_count": row["vote_count"], "percent": round(pct, 1), "rank": rank, "message": random.choice(CELEBRATIONS)})


@app.route("/api/petitions/<int:pid>", methods=["DELETE"])
def delete_petition(pid):
    conn = get_db()
    row = conn.execute("SELECT id FROM petitions WHERE id=?", (pid,)).fetchone()
    if not row:
        conn.close()
        return jsonify({"error": "not found"}), 404
    conn.execute("DELETE FROM petitions WHERE id=?", (pid,))
    conn.execute("DELETE FROM votes WHERE petition_id=?", (pid,))
    conn.commit()
    conn.close()
    return jsonify({"status": "deleted", "id": pid})


@app.route("/api/leaderboard", methods=["GET"])
def leaderboard():
    conn = get_db()
    rows = conn.execute("SELECT * FROM petitions ORDER BY vote_count DESC LIMIT 5").fetchall()
    conn.close()
    medals = ["***", "** ", "*  ", " 4 ", " 5 "]
    leaders = []
    for i, r in enumerate(rows):
        pct = min(100.0, (r["vote_count"] / r["goal"]) * 100) if r["goal"] else 0
        leaders.append({
            "id": r["id"],
            "rank": i + 1,
            "title": r["title"],
            "vote_count": r["vote_count"],
            "goal": r["goal"],
            "percent": round(pct, 1),
            "medal": medals[i] if i < len(medals) else f" {i+1} ",
        })
    return jsonify({"leaders": leaders})


@app.route("/api/rebuttal/<int:pid>", methods=["GET"])
def regen_rebuttal(pid):
    conn = get_db()
    row = conn.execute("SELECT id FROM petitions WHERE id=?", (pid,)).fetchone()
    if not row:
        conn.close()
        return jsonify({"error": "not found"}), 404
    new_reb = generate_rebuttal()
    conn.execute("UPDATE petitions SET rebuttal=? WHERE id=?", (new_reb, pid))
    conn.commit()
    conn.close()
    return jsonify({"rebuttal": new_reb, "id": pid})


@app.route("/api/stats", methods=["GET"])
def stats():
    conn = get_db()
    r = conn.execute("SELECT COUNT(*) AS n, COALESCE(SUM(vote_count),0) AS v FROM petitions").fetchone()
    conn.close()
    up = datetime.now() - START_TIME
    h, rem = divmod(int(up.total_seconds()), 3600)
    m, s = divmod(rem, 60)
    return jsonify({"total_petitions": r["n"], "total_votes": r["v"], "uptime": f"{h:02d}:{m:02d}:{s:02d}"})


INDEX_HTML = r"""<!DOCTYPE html>
<html data-bs-theme="dark" lang="en">
<head>
<meta charset="UTF-8" />
<title>PixelPetition BBS v2.1</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.0/font/bootstrap-icons.css">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=VT323&family=Share+Tech+Mono&family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
<style>
:root {
  --bg: #050a05;
  --surface: #0a1a0a;
  --surface-2: #0f240f;
  --accent: #39ff14;
  --accent-dim: #1f8a0f;
  --text: #c8ffc8;
  --muted: #4a8a4a;
  --danger: #ff4d4d;
  --amber: #ffb000;
}
* { box-sizing: border-box; }
html, body { background: var(--bg); color: var(--text); }
body {
  font-family: 'Share Tech Mono', 'VT323', monospace;
  margin: 0;
  min-height: 100vh;
  background:
    radial-gradient(ellipse at center, #082008 0%, #020602 100%);
  position: relative;
  overflow-x: hidden;
}
body::before {
  content: "";
  position: fixed; inset: 0;
  background: repeating-linear-gradient(
    0deg, rgba(0,0,0,0.15) 0px, rgba(0,0,0,0.15) 1px, transparent 1px, transparent 3px
  );
  pointer-events: none; z-index: 9999;
}
body::after {
  content: "";
  position: fixed; inset: 0;
  background: radial-gradient(ellipse at center, transparent 50%, rgba(0,0,0,0.6) 100%);
  pointer-events: none; z-index: 9998;
}
.glow { text-shadow: 0 0 4px var(--accent), 0 0 8px rgba(57,255,20,0.4); }
.navbar-bbs {
  position: sticky; top: 0; z-index: 100;
  background: linear-gradient(180deg, #0a1f0a 0%, #061306 100%);
  border-bottom: 2px solid var(--accent);
  padding: 12px 20px;
  box-shadow: 0 4px 24px rgba(57,255,20,0.15);
}
.banner {
  color: var(--accent);
  font-family: 'VT323', monospace;
  font-size: 1.6rem;
  line-height: 1;
  letter-spacing: 2px;
  text-shadow: 0 0 6px var(--accent);
}
.cursor { display: inline-block; width: 10px; background: var(--accent); animation: blink 1s steps(1) infinite; }
@keyframes blink { 50% { opacity: 0; } }
.ticker {
  color: var(--amber);
  font-size: 0.85rem;
  margin-top: 4px;
  letter-spacing: 1px;
}
.nav-btn {
  background: transparent;
  color: var(--accent);
  border: 1px solid var(--accent-dim);
  padding: 6px 14px;
  font-family: inherit;
  cursor: pointer;
  transition: all 0.2s ease;
  border-radius: 4px;
  letter-spacing: 1px;
}
.nav-btn:hover {
  background: var(--accent);
  color: #000;
  transform: translateY(-2px);
  box-shadow: 0 0 12px var(--accent);
}
.container-main { max-width: 1100px; margin: 24px auto; padding: 0 16px; }
.panel {
  background: var(--surface);
  border: 1px solid var(--accent-dim);
  border-radius: 10px;
  padding: 16px;
  margin-bottom: 24px;
  box-shadow: 0 0 20px rgba(57,255,20,0.08), inset 0 0 30px rgba(57,255,20,0.03);
  position: relative;
}
.panel-title {
  color: var(--accent);
  font-size: 1.2rem;
  letter-spacing: 2px;
  border-bottom: 1px dashed var(--accent-dim);
  padding-bottom: 8px;
  margin-bottom: 12px;
}
.leader-row {
  display: grid;
  grid-template-columns: 50px 1fr 240px 120px;
  gap: 10px;
  padding: 6px 4px;
  align-items: center;
  cursor: pointer;
  border-radius: 4px;
  transition: background 0.2s ease;
}
.leader-row:hover { background: rgba(57,255,20,0.08); }
.medal { color: var(--amber); font-weight: bold; }
.leader-title { color: var(--text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.bar-wrap {
  font-family: 'Share Tech Mono', monospace;
  color: var(--accent);
  background: #000;
  border: 1px solid var(--accent-dim);
  padding: 2px 6px;
  border-radius: 4px;
  letter-spacing: -1px;
  font-size: 0.85rem;
  overflow: hidden;
}
.card-pet {
  background: var(--surface);
  border: 1px solid var(--accent-dim);
  border-radius: 10px;
  padding: 16px;
  margin-bottom: 16px;
  transition: all 0.25s ease;
  position: relative;
}
.card-pet:hover {
  transform: translateY(-2px);
  border-color: var(--accent);
  box-shadow: 0 6px 24px rgba(57,255,20,0.15);
}
.card-pet.flash { animation: flashGlow 1.2s ease; }
@keyframes flashGlow {
  0%, 100% { box-shadow: 0 0 0 rgba(57,255,20,0); }
  50% { box-shadow: 0 0 30px rgba(57,255,20,0.7), inset 0 0 20px rgba(57,255,20,0.2); }
}
.card-pet.fadeout { opacity: 0; transform: scale(0.95); transition: all 0.5s; }
.pet-title { color: var(--accent); font-size: 1.15rem; letter-spacing: 1px; }
.pet-meta { color: var(--muted); font-size: 0.82rem; margin: 4px 0 10px; }
.pet-desc { color: var(--text); margin: 10px 0; line-height: 1.45; }
.progress-line {
  font-family: 'Share Tech Mono', monospace;
  color: var(--accent);
  background: #000;
  padding: 6px 10px;
  border: 1px solid var(--accent-dim);
  border-radius: 4px;
  margin: 10px 0;
  letter-spacing: -1px;
  overflow: hidden;
  white-space: nowrap;
}
.btn-row { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }
.btn-bbs {
  background: transparent;
  color: var(--accent);
  border: 1px solid var(--accent-dim);
  padding: 6px 12px;
  font-family: inherit;
  cursor: pointer;
  border-radius: 4px;
  transition: all 0.2s ease;
  letter-spacing: 1px;
  font-size: 0.85rem;
}
.btn-bbs:hover {
  background: var(--accent);
  color: #000;
  box-shadow: 0 0 10px var(--accent);
}
.btn-bbs.signed { background: var(--accent-dim); color: #000; cursor: default; }
.btn-danger-bbs { color: var(--danger); border-color: var(--danger); }
.btn-danger-bbs:hover { background: var(--danger); color: #000; box-shadow: 0 0 10px var(--danger); }
.rebuttal {
  margin-top: 10px;
  background: #1a0a0a;
  border: 1px dashed var(--amber);
  border-radius: 6px;
  padding: 10px;
  color: var(--amber);
  font-style: italic;
  display: none;
  white-space: pre-wrap;
}
.rebuttal.open { display: block; }
.modal-overlay {
  position: fixed; inset: 0;
  background: rgba(0,0,0,0.85);
  display: none;
  align-items: center; justify-content: center;
  z-index: 200;
}
.modal-overlay.open { display: flex; }
.modal-box {
  background: var(--surface);
  border: 2px solid var(--accent);
  border-radius: 12px;
  padding: 24px;
  width: 90%; max-width: 560px;
  box-shadow: 0 0 40px rgba(57,255,20,0.4);
}
.modal-box label { display: block; color: var(--accent); margin-top: 12px; font-size: 0.9rem; letter-spacing: 1px;}
.modal-box input, .modal-box textarea {
  width: 100%;
  background: #000;
  color: var(--text);
  border: 1px solid var(--accent-dim);
  padding: 8px;
  font-family: inherit;
  border-radius: 4px;
  margin-top: 4px;
}
.modal-box input:focus, .modal-box textarea:focus {
  outline: none; border-color: var(--accent); box-shadow: 0 0 8px var(--accent);
}
.char-count { font-size: 0.75rem; color: var(--muted); text-align: right; }
.err { color: var(--danger); min-height: 1.2em; margin-top: 6px; font-size: 0.85rem; }
footer {
  text-align: center;
  color: var(--muted);
  padding: 30px 10px;
  border-top: 1px dashed var(--accent-dim);
  margin-top: 40px;
  font-size: 0.85rem;
}
.tagline { color: var(--amber); margin-top: 6px; }
.sep { color: var(--accent-dim); letter-spacing: 2px; }
</style>
</head>
<body>

<div class="navbar-bbs">
  <div class="banner glow">[[ PIXEL PETITION BBS v2.1 ]]<span class="cursor">&nbsp;</span></div>
  <div class="ticker" id="ticker">TOTAL PETITIONS: 0 | TOTAL VOTES: 0 | UPTIME: 00:00:00</div>
  <div style="margin-top:10px; display:flex; gap:8px; flex-wrap:wrap;">
    <button class="nav-btn" onclick="scrollTo2('leaderboard')"><i class="bi bi-trophy"></i> LEADERBOARD</button>
    <button class="nav-btn" onclick="scrollTo2('feed')"><i class="bi bi-list-ul"></i> ALL PETITIONS</button>
    <button class="nav-btn" onclick="openModal()"><i class="bi bi-plus-square"></i> NEW PETITION</button>
  </div>
</div>

<div class="container-main">
  <section id="leaderboard" class="panel">
    <div class="panel-title">&gt;&gt; TOP 5 PETITIONS // LIVE LEADERBOARD &lt;&lt;</div>
    <div id="leader-list"></div>
  </section>

  <section id="feed" class="panel">
    <div class="panel-title">&gt;&gt; ALL FILED PETITIONS &lt;&lt;</div>
    <div id="feed-list"></div>
  </section>
</div>

<div class="modal-overlay" id="modal">
  <div class="modal-box">
    <div class="panel-title">&gt;&gt; FILE A NEW PETITION &lt;&lt;</div>
    <label>PETITION TITLE: <span class="char-count" id="cc-title">0/80</span></label>
    <input id="f-title" maxlength="80" placeholder="Make Pizza a Vegetable" />
    <label>YOUR CAUSE (describe it): <span class="char-count" id="cc-desc">0/300</span></label>
    <textarea id="f-desc" maxlength="300" rows="4" placeholder="Tomato sauce counts. We have charts."></textarea>
    <label>YOUR HANDLE: <span class="char-count" id="cc-author">0/30</span></label>
    <input id="f-author" maxlength="30" placeholder="SauceLord99" />
    <label>VOTE GOAL:</label>
    <input id="f-goal" type="number" value="100" min="10" max="10000" />
    <div class="err" id="f-err"></div>
    <div class="btn-row" style="margin-top:14px;">
      <button class="btn-bbs" onclick="submitPetition()"><i class="bi bi-send"></i> SUBMIT PETITION</button>
      <button class="btn-bbs btn-danger-bbs" onclick="closeModal()">CANCEL [ESC]</button>
    </div>
  </div>
</div>

<footer>
  <div class="sep">==========================================================================</div>
  <div>PIXEL PETITION BBS | RUNNING ON FLASK + SQLITE | EST. 1994 (APPROX)</div>
  <div class="tagline" id="tagline">No carrier.</div>
</footer>

<script>
const TAGLINES = [
  "// Where 14.4k modems meet democracy //",
  "// Press ANY key to continue. ANY key. //",
  "// This BBS is not Y2K compliant, deal with it //",
  "// Sysop is asleep. Petitions remain open. //",
  "// All your petitions are belong to us //",
  "// Save the floppy disk. Save the world. //",
  "// Beware: contains traces of ASCII //",
  "// Powered by green phosphor and spite //",
];
document.getElementById('tagline').textContent = TAGLINES[Math.floor(Math.random()*TAGLINES.length)];

const VOTED_KEY = "pp_voted";
function getVoted() { try { return JSON.parse(localStorage.getItem(VOTED_KEY) || "[]"); } catch { return []; } }
function setVoted(id) { const v = getVoted(); if(!v.includes(id)) { v.push(id); localStorage.setItem(VOTED_KEY, JSON.stringify(v)); } }

function asciiBar(percent, width) {
  width = width || 30;
  const filled = Math.round((percent/100)*width);
  const empty = width - filled;
  return "[" + "#".repeat(filled < 0 ? 0 : filled) + ".".repeat(empty < 0 ? 0 : empty) + "]";
}

async function api(path, opts) {
  opts = opts || {};
  const headers = Object.assign({'Content-Type':'application/json'}, opts.headers || {});
  const res = await fetch(path, Object.assign({}, opts, { headers: headers }));
  let data = {};
  try { data = await res.json(); } catch(e) {}
  return { ok: res.ok, status: res.status, data: data };
}

async function loadStats() {
  const r = await api('/api/stats');
  if(r.ok) {
    const s = r.data;
    document.getElementById('ticker').textContent =
      'TOTAL PETITIONS: ' + s.total_petitions + ' | TOTAL VOTES: ' + s.total_votes + ' | UPTIME: ' + s.uptime;
  }
}

async function loadLeaderboard() {
  const r = await api('/api/leaderboard');
  if(!r.ok) return;
  const el = document.getElementById('leader-list');
  el.innerHTML = '';
  r.data.leaders.forEach(function(l) {
    const row = document.createElement('div');
    row.className = 'leader-row';
    row.onclick = function() { scrollToCard(l.id); };
    const title = l.title.length > 40 ? l.title.slice(0,37)+'...' : l.title;
    row.innerHTML =
      '<span class="medal">' + escapeHTML(l.medal) + '</span>' +
      '<span class="leader-title">' + escapeHTML(title) + '</span>' +
      '<span class="bar-wrap">' + asciiBar(l.percent, 30) + ' ' + l.percent.toFixed(0) + '%</span>' +
      '<span style="color:var(--amber)">' + l.vote_count + '/' + l.goal + '</span>';
    el.appendChild(row);
  });
}

function escapeHTML(s){
  return (s||'').replace(/[&<>"']/g, function(c){
    return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c];
  });
}

async function loadFeed() {
  const r = await api('/api/petitions');
  if(!r.ok) return;
  const el = document.getElementById('feed-list');
  el.innerHTML = '';
  const voted = getVoted();
  r.data.petitions.forEach(function(p) { el.appendChild(renderCard(p, voted)); });
}

function renderCard(p, voted) {
  voted = voted || getVoted();
  const card = document.createElement('div');
  card.className = 'card-pet';
  card.id = 'pet-' + p.id;
  const isVoted = voted.includes(p.id);
  const dt = (p.created_at || '').replace('T',' ').slice(0,16);
  const signBtn = isVoted
    ? '<button class="btn-bbs signed" disabled data-act="sign" data-id="' + p.id + '">[SIGNED! &#10003;]</button>'
    : '<button class="btn-bbs" data-act="sign" data-id="' + p.id + '"><i class="bi bi-pen"></i> [SIGN PETITION]</button>';
  card.innerHTML =
    '<div class="pet-title">[ #' + p.rank + ' ] &gt; ' + escapeHTML(p.title.toUpperCase()) + ' &lt;</div>' +
    '<div class="pet-meta">FILED BY: ' + escapeHTML(p.author) + ' | TIMESTAMP: ' + escapeHTML(dt) + '</div>' +
    '<div class="pet-desc">' + escapeHTML(p.description) + '</div>' +
    '<div class="progress-line">' + asciiBar(p.percent, 40) + ' ' + p.percent.toFixed(0) + '% (' + p.vote_count + '/' + p.goal + ' votes)</div>' +
    '<div class="btn-row">' +
      signBtn +
      '<button class="btn-bbs" data-act="reb" data-id="' + p.id + '"><i class="bi bi-robot"></i> [READ AI REBUTTAL]</button>' +
      '<button class="btn-bbs" data-act="stump" data-id="' + p.id + '"><i class="bi bi-lightning"></i> [STUMP THE AI]</button>' +
      '<button class="btn-bbs btn-danger-bbs" data-act="del" data-id="' + p.id + '"><i class="bi bi-trash"></i> [DELETE]</button>' +
    '</div>' +
    '<div class="rebuttal" id="reb-' + p.id + '" data-text="' + escapeHTML(p.rebuttal) + '"></div>';
  card.querySelectorAll('button[data-act]').forEach(function(b) {
    b.addEventListener('click', function(){ handleAction(b.dataset.act, parseInt(b.dataset.id), b); });
  });
  return card;
}

async function handleAction(act, id, btn) {
  if(act === 'sign') {
    const r = await api('/api/petitions/' + id + '/vote', { method:'POST', body: '{}' });
    if(r.status === 429) {
      btn.textContent = '[ALREADY SIGNED]';
      btn.classList.add('signed'); btn.disabled = true;
      setVoted(id);
      return;
    }
    if(r.ok) {
      setVoted(id);
      btn.textContent = '[SIGNED! \u2713]';
      btn.classList.add('signed'); btn.disabled = true;
      flashCard(id);
      await loadFeed(); await loadLeaderboard(); await loadStats();
      toast(r.data.message);
    }
  } else if(act === 'reb') {
    const reb = document.getElementById('reb-'+id);
    if(reb.classList.contains('open')) {
      reb.classList.remove('open');
      btn.innerHTML = '<i class="bi bi-robot"></i> [READ AI REBUTTAL]';
    } else {
      reb.classList.add('open');
      typewrite(reb, reb.dataset.text);
      btn.innerHTML = '<i class="bi bi-eye-slash"></i> [HIDE REBUTTAL]';
    }
  } else if(act === 'stump') {
    const r = await api('/api/rebuttal/'+id);
    if(r.ok) {
      const reb = document.getElementById('reb-'+id);
      reb.dataset.text = r.data.rebuttal;
      reb.classList.add('open');
      typewrite(reb, r.data.rebuttal);
    }
  } else if(act === 'del') {
    if(!confirm('Delete this petition forever?')) return;
    const r = await api('/api/petitions/'+id, { method:'DELETE' });
    if(r.ok) {
      const c = document.getElementById('pet-'+id);
      if(c) { c.classList.add('fadeout'); setTimeout(function(){ c.remove(); loadFeed(); loadLeaderboard(); loadStats(); }, 500); }
    }
  }
}

function typewrite(el, text) {
  el.textContent = '';
  let i = 0;
  const tick = function() {
    if(i <= text.length) { el.textContent = text.slice(0, i); i++; setTimeout(tick, 14); }
  };
  tick();
}

function flashCard(id) {
  const c = document.getElementById('pet-'+id);
  if(!c) return;
  c.classList.remove('flash'); void c.offsetWidth; c.classList.add('flash');
}

function scrollToCard(id) {
  const c = document.getElementById('pet-'+id);
  if(c) { c.scrollIntoView({behavior:'smooth', block:'center'}); flashCard(id); }
}
function scrollTo2(id) { document.getElementById(id).scrollIntoView({behavior:'smooth'}); }

function openModal(){ document.getElementById('modal').classList.add('open'); document.getElementById('f-title').focus(); }
function closeModal(){
  document.getElementById('modal').classList.remove('open');
  ['f-title','f-desc','f-author'].forEach(function(i){ document.getElementById(i).value=''; });
  document.getElementById('f-goal').value=100;
  document.getElementById('f-err').textContent='';
  updateCounts();
}
document.addEventListener('keydown', function(e) { if(e.key==='Escape') closeModal(); });

function updateCounts(){
  document.getElementById('cc-title').textContent = document.getElementById('f-title').value.length + '/80';
  document.getElementById('cc-desc').textContent = document.getElementById('f-desc').value.length + '/300';
  document.getElementById('cc-author').textContent = document.getElementById('f-author').value.length + '/30';
}
['f-title','f-desc','f-author'].forEach(function(i){ document.getElementById(i).addEventListener('input', updateCounts); });

async function submitPetition() {
  const title = document.getElementById('f-title').value.trim();
  const description = document.getElementById('f-desc').value.trim();
  const author = document.getElementById('f-author').value.trim();
  const goal = parseInt(document.getElementById('f-goal').value || '100', 10);
  const errEl = document.getElementById('f-err');
  errEl.textContent = '';
  if(!title || !description || !author) { errEl.textContent = 'ERR: All fields except goal are required.'; return; }
  const r = await api('/api/petitions', { method:'POST', body: JSON.stringify({title: title, description: description, author: author, goal: goal}) });
  if(!r.ok) { errEl.textContent = 'ERR: ' + (r.data.error || 'Submission failed'); return; }
  closeModal();
  await loadFeed(); await loadLeaderboard(); await loadStats();
  setTimeout(function(){ flashCard(r.data.petition.id); }, 200);
  toast(">>> PETITION FILED. THE AI HAS PREPARED A REBUTTAL <<<");
}

function toast(msg){
  const t = document.createElement('div');
  t.textContent = msg;
  t.style.cssText = 'position:fixed;bottom:30px;left:50%;transform:translateX(-50%);background:#000;color:var(--accent);border:1px solid var(--accent);padding:10px 18px;border-radius:6px;z-index:500;box-shadow:0 0 20px var(--accent);font-family:inherit;letter-spacing:1px;';
  document.body.appendChild(t);
  setTimeout(function(){ t.style.transition='opacity 0.5s'; t.style.opacity='0'; setTimeout(function(){ t.remove(); }, 500); }, 2200);
}

loadStats(); loadLeaderboard(); loadFeed();
setInterval(loadStats, 5000);
setInterval(loadLeaderboard, 10000);
setInterval(loadFeed, 15000);
</script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(INDEX_HTML)


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=False)