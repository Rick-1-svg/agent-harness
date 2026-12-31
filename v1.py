import sys

sys.stdout.reconfigure(encoding="utf-8")

import json
from pathlib import Path # a modern Python tool for handling file and folder paths cleanly across Windows and Linux without worrying about backslashes (\) vs. forward slashes (/).
from openai import OpenAI

client = OpenAI(base_url="http://localhost:11434/v1", api_key = "ollama")
MODEL = "llama3.2:3b"

WORKSPASE = Path (__file__).parent / "workspace" # __file__ path to current Python script

def list_file() -> str:
    """List the files in assistant's workspace folder."""
    return "\n".join(p.name for p in WORKSPASE.iterdir()) or "(Empty)" # WORKSPASE.iterdir() loops through every item inside the workspace folder. 

def read_file(filename: str) -> str:
    """Read a file from Workspace folder."""
    path = WORKSPASE / filename
    if not path.is_file():
        return f"error: no file named {filename}"
    return path.read_text(encoding="utf-8")

TOOLS = {"list_file": list_file, "read_file": read_file}  # Map the tools

# ------- What the model sees: a JSON description of each tool ------------

TOOL_SCHEMAS = [ # Python list holding one dictionary per tool, will pass this list into client.chat.completions.create(..., tools=TOOL_SCHEMAS).
    {
        "type": "function",
        "function": {      # metadata
            "name":"list_file",
            "description": "List the files in the user's workspace folder.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name":"read_file",
            "description": "Read one files from the user's workspace folder.",
            "parameters": {
                "type": "object", 
                "properties": {"filename": {"type":"string"}},
                "requried": ["filename"],
            },
        },
    },
]

def chat(user_message: str) -> str:
    messages = [
        {
            "role" : "system",
            "content" : "You are a helpful coding and technical assistant.", # system role and persona
        },
        {
            "role": "user",
            "content" : user_message,
        },
    ]

    response = client.chat.completions.create(
        model = MODEL, messages=messages, tools = TOOL_SCHEMAS
    )
    message = response.choices[0].message

    # The model didn't want a tool - just answer.
    if not message.tool_calls:
        return message.content or ""

    # Run the tool it asked for and give it the result... ONCE.
    messages.append(message)
    for call in message.tool_calls:   # loop
        args = json.loads(call.function.arguments or "{}")
        print(f" [tool] {call.function.name}({args})")  # Print the called tool names
        result = TOOLS[call.function.name](**args)
        messages.append(
            {"role": "tool", "tool_call_id": call.id, "content": result}
        )
    final = client.chat.completions.create(model=MODEL, messages=messages)
    return final.choices[0].message.content or ""

if __name__ == "__main__":
    print(f"v0 assistance ({MODEL}) - ctrl+ c to quit")
    try:
        while True:
            question = input("\nYou> ")
            print("\nAssistant> ", chat(question))
    except (EOFError, KeyboardInterrupt) :
        print("\nBye!!!")