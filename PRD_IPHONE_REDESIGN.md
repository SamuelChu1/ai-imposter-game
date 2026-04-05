# PRD: iPhone-Native Web UI Redesign — AI Imposter Game

## Overview

Redesign the web UI for the AI Imposter Game from its current 1080x1920 TikTok-scaled layout to a native iPhone 14/15 Pro (393x852) viewport. The visual direction is inspired by a reference showing player cards in a grid on a pure black background, with model names and versions, and a clean minimal aesthetic.

**DO NOT modify `game.py` or `server.py`.** Only the 4 web files and 3 SVG assets change.

---

## Project Structure

```
ai-imposter-game/
├── game.py              # DO NOT TOUCH — backend game engine
├── server.py            # DO NOT TOUCH — Flask server (POST /api/play + serves web/)
├── web/
│   ├── index.html       # REWRITE — new iPhone-native layout
│   ├── style.css        # REWRITE — pure black, Sora font, iPhone sizing
│   ├── app.js           # UPDATE — selectors, timing, scroll, compact mode
│   └── assets/
│       ├── claude.svg    # REPLACE — new animated abstract brand icon
│       ├── chatgpt.svg   # REPLACE — new animated abstract brand icon
│       └── gemini.svg    # REPLACE — new animated abstract brand icon
└── requirements.txt     # DO NOT TOUCH
```

---

## API Data Contract (unchanged — for reference)

`POST /api/play` returns:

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

There are always 3 rounds, 3 players, 3 clues per round, 3 discussion entries per round.

---

## Design Specifications

### Viewport & Layout
- **Target**: iPhone 14/15 Pro — 393x852 logical pixels
- **No scale transforms** — everything at actual pixel size
- **`max-width: 393px`** centered on desktop, fills screen on mobile
- **`100dvh`** height (with `100vh` fallback) for mobile Safari address bar
- **Safe areas**: Use `env(safe-area-inset-top)` and `env(safe-area-inset-bottom)` with fallbacks

### Colors (CSS variables)
```
--bg:           #000000    (pure black background)
--card-bg:      #111111    (card surfaces)
--card-bg-hover:#1A1A1A    (hover/active states)
--claude:       #A855F7    (purple)
--chatgpt:      #22C55E    (green)
--gemini:       #3B82F6    (blue)
--text:         #FFFFFF    (pure white)
--text-dim:     #666666    (secondary text)
--danger:       #EF4444    (red — imposter, votes)
--success:      #22C55E    (green — caught)
--gold:         #FBBF24    (category label, round labels)
```

