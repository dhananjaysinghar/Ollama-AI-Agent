# import json
# import os
# import urllib.request
#
# from dotenv import load_dotenv
#
# load_dotenv()
#
# API_KEY = os.getenv("OPENCODE_ZEN_API_KEY")
# BASE_URL = os.getenv("LLM_BASE_URL", "https://opencode.ai/zen/v1")
# MODEL = os.getenv("LLM_MODEL", "deepseek-v4-flash-free")
#
#
# def chat(messages: list[dict[str, str]], model: str = MODEL, temperature: float = 0.7) -> str:
#     body = json.dumps(
#         {"model": model, "messages": messages, "temperature": temperature}
#     ).encode()
#     req = urllib.request.Request(
#         f"{BASE_URL}/chat/completions",
#         data=body,
#         headers={
#             "Content-Type": "application/json",
#             "Authorization": f"Bearer {API_KEY}",
#             "User-Agent": "llm-agent/1.0",
#         },
#     )
#     with urllib.request.urlopen(req) as resp:
#         data = json.loads(resp.read())
#     return data["choices"][0]["message"]["content"]


import json
import urllib.request

BASE_URL = "http://localhost:11434"
MODEL = "llama3.2:latest"  # Change to your installed model >> ollama list


def chat(messages: list[dict[str, str]], model: str = MODEL, temperature: float = 0.7) -> str:
    body = json.dumps(
        {
            "model": model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
            },
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        f"{BASE_URL}/api/chat",
        data=body,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "llm-agent/1.0",
        },
    )

    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read())

    return data["message"]["content"]