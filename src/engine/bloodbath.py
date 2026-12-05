import json
import random
import re

from rich.console import Console
from rich.markup import escape
from rich.table import Table

from models.arena import Arena

BLOODBATH_MESSAGES_FILE = "data/bloodbath_messages.json"
WEAPONS = ["knife", "spear", "sword"]


def _load_bloodbath_messages() -> dict[str, list[str]]:
    '''Load bloodbath messages from the JSON file.'''
    with open(BLOODBATH_MESSAGES_FILE, encoding="utf-8") as file:
        return json.load(file)


def _move_tribute(tribute: dict, position: tuple[int, int], arena: Arena) -> None:
    '''Move a tribute to a new position in the arena.'''
    old_row, old_column = tribute["position"]
    arena.tribute_map[old_row][old_column].remove(tribute)
    tribute["position"] = position
    row, column = position
    arena.tribute_map[row][column].append(tribute)


def _highlight_name(name: str, alive: bool) -> str:
    '''Return the tribute's name styled in green if alive, or red if dead.'''
    color = "green" if alive else "red"
    return f"[{color}]{escape(name)}[/{color}]"


def _capitalize_message(message: str) -> str:
    '''Capitalize the first letter of bloodbath messages, ignoring any leading markup.'''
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
    """Build styled name, pronoun, and verb-form fields for a message template."""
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

    # Determine if the tribute is the player tribute for highlighting purposes
    is_player = tribute is player_tribute
    fields = {
        role: (
            _highlight_name("you", tribute["alive"])
            if is_player
            else _highlight_name(tribute["name"], tribute["alive"])
        ),
    }
    fields.update(
        {f"{role}_{key}": value for key, value in pronouns.items()}
    )
    return fields


def _print_run_message(
    tribute: dict,
    player_tribute: dict,
    run_messages: list[str],
    console: Console,
) -> None:
    '''Print a message indicating that a tribute has run away from the Cornucopia.'''
    fields = _narration_fields(tribute, player_tribute, "tribute")
    message = random.choice(run_messages).format(**fields)
    console.print(_capitalize_message(message))


def _fight(
    first: dict,
    second: dict,
    arena: Arena,
    console: Console,
    player_tribute: dict,
    fight_messages: list[str],
) -> None:
    '''Simulate a fight between two tributes. The tribute with the higher score wins.'''
    first_score = first["strength"] + random.randint(1, 10)
    second_score = second["strength"] + random.randint(1, 10)
    winner, loser = (first, second) if first_score >= second_score else (second, first)

    # Assign a random weapon to the winner and mark the loser as dead
    winner["weapon"] = random.choice(WEAPONS)
    loser["alive"] = False

    # Remove the loser from the arena's tribute map
    row, column = loser["position"]
    arena.tribute_map[row][column].remove(loser)
    fields = _narration_fields(winner, player_tribute, "winner")
    fields.update(_narration_fields(loser, player_tribute, "loser"))
    fields["weapon"] = f"[yellow]{escape(winner['weapon'])}[/yellow]"
    message = random.choice(fight_messages).format(**fields)
    console.print(_capitalize_message(message))


def run_bloodbath(
    tributes: list[dict], player_tribute: dict, arena: Arena, console: Console
) -> None:
    '''Run the bloodbath phase of the game. Tributes gather at the Cornucopia and either fight or run.'''
    messages = _load_bloodbath_messages()
    center = arena.center
    center_row, center_column = center

    # Initialize the tribute map with empty lists and place all tributes at the center
    arena.tribute_map = [[[] for _ in row] for row in arena.tribute_map]
    for tribute in tributes:
        tribute["position"] = center
        tribute["alive"] = True
        arena.tribute_map[center_row][center_column].append(tribute)

    # Prompt the player to choose to run or fight for a weapon
    console.print("The tributes gather at the Cornucopia. Do you run or fight for a weapon?")
    while True:
        action = console.input("[bold]Choose [yellow]run[/yellow] or [yellow]fight[/yellow]: [/bold]").strip().lower()
        if action in ("run", "fight"):
            break
        console.print("Please choose run or fight.")
    console.print("")

    # move the player tribute and process their action
    processed = {id(player_tribute)}
    if action == "run":
        offsets = [(row, column) for row in (-1, 0, 1) for column in (-1, 0, 1) if (row, column) != (0, 0)]
        row_offset, column_offset = random.choice(offsets)
        _move_tribute(
            player_tribute,
            (center_row + row_offset, center_column + column_offset),
            arena,
        )
        _print_run_message(player_tribute, player_tribute, messages["runs"], console)
    else:
        opponents = [tribute for tribute in tributes if tribute is not player_tribute]
        if opponents:
            opponent = random.choice(opponents)
            _fight(
                player_tribute,
                opponent,
                arena,
                console,
                player_tribute,
                messages["fights"],
            )
            processed.add(id(opponent))
        else:
            #TODO: return an error message in this case
            console.print("There is no one to fight, so you leave without a weapon.")

    # Process the remaining tributes in random order
    for tribute in random.sample(tributes, len(tributes)):
        if id(tribute) in processed or not tribute["alive"] or tribute["position"] != center:
            continue
        opponents = [
            other for other in arena.tribute_map[center_row][center_column]
            if other is not tribute and id(other) not in processed
        ]
        # Triggers if the tribute chooses to run or if there are no opponents left to fight
        if random.choice(("run", "fight")) == "run" or not opponents:
            row_offset, column_offset = random.choice(
                [(row, column) for row in (-1, 0, 1) for column in (-1, 0, 1) if (row, column) != (0, 0)]
            )
            _move_tribute(
                tribute,
                (center_row + row_offset, center_column + column_offset),
                arena,
            )
            _print_run_message(tribute, player_tribute, messages["runs"], console)
            processed.add(id(tribute))
            continue
        opponent = random.choice(opponents)
        _fight(
            tribute,
            opponent,
            arena,
            console,
            player_tribute,
            messages["fights"],
        )
        processed.update((id(tribute), id(opponent)))

    # After all tributes have acted, print a summary of deaths and optionally display the arena map
    dead_tributes = [tribute for tribute in tributes if not tribute["alive"]]
    if dead_tributes:
        cannon_count = len(dead_tributes)
        cannon_message = (
            "At the end of the bloodbath, 1 cannon fires."
            if cannon_count == 1
            else f"At the end of the bloodbath, {cannon_count} cannons fire."
        )
        console.print()
        console.print(f"\n[bold red]{cannon_message}[/bold red]")

        table = Table()
        table.add_column("Tribute")
        table.add_column("Gender")
        table.add_column("District")
        for tribute in dead_tributes:
            table.add_row(
                escape(tribute["name"]),
                tribute["gender"],
                f"District {tribute['district']}",
            )
        console.print(table)
    else:
        console.print()
        console.print("[bold red]no cannons[/bold red]")

    show_map = console.input(
        "[bold]Would you like to see the tribute arena map? (Y/N): "
    )
    console.print()
    if show_map.strip().casefold() == "y":
        arena.print_map(console)

    while True:
        answer = console.input("[bold]Type [yellow]Y[/yellow] and press [yellow]Enter[/yellow] to continue: [/bold]")
        if answer.strip().lower() == "y":
            break
    console.print()