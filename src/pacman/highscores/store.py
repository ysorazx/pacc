"""Persistent top-10 highscores storage (pure Python, no pygame).

Scores are stored as a JSON list of ``{"name": str, "score": int}``
objects, sorted from highest to lowest score, capped at 10 entries.
"""

from dataclasses import dataclass
import json
import os
from pathlib import Path

MAX_ENTRIES = 10
MAX_NAME_LENGTH = 10
DEFAULT_NAME = "PLAYER"


@dataclass(frozen=True)
class ScoreEntry:
    """One highscore row.

    Attributes:
        name: Player name (1 to 10 ASCII alphanumeric/space characters).
        score: Non-negative integer score.
    """

    name: str
    score: int


def is_valid_name(name: str) -> bool:
    """Return True if ``name`` respects the subject's name rules.

    A valid name is non-empty (not only spaces), at most 10 characters
    long, and contains only ASCII letters, digits and spaces.

    Args:
        name: Candidate player name.

    Returns:
        True if valid, False otherwise.
    """
    if not name or not name.strip() or len(name) > MAX_NAME_LENGTH:
        return False
    return all(ch.isascii() and (ch.isalnum() or ch == " ") for ch in name)


def sanitize_name(raw: str) -> str:
    """Clean raw player input into a valid highscore name.

    Invalid characters are dropped, outer spaces are stripped, the
    length is capped at 10, and an empty result becomes ``"PLAYER"``.

    Args:
        raw: Raw text typed by the player.

    Returns:
        A valid name ready to be stored.
    """
    cleaned = "".join(ch for ch in raw if ch.isascii() and (ch.isalnum() or ch == " "))
    cleaned = cleaned.strip()[:MAX_NAME_LENGTH]
    return cleaned if cleaned else DEFAULT_NAME


class HighscoreStore:
    """Load, update and atomically save the top-10 highscores.

    Attributes:
        path: Path to the JSON highscore file.
        entries: Current top-10 entries, sorted by score descending.
    """

    def __init__(self, path: Path) -> None:
        """Create a store bound to ``path`` and load existing scores.

        Args:
            path: File path for reading and writing highscores.
        """
        self.path: Path = path
        self.entries: list[ScoreEntry] = []
        self.load()

    def load(self) -> list[ScoreEntry]:
        """Read highscores from disk, tolerating missing or bad data.

        Returns:
            The loaded list of valid top-10 entries.
        """
        self.entries = []
        try:
            with self.path.open("r", encoding="utf-8") as handle:
                raw = json.load(handle)
        except FileNotFoundError:
            return self.entries
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            print(f"Warning: could not load highscores ({exc})")
            return self.entries

        parsed = self._parse_raw(raw)
        parsed.sort(key=lambda entry: entry.score, reverse=True)
        self.entries = parsed[:MAX_ENTRIES]
        return self.entries

    def _parse_raw(self, raw: object) -> list[ScoreEntry]:
        """Extract valid ScoreEntry items from decoded JSON data.

        Accepts the list-of-objects format and also tolerates the legacy
        ``{name: score}`` dict format. Bad entries are skipped one by
        one with a warning instead of wiping the whole file.

        Args:
            raw: Decoded JSON object.

        Returns:
            All valid entries found (unsorted, uncapped).
        """
        items: list[tuple[object, object]] = []
        if isinstance(raw, list):
            for entry in raw:
                if isinstance(entry, dict):
                    items.append((entry.get("name"), entry.get("score")))
                else:
                    print("Warning: skipping malformed highscore entry")
        elif isinstance(raw, dict):
            for name, score in raw.items():
                items.append((name, score))
        else:
            print("Warning: invalid highscores format, starting empty")
            return []

        result: list[ScoreEntry] = []
        for name, score in items:
            # Reject bools explicitly because isinstance(True, int) is True.
            if (
                isinstance(name, str)
                and is_valid_name(name)
                and isinstance(score, int)
                and not isinstance(score, bool)
                and score >= 0
            ):
                result.append(ScoreEntry(name=name, score=score))
            else:
                print("Warning: skipping invalid highscore " f"({name!r}: {score!r})")
        return result

    def qualifies(self, score: int) -> bool:
        """Return True if ``score`` enters the top 10.

        Args:
            score: Candidate non-negative integer score.

        Returns:
            True if fewer than 10 scores exist or ``score`` beats the
            10th score.
        """
        if score < 0:
            return False
        if len(self.entries) < MAX_ENTRIES:
            return True
        return score > self.entries[-1].score

    def add(self, name: str, score: int) -> bool:
        """Insert a score if it qualifies, trim to 10, and save.

        Args:
            name: Player name (sanitized automatically).
            score: Non-negative integer score.

        Returns:
            True if the score entered the top 10, False otherwise.
        """
        if not self.qualifies(score):
            return False
        entry = ScoreEntry(name=sanitize_name(name), score=score)
        self.entries.append(entry)
        self.entries.sort(key=lambda item: item.score, reverse=True)
        self.entries = self.entries[:MAX_ENTRIES]
        self.save()
        return True

    def save(self) -> bool:
        """Write the top-10 table atomically to disk.

        Writes to a temporary sibling file first and replaces the target
        with ``os.replace`` so a crash mid-write cannot corrupt scores.

        Returns:
            True if the file was saved, False on any I/O error.
        """
        payload = [{"name": entry.name, "score": entry.score} for entry in self.entries]
        tmp_path = self.path.with_suffix(self.path.suffix + ".tmp")
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with tmp_path.open("w", encoding="utf-8") as handle:
                json.dump(payload, handle, indent=2)
                handle.write("\n")
            os.replace(tmp_path, self.path)
            return True
        except OSError as exc:
            print(f"Warning: could not save highscores ({exc})")
            return False