### Typography
- **Font**: `Sora` from Google Fonts (weights: 400, 600, 700, 800)
- **Title h1**: 28px, weight 800, gradient text (purple→green→blue)
- **Category label**: 18px, weight 700, gold, uppercase, letter-spacing 3px
- **Player name**: 13px, weight 700, white
- **Player model**: 11px, weight 400, dim gray (#666)
- **Clue words**: 20px, weight 800, letter-spacing 1px
- **Discussion text**: 14px, weight 600, italic, line-height 1.4
- **Round label**: 16px, weight 700, gold, uppercase
- **Vote target**: 18px, weight 800, red
- **Result title**: 36px, weight 800 (biggest text — climactic moment)
- **Phase label**: 11px, weight 700, uppercase, letter-spacing 2px
- **Hook text**: 24px weight 700; "LYING" highlight: 32px weight 800, red glow

### Player Grid
- **3 players in a row**: CSS Grid `grid-template-columns: 1fr 1fr 1fr`, gap 8px
- **Each card**: flex column, centered
- **Card surface**: `aspect-ratio: 1`, `max-width: 110px`, bg `#111`, border-radius 20px
- **Avatar**: 56px SVG icon centered in card
- **Below card**: player name (13px) then model version (11px dim)
- **Per-card glow color** via `--glow-color` CSS variable:
  - `#player-claude .card-surface { --glow-color: var(--claude); }`
  - `#player-chatgpt .card-surface { --glow-color: var(--chatgpt); }`
  - `#player-gemini .card-surface { --glow-color: var(--gemini); }`

### Compact Mode (during rounds)
When rounds begin, player grid shrinks via `.compact` class:
- Card surface: `max-width: 72px`, border-radius 14px
- Avatar: 40px
- Player name: 11px
- Model version: `display: none`
- Transition smoothly via CSS transitions on size properties

### Active Speaker
- `.card-surface.active-speaker`: box-shadow glow using `color-mix(in srgb, var(--glow-color) 50%, transparent)`

### Imposter Reveal
- `.card-surface.imposter-reveal`: red border glow, pulsing animation

---

## Animation Timeline (~44 seconds total)

| Time | Scene | Phase Label | Details |
|------|-------|-------------|---------|
| 0–2.5s | Hook | (empty) | "3 AIs got a secret word..." fade+scale in (1.2s), then "one is LYING" (1.4s) |
| 2.5–4s | Category | CATEGORY REVEAL | Category text fades in with gold color |
| 4–5.5s | Player Intro | MEET THE PLAYERS | 3 cards stagger in (400ms apart), translateY+scale entrance |
| 5.5–6s | Compact transition | — | Player grid adds `.compact` class, cards shrink smoothly |
| 6–10s | Round 1 Clues | ROUND 1 — CLUES | 3 bubbles with typewriter (50ms/char), 1.2s delay between |
| 10–14s | Round 1 Discussion | ROUND 1 — DISCUSSION | 3 discussion bubbles (25ms/char), 1.5s delay, alternating sides |
| 14–17s | Round 2 Clues | ROUND 2 — CLUES | Same, 1.0s delay (faster) |
| 17–20s | Round 2 Discussion | ROUND 2 — DISCUSSION | Same, 1.2s delay |
| 20–23s | Round 3 Clues | ROUND 3 — CLUES | Same as round 2 timing |
| 23–26s | Round 3 Discussion | ROUND 3 — DISCUSSION | Same as round 2 timing |
| 26–30s | Voting | FINAL VOTE | 3 vote cards appear (400ms apart), then flip one-by-one (1s each) |
| 30–32s | Dramatic Pause | THE REVEAL | Spotlight overlay darkens screen |
| 32–37s | Reveal | THE REVEAL | "The imposter was..." text, name, card glows red, word table |
| 37–41s | Result | CAUGHT!/ESCAPED! | Big text + confetti (100 particles) or explosion (60 particles) |
| 41–44s | End Card | (empty, 100%) | "Like & follow for more" + "AI BATTLES" gradient text |

---

## File 1: `web/index.html` — Complete Rewrite

### Requirements
- Viewport: `width=device-width, initial-scale=1, viewport-fit=cover`
- Apple meta tags: `apple-mobile-web-app-capable=yes`, `apple-mobile-web-app-status-bar-style=black-translucent`, `theme-color=#000000`
- Google Fonts: Sora with weights 400, 600, 700, 800
- No emoji icons in the title bar (clean design)

### Structure
```
body
  #game-container
    #safe-top                          (env safe area spacer)
    header#title-bar
      h1 "AI IMPOSTER"
      p#category-label.hidden
    section#player-grid.hidden
      .player-card#player-claude[data-player="Claude"]
        .card-surface
          .avatar-container
            img[src="assets/claude.svg"]
        span.player-name "Claude"
        span.player-model "Sonnet 4"
      .player-card#player-chatgpt[data-player="ChatGPT"]
        .card-surface
          .avatar-container
            img[src="assets/chatgpt.svg"]
        span.player-name "ChatGPT"
        span.player-model "GPT-4o"
      .player-card#player-gemini[data-player="Gemini"]
        .card-surface
          .avatar-container
            img[src="assets/gemini.svg"]
        span.player-name "Gemini"
        span.player-model "2.5 Flash"
    section#stage
      #scene-hook.scene
        p.hook-line.line-1 "3 AIs got a secret word..."
        p.hook-line.line-2 "one is <span.highlight>LYING</span>"
      #scene-clues.scene.hidden
        #clue-container.scroll-area
      #scene-discussion.scene.hidden
        #discussion-container.scroll-area
      #scene-voting.scene.hidden
        h2.scene-title "FINAL VOTE"
        #vote-container
      #scene-reveal.scene.hidden
        #reveal-content
      #scene-result.scene.hidden
        #result-content
      #scene-end.scene.hidden
        p.end-line "Like & follow for more"
        p.end-line.big "AI BATTLES"
      #scene-loading.scene.hidden
        .spinner
        p.loading-text "AIs are playing..."
    footer#phase-bar
      p#phase-label "TAP TO START"
      #progress-track
        #progress-fill
    #safe-bottom                       (env safe area spacer)
  canvas#confetti-canvas
  script[src="app.js"]
```

Key differences from current HTML:
- `#player-row` → `#player-grid` (CSS grid, not flexbox row)
- `.avatar-ring` → `.card-surface` > `.avatar-container` > `img`
- Added `data-player` attributes on each `.player-card`
- Added `.player-model` spans (Sonnet 4, GPT-4o, 2.5 Flash)
- Added `#safe-top` and `#safe-bottom` divs
- Added `.scroll-area` class on clue/discussion containers
- Removed `.title-icon` emoji div
- Title text: "AI IMPOSTER" (not "AI IMPOSTER GAME")

---

## File 2: `web/style.css` — Complete Rewrite

### All CSS sections needed (write from scratch, ~300 lines):

1. **Reset & Variables**: `box-sizing`, `:root` vars (colors, spacing, font, safe areas)
2. **Body**: Sora font, `#000` background, overflow hidden, 100dvh, centered, tap-highlight transparent
3. **#game-container**: max-width 393px, margin auto, flex column, 100% height, overflow hidden, relative
4. **#safe-top / #safe-bottom**: height from `env(safe-area-inset-*)` with fallbacks
5. **#title-bar**: centered, padding 8px 16px 12px
6. **h1**: 28px weight 800, gradient text, letter-spacing 2px
7. **#category-label**: 18px weight 700, gold, uppercase, opacity transition
8. **#player-grid**: CSS grid 3 columns, gap 8px, padding 8px 16px
9. **#player-grid.compact**: shrunk sizes (72px cards, 40px avatars, hide model text)
10. **.player-card**: flex column centered, opacity/transform entrance transition (spring cubic-bezier)
11. **.card-surface**: aspect-ratio 1, max-width 110px, bg #111, border-radius 20px, centered flex
12. **.card-surface.active-speaker**: colored glow box-shadow
13. **.card-surface.imposter-reveal**: red glow + pulse animation
14. **.avatar-container**: 64px square, centered
15. **.avatar-icon**: 56px
16. **.player-name**: 13px weight 700
17. **.player-model**: 11px weight 400, dim
18. **#stage**: flex 1, flex column centered, padding 8px 16px, overflow hidden, min-height 0
19. **.scene**: flex column centered, gap 12px
20. **.hidden**: display none !important
21. **.scroll-area**: overflow-y auto, touch scrolling, hidden scrollbar, max-height 100%
22. **.hook-line**: 24px weight 700, scale entrance, .highlight 32px weight 800 red glow pulse
23. **.speech-bubble**: bg #111, border-radius 16px, padding 12px 14px, 3px left border, translateX entrance
24. **.bubble-header**: flex, gap 8px, margin-bottom 4px
25. **.bubble-dot**: 8px circle
26. **.bubble-name**: 12px weight 700
27. **.bubble-text**: 20px weight 800 (clues), .discussion-text 14px weight 600 italic
28. **.typewriter**: border-right cursor, blink animation. `.bubble-text.typewriter:not(.discussion-text)` gets white-space nowrap
29. **.round-label**: 16px weight 700, gold, uppercase
30. **.scene-title**: 20px weight 800, uppercase, letter-spacing 3px
31. **.vote-card**: perspective 800px, margin-bottom 10px
32. **.vote-card-inner**: min-height 60px, preserve-3d, 0.8s flip transition
33. **.vote-front/.vote-back**: min-height 60px, border-radius 14px, backface hidden, absolute positioned
34. **.vote-front**: bg #111, 2px border colored
35. **.vote-back**: bg #1A1A1A, 2px red border, rotateY 180deg, column layout
36. **.vote-target**: 18px weight 800, red
37. **.vote-label**: 11px, dim
38. **#reveal-content**: centered column, gap 20px
39. **.reveal-text**: 20px weight 700, gold, opacity transition
40. **.word-table**: border-spacing 0 6px, td padding 8px 12px, font-size 14px, bg #111, rounded corners
41. **.word-imposter**: red color + text-shadow
42. **#result-content**: centered column, gap 12px
43. **.result-title**: 36px weight 800, scale entrance (spring cubic-bezier)
44. **.result-caught**: green + glow; **.result-escaped**: red + glow
45. **.result-subtitle**: 16px weight 600, dim, delayed opacity
46. **.end-line**: 18px weight 600, dim, opacity transition. `.big`: 28px weight 800, gradient text
47. **#phase-bar**: padding 8px 16px 4px
48. **#phase-label**: 11px weight 700, uppercase, letter-spacing 2px, dim
49. **#progress-track**: height 3px, bg rgba(255,255,255,0.08), border-radius 2px
50. **#progress-fill**: gradient fill, transition width 0.5s
51. **.spinner**: 32px, 2px border, tri-color, spin animation
52. **.loading-text**: 14px weight 600, dim, pulse animation
53. **#confetti-canvas**: fixed full-screen, pointer-events none, z-index 1000
54. **Keyframes**: pulse, spin, imposterPulse (reduced glow values), slideUp (20px), fadeIn, blink-caret, highlightPulse (scale 1→1.05 + glow)
55. **.spotlight-overlay**: absolute full-size, radial gradient (transparent 80px, black 200px), opacity transition

---

## File 3: `web/app.js` — Targeted Updates

The current app.js is 457 lines. Apply these specific changes:

### 1. DOM reference update (line 21)
```javascript
// OLD: const playerRow = $("#player-row");
// NEW:
const playerGrid = $("#player-grid");
```

### 2. getPlayerCard() — use data attribute (lines 51-54)
```javascript
// OLD:
function getPlayerCard(name) {
  const slug = name.toLowerCase().replace(/\s/g, "");
  return $(`#player-${slug}`);
}
// NEW:
function getPlayerCard(name) {
  return $(`.player-card[data-player="${name}"]`);
}
```

### 3. setActiveSpeaker() — target .card-surface (lines 56-62)
```javascript
// OLD: targets .avatar-ring
// NEW:
function setActiveSpeaker(name) {
  $$(".card-surface").forEach((s) => s.classList.remove("active-speaker"));
  if (name) {
    const card = getPlayerCard(name);
    if (card) card.querySelector(".card-surface").classList.add("active-speaker");
  }
}
```

### 4. Add scrollToBottom utility (after line 73)
```javascript
function scrollToBottom(container) {
  container.scrollTo({ top: container.scrollHeight, behavior: 'smooth' });
}
```

### 5. Hook timing (lines 227-234)
```javascript
await wait(400);     // unchanged
// line1 visible
await wait(1200);    // was 1400
// line2 visible
await wait(1400);    // was 1600
```

### 6. Category timing (line 243)
```javascript
await wait(1800);    // was 2000
```

### 7. Player intro — update ref + timing (lines 247-254)
```javascript
playerGrid.classList.remove("hidden");   // was playerRow
const cards = $$(".player-card");
for (let i = 0; i < cards.length; i++) {
  cards[i].classList.add("visible");
  await wait(400);   // was 500
}
setPhase("MEET THE PLAYERS", Math.round((phase / totalPhases) * 100));
await wait(800);     // was 1000
```

### 8. Add compact mode before rounds loop (after line 255, before the `for` loop)
```javascript
playerGrid.classList.add("compact");
await wait(500);
```

### 9. Round timing (lines 261-262)
```javascript
const clueDelay = r === 0 ? 1200 : 1000;  // was 1500/1200
const discDelay = r === 0 ? 1500 : 1200;   // was 1800/1400
```

### 10. Typewriter speeds (line 276, 297)
```javascript
// Clues: was 60, now 50
await typewriter(bubble.querySelector(".bubble-text"), clueEntry.clue, 50);

