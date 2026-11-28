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

    

