from dataclasses import dataclass
from typing import List, Tuple

@dataclass
class Token:
    type: str
    value: str
    start: Tuple[int, int]  # (line, col)
    end: Tuple[int, int]

BRACKETS = {
    '(': ')',
    '[': ']',
    '{': '}',
}

REV_BRACKETS = {v: k for k, v in BRACKETS.items()}

HEADER_KEYWORDS = {
    'def','if','elif','else','for','while','try','except','finally','class','with'
}
