import torch
import os

from openai import OpenAI
from dotenv import load_dotenv
from transformers import AutoTokenizer, AutoModelForCausalLM

from nl.prompt_builder import build_prompt
from nl.sql_validator import validate_sql
from nl.logger import log_interaction

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def generate_sql_openai(prompt: str) -> str:
    response = client.chat.completions.create(
        model="gpt-4.1-nano",
        messages=[
            {
                "role": "system",
                "content": "You are an expert SQL generator. Output ONLY valid SQL."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0,
        max_tokens=300
    )

    return response.choices[0].message.content.strip()

def process_question(question: str) -> dict:
    # Construir prompt NL2SQL
    prompt = build_prompt(question)

    # Generar SQL con OpenAI
    sql = generate_sql_openai(prompt)

    # Validar SQL
    validation = validate_sql(sql)

    # ❌ Caso error
    if not validation["valid"]:
        log_interaction(
            question=question,
            sql=sql,
            status="error",
            errors=validation["errors"],
            model="gpt-4.1-nano"
        )

        return {
            "status": "error",
            "errors": validation["errors"],
            "sql": sql
        }

    log_interaction(
        question=question,
        sql=sql,
        status="ok",
        errors=[],
        model="gpt-4.1-nano"
    )

    return {
        "status": "ok",
        "sql": sql
    }

questions = [
    "How many matches were played?",
    "How many matches did each team play?",
    "List all matches played in 2023",
    "Total goals scored by home teams",
    "Matches played in Barcelona",
    "Top 5 teams by goals scored",
    "How many matches were refereed by each referee?",
    "Matches played on each field",
    "Goals scored by each team as home team",
    "How many matches ended in a draw?"
]

for i, question in enumerate(questions, start=1):
    print(f"\n[{i}] Question: {question}")

    result = process_question(question)

    print("Status:", result["status"])
    print("SQL:", result["sql"])

    if result["status"] == "error":
        print("Errors:", result["errors"])