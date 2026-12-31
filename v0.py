import sys # imports Python's built-in system module.

sys.stdout.reconfigure(encoding="utf-8") # prevents emoji/unicode crashes in Windows terminal.

from openai import OpenAI

# Connect the OpenAI SDK to your local Ollama server.
client = OpenAI(
    base_url="http://localhost:11434/v1", #ollama api end point
    api_key="ollama",
    )
MODEL = "llama3.2:3b"     # set ollama model, use 'ollama list' to see the avaialbe models

def chat(user_message: str) -> str:     # take user input as a string and answer is in string.
    response = client.chat.completions.create(  # sends the request to local Ollama server and waits for the model to generate a reply.
        model = MODEL,
        messages = [
            {
                "role" : "system",
                "content" : "You are a helpful coding and technical assistant.", # system role and persona
            },
            {
                "role": "user",
                "content" : user_message,
            },
        ],
    )
    return response.choices[0].message.content or "" # We just want the text massage not any tool call, tokens etc.

if __name__ == "__main__":
    print(f"v0 assistance ({MODEL}) - ctrl+ c to quit")
    try:
        while True:
            question = input("\nYou> ")
            print("\nAssistant: ", chat(question))
    except (EOFError, KeyboardInterrupt) :
        print("\nBye!!!")