"""Load the settings file that holds dates, work shifts, school terms and locations.

These details describe someone's routine, so they live in a config file instead
of the code. The real one (config/personal.json) is private and ignored by Git.
config/example.json is a made-up version with the same structure.
"""
import json
from pathlib import Path


def load_config(path):
    """Return the settings as a dictionary."""
    return json.loads(Path(path).read_text(encoding="utf-8"))
