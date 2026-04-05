#!/usr/bin/env python3
"""AI Imposter Game - LLMs play the viral TikTok 'Imposter' game against each other."""

import os
import sys
import time
import random

from dotenv import load_dotenv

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
        print(f"  ⚠ Claude error: {type(e).__name__}")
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
        print(f"  ⚠ ChatGPT error: {type(e).__name__}")
        return "pass"


def call_gemini(system_prompt: str, user_prompt: str) -> str:
    try:
        resp = gemini_model.generate_content(
            f"System instructions: {system_prompt}\n\nUser: {user_prompt}"
        )
        return resp.text.strip()
    except Exception as e:
        print(f"  ⚠ Gemini error: {type(e).__name__}")
        return "pass"


CALL_FNS = [call_claude, call_chatgpt, call_gemini]

PLAYER_COLORS_HEX = {
    "Claude": "#A855F7",
    "ChatGPT": "#22C55E",
    "Gemini": "#3B82F6",
}


# ── Core game engine (returns structured data) ────────────────────────────

def run_game_engine():
    """Run a full game and return structured JSON-ready data."""
    category, word_a, word_b = random.choice(WORD_PAIRS)
    imposter_idx = random.randint(0, 2)

    words = [word_a] * 3
    words[imposter_idx] = word_b

    players_data = []
    for i, p in enumerate(PLAYERS):
        players_data.append({
            "name": p["name"],
            "color": PLAYER_COLORS_HEX[p["name"]],
            "word": words[i],
            "role": "imposter" if i == imposter_idx else "normal",
        })

    history = []
    rounds = []
    NUM_ROUNDS = 3

    for round_num in range(1, NUM_ROUNDS + 1):
        order = list(range(3))
        random.shuffle(order)
        round_clues = []
        clues_data = []

        # Clue phase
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
                context += "This round so far:\n"
                for rc in round_clues:
                    context += f"  {rc}\n"
            context += "\nGive your one-word clue now."

            clue = CALL_FNS[idx](system, context)
            clue = clue.split()[0].strip('."\'!,') if clue else "..."

            clues_data.append({"player": p["name"], "clue": clue})
            entry = f"{p['name']}: \"{clue}\""
            round_clues.append(entry)
            history.append(entry)

        # Discussion phase
        random.shuffle(order)
        discussion_data = []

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

            discussion = CALL_FNS[idx](system, context)
            discussion = discussion.split(".")[0] + "." if "." in discussion else discussion
            if len(discussion) > 120:
                discussion = discussion[:117] + "..."

            discussion_data.append({"player": p["name"], "text": discussion})
            history.append(f"{p['name']} said: \"{discussion}\"")

        rounds.append({"clues": clues_data, "discussion": discussion_data})

    # Voting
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

        vote = CALL_FNS[idx](system, context)
        vote_name = None
        for other in other_names:
            if other.lower() in vote.lower():
                vote_name = other
                break
        if not vote_name:
            vote_name = random.choice(other_names)

        votes[p["name"]] = vote_name

    # Determine result
    vote_counts = {}
    for voter, target in votes.items():
        vote_counts[target] = vote_counts.get(target, 0) + 1

    most_voted = max(vote_counts, key=vote_counts.get)
    imposter_name = PLAYERS[imposter_idx]["name"]
    caught = most_voted == imposter_name

    return {
        "category": category,
        "players": players_data,
        "rounds": rounds,
        "votes": votes,
        "result": {
            "imposter": imposter_name,
            "most_voted": most_voted,
            "caught": caught,
        },
    }


# ── CLI display (original console game) ───────────────────────────────────

