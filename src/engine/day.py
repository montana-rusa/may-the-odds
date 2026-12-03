import json
import random
import re

from rich.console import Console
from rich.markup import escape
from rich.table import Table

from models.arena import Arena

BLOODBATH_MESSAGES_FILE = "data/bloodbath_messages.json"