// Discussion: was 30, now 25
await typewriter(bubble.querySelector(".bubble-text"), disc.text, 25);
```

### 11. Add scrollToBottom calls after each bubble becomes visible
In the clue loop (after line 275):
```javascript
bubble.classList.add("visible");
scrollToBottom(clueContainer);    // ADD THIS
```

In the discussion loop (after line 296):
```javascript
bubble.classList.add("visible");
scrollToBottom(discContainer);    // ADD THIS
```

### 12. Imposter reveal — target .card-surface (lines 356-358)
```javascript
// OLD: imposterCard.querySelector(".avatar-ring").classList.add("imposter-reveal");
// NEW:
if (imposterCard) {
  imposterCard.querySelector(".card-surface").classList.add("imposter-reveal");
}
```

### 13. Imposter name font size (line 363)
```javascript
// OLD: imposterName.style.fontSize = "80px";
// NEW:
imposterName.style.fontSize = "28px";
```

### 14. Confetti particle count (line 121)
```javascript
// OLD: for (let i = 0; i < 200; i++)
// NEW:
for (let i = 0; i < 100; i++)
```

### 15. Confetti velocity (lines 125-126)
```javascript
// OLD: vx: (Math.random() - 0.5) * 20, vy: (Math.random() - 0.5) * 20 - 8,
// NEW:
vx: (Math.random() - 0.5) * 12,
vy: (Math.random() - 0.5) * 12 - 6,
```

### 16. Confetti particle size (line 128)
```javascript
// OLD: size: Math.random() * 10 + 4,
// NEW:
size: Math.random() * 6 + 3,
```

### 17. Explosion particle count (line 173)
```javascript
// OLD: for (let i = 0; i < 120; i++)
// NEW:
for (let i = 0; i < 60; i++)
```

### 18. Explosion speed (line 175)
```javascript
// OLD: const speed = Math.random() * 12 + 4;
// NEW:
const speed = Math.random() * 8 + 3;
```

### 19. Explosion particle size (line 181)
```javascript
// OLD: size: Math.random() * 8 + 3,
// NEW:
size: Math.random() * 5 + 2,
```

---

## File 4: `web/assets/claude.svg` — Replace

64x64 viewBox, transparent background. Central purple (#A855F7) orb with 4 radiating quarter-circle arcs. Embedded `<style>` with staggered pulse animations on each arc.

Concept: Abstract "neural spark" — a glowing core with energy arcs radiating outward.

```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" fill="none">
  <style>
    .claude-core { animation: cPulse 3s ease-in-out infinite; }
    .claude-ray { animation: cRay 3s ease-in-out infinite; transform-origin: 32px 32px; }
    .claude-ray:nth-child(3) { animation-delay: 0.5s; }
    .claude-ray:nth-child(4) { animation-delay: 1s; }
    .claude-ray:nth-child(5) { animation-delay: 1.5s; }
    @keyframes cPulse { 0%,100%{opacity:.8} 50%{opacity:1} }
    @keyframes cRay { 0%,100%{opacity:.3;transform:scale(1)} 50%{opacity:.7;transform:scale(1.1)} }
  </style>
  <circle class="claude-core" cx="32" cy="32" r="8" fill="#A855F7"/>
  <path class="claude-ray" d="M32 12A20 20 0 0 1 52 32" stroke="#A855F7" stroke-width="2.5" stroke-linecap="round" fill="none"/>
  <path class="claude-ray" d="M52 32A20 20 0 0 1 32 52" stroke="#A855F7" stroke-width="2.5" stroke-linecap="round" fill="none"/>
  <path class="claude-ray" d="M32 52A20 20 0 0 1 12 32" stroke="#A855F7" stroke-width="2.5" stroke-linecap="round" fill="none"/>
  <path class="claude-ray" d="M12 32A20 20 0 0 1 32 12" stroke="#A855F7" stroke-width="2.5" stroke-linecap="round" fill="none"/>
  <circle cx="32" cy="10" r="2" fill="#A855F7" opacity=".5"/>
  <circle cx="54" cy="32" r="1.5" fill="#A855F7" opacity=".4"/>
  <circle cx="32" cy="54" r="2" fill="#A855F7" opacity=".5"/>
  <circle cx="10" cy="32" r="1.5" fill="#A855F7" opacity=".4"/>
