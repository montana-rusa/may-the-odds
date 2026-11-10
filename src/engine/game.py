from rich.console import Console

from models.arena import Arena
from engine.bloodbath import run_bloodbath


class Game:

    def __init__(self) -> None:
        self.arena = Arena()
        self.console = Console()

    def start_game(self, tributes: list[dict], player_tribute: dict) -> None:
         
        self.console.print()
        self.console.rule("[bold red]THE BLOODBATH[/bold red]")
        self.console.print()
        run_bloodbath(tributes, player_tribute, self.arena, self.console)

