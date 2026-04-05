/**
 * AI Imposter Game — Animated Playback Engine
 * Drives the scene-by-scene TikTok-style animation.
 */

const PLAYER_COLORS = {
  Claude: "#A855F7",
  ChatGPT: "#22C55E",
  Gemini: "#3B82F6",
};

let gameData = null;
let started = false;

// ── DOM refs ────────────────────────────────────────────────────────────
const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => document.querySelectorAll(sel);

const container = $("#game-container");
const categoryLabel = $("#category-label");
const playerGrid = $("#player-grid");
const phaseLabel = $("#phase-label");
const progressFill = $("#progress-fill");

const scenes = {
  hook: $("#scene-hook"),
  clues: $("#scene-clues"),
  discussion: $("#scene-discussion"),
  voting: $("#scene-voting"),
  reveal: $("#scene-reveal"),
  result: $("#scene-result"),
  end: $("#scene-end"),
  loading: $("#scene-loading"),
};

// ── Utilities ───────────────────────────────────────────────────────────
function wait(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

function showScene(name) {
  Object.values(scenes).forEach((s) => s.classList.add("hidden"));
  scenes[name].classList.remove("hidden");
}

function setPhase(text, progress) {
  phaseLabel.textContent = text;
  progressFill.style.width = progress + "%";
}

function getPlayerCard(name) {
  return $(`.player-card[data-player="${name}"]`);
}

function setActiveSpeaker(name) {
  $$(".card-surface").forEach((s) => s.classList.remove("active-speaker"));
  if (name) {
    const card = getPlayerCard(name);
    if (card) card.querySelector(".card-surface").classList.add("active-speaker");
  }
}

// ── Typewriter effect ───────────────────────────────────────────────────
async function typewriter(element, text, speed = 40) {
  element.textContent = "";
  element.classList.add("typewriter");
  for (let i = 0; i < text.length; i++) {
    element.textContent += text[i];
    await wait(speed);
  }
  element.classList.remove("typewriter");
}

function scrollToBottom(container) {
  container.scrollTo({ top: container.scrollHeight, behavior: 'smooth' });
}

// ── Create speech bubble ────────────────────────────────────────────────
function createBubble(player, text, isDiscussion = false, fromRight = false) {
  const color = PLAYER_COLORS[player] || "#888";
  const bubble = document.createElement("div");
  bubble.className = `speech-bubble${fromRight ? " from-right" : ""}`;
  bubble.style.setProperty("--bubble-color", color);
  bubble.innerHTML = `
    <div class="bubble-header">
      <div class="bubble-dot"></div>
      <span class="bubble-name">${player}</span>
    </div>
    <div class="bubble-text${isDiscussion ? " discussion-text" : ""}"></div>
  `;
  return bubble;
}

// ── Create vote card ────────────────────────────────────────────────────
function createVoteCard(voter, target) {
  const color = PLAYER_COLORS[voter] || "#888";
  const card = document.createElement("div");
  card.className = "vote-card";
  card.style.setProperty("--bubble-color", color);
  card.innerHTML = `
    <div class="vote-card-inner">
      <div class="vote-front">
        <span class="bubble-name" style="color:${color}">${voter}</span>
      </div>
      <div class="vote-back">
        <span class="vote-label">votes for</span>
        <span class="vote-target">${target}</span>
      </div>
    </div>
  `;
  return card;
}

// ── Confetti ────────────────────────────────────────────────────────────
function launchConfetti() {
  const canvas = $("#confetti-canvas");
  const ctx = canvas.getContext("2d");
  canvas.width = window.innerWidth;
  canvas.height = window.innerHeight;

  const particles = [];
  const colors = ["#A855F7", "#22C55E", "#3B82F6", "#FBBF24", "#EF4444", "#F1F1F1"];

  for (let i = 0; i < 100; i++) {
    particles.push({
      x: canvas.width / 2,
      y: canvas.height / 2,
      vx: (Math.random() - 0.5) * 12,
      vy: (Math.random() - 0.5) * 12 - 6,
      size: Math.random() * 6 + 3,
      color: colors[Math.floor(Math.random() * colors.length)],
      rotation: Math.random() * 360,
      rotSpeed: (Math.random() - 0.5) * 10,
      life: 1,
    });
  }

  function animate() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    let alive = false;

    for (const p of particles) {
      if (p.life <= 0) continue;
      alive = true;

      p.x += p.vx;
      p.y += p.vy;
      p.vy += 0.4; // gravity
      p.rotation += p.rotSpeed;
      p.life -= 0.012;

      ctx.save();
      ctx.translate(p.x, p.y);
      ctx.rotate((p.rotation * Math.PI) / 180);
      ctx.globalAlpha = p.life;
      ctx.fillStyle = p.color;
      ctx.fillRect(-p.size / 2, -p.size / 2, p.size, p.size * 0.6);
      ctx.restore();
    }

    if (alive) requestAnimationFrame(animate);
    else ctx.clearRect(0, 0, canvas.width, canvas.height);
  }

  animate();
}

