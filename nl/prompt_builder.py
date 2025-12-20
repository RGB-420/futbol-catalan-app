from nl.schema import get_database_schema
from nl.schema_to_text import schema_to_text
from nl.relations import get_relations
from nl.relations_to_text import relations_to_text


def build_nl2sql_prompt(question: str) -> str:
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
                    - Use ONLY the tables and columns provided.
                    - Use ONLY the relationships described.
                    - Do NOT invent tables, columns, or relationships.
                    - Prefer explicit JOINs when needed.
                    - The final output must be ONLY the SQL query.
                    - Do NOT include explanations or comments.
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
    print(build_nl2sql_prompt(test_question))
