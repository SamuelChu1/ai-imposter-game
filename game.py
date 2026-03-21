#!/usr/bin/env python3
"""AI Imposter Game - LLMs play the viral TikTok 'Imposter' game against each other."""

import os
import sys
import time
import random

from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.columns import Columns
from rich.align import Align
from rich import box

load_dotenv()

import openai
import anthropic
import google.generativeai as genai

# ── Config ──────────────────────────────────────────────────────────────────

OPENAI_KEY = os.getenv("OPENAI_API_KEY")
ANTHROPIC_KEY = os.getenv("ANTHROPIC_API_KEY")
GEMINI_KEY = os.getenv("GEMINI_API_KEY")

openai_client = openai.OpenAI(api_key=OPENAI_KEY)
anthropic_client = anthropic.Anthropic(api_key=ANTHROPIC_KEY)
genai.configure(api_key=GEMINI_KEY)
gemini_model = genai.GenerativeModel("gemini-2.5-flash")

console = Console()

# ── Word pairs (category, normal_word, imposter_word) ───────────────────────

WORD_PAIRS = [
    ("Food", "pizza", "pasta"),
    ("Food", "sushi", "ramen"),
    ("Animals", "dog", "wolf"),
    ("Animals", "cat", "lion"),
    ("Fruit", "apple", "pear"),
    ("Fruit", "banana", "mango"),
    ("Drinks", "coffee", "tea"),
    ("Drinks", "beer", "wine"),
    ("Sports", "basketball", "volleyball"),
    ("Sports", "soccer", "rugby"),
    ("Vehicles", "car", "truck"),
    ("Instruments", "guitar", "ukulele"),
    ("Weather", "rain", "snow"),
    ("Clothing", "jacket", "hoodie"),
    ("Tech", "laptop", "tablet"),
]

# ── Player definitions ──────────────────────────────────────────────────────

PLAYERS = [
    {"name": "Claude", "color": "magenta", "emoji": "🟣"},
    {"name": "ChatGPT", "color": "green", "emoji": "🟢"},
    {"name": "Gemini", "color": "blue", "emoji": "🔵"},
]

TYPING_SPEED = 0.03  # seconds per character for typing effect


# ── API call functions ──────────────────────────────────────────────────────

def call_claude(system_prompt: str, user_prompt: str) -> str:
    try:
        resp = anthropic_client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=150,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )
        return resp.content[0].text.strip()
    except Exception as e:
        console.print(f"\n  [dim red]⚠ Claude error: {type(e).__name__}[/dim red]")
        return "pass"