</svg>
```

## File 5: `web/assets/chatgpt.svg` — Replace

64x64 viewBox, transparent. Hexagonal network with green (#22C55E) pulsing nodes and fading connection lines. Center node larger.

```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" fill="none">
  <style>
    .gpt-node { animation: gPulse 2.5s ease-in-out infinite; }
    .gpt-node:nth-child(n+3) { animation-delay: .4s; }
    .gpt-node:nth-child(n+5) { animation-delay: .8s; }
    .gpt-link { animation: gLink 2.5s ease-in-out infinite; }
    @keyframes gPulse { 0%,100%{r:3;opacity:.6} 50%{r:4;opacity:1} }
    @keyframes gLink { 0%,100%{opacity:.2} 50%{opacity:.5} }
  </style>
  <circle cx="32" cy="32" r="22" stroke="#22C55E" stroke-width="1.5" fill="none" opacity=".3"/>
  <line class="gpt-link" x1="32" y1="12" x2="50" y2="24" stroke="#22C55E" stroke-width="1.5"/>
  <line class="gpt-link" x1="50" y1="24" x2="50" y2="40" stroke="#22C55E" stroke-width="1.5"/>
  <line class="gpt-link" x1="50" y1="40" x2="32" y2="52" stroke="#22C55E" stroke-width="1.5"/>
  <line class="gpt-link" x1="32" y1="52" x2="14" y2="40" stroke="#22C55E" stroke-width="1.5"/>
  <line class="gpt-link" x1="14" y1="40" x2="14" y2="24" stroke="#22C55E" stroke-width="1.5"/>
  <line class="gpt-link" x1="14" y1="24" x2="32" y2="12" stroke="#22C55E" stroke-width="1.5"/>
  <line class="gpt-link" x1="32" y1="12" x2="32" y2="52" stroke="#22C55E" stroke-width="1" opacity=".2"/>
  <line class="gpt-link" x1="14" y1="24" x2="50" y2="40" stroke="#22C55E" stroke-width="1" opacity=".2"/>
  <line class="gpt-link" x1="50" y1="24" x2="14" y2="40" stroke="#22C55E" stroke-width="1" opacity=".2"/>
  <circle class="gpt-node" cx="32" cy="12" r="3" fill="#22C55E"/>
  <circle class="gpt-node" cx="50" cy="24" r="3" fill="#22C55E"/>
  <circle class="gpt-node" cx="50" cy="40" r="3" fill="#22C55E"/>
  <circle class="gpt-node" cx="32" cy="52" r="3" fill="#22C55E"/>
  <circle class="gpt-node" cx="14" cy="40" r="3" fill="#22C55E"/>
  <circle class="gpt-node" cx="14" cy="24" r="3" fill="#22C55E"/>
  <circle cx="32" cy="32" r="5" fill="#22C55E" opacity=".9"/>
