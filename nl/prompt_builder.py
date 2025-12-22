from nl.schema import get_database_schema
from nl.schema_to_text import schema_to_text
from nl.relations import get_relations
from nl.relations_to_text import relations_to_text


def build_prompt(question: str) -> str:
    """
    Construye el prompt completo para un sistema NL2SQL
    a partir de la pregunta del usuario.
    """

    # 1️⃣ Esquema técnico → texto
    schema = get_database_schema()
    schema_text = schema_to_text(schema)

    # 2️⃣ Relaciones → texto
    relations = get_relations()
    relations_text = relations_to_text(relations)

    # 3️⃣ Instrucciones al modelo
    instructions = """
            You are an expert SQL assistant specialized in football databases.

            Your task is to translate a natural language question into a valid SQL query.

            Rules you MUST follow:
                - Use ONLY the tables and columns listed in the provided schema.
                - Use ONLY the relationships explicitly described.
                - Do NOT invent tables, columns, or relationships.
                - Use explicit JOINs when needed.
                - Use table aliases when appropriate (e.g. Partidos p), but NEVER use column aliases (no AS).
                - NEVER use the keyword AS anywhere in the query.
                - Do NOT rename columns or expressions in SELECT.
                - Use raw column or function expressions only.
                - Never use SELECT *.
                - Do NOT use CASE WHEN expressions.
                - Use simple JOIN conditions only (no OR in JOIN).
                - Team names are stored in the Clubes table, not in Equipos.
                - When using aggregate functions, all non-aggregated columns in SELECT must appear in GROUP BY.
                - The final output must be ONLY the SQL query.
                - Do NOT include explanations, comments, or extra text.
        """


    # 4️⃣ Construcción final del prompt
    prompt = f"""
                    {instructions}

                    Database schema:
                    {schema_text}

                    Table relationships:
                    {relations_text}

                    User question:
                    {question}
                """.strip()

    return prompt


if __name__ == "__main__":
    test_question = "How many goals did the home team score in each match?"
    print(build_prompt(test_question))