def call_chatgpt(system_prompt: str, user_prompt: str) -> str:
    try:
        resp = openai_client.chat.completions.create(
            model="gpt-4o",
            max_tokens=150,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        console.print(f"\n  [dim red]⚠ ChatGPT error: {type(e).__name__}[/dim red]")
        return "pass"


def call_gemini(system_prompt: str, user_prompt: str) -> str:
    try:
        resp = gemini_model.generate_content(
            f"System instructions: {system_prompt}\n\nUser: {user_prompt}"
        )
        return resp.text.strip()
    except Exception as e:
        console.print(f"\n  [dim red]⚠ Gemini error: {type(e).__name__}[/dim red]")
        return "pass"


CALL_FNS = [call_claude, call_chatgpt, call_gemini]


# ── Display helpers ─────────────────────────────────────────────────────────

def type_text(text: str, style: str = ""):
    """Print text with a typing animation."""
    for char in text:
        console.print(char, end="", style=style, highlight=False)
        time.sleep(TYPING_SPEED)
    console.print()


def player_panel(player: dict, content: str, subtitle: str = "") -> Panel:
    return Panel(
        content,
        title=f"{player['emoji']} {player['name']}",
        subtitle=subtitle,
        border_style=player["color"],
        padding=(1, 2),
    )


def dramatic_pause(seconds: float = 1.5):
    time.sleep(seconds)


def countdown(msg: str = "Starting in"):
    for i in [3, 2, 1]:
        console.print(f"  {msg} [bold yellow]{i}[/bold yellow]...", end="\r")
        time.sleep(0.8)
    console.print(" " * 40, end="\r")


# ── Pre-flight check ───────────────────────────────────────────────────────

def preflight_check():
    """Validate all API keys before starting the game."""
    console.print("[bold]🔑 Checking API keys...[/bold]\n")
    all_ok = True

    # Check Anthropic (Claude)
    try:
        anthropic_client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=5,
            messages=[{"role": "user", "content": "Hi"}],
        )
        console.print("  [green]✓[/green] Claude (Anthropic)")
    except Exception as e:
        console.print(f"  [red]✗[/red] Claude (Anthropic) — {type(e).__name__}")
        all_ok = False

    # Check OpenAI (ChatGPT)
    try:
        openai_client.chat.completions.create(
            model="gpt-4o",
            max_tokens=5,
            messages=[{"role": "user", "content": "Hi"}],
        )
        console.print("  [green]✓[/green] ChatGPT (OpenAI)")
    except Exception as e:
        console.print(f"  [red]✗[/red] ChatGPT (OpenAI) — {type(e).__name__}")
        all_ok = False

    # Check Google (Gemini)
    try:
        gemini_model.generate_content("Hi")
        console.print("  [green]✓[/green] Gemini (Google)")
    except Exception as e:
        console.print(f"  [red]✗[/red] Gemini (Google) — {type(e).__name__}")
        all_ok = False

    console.print()
    if not all_ok:
        console.print("[bold yellow]⚠ Some APIs failed. The game will still run, but failing AIs will say \"pass\".[/bold yellow]")
        console.print("[dim]Fix your .env file and try again for the full experience.[/dim]\n")
    else:
        console.print("[bold green]All APIs ready! Let's go.[/bold green]\n")

    return all_ok


# ── Game logic ──────────────────────────────────────────────────────────────

