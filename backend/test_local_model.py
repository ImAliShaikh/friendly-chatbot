import ollama

def call_local_model(message: str) -> str:
    response = ollama.chat(
        model="qwen2.5:1.5b",
        messages=[
            {"role": "system", "content": "You are a friendly, casual companion chatting with someone in their 20s."},
            {"role": "user", "content": message}
        ]
    )
    return response["message"]["content"]

if __name__ == "__main__":
    reply = call_local_model("Heyyy what's up? How was your day?")
    print(reply)