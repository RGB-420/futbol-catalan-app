from huggingface_hub import InferenceClient
from dotenv import load_dotenv
import os

load_dotenv()

HF_TOKEN = os.getenv("HF_TOKEN")
assert HF_TOKEN is not None, "HF_TOKEN not found"

client = InferenceClient(
    model="defog/llama-3-sqlcoder-8b",
    token=HF_TOKEN
)

prompt = "Write a SQL query to count rows in the Partidos table."

response = client.text_generation(
    prompt,
    max_new_tokens=128,
    do_sample=False
)

print(response)
