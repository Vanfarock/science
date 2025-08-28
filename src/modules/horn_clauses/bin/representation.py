from modules.horn_clauses.clause import Fact, Pattern, Rule, Variable


def main():
    fact = Fact("parent", ["Alice", "Bob"])

    pattern = Pattern("parent", [Variable("X"), "Bob"])

    substitution = pattern.unify(fact)
    assert substitution is not None
    new_pattern = pattern.substitute(substitution)

    print("**Unification and Substitution**")
    print("Fact:")
    print(fact)
    print()
    print("Pattern:")
    print(pattern)
    print()
    print("Substitution:")
    print(substitution)
    print()
    print("New Pattern:")
    print(new_pattern)

    print()
    print()

    facts = [
        Fact("parent", ["Alice", "Bob"]),
        Fact("parent", ["Bob", "Charlie"]),
        Fact("parent", ["Alice", "David"]),
        # Fact("parent", ["David", "John"]),
    ]
    head = Pattern("grandparent", [Variable("X"), Variable("Z")])
    body = [
        Pattern("parent", [Variable("X"), Variable("Y")]),
        Pattern("parent", [Variable("Y"), Variable("Z")]),
    ]
    rule = Rule(head, body)
    # substitutions = rule.match(facts)

    # print("**Rule Matching**")
    # print("Facts:")
    # print(list(map(str, facts)))
    # print()
    # print("Rule:")
    # print(rule)
    # print()
    # print("Match:")
    # print(list(map(str, substitutions)))

    # print(rule.match(facts))

    bla1 = Pattern("likes", ["Murat", Variable("X")])
    bla2 = Pattern("likes", [Variable("Y"), "Pizza"])

    print(bla1.unify(bla2))


if __name__ == "__main__":
    main()
