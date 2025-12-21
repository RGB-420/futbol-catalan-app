import torch
import os

from openai import OpenAI
from dotenv import load_dotenv
from transformers import AutoTokenizer, AutoModelForCausalLM

from nl.prompt_builder import build_prompt
from nl.sql_validator import validate_sql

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

    if not validation["valid"]:
        return {
            "status": "error",
            "errors": validation["errors"],
            "sql": sql
        }

    return {
        "status": "ok",
        "sql": sql
    }

result = process_question("How many matches were played?")
print(result)