from rich.console import Console
from rich.markup import escape
from rich.table import Table


class Arena:
    """Represent the grid where tributes move during a game."""

    def __init__(self) -> None:
        """Create a 5-by-5 grid and record its center as a row-column pair."""
        self.tribute_map = [[[], [], [], [], []] for _ in range(5)]
        self.center = (len(self.tribute_map) // 2, len(self.tribute_map[0]) // 2)

    @property
    def tribute_map(self) -> list[list]:
        """Return the arena grid, grouped by row and column."""
        return self._tribute_map

    @tribute_map.setter
    def tribute_map(self, value: list[list]) -> None:
        self._tribute_map = value

    def print_map(self, console: Console) -> None:
        """Print the arena grid with the names of its current occupants."""
        table = Table(title="Tribute Arena Map", show_lines=True)
        table.add_column("Row", style="bold cyan", justify="center")

        column_count = max((len(row) for row in self.tribute_map), default=0)
        for column_number in range(1, column_count + 1):
            table.add_column(str(column_number), justify="center")

        for row_number, row in enumerate(self.tribute_map, start=1):
            cells = [
                "\n".join(escape(tribute["name"]) for tribute in cell) or "-"
                for cell in row
            ]
            cells.extend([""] * (column_count - len(cells)))
            table.add_row(str(row_number), *cells)

        console.print(table)

