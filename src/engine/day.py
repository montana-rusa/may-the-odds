import json
import random
import re

from rich.console import Console
from rich.markup import escape
from rich.table import Table

from models.arena import Arena

DAY_MESSAGES_FILE = "data/day_messages.json"
DAYS_MESSAGES_FILE = DAY_MESSAGES_FILE

def _load_day_messages() -> dict[str, list[str]]:
    """Load the day-phase narration templates."""
    with open(DAY_MESSAGES_FILE, encoding="utf-8") as file:
        return json.load(file)


def _move_tribute(tribute: dict, position: tuple[int, int], arena: Arena) -> None:
    """Move a tribute to a new position in the arena."""
    old_row, old_column = tribute["position"]
    arena.tribute_map[old_row][old_column].remove(tribute)
    tribute["position"] = position
    row, column = position
    arena.tribute_map[row][column].append(tribute)


def _highlight_name(name: str, alive: bool) -> str:
    """Return a tribute name styled according to their state."""
    color = "green" if alive else "red"
    return f"[{color}]{escape(name)}[/{color}]"


def _capitalize_message(message: str) -> str:
    """Capitalize the first visible letter of a narration message."""
    return re.sub(
        r"^(\s*(?:\[[^\]]+\]\s*)*)([a-z])",
        lambda match: f"{match.group(1)}{match.group(2).upper()}",
        message,
        count=1,
    )


def _narration_fields(
    tribute: dict,
    player_tribute: dict,
    role: str,
) -> dict[str, str]:
    """Build styled name, pronoun, and verb fields for a message template."""
    if tribute is player_tribute:
        pronouns = {
            "subject": "you",
            "object": "you",
            "possessive": "your",
            "be": "are",
            "verb_s": "",
        }
    elif tribute["gender"] == "male":
        pronouns = {
            "subject": "he",
            "object": "him",
            "possessive": "his",
            "be": "is",
            "verb_s": "s",
        }
    elif tribute["gender"] == "female":
        pronouns = {
            "subject": "she",
            "object": "her",
            "possessive": "her",
            "be": "is",
            "verb_s": "s",
        }
    else:
        raise ValueError(f"Unsupported tribute gender: {tribute['gender']!r}")

    is_player = tribute is player_tribute
    fields = {
        role: (
            _highlight_name("you", tribute["alive"])
            if is_player
            else _highlight_name(tribute["name"], tribute["alive"])
        ),
    }
    fields.update({f"{role}_{key}": value for key, value in pronouns.items()})
    return fields


def _valid_moves(position: tuple[int, int], arena: Arena) -> list[tuple[tuple[int, int], str]]:
    """Return valid adjacent positions and their human-readable directions."""
    row, column = position
    moves = []
    candidates = [
        ((row - 1, column), "north"),
        ((row + 1, column), "south"),
        ((row, column - 1), "west"),
        ((row, column + 1), "east"),
        ((row - 1, column - 1), "northwest"),
        ((row - 1, column + 1), "northeast"),
        ((row + 1, column - 1), "southwest"),
        ((row + 1, column + 1), "southeast"),
    ]
    for destination, direction in candidates:
        destination_row, destination_column = destination
        if (
            0 <= destination_row < len(arena.tribute_map)
            and 0 <= destination_column < len(arena.tribute_map[destination_row])
        ):
            moves.append((destination, direction))
    return moves


def _tributes_on_tile(
    tribute: dict,
    arena: Arena,
    processed: set[int],
) -> list[dict]:
    """Return unprocessed living tributes sharing the tribute's tile."""
    row, column = tribute["position"]
    return [
        other
        for other in arena.tribute_map[row][column]
        if other is not tribute and other["alive"] and id(other) not in processed
    ]


def _print_move_message(
    tribute: dict,
    player_tribute: dict,
    direction: str,
    move_messages: list[str],
    console: Console,
) -> None:
    """Print a narration for a tribute moving through the arena."""
    fields = _narration_fields(tribute, player_tribute, "tribute")
    fields["direction"] = direction
    message = random.choice(move_messages).format(**fields)
    console.print(_capitalize_message(message))


