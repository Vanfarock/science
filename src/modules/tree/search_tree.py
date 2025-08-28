from typing import TypeVar

T = TypeVar("T")


class Node[T]:
    def __init__(self, value: T, children: list["Node[T]"]) -> None:
        self.value = value
        self.children = children

    def add_child(self, child: "Node[T]") -> None:
        self.children.append(child)

    def get_children(self) -> "list[Node[T]]":
        return self.children

    def is_leave(self) -> bool:
        return len(self.get_children()) == 0

    def get_leaves(self) -> "list[Node[T]]":
        if self.is_leave():
            return [self]

        children_leaves = []
        for child in self.get_children():
            children_leaves.extend(child.get_leaves())
        return children_leaves

    def __str__(self) -> str:
        return f"Node({self.value} -> {list(map(str, self.get_children()))})"


class SearchTree[T]:
    def __init__(self, root: Node[T]) -> None:
        self.root = root

    def get_leaves(self) -> list[Node[T]]:
        return self.root.get_leaves()

    def __str__(self) -> str:
        return f"SearchTree({self.root})"
