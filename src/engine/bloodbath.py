import random

from rich.console import Console

from models.arena import Arena

WEAPONS = ["bow", "knife", "spear", "sword"]


def _move_tribute(tribute: dict, position: tuple[int, int], arena: Arena) -> None:
    old_row, old_column = tribute["position"]
    arena.tribute_map[old_row][old_column].remove(tribute)
    tribute["position"] = position
    row, column = position
    arena.tribute_map[row][column].append(tribute)


def _fight(first: dict, second: dict, arena: Arena, console: Console) -> None:
    first_score = first["strength"] + random.randint(1, 10)
    second_score = second["strength"] + random.randint(1, 10)
    winner, loser = (first, second) if first_score >= second_score else (second, first)

    winner["weapon"] = random.choice(WEAPONS)
    loser["alive"] = False
    row, column = loser["position"]
    arena.tribute_map[row][column].remove(loser)
    console.print(f"[bold yellow]{winner['name']}[/bold yellow] defeats {loser['name']} and claims a {winner['weapon']}.")


def run_bloodbath(
    tributes: list[dict], player_tribute: dict, arena: Arena, console: Console
) -> None:
    center = arena.center
    center_row, center_column = center
    arena.tribute_map = [[[] for _ in row] for row in arena.tribute_map]
    for tribute in tributes:
        tribute["position"] = center
        tribute["alive"] = True
        arena.tribute_map[center_row][center_column].append(tribute)

    console.print("The tributes gather at the Cornucopia. Do you run or fight for a weapon?")
    while True:
        action = console.input("[bold]Choose [yellow]run[/yellow] or [yellow]fight[/yellow]: [/bold]").strip().lower()
        if action in ("run", "fight"):
            break
        console.print("Please choose run or fight.")

    processed = {id(player_tribute)}
    if action == "run":
        offsets = [(row, column) for row in (-1, 0, 1) for column in (-1, 0, 1) if (row, column) != (0, 0)]
        row_offset, column_offset = random.choice(offsets)
        _move_tribute(
            player_tribute,
            (center_row + row_offset, center_column + column_offset),
            arena,
        )
        console.print("You run from the Cornucopia without a weapon.")
    else:
        opponents = [tribute for tribute in tributes if tribute is not player_tribute]
        if opponents:
            opponent = random.choice(opponents)
            _fight(player_tribute, opponent, arena, console)
            processed.add(id(opponent))
        else:
            console.print("There is no one to fight, so you leave without a weapon.")

    for tribute in random.sample(tributes, len(tributes)):
        if id(tribute) in processed or not tribute["alive"] or tribute["position"] != center:
            continue
        opponents = [
            other for other in arena.tribute_map[center_row][center_column]
            if other is not tribute and id(other) not in processed
        ]
        if random.choice(("run", "fight")) == "run" or not opponents:
            row_offset, column_offset = random.choice(
                [(row, column) for row in (-1, 0, 1) for column in (-1, 0, 1) if (row, column) != (0, 0)]
            )
            _move_tribute(
                tribute,
                (center_row + row_offset, center_column + column_offset),
                arena,
            )
            processed.add(id(tribute))
            continue

        opponent = random.choice(opponents)
        _fight(tribute, opponent, arena, console)
        processed.update((id(tribute), id(opponent)))