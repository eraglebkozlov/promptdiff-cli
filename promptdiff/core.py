'''Semantic line diff for prompt revisions.'''
from __future__ import annotations

import difflib
import re
from dataclasses import dataclass
from pathlib import Path

CONSTRAINT_RE = re.compile(
    r'(must|should|shall|never|only|required|require|avoid|ensure|do not|limit|maximum|minimum|at most|at least)',
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Change:
    kind: str
    old_line: int | None
    new_line: int | None
    old_text: str | None
    new_text: str | None
    constraint: bool = False

    def as_dict(self) -> dict[str, object]:
        return {
            'kind': self.kind,
            'old_line': self.old_line,
            'new_line': self.new_line,
            'old_text': self.old_text,
            'new_text': self.new_text,
            'constraint': self.constraint,
        }


@dataclass(frozen=True)
class DiffStats:
    added: int = 0
    removed: int = 0
    modified: int = 0
    unchanged: int = 0

    def as_dict(self) -> dict[str, int]:
        return {
            'added': self.added,
            'removed': self.removed,
            'modified': self.modified,
            'unchanged': self.unchanged,
        }


@dataclass(frozen=True)
class DiffResult:
    changes: tuple[Change, ...]
    removed_constraints: tuple[Change, ...]
    stats: DiffStats

    def as_dict(self) -> dict[str, object]:
        return {
            'changes': [change.as_dict() for change in self.changes],
            'removed_constraints': [change.as_dict() for change in self.removed_constraints],
            'stats': self.stats.as_dict(),
        }


def normalize_line(line: str) -> str:
    return ' '.join(line.split())


def is_constraint(line: str) -> bool:
    return bool(CONSTRAINT_RE.search(line))


def diff_texts(old_text: str, new_text: str) -> DiffResult:
    old_lines = old_text.splitlines()
    new_lines = new_text.splitlines()
    old_norm = [normalize_line(line) for line in old_lines]
    new_norm = [normalize_line(line) for line in new_lines]
    matcher = difflib.SequenceMatcher(a=old_norm, b=new_norm, autojunk=False)
    changes: list[Change] = []
    added = 0
    removed = 0
    modified = 0
    unchanged = 0
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == 'equal':
            unchanged += i2 - i1
            continue
        if tag == 'delete':
            for idx in range(i1, i2):
                text = old_lines[idx]
                changes.append(Change('removed', idx + 1, None, text, None, is_constraint(text)))
                removed += 1
            continue
        if tag == 'insert':
            for idx in range(j1, j2):
                text = new_lines[idx]
                changes.append(Change('added', None, idx + 1, None, text, False))
                added += 1
            continue
        old_count = i2 - i1
        new_count = j2 - j1
        paired = min(old_count, new_count)
        for offset in range(paired):
            old_idx = i1 + offset
            new_idx = j1 + offset
            old_text_line = old_lines[old_idx]
            new_text_line = new_lines[new_idx]
            changes.append(
                Change(
                    'modified',
                    old_idx + 1,
                    new_idx + 1,
                    old_text_line,
                    new_text_line,
                    is_constraint(old_text_line),
                )
            )
            modified += 1
        for idx in range(i1 + paired, i2):
            text = old_lines[idx]
            changes.append(Change('removed', idx + 1, None, text, None, is_constraint(text)))
            removed += 1
        for idx in range(j1 + paired, j2):
            text = new_lines[idx]
            changes.append(Change('added', None, idx + 1, None, text, False))
            added += 1
    removed_constraints = tuple(
        change
        for change in changes
        if change.constraint and change.kind in {'removed', 'modified'}
    )
    stats = DiffStats(added=added, removed=removed, modified=modified, unchanged=unchanged)
    return DiffResult(tuple(changes), removed_constraints, stats)


def diff_files(old_path: Path | str, new_path: Path | str) -> DiffResult:
    old_text = Path(old_path).read_text(encoding='utf-8')
    new_text = Path(new_path).read_text(encoding='utf-8')
    return diff_texts(old_text, new_text)
