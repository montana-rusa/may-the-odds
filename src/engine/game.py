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

        day = 1

        while player_tribute["alive"] and sum(
            tribute["alive"] for tribute in tributes
        ) > 1:

            # Run the day phase of the game
            self.console.print()
            self.console.rule(f"[bold red]DAY {day}[/bold red]")
            self.console.print()
            run_day(tributes, player_tribute, self.arena, self.console)

            # End the game before the night phase if the player tribute is dead or only one tribute remains alive
            if not player_tribute["alive"] or sum(
                tribute["alive"] for tribute in tributes
            ) <= 1:
                break

            # Run the night phase of the game
            self.console.print()
            self.console.rule(f"[bold red]NIGHT {day}[/bold red]")
            self.console.print()
            run_night(tributes, player_tribute, self.arena, self.console)

            # Increment the day counter for the next iteration
            day += 1

        self.console.print()
        self.console.rule(f"[bold red]GAME OVER[/bold red]")
        self.console.print()

        

