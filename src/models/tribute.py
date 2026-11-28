class Tribute:
    """Store a tribute's identity, attributes, and current game state."""

    def __init__(self, name, id, gender, age, district, strength, personality):
        """Initialize a tribute with stats and default bloodbath state."""
        self.name = name
        self.id = id
        self.gender = gender
        self.district = district
        self.age = age
        self.strength = strength
        self.personality = personality
        self.alive = True
        self.weapon = None
        self.position = None

    def __str__(self):
        """Return the tribute's attributes and current state as readable text."""
        return (
            f"Tribute Name: {self.name}, "
            f"Alive: {self.alive}, "
            f"Age: {self.age}, "
            f"ID: {self.id}, "
            f"District: {self.district}, "
            f"Strength: {self.strength}, "
            f"Personality: {self.personality}, "
            f"Weapon: {self.weapon}, "
            f"Position: {self.position}"
        )