def run_game_cli():
    """Run the game with Rich console output (original behavior)."""
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.text import Text
    from rich.columns import Columns
    from rich.align import Align
    from rich import box

    console = Console()

    def player_panel(player, content, subtitle=""):
        return Panel(
            content,
            title=f"{player['emoji']} {player['name']}",
            subtitle=subtitle,
            border_style=player["color"],
            padding=(1, 2),
        )

    def dramatic_pause(seconds=1.5):
        time.sleep(seconds)

    def countdown(msg="Starting in"):
        for i in [3, 2, 1]:
            console.print(f"  {msg} [bold yellow]{i}[/bold yellow]...", end="\r")
            time.sleep(0.8)
        console.print(" " * 40, end="\r")

    # Title screen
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

    console.print("[bold]Running game via API...[/bold]\n")
    data = run_game_engine()

    console.print(Align.center(f"[bold cyan]Category: {data['category']}[/bold cyan]"))
    console.print(Align.center("[dim]One of these AIs has a DIFFERENT word...[/dim]"))
    console.print()

    panels = []
    for p in PLAYERS:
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

    for round_num, rnd in enumerate(data["rounds"], 1):
        console.rule(f"[bold yellow]⚡ ROUND {round_num} — CLUE PHASE ⚡[/bold yellow]", style="yellow")
        console.print()
        for clue_entry in rnd["clues"]:
            p = next(pl for pl in PLAYERS if pl["name"] == clue_entry["player"])
            panel = player_panel(p, Align.center(f"[bold]{clue_entry['clue']}[/bold]"), subtitle=f"Round {round_num}")
            console.print(panel)
        console.print()

        console.rule(f"[bold cyan]💬 ROUND {round_num} — DISCUSSION 💬[/bold cyan]", style="cyan")
        console.print()
        for disc_entry in rnd["discussion"]:
            p = next(pl for pl in PLAYERS if pl["name"] == disc_entry["player"])
            panel = player_panel(p, f"[italic]{disc_entry['text']}[/italic]", subtitle="💬")
            console.print(panel)
        console.print()

    console.rule("[bold red]🗳️  FINAL VOTE  🗳️[/bold red]", style="red")
    console.print()
    for voter, target in data["votes"].items():
        p = next(pl for pl in PLAYERS if pl["name"] == voter)
        panel = player_panel(p, Align.center(f"[bold]I vote for [red]{target}[/red]![/bold]"), subtitle="🗳️")
        console.print(panel)
    console.print()

    console.rule("[bold red]🔍 THE REVEAL 🔍[/bold red]", style="red")
    console.print()

    imposter_name = data["result"]["imposter"]
    imposter_p = next(pl for pl in PLAYERS if pl["name"] == imposter_name)
    reveal = Text()
    reveal.append(f"\n{imposter_p['emoji']} ", style="bold")
    reveal.append(imposter_p["name"], style=f"bold {imposter_p['color']}")
    reveal.append(" WAS THE IMPOSTER!", style="bold red")
    console.print(Align.center(reveal))
    console.print()

    table = Table(title="🔑 Secret Words", box=box.DOUBLE_EDGE, border_style="bright_yellow", title_style="bold yellow")
    table.add_column("Player", style="bold", justify="center")
    table.add_column("Word", justify="center")
    table.add_column("Role", justify="center")
    for pd in data["players"]:
        role = "[bold red]IMPOSTER[/bold red]" if pd["role"] == "imposter" else "[green]Normal[/green]"
        word_style = "bold red" if pd["role"] == "imposter" else "bold green"
        table.add_row(pd["name"], f"[{word_style}]{pd['word']}[/{word_style}]", role)
    console.print(Align.center(table))
    console.print()

    if data["result"]["caught"]:
        verdict = Panel(
            Align.center(f"[bold green]🎉 THE AIs FOUND THE IMPOSTER! 🎉[/bold green]\n\n[bold]{imposter_name}[/bold] was caught!"),
            border_style="green", box=box.DOUBLE, padding=(1, 3),
        )
    else:
        verdict = Panel(
            Align.center(f"[bold red]😈 THE IMPOSTER WINS! 😈[/bold red]\n\n[bold]{imposter_name}[/bold] fooled everyone!"),
            border_style="red", box=box.DOUBLE, padding=(1, 3),
        )
    console.print(Align.center(verdict))
    console.print()
    console.print(Align.center("[dim]Thanks for watching! Like & follow for more AI battles 🔥[/dim]"))
    console.print()


if __name__ == "__main__":
    try:
        run_game_cli()
    except KeyboardInterrupt:
        print("\nGame interrupted.")
        sys.exit(0)
