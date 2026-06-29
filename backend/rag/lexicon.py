"""
lexicon.py — Query normalisation using the domain lexicon.

Replaces alias terms with canonical terms before retrieval.
Example: "sev1 ack time" → "SEV-1 acknowledge time"
"""

import json
import re
from pathlib import Path
from typing import Optional

from backend import config


class Lexicon:
    """Loads the domain lexicon and normalises query strings."""

    def __init__(self, path: Optional[Path] = None):
        lexicon_path = path or config.LEXICON_PATH
        try:
            with open(lexicon_path, "r", encoding="utf-8") as f:
                raw = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            raw = {}

        # Flatten all alias categories into one mapping: alias → canonical
        self._map: dict[str, str] = {}
        for category_dict in raw.values():
            if isinstance(category_dict, dict):
                for alias, canonical in category_dict.items():
                    self._map[alias.lower()] = canonical

    def normalize(self, query: str) -> str:
        """
        Replace alias terms in the query with their canonical equivalents.

        Replacement is case-insensitive and whole-word only.
        """
        result = query
        # Sort by length (longest first) to avoid partial replacements
        for alias, canonical in sorted(self._map.items(), key=lambda x: -len(x[0])):
            # Use word-boundary regex for whole-word replacement
            pattern = r"(?<!\w)" + re.escape(alias) + r"(?!\w)"
            result = re.sub(pattern, canonical, result, flags=re.IGNORECASE)
        return result


# Singleton instance
_lexicon: Optional[Lexicon] = None


def get_lexicon() -> Lexicon:
    """Return the singleton Lexicon instance (lazy-loaded)."""
    global _lexicon
    if _lexicon is None:
        _lexicon = Lexicon()
    return _lexicon


def normalize_query(query: str) -> str:
    """Convenience function: normalise a query string."""
    return get_lexicon().normalize(query)