// ── Explosion effect (for escaped) ──────────────────────────────────────
function launchExplosion() {
  const canvas = $("#confetti-canvas");
  const ctx = canvas.getContext("2d");
  canvas.width = window.innerWidth;
  canvas.height = window.innerHeight;

  const particles = [];
  for (let i = 0; i < 60; i++) {
    const angle = (Math.PI * 2 * i) / 60;
    const speed = Math.random() * 8 + 3;
    particles.push({
      x: canvas.width / 2,
      y: canvas.height / 2,
      vx: Math.cos(angle) * speed,
      vy: Math.sin(angle) * speed,
      size: Math.random() * 5 + 2,
      color: `hsl(${Math.random() * 30}, 100%, ${50 + Math.random() * 20}%)`,
      life: 1,
    });
  }

  function animate() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    let alive = false;

    for (const p of particles) {
      if (p.life <= 0) continue;
      alive = true;

      p.x += p.vx;
      p.y += p.vy;
      p.life -= 0.018;

      ctx.globalAlpha = p.life;
      ctx.fillStyle = p.color;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
      ctx.fill();
    }

    if (alive) requestAnimationFrame(animate);
    else ctx.clearRect(0, 0, canvas.width, canvas.height);
  }

  animate();
}

// ── Main animation sequence ─────────────────────────────────────────────
async function playGame(data) {
  gameData = data;
  const totalPhases = 3 + data.rounds.length * 2 + 3; // hook, category, intro, rounds*2, vote, reveal, result, end
  let phase = 0;

  function advanceProgress() {
    phase++;
    progressFill.style.width = Math.round((phase / totalPhases) * 100) + "%";
  }

  // ── Scene 1: Hook (0-3s) ──────────────────────────────────────────
  showScene("hook");
  setPhase("", 0);
  await wait(400);

  const line1 = $(".hook-line.line-1");
  const line2 = $(".hook-line.line-2");
  line1.classList.add("visible");
  await wait(1200);
  line2.classList.add("visible");
  await wait(1400);
  advanceProgress();

  // ── Scene 2: Category reveal (3-5s) ───────────────────────────────
  scenes.hook.classList.add("hidden");
  categoryLabel.textContent = `Category: ${data.category}`;
  categoryLabel.classList.remove("hidden");
  categoryLabel.classList.add("visible");
  setPhase("CATEGORY REVEAL", Math.round((phase / totalPhases) * 100));
  await wait(1800);
  advanceProgress();

  // ── Scene 3: Player intro (5-7s) ─────────────────────────────────
  playerGrid.classList.remove("hidden");
  const cards = $$(".player-card");
  for (let i = 0; i < cards.length; i++) {
    cards[i].classList.add("visible");
    await wait(400);
  }
  setPhase("MEET THE PLAYERS", Math.round((phase / totalPhases) * 100));
  await wait(800);
  advanceProgress();

  // ── Compact mode ────────────────────────────────────────────────
  playerGrid.classList.add("compact");
  await wait(500);

  // ── Rounds ────────────────────────────────────────────────────────
  for (let r = 0; r < data.rounds.length; r++) {
    const round = data.rounds[r];
    const roundNum = r + 1;
    const clueDelay = r === 0 ? 1200 : 1000; // faster pace in later rounds
    const discDelay = r === 0 ? 1500 : 1200;

    // Clue phase
    showScene("clues");
    const clueContainer = $("#clue-container");
    clueContainer.innerHTML = `<h2 class="round-label">Round ${roundNum} — Clues</h2>`;
    setPhase(`ROUND ${roundNum} — CLUES`, Math.round((phase / totalPhases) * 100));

    for (const clueEntry of round.clues) {
      setActiveSpeaker(clueEntry.player);
      const bubble = createBubble(clueEntry.player, clueEntry.clue);
      clueContainer.appendChild(bubble);
      await wait(100);
      bubble.classList.add("visible");
      scrollToBottom(clueContainer);
      await typewriter(bubble.querySelector(".bubble-text"), clueEntry.clue, 50);
      await wait(clueDelay);
    }
    setActiveSpeaker(null);
    advanceProgress();
    await wait(600);

    // Discussion phase
    showScene("discussion");
    const discContainer = $("#discussion-container");
    discContainer.innerHTML = `<h2 class="round-label">Round ${roundNum} — Discussion</h2>`;
    setPhase(`ROUND ${roundNum} — DISCUSSION`, Math.round((phase / totalPhases) * 100));

    for (let d = 0; d < round.discussion.length; d++) {
      const disc = round.discussion[d];
      setActiveSpeaker(disc.player);
      const fromRight = d % 2 === 1;
      const bubble = createBubble(disc.player, disc.text, true, fromRight);
      discContainer.appendChild(bubble);
      await wait(100);
      bubble.classList.add("visible");
      scrollToBottom(discContainer);
      await typewriter(bubble.querySelector(".bubble-text"), disc.text, 25);
      await wait(discDelay);
    }
    setActiveSpeaker(null);
    advanceProgress();
    await wait(600);
  }

  // ── Voting (38-42s) ───────────────────────────────────────────────
  showScene("voting");
  setPhase("FINAL VOTE", Math.round((phase / totalPhases) * 100));
  const voteContainer = $("#vote-container");
  voteContainer.innerHTML = "";

  const voteEntries = Object.entries(data.votes);
  const voteCards = [];

  for (const [voter, target] of voteEntries) {
    const card = createVoteCard(voter, target);
    voteContainer.appendChild(card);
    voteCards.push(card);
    await wait(400);
  }

  await wait(800);

  // Flip cards one by one
  for (const card of voteCards) {
    card.classList.add("flipped");
    await wait(1000);
  }
  advanceProgress();
  await wait(1000);

  // ── Dramatic pause (42-45s) ───────────────────────────────────────
  const spotlight = document.createElement("div");
  spotlight.className = "spotlight-overlay";
  container.appendChild(spotlight);
  await wait(200);
  spotlight.classList.add("visible");
  setPhase("THE REVEAL", Math.round((phase / totalPhases) * 100));
  await wait(2500);
  spotlight.remove();

  // ── Reveal (45-50s) ───────────────────────────────────────────────
  showScene("reveal");
  const revealContent = $("#reveal-content");

  const revealText = document.createElement("p");
  revealText.className = "reveal-text";
  revealText.textContent = "The imposter was...";
  revealContent.innerHTML = "";
  revealContent.appendChild(revealText);
  await wait(300);
  revealText.classList.add("visible");
  await wait(1500);

  // Imposter avatar pulse
  const imposterCard = getPlayerCard(data.result.imposter);
  if (imposterCard) {
    imposterCard.querySelector(".card-surface").classList.add("imposter-reveal");
  }

  const imposterName = document.createElement("p");
  imposterName.className = "result-title result-escaped";
  imposterName.textContent = data.result.imposter;
  imposterName.style.fontSize = "28px";
  revealContent.appendChild(imposterName);
  await wait(100);
  imposterName.classList.add("visible");
  await wait(1500);

  // Word table
  const table = document.createElement("table");
  table.className = "word-table";
  for (const p of data.players) {
    const row = document.createElement("tr");
    const isImp = p.role === "imposter";
    row.innerHTML = `
      <td style="color:${p.color}">${p.name}</td>
      <td class="${isImp ? "word-imposter" : ""}">${p.word}</td>
      <td class="${isImp ? "word-imposter" : ""}" style="color:${isImp ? "var(--danger)" : "var(--success)"}">${isImp ? "IMPOSTER" : "Normal"}</td>
    `;
    table.appendChild(row);
  }
  revealContent.appendChild(table);
  table.style.animation = "slideUp 0.6s ease forwards";
  advanceProgress();
  await wait(3000);

  // ── Result (50-55s) ───────────────────────────────────────────────
  showScene("result");
  setPhase(data.result.caught ? "CAUGHT!" : "ESCAPED!", Math.round((phase / totalPhases) * 100));
  const resultContent = $("#result-content");
  resultContent.innerHTML = "";

  const resultTitle = document.createElement("p");
  resultTitle.className = `result-title ${data.result.caught ? "result-caught" : "result-escaped"}`;
  resultTitle.textContent = data.result.caught ? "CAUGHT!" : "ESCAPED!";
  resultContent.appendChild(resultTitle);
  await wait(200);
  resultTitle.classList.add("visible");

  if (data.result.caught) {
    launchConfetti();
  } else {
    launchExplosion();
  }

  const resultSub = document.createElement("p");
  resultSub.className = "result-subtitle";
  resultSub.textContent = data.result.caught
    ? `${data.result.imposter} was voted out!`
    : `${data.result.imposter} fooled everyone!`;
  resultContent.appendChild(resultSub);
  await wait(400);
  resultSub.classList.add("visible");
  advanceProgress();
  await wait(4000);

  // ── End card (55-60s) ─────────────────────────────────────────────
  showScene("end");
  setPhase("", 100);
  const endLines = $$(".end-line");
  for (const line of endLines) {
    line.classList.add("visible");
    await wait(800);
  }
  advanceProgress();
}

// ── Start ───────────────────────────────────────────────────────────────
async function startGame() {
  if (started) return;
  started = true;

  phaseLabel.textContent = "LOADING...";
  showScene("loading");

  try {
    const resp = await fetch("/api/play", { method: "POST" });
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    const data = await resp.json();
    await playGame(data);
  } catch (err) {
    phaseLabel.textContent = "ERROR — TAP TO RETRY";
    showScene("hook");
    $(".hook-line.line-1").textContent = "Something went wrong";
    $(".hook-line.line-1").classList.add("visible");
    $(".hook-line.line-2").textContent = err.message;
    $(".hook-line.line-2").classList.add("visible");
    started = false;
  }
}

// Listen for click/tap to start
document.addEventListener("click", startGame, { once: true });
document.addEventListener("keydown", (e) => {
  if (e.key === " " || e.key === "Enter") startGame();
}, { once: true });