</svg>
```

## File 6: `web/assets/gemini.svg` — Replace

64x64 viewBox, transparent. Twin blue (#3B82F6) orbs with halos connected by arcs. Staggered floating animation.

```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" fill="none">
  <style>
    .gem-1 { animation: gFloat 3s ease-in-out infinite; }
    .gem-2 { animation: gFloat 3s ease-in-out infinite 1.5s; }
    .gem-arc { animation: gArc 3s ease-in-out infinite; }
    @keyframes gFloat { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-2px)} }
    @keyframes gArc { 0%,100%{opacity:.3} 50%{opacity:.6} }
  </style>
  <g class="gem-1">
    <circle cx="22" cy="26" r="7" fill="#3B82F6" opacity=".9"/>
    <circle cx="22" cy="26" r="11" stroke="#3B82F6" stroke-width="1.5" fill="none" opacity=".3"/>
  </g>
  <g class="gem-2">
    <circle cx="42" cy="26" r="7" fill="#3B82F6" opacity=".9"/>
    <circle cx="42" cy="26" r="11" stroke="#3B82F6" stroke-width="1.5" fill="none" opacity=".3"/>
  </g>
  <path class="gem-arc" d="M22 37Q32 48 42 37" stroke="#3B82F6" stroke-width="2" stroke-linecap="round" fill="none"/>
  <path class="gem-arc" d="M18 44Q32 54 46 44" stroke="#3B82F6" stroke-width="1.5" stroke-linecap="round" fill="none" opacity=".2"/>
