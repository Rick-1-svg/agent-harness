import sys

sys.output.reconfigure(encoding"utf-8")

from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:11434/vi",
    api_key="ollama",
    )
MODEL = "llama3.2:3b"