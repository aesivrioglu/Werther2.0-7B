import json
import requests

from tools.get_weather import get_weather
from tools.rag import search_retrieve_based, ingest_file

URL = "http://localhost:11434/api/chat" # api/chat -> stateless -> It cant remember the old conversation or respond -> Eveytime it rewrite the messages agian and again
MODEL = " hf.co/ErenSivrioglu/qwen-persona-c3-highlr"

tools = [
    {
        "type": "function",          # Type of tool
        "function": {
            "name": "get_weather",
            "description": "Bir şehrin güncel hava durumunu döndürür.",  # When It gonna be calling
            "parameters": {          # json schema -> Which parameters that tools want
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "Şehir adı, örn: Izmir"
                    }
                },
                "required": ["city"]

            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_retrieve_based",
            "description": (
                "Search the local document knowledge base for information needed to "
                "answer the user's question. Use this whenever the user asks about "
                "specific facts, policies, or domain knowledge that may be in the documents."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "What to search for, phrased as a clear query.",
                    }
                },
                "required": ["query"],
            },
        },
    }
]

def get_reply(messages):

    payload = {
        "model": MODEL,        # ZORUNLU — hangi model cevaplayacak
        "messages": messages,  # ZORUNLU — konuşmanın tamamı (hafıza burada)
        "stream": False,       # tek parça JSON dönsün
        "tools":  tools,
    }

    response = requests.post(URL, json=payload).json()
    message = response["message"]


    if message.get("tool_calls"):
        call = message["tool_calls"][0]
        name = call["function"]["name"]
        arglar = call["function"]["arguments"]


        if name == "get_weather":
            res = get_weather(**arglar)
        elif name == "search_retrieve_based":

            res = search_retrieve_based(**arglar)

        messages.append(message)

        #   messages = [
        #       {"role": "user", "content": "İzmir'de hava nasıl?"},
        #       {"role": "assistant", "content": "", "tool_calls": [...]}   # ← yeni
        #       ]

        messages.append({
            "role": "tool",
            "tool_name": name, #get_weather is my tool func
            "content": json.dumps(res) #It always take string
        })

        #   messages = [
        #       {"role": "user", "content": "İzmir'de hava nasıl?"},
        #       {"role": "assistant", "content": "", "tool_calls": [...]},
        #       {"role": "tool", "tool_name": "get_weather",
        #         "content": '{"city": "İzmir", "temp": 28.4, ...}'}      # ← yeni
        #   ]


# After updating the prompt it sends a last promt to the LLM and it receive the response
        payload["messages"] = messages
        response2 = requests.post(URL, json=payload).json()
        message = response2["message"]
    return message["content"]

if __name__ == "__main__":
    ingest_file("./deneme.txt")
    messages = []


    print("Chat is started (Press 'q' for exit)")
    while True:
        user_input = input("\nYou: ")
        if user_input.strip().lower() == "q":
            break

        messages.append({"role": "user", "content": user_input})
        answer = get_reply(messages)

        print(f"Bot: {answer}")
        messages.append({"role": "assistant", "content": answer})


