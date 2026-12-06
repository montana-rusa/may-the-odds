"""Coordinate the arena and game phases."""

from rich.console import Console

from models.arena import Arena
from engine.bloodbath import run_bloodbath
from engine.day import run_day
from engine.night import run_night


class Game:
    """Manage shared game state and start the simulation."""

    def __init__(self) -> None:
        """Create the arena and terminal console used by the game."""
        self.arena = Arena()
        self.console = Console()

    def start_game(self, tributes: list[dict], player_tribute: dict) -> None:
        """Begin the game with the given roster and player tribute."""
        self.console.print()
        self.console.rule("[bold red]THE BLOODBATH[/bold red]")
        self.console.print()

        # Run the bloodbath phase of the game
        run_bloodbath(tributes, player_tribute, self.arena, self.console)

        self.console.print()
        self.console.rule("[bold red]DAY 1[/bold red]")
        self.console.print()

        run_day(tributes, player_tribute, self.arena, self.console)

        self.console.print()
        self.console.rule("[bold red]NIGHT 1[/bold red]")
        self.console.print()

        run_night(tributes, player_tribute, self.arena, self.console)

