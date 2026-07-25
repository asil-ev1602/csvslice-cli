"""Dataclasses describing a column projection and equality filters."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Predicate:
    """A single equality test against one CSV column."""

    column: str
    value: str

    def matches(self, row: dict[str, str]) -> bool:
        return row.get(self.column) == self.value


@dataclass(frozen=True)
class Projection:
    """Ordered columns to emit; an empty tuple means keep every column."""

    columns: tuple[str, ...] = ()

    def select(self, row: dict[str, str]) -> dict[str, str]:
        if not self.columns:
            return dict(row)
        return {name: row.get(name, "") for name in self.columns}

    def header(self, fallback: list[str]) -> list[str]:
        return list(self.columns) if self.columns else list(fallback)


@dataclass(frozen=True)
class Query:
    """A projection plus the predicates that rows must satisfy."""

    projection: Projection = field(default_factory=Projection)
    predicates: tuple[Predicate, ...] = ()

    def accepts(self, row: dict[str, str]) -> bool:
        return all(predicate.matches(row) for predicate in self.predicates)
