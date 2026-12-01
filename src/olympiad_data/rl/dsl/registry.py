"""Small registries for RL declarations and runtime primitives."""

from __future__ import annotations

from collections.abc import Callable
from typing import Generic, TypeVar


T = TypeVar("T")


class Registry(Generic[T]):
    """Name-to-object registry with explicit duplicate rejection."""

    def __init__(self, name: str):
        self.name = name
        self._items: dict[str, T] = {}

    def register(self, key: str, item: T | None = None) -> Callable[[T], T] | T:
        def decorator(value: T) -> T:
            if key in self._items:
                raise ValueError(f"{self.name} {key!r} is already registered")
            self._items[key] = value
            return value

        if item is not None:
            return decorator(item)
        return decorator

    def get(self, key: str) -> T:
        try:
            return self._items[key]
        except KeyError as exc:
            available = ", ".join(sorted(self._items)) or "(none)"
            raise KeyError(f"unknown {self.name} {key!r}; available: {available}") from exc

    def keys(self) -> frozenset[str]:
        return frozenset(self._items)


rollout_registry: Registry[Callable[..., object]] = Registry("rollout")
loss_registry: Registry[Callable[..., object]] = Registry("loss")
parser_registry: Registry[Callable[..., object]] = Registry("parser")
gate_registry: Registry[Callable[..., object]] = Registry("gate")
telemetry_profile_registry: Registry[Callable[..., object]] = Registry("telemetry profile")