def run_game():
    # ── Pre-flight API check ─────────────────────────────────────────────
    preflight_check()
    dramatic_pause(2)

    # ── Title screen ────────────────────────────────────────────────────
    console.clear()
    title = Text()
    title.append("╔══════════════════════════════════════╗\n", style="bold red")
    title.append("║        ", style="bold red")
    title.append("🕵️  AI IMPOSTER GAME  🕵️", style="bold white")
    title.append("        ║\n", style="bold red")
    title.append("║   ", style="bold red")
    title.append("Claude vs ChatGPT vs Gemini", style="bold yellow")
    title.append("   ║\n", style="bold red")
    title.append("╚══════════════════════════════════════╝", style="bold red")
    console.print(Align.center(title))
    console.print()

    # ── Setup ───────────────────────────────────────────────────────────
    category, word_a, word_b = random.choice(WORD_PAIRS)
    imposter_idx = random.randint(0, 2)

    words = [word_a] * 3
    words[imposter_idx] = word_b

    console.print(
        Align.center(f"[bold cyan]Category: {category}[/bold cyan]")
    )
    console.print(
        Align.center("[dim]One of these AIs has a DIFFERENT word...[/dim]")
    )
    console.print()
    dramatic_pause(2)

    # Show player cards
    panels = []
    for i, p in enumerate(PLAYERS):
        panels.append(
            Panel(
                Align.center("[bold]Ready to play![/bold]"),
                title=f"{p['emoji']} {p['name']}",
                border_style=p["color"],
                width=22,
                padding=(1, 1),
            )
        )
    console.print(Align.center(Columns(panels, padding=1)))
    console.print()

    countdown()

    # ── Game history for context ────────────────────────────────────────
    history = []

    # ── Rounds ──────────────────────────────────────────────────────────
    NUM_ROUNDS = 3
    for round_num in range(1, NUM_ROUNDS + 1):
        console.rule(
            f"[bold yellow]⚡ ROUND {round_num} — CLUE PHASE ⚡[/bold yellow]",
            style="yellow",
        )
        console.print()

        # Shuffle order each round for variety
        order = list(range(3))
        random.shuffle(order)

        round_clues = []

        for idx in order:
            p = PLAYERS[idx]
            word = words[idx]

            system = (
                f"You are {p['name']}, playing a word guessing game called 'Imposter'. "
                f"Your secret word is: \"{word}\". "
                f"Category: {category}. "
                f"Give EXACTLY ONE WORD as a clue that relates to your word. "
                f"If you are the imposter (you have a different word), try to blend in. "
                f"Respond with ONLY one word, nothing else."
            )
            context = "Previous clues this game:\n"
            if history:
                for h in history:
                    context += f"  {h}\n"
            if round_clues:
                context += f"This round so far:\n"
                for rc in round_clues:
                    context += f"  {rc}\n"
            context += "\nGive your one-word clue now."

            console.print(f"  {p['emoji']} [bold {p['color']}]{p['name']}[/] is thinking...", end="")
            clue = CALL_FNS[idx](system, context)
            # Clean to single word
            clue = clue.split()[0].strip('."\'!,') if clue else "..."
            console.print("\r" + " " * 50, end="\r")

            panel = player_panel(p, Align.center(f"[bold]{clue}[/bold]"), subtitle=f"Round {round_num}")
            console.print(panel)
            dramatic_pause(1)

            entry = f"{p['name']}: \"{clue}\""
            round_clues.append(entry)
            history.append(entry)

        console.print()

        # ── Discussion phase ────────────────────────────────────────────
        console.rule(
            f"[bold cyan]💬 ROUND {round_num} — DISCUSSION 💬[/bold cyan]",
            style="cyan",
        )
        console.print()

        random.shuffle(order)
        for idx in order:
            p = PLAYERS[idx]
            word = words[idx]

            other_names = [PLAYERS[j]["name"] for j in range(3) if j != idx]

            system = (
                f"You are {p['name']} playing 'Imposter'. Your secret word is \"{word}\" (category: {category}). "
                f"The other players are {other_names[0]} and {other_names[1]}. "
                f"Based on the clues so far, share your suspicion in ONE short sentence (max 15 words). "
                f"Be strategic — if you're the imposter, deflect suspicion. "
                f"Respond with ONLY your one sentence."
            )
            context = "All clues so far:\n"
            for h in history:
                context += f"  {h}\n"
            context += "\nShare your suspicion now."

            console.print(f"  {p['emoji']} [bold {p['color']}]{p['name']}[/] is thinking...", end="")
            discussion = CALL_FNS[idx](system, context)
            # Trim to one sentence
            discussion = discussion.split(".")[0] + "." if "." in discussion else discussion
            if len(discussion) > 120:
                discussion = discussion[:117] + "..."
            console.print("\r" + " " * 50, end="\r")

            panel = player_panel(p, f"[italic]{discussion}[/italic]", subtitle="💬")
            console.print(panel)
            history.append(f"{p['name']} said: \"{discussion}\"")
            dramatic_pause(1.2)

        console.print()

    # ── Final vote ──────────────────────────────────────────────────────
    console.rule(
        "[bold red]🗳️  FINAL VOTE  🗳️[/bold red]", style="red"
    )
    console.print()
    dramatic_pause(1)

    votes = {}
    for idx in range(3):
        p = PLAYERS[idx]
        word = words[idx]
        other_names = [PLAYERS[j]["name"] for j in range(3) if j != idx]

        system = (
            f"You are {p['name']} playing 'Imposter'. Your word is \"{word}\" (category: {category}). "
            f"The other players are {other_names[0]} and {other_names[1]}. "
            f"Based on ALL the clues and discussion, vote for who you think is the IMPOSTER. "
            f"You MUST vote for one of: {other_names[0]} or {other_names[1]}. "
            f"Respond with ONLY the name, nothing else."
        )
        context = "Complete game history:\n"
        for h in history:
            context += f"  {h}\n"
        context += f"\nVote now. Choose either {other_names[0]} or {other_names[1]}."

        console.print(f"  {p['emoji']} [bold {p['color']}]{p['name']}[/] is voting...", end="")
        vote = CALL_FNS[idx](system, context)
        # Parse the vote
        vote_name = None
        for other in other_names:
            if other.lower() in vote.lower():
                vote_name = other
                break
        if not vote_name:
            vote_name = random.choice(other_names)

        votes[p["name"]] = vote_name
        console.print("\r" + " " * 50, end="\r")

        panel = player_panel(
            p,
            Align.center(f"[bold]I vote for [red]{vote_name}[/red]![/bold]"),
            subtitle="🗳️",
        )
        console.print(panel)
        dramatic_pause(1.5)

    console.print()

    # ── Results ─────────────────────────────────────────────────────────
    console.rule("[bold red]🔍 THE REVEAL 🔍[/bold red]", style="red")
    console.print()
    dramatic_pause(1)

    console.print(Align.center("[bold yellow]The imposter was...[/bold yellow]"))
    dramatic_pause(2)

    imposter = PLAYERS[imposter_idx]
    reveal = Text()
    reveal.append(f"\n{imposter['emoji']} ", style="bold")
    reveal.append(imposter["name"], style=f"bold {imposter['color']}")
    reveal.append(" WAS THE IMPOSTER!", style="bold red")
    console.print(Align.center(reveal))
    console.print()

    # Word reveal table
    table = Table(
        title="🔑 Secret Words",
        box=box.DOUBLE_EDGE,
        border_style="bright_yellow",
        title_style="bold yellow",
    )
    table.add_column("Player", style="bold", justify="center")
    table.add_column("Word", justify="center")
    table.add_column("Role", justify="center")

    for i, p in enumerate(PLAYERS):
        role = "[bold red]IMPOSTER[/bold red]" if i == imposter_idx else "[green]Normal[/green]"
        word_style = "bold red" if i == imposter_idx else "bold green"
        table.add_row(
            f"{p['emoji']} {p['name']}",
            f"[{word_style}]{words[i]}[/{word_style}]",
            role,
        )

    console.print(Align.center(table))
    console.print()

    # Vote results
    vote_counts = {}
    for voter, target in votes.items():
        vote_counts[target] = vote_counts.get(target, 0) + 1

    most_voted = max(vote_counts, key=vote_counts.get)
    correct = most_voted == imposter["name"]

    vote_table = Table(
        title="🗳️ Vote Results",
        box=box.ROUNDED,
        border_style="cyan",
        title_style="bold cyan",
    )
    vote_table.add_column("Voter", style="bold", justify="center")
    vote_table.add_column("Voted For", justify="center")
    vote_table.add_column("Correct?", justify="center")

    for voter, target in votes.items():
        is_correct = target == imposter["name"]
        check = "[bold green]✓[/bold green]" if is_correct else "[bold red]✗[/bold red]"
        vote_table.add_row(voter, target, check)

    console.print(Align.center(vote_table))
    console.print()

    # Final verdict
    if correct:
        verdict = Panel(
            Align.center(
                f"[bold green]🎉 THE AIs FOUND THE IMPOSTER! 🎉[/bold green]\n\n"
                f"[bold]{imposter['name']}[/bold] was voted out with {vote_counts[most_voted]} vote(s)!"
            ),
            border_style="green",
            box=box.DOUBLE,
            padding=(1, 3),
        )
    else:
        verdict = Panel(
            Align.center(
                f"[bold red]😈 THE IMPOSTER WINS! 😈[/bold red]\n\n"
                f"[bold]{imposter['name']}[/bold] fooled everyone!\n"
                f"[dim]{most_voted} was wrongly accused with {vote_counts[most_voted]} vote(s)[/dim]"
            ),
            border_style="red",
            box=box.DOUBLE,
            padding=(1, 3),
        )
    console.print(Align.center(verdict))
    console.print()

    console.print(
        Align.center("[dim]Thanks for watching! Like & follow for more AI battles 🔥[/dim]")
    )
    console.print()


if __name__ == "__main__":
    try:
        run_game()
    except KeyboardInterrupt:
        console.print("\n[dim]Game interrupted.[/dim]")
        sys.exit(0)
