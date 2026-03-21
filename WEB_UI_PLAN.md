# Web UI Plan — AI Imposter Game (TikTok Edition)

## Goal
Build a vertical (9:16) animated web page that plays the AI Imposter Game with cinematic visuals optimized for TikTok screen recording or automated video export.

---

## Architecture

```
ai-imposter-game/
├── game.py                 # Existing — backend game engine
├── server.py               # NEW — Flask/FastAPI server, runs game + serves results as JSON
├── web/
│   ├── index.html          # Single-page app, 9:16 vertical layout
│   ├── style.css           # Animations, gradients, player colors
│   ├── app.js              # Drives the animated playback scene-by-scene
│   └── assets/
│       ├── claude.png       # Player avatar (purple ring)
│       ├── chatgpt.png      # Player avatar (green ring)
│       └── gemini.png       # Player avatar (blue ring)
└── record.py               # NEW — Headless browser auto-record to MP4 (optional)
```

---

## Phase 1: Backend API

**File:** `server.py`

- [ ] Refactor `game.py` game logic into a function that returns structured JSON instead of printing to console
- [ ] Create a `/api/play` endpoint that runs one full game and returns:
  ```json
  {
    "category": "Food",
    "players": [
      {"name": "Claude", "color": "#A855F7", "word": "sushi", "role": "normal"},
      {"name": "ChatGPT", "color": "#22C55E", "word": "sushi", "role": "normal"},
      {"name": "Gemini", "color": "#3B82F6", "word": "ramen", "role": "imposter"}
    ],
    "rounds": [
      {
        "clues": [
          {"player": "Claude", "clue": "rice"},
          {"player": "ChatGPT", "clue": "seaweed"},
          {"player": "Gemini", "clue": "noodles"}
        ],
        "discussion": [
          {"player": "Claude", "text": "Gemini's clue seems off..."},
          {"player": "ChatGPT", "text": "I agree, noodles is suspicious."},
          {"player": "Gemini", "text": "I think Claude is deflecting."}
        ]
      }
    ],
    "votes": {
      "Claude": "Gemini",
      "ChatGPT": "Gemini",
      "Gemini": "Claude"
    },
    "result": {
      "imposter": "Gemini",
      "most_voted": "Gemini",
      "caught": true
    }
  }
  ```
- [ ] Add CORS headers so the web page can fetch from localhost

---

## Phase 2: Web UI Layout (9:16)

**File:** `web/index.html`, `web/style.css`

**Viewport:** 1080 x 1920 pixels (standard TikTok)

### Screen Sections (top to bottom)

```
┌──────────────────────────┐
│     🕵️ AI IMPOSTER GAME   │  ← Title bar (fixed)
│    Category: Food         │
├──────────────────────────┤
│                          │
│   [Avatar]  [Avatar]     │  ← Player row (3 circles)
│   Claude    ChatGPT      │
│        [Avatar]          │
│        Gemini            │
│                          │
├──────────────────────────┤
│                          │
│   ┌─────────────────┐   │  ← Speech bubble area
│   │  "rice" 🟣       │   │    (one at a time, animated)
│   └─────────────────┘   │
│                          │
│                          │
│                          │
├──────────────────────────┤
│    ROUND 1 / CLUE PHASE  │  ← Phase indicator
│    ████████░░ 2/3         │
└──────────────────────────┘
```

### Design Tokens
- **Background:** Dark gradient (#0F0F1A → #1A1A2E)
- **Claude:** #A855F7 (purple)
- **ChatGPT:** #22C55E (green)
- **Gemini:** #3B82F6 (blue)
- **Font:** Inter or system sans-serif, bold, large (min 48px for readability)
- **Rounded corners** on everything, soft shadows

---

## Phase 3: Animations (`app.js`)

The web page plays back a pre-computed game as a timed animation sequence.

### Scene Timeline

| Time   | Scene                  | Animation                                           |
|--------|------------------------|-----------------------------------------------------|
| 0-3s   | **Hook**               | "3 AIs got a secret word... one is LYING" text zoom |
| 3-5s   | **Category reveal**    | Category fades in with glow effect                  |
| 5-7s   | **Player intro**       | Avatars bounce in one by one                        |
| 7-12s  | **Round 1 — Clues**    | Each player's clue appears in speech bubble (1.5s each) |
| 12-18s | **Round 1 — Discussion** | Chat bubbles slide in from left/right             |
| 18-23s | **Round 2 — Clues**    | Same pattern, faster pace                           |
| 23-28s | **Round 2 — Discussion** | Chat bubbles                                      |
| 28-33s | **Round 3 — Clues**    | Same pattern                                        |
| 33-38s | **Round 3 — Discussion** | Chat bubbles                                      |
| 38-42s | **Voting**             | Each player's vote card flips to reveal name        |
| 42-45s | **Dramatic pause**     | Screen darkens, spotlight effect, suspense music cue|
| 45-50s | **Reveal**             | Imposter's avatar gets red ring, word table shows   |
| 50-55s | **Result**             | "CAUGHT!" or "ESCAPED!" with confetti/explosion     |
| 55-60s | **End card**           | "Like & follow for more AI battles" CTA             |

### Key Animation Details
- [ ] Speech bubbles: CSS `@keyframes` slide-in + fade, color-coded border per player
- [ ] Clue words: Type-writer effect (letter by letter)
- [ ] Vote flip: CSS 3D transform `rotateY(180deg)` card flip
- [ ] Reveal: Red pulse ring animation on imposter avatar
- [ ] Confetti: Canvas or CSS particle burst on "CAUGHT!"
- [ ] Smooth transitions between phases using `opacity` + `transform`

---

## Phase 4: Audio Cues (optional but helps virality)

- [ ] Add Web Audio API or `<audio>` tags for:
  - Tick sound on each clue reveal
  - Suspense drum roll before reveal
  - Victory / defeat jingle
- [ ] Or just add TikTok music in post — simpler and more on-trend

---

## Phase 5: Auto-Recording (optional)

**File:** `record.py`

- [ ] Use Playwright or Puppeteer to open `index.html` at 1080x1920
- [ ] Start screen recording via CDP `Page.startScreencast` or `ffmpeg`
- [ ] Wait for animation to complete (~60s)
- [ ] Save as `output.mp4`
- [ ] Script: `python record.py` → runs game API → opens browser → records → saves video

---

## Tech Stack Summary

| Layer     | Tech                        |
|-----------|-----------------------------|
| Backend   | Python (Flask or FastAPI)   |
| Frontend  | Vanilla HTML/CSS/JS         |
| Avatars   | PNG or SVG with colored rings |
| Animation | CSS keyframes + JS timers   |
| Recording | Playwright + ffmpeg (optional) |

---

## Implementation Order

1. **`server.py`** — Refactor game logic to return JSON, add Flask endpoint
2. **`web/index.html` + `style.css`** — Static layout at 1080x1920, dark theme, player avatars
3. **`web/app.js`** — Fetch game data, animate scene-by-scene with timers
4. **Polish** — Typewriter effects, card flips, confetti, transitions
5. **`record.py`** — Headless browser recording (stretch goal)

---

## TikTok Optimization Checklist

- [ ] 9:16 vertical (1080x1920)
- [ ] Hook in first 2 seconds (big text, dramatic statement)
- [ ] All text 48px+ (readable on phone)
- [ ] Total duration 45-60 seconds
- [ ] No dead time — every second has movement
- [ ] Clear "who won" payoff at the end
- [ ] End card with CTA ("Follow for more")
- [ ] Leave room for TikTok UI (bottom 15% is covered by description/buttons)
