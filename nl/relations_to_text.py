from nl.relations import get_relations


def relations_to_text(relations: list) -> str:
    """
    Convierte las relaciones entre tablas en texto explicativo
    para ser usado en prompts NL2SQL.
    """

    lines = []
    lines.append("Relationships between tables:")

    for rel in relations:
        from_table = rel["from_table"]
        from_column = rel["from_column"]
        to_table = rel["to_table"]
        to_column = rel["to_column"]
        description = rel.get("description", "")

        sentence = (
            f"Table {from_table} is related to table {to_table} "
            f"through column {from_table}.{from_column}, "
            f"which references {to_table}.{to_column}."
        )

        if description:
            sentence += f" This means that {description}."

        lines.append(f"- {sentence}")

    return "\n".join(lines)


if __name__ == "__main__":
    relations = get_relations()
    print(relations_to_text(relations))
