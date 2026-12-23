from typing import TypeVar

Td = TypeVar("T", bound=int)


def hello(v: Td):
    print(type(v))


hello(1)
print(type(Td))
