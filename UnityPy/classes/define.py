"""The data class decorator of the generated classes.

attrs compiles an __init__, __repr__, __eq__ and __hash__ for each of about 900 classes when the
package is imported, which takes most of its import time; a program reads objects of a few dozen.
One shared set of methods does the same from the annotations of the class.
"""

from __future__ import annotations

from typing import Any, TypeVar

T = TypeVar("T")

# class -> its field names in order, the same as a set, the defaults of the optional ones
_FIELDS: dict[type, tuple[tuple[str, ...], frozenset[str], dict[str, Any]]] = {}


def _fields(cls: type) -> tuple[tuple[str, ...], frozenset[str], dict[str, Any]]:
    fields = _FIELDS.get(cls)
    if fields is None:
        # A generated class lists all of its fields. Its base is loosely related and may have others.
        owner = next(base for base in cls.__mro__ if base.__dict__.get("__unitypy_class__"))
        names = tuple(owner.__annotations__)
        defaults = {name: owner.__dict__[name] for name in names if name in owner.__dict__}
        fields = _FIELDS[cls] = names, frozenset(names), defaults
    return fields


def _init(self, *args, **kwargs) -> None:
    names, known, defaults = _FIELDS.get(type(self)) or _fields(type(self))
    if args:
        if len(args) > len(names):
            raise TypeError(f"{type(self).__name__} takes {len(names)} fields but {len(args)} were given")
        for name, value in zip(names, args):
            if name in kwargs:
                raise TypeError(f"{type(self).__name__} got multiple values for field '{name}'")
            kwargs[name] = value
    if not known.issuperset(kwargs):
        raise TypeError(f"{type(self).__name__} got unexpected fields: {', '.join(sorted(kwargs.keys() - known))}")
    if len(kwargs) != len(names):
        missing = known - kwargs.keys() - defaults.keys()
        if missing:
            raise TypeError(f"{type(self).__name__} is missing fields: {', '.join(sorted(missing))}")
        kwargs = {**defaults, **kwargs}
    self.__dict__ = kwargs


def _values(self) -> tuple[Any, ...]:
    return tuple(getattr(self, name) for name in _fields(type(self))[0])


def _repr(self) -> str:
    fields = ", ".join(f"{name}={getattr(self, name)!r}" for name in _fields(type(self))[0])
    return f"{type(self).__name__}({fields})"


def _eq(self, other: object) -> bool:
    if type(other) is not type(self):
        return NotImplemented
    return _values(self) == _values(other)


def _hash(self) -> int:
    return hash((type(self), _values(self)))


def unitypy_define(cls: T) -> T:
    cls.__unitypy_class__ = True  # type: ignore
    cls.__init__ = _init  # type: ignore
    cls.__repr__ = _repr  # type: ignore
    cls.__eq__ = _eq  # type: ignore
    cls.__hash__ = _hash  # type: ignore
    return cls


__all__ = ["unitypy_define"]
