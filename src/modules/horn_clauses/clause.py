from modules.tree.search_tree import Node


class Variable:
    def __init__(self, name: str):
        self.name = name

    def __str__(self):
        return self.name

    def __eq__(self, other: object):
        return isinstance(other, Variable) and self.name == other.name

    def __hash__(self):
        return hash(self.name)


class Substitution:
    def __init__(self, substitutions: dict[Variable, str]):
        self.substitutions = substitutions

    def get(self, variable: Variable) -> str | None:
        return self.substitutions.get(variable)

    def has_fact(self, fact: "Fact") -> bool:
        constants = list(set([arg for arg in fact.args]))
        return all([constant in self.substitutions.values() for constant in constants])

    def merge(self, other: "Substitution", override: bool = False) -> "Substitution":
        for key, value in other.substitutions.items():
            if key not in self.substitutions or override:
                self.substitutions[key] = value
        return self

    def __str__(self):
        content = [f"{key}: {value}" for key, value in self.substitutions.items()]
        content_str = ", ".join(content)
        return f"{ {content_str} }"


class Fact:
    def __init__(self, name: str, args: list[str]):
        self.name = name
        self.args = args

    def __str__(self):
        return f"{self.name}({', '.join(self.args)})"

    def __eq__(self, other: object):
        return (
            isinstance(other, Fact)
            and self.name == other.name
            and self.args == other.args
        )

    def __hash__(self):
        return hash((self.name, tuple(self.args)))


class Pattern:
    def __init__(self, name: str, args: list[str | Variable]):
        self.name = name
        self.args = args

    def has_variables(self) -> bool:
        return any([isinstance(arg, Variable) for arg in self.args])

    def unify(self, pattern: "Fact | Pattern") -> Substitution | None:
        if self.name != pattern.name or len(self.args) != len(pattern.args):
            return None

        substitutions = {}
        for i, arg in enumerate(self.args):
            pattern_arg = arg
            fact_arg = pattern.args[i]

            if (
                isinstance(pattern_arg, Variable)
                and isinstance(fact_arg, str)
                and pattern_arg not in substitutions
            ):
                substitutions[pattern_arg] = fact_arg
            elif (
                isinstance(pattern_arg, str)
                and isinstance(fact_arg, Variable)
                and fact_arg not in substitutions
            ):
                substitutions[fact_arg] = pattern_arg
            elif pattern_arg != fact_arg:
                return None

        return Substitution(substitutions)

    def substitute(self, substitution: Substitution) -> "Pattern | None":
        new_args = []
        for arg in self.args:
            if isinstance(arg, Variable):
                new_value = substitution.get(arg)
                if new_value is None:
                    return None
                new_args.append(new_value)
            else:
                new_args.append(arg)
        return Pattern(self.name, new_args)

    def unify_and_substitute(self, fact: Fact) -> "Pattern | None":
        substitution = self.unify(fact)
        if substitution is None:
            return None
        return self.substitute(substitution)

    def __str__(self):
        return f"{self.name}({', '.join(str(a) for a in self.args)})"


class Rule:
    def __init__(self, head: Pattern, body: list[Pattern]):
        self.head = head
        self.body = body

    def test(self, facts: list[Fact]):
        roots = []
        for parent_fact in facts:
            root = Node(parent_fact, [])
            roots.append(root)
            visited = []
            self._internal_test(root, parent_fact, facts, visited, 0)

        for root in roots:
            print(root)

    def _internal_test(
        self,
        root: Node[Fact],
        parent_fact: Fact,
        facts: list[Fact],
        visited: list[Fact],
        depth: int,
    ):
        if depth >= len(self.body):
            return
        visited.append(parent_fact)
        for child_fact in facts:
            if child_fact in visited:
                continue
            substitution = self.body[depth].unify(child_fact)
            if substitution is None:
                continue
            new_pattern = self.body[depth].substitute(substitution)
            visited.append(child_fact)

            child_node = Node(child_fact, [])
            self._internal_test(child_node, child_fact, facts, visited, depth + 1)
            root.add_child(child_node)

            visited.remove(child_fact)
        visited.remove(parent_fact)

    def match(self, facts: list[Fact]) -> list[Fact]:
        all_possible_subs = [self.body[0].unify(fact) for fact in facts]
        possible_subs = [sub for sub in all_possible_subs if sub]
        inferred = set(facts)

        added = True
        while added:
            for subs in possible_subs:
                valid = True
                for pattern in self.body[1:]:
                    found = False
                    for fact in inferred:
                        derived_pattern = pattern.substitute(subs)
                        if derived_pattern and derived_pattern.unify(fact):
                            found = True
                            break
                    if not found:
                        valid = False
                if valid:
                    derived_pattern = self.head.substitute(subs)
                    if derived_pattern and not derived_pattern.has_variables():
                        new_fact = Fact(
                            derived_pattern.name,
                            [str(a) for a in derived_pattern.args],
                        )
                        if new_fact not in inferred:
                            print(f"New Fact: {new_fact}")
                            inferred.add(new_fact)
                            added = True

        return list(inferred)

    def __str__(self):
        return f"{self.head} :- {', '.join(str(p) for p in self.body)}"