</svg>
```

---

## Implementation Order

1. **`web/style.css`** — Write complete new stylesheet from scratch
2. **`web/index.html`** — Write new HTML structure from scratch
3. **SVG assets** — Replace all 3 files with the SVGs above
4. **`web/app.js`** — Apply the 19 targeted edits listed above

---

## Verification Checklist

After all changes, test by running the server and opening http://localhost:5000:

```bash
C:\Users\samue\AppData\Local\Programs\Python\Python312\python.exe server.py
```

1. [ ] Page loads with pure black background, Sora font
2. [ ] "TAP TO START" visible at bottom, progress bar is thin 3px gradient
3. [ ] Click/tap starts the game — loading spinner appears
4. [ ] Hook text animates in with scale effect, "LYING" pulses red
5. [ ] Category label appears in gold uppercase
6. [ ] 3 player cards animate into a 3-column grid with names + model versions
7. [ ] Cards show animated SVG icons (pulse/float effects)
8. [ ] Cards shrink smoothly when rounds begin (compact mode)
9. [ ] Clue bubbles appear with typewriter effect, auto-scroll
10. [ ] Active speaker's card surface glows their color
11. [ ] Discussion bubbles alternate left/right sides
12. [ ] Vote cards appear and flip with 3D animation
13. [ ] Spotlight overlay darkens screen during dramatic pause
14. [ ] Imposter's card surface pulses red on reveal
15. [ ] Word comparison table shows with correct colors
16. [ ] "CAUGHT!" (green + confetti) or "ESCAPED!" (red + explosion) appears
17. [ ] End card shows gradient "AI BATTLES" text
18. [ ] Test in Chrome DevTools → iPhone 14 Pro preset (393x852)
19. [ ] All text is readable at native iPhone size (no zoom needed)
20. [ ] No horizontal overflow or layout breaking
