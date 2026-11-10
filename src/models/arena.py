class Arena:
    def __init__(self) -> None:
        self.tribute_map = [[[], [], [], [], []] for _ in range(5)]
        self.center = (len(self.tribute_map) // 2, len(self.tribute_map[0]) // 2)

    @property
    def tribute_map(self) -> list[list]:
        return self._tribute_map

    @tribute_map.setter
    def tribute_map(self, value: list[list]) -> None:
        self._tribute_map = value

    