def _fight(
    winner: dict,
    loser: dict,
    arena: Arena,
    console: Console,
    player_tribute: dict,
    messages: dict[str, list[str]],
) -> None:
    """Resolve a fight and remove the defeated tribute from the arena."""
    winner_score = winner["strength"] + random.randint(1, 10)
    loser_score = loser["strength"] + random.randint(1, 10)
    if loser_score > winner_score:
        winner, loser = loser, winner

    loser["alive"] = False
    loser_row, loser_column = loser["position"]
    arena.tribute_map[loser_row][loser_column].remove(loser)

    fields = _narration_fields(winner, player_tribute, "winner")
    fields.update(_narration_fields(loser, player_tribute, "loser"))

    if winner["weapon"]:
        fields["weapon"] = f"[yellow]{escape(winner['weapon'])}[/yellow]"
        fight_messages = messages["fights_with_weapons"]
    else:
        fight_messages = messages["fights_without_weapons"]

    message = random.choice(fight_messages).format(**fields)
    console.print(_capitalize_message(message))


def run_day(
    tributes: list[dict], player_tribute: dict, arena: Arena, console: Console
) -> None:
    """Run a day phase: tributes move or fight, then deaths are summarized."""
    messages = _load_day_messages()

    alive_tributes = [tribute for tribute in tributes if tribute["alive"]]
    if len(alive_tributes) <= 1:
        console.print("[bold yellow]Only one tribute remains alive.[/bold yellow]")
        arena.print_map(console)
        return

    alive_at_start = {id(tribute) for tribute in alive_tributes}

    processed: set[int] = set()
    console.print("The day begins.\n")

    opponents = _tributes_on_tile(player_tribute, arena, processed)
    if opponents and random.choice((True, False)):
        console.print("Before you can move, you spot another tribute!")
        opponent = random.choice(opponents)
        _fight(
            player_tribute,
            opponent,
            arena,
            console,
            player_tribute,
            messages,
        )
        processed.update((id(player_tribute), id(opponent)))
    elif player_tribute["alive"]:
        moves = _valid_moves(player_tribute["position"], arena)
        if moves:
            valid_directions = {direction: position for position, direction in moves}
            directions = ", ".join(valid_directions)
            while True:
                direction = console.input(
                    f"[bold]Seeing no one nearby, you choose a new direction to travel in ({directions}): [/bold]"
                ).strip().lower()
                if direction in valid_directions:
                    break
                console.print(f"Please choose one of: {directions}.")
            console.print()
            _move_tribute(player_tribute, valid_directions[direction], arena)
            _print_move_message(
                player_tribute,
                player_tribute,
                direction,
                messages["moves"],
                console,
            )
            processed.add(id(player_tribute))

    for tribute in random.sample(alive_tributes, len(alive_tributes)):
        if (
            tribute is player_tribute
            or id(tribute) in processed
            or not tribute["alive"]
        ):
            continue

        opponents = _tributes_on_tile(tribute, arena, processed)
        if opponents and random.choice((True, False)):
            opponent = random.choice(opponents)
            _fight(
                tribute,
                opponent,
                arena,
                console,
                player_tribute,
                messages,
            )
            processed.update((id(tribute), id(opponent)))
            continue

        moves = _valid_moves(tribute["position"], arena)
        if moves:
            position, direction = random.choice(moves)
            _move_tribute(tribute, position, arena)
            _print_move_message(
                tribute,
                player_tribute,
                direction,
                messages["moves"],
                console,
            )
            processed.add(id(tribute))

    dead_this_phase = [
        tribute
        for tribute in tributes
        if id(tribute) in alive_at_start and not tribute["alive"]
    ]

    console.print()
    if dead_this_phase:
        cannons = len(
            {
                tribute["id"]
                for tribute in dead_this_phase
                if tribute["alive"] is False
            }
        )
        cannon_message = (
            "At the end of the day, 1 cannon fires."
            if cannons == 1
            else f"At the end of the day, {cannons} cannons fire."
        )
        console.print(f"[bold red]{cannon_message}[/bold red]")

        table = Table()
        table.add_column("Tribute")
        table.add_column("Gender")
        table.add_column("District")
        for tribute in dead_this_phase:
            table.add_row(
                escape(tribute["name"]),
                tribute["gender"],
                f"District {tribute['district']}",
            )
        console.print(table)
    else:
        console.print("[bold red]The day is silent. No cannons fire.[/bold red]")

    show_map = console.input(
        "[bold]Would you like to see the tribute arena map? (Y/N): "
    )
    console.print()
    if show_map.strip().casefold() == "y":
        arena.print_map(console)

    while True:
        proceed = console.input(
            "[bold]Would you like to proceed? (Y/N): [/bold]"
        ).strip().casefold()
        console.print()
        if proceed in ("y", "n"):
            break
        console.print("Please choose Y or N.")