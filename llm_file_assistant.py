import json
from openai import OpenAI
import fs_tools

client = OpenAI(api_key="your-key")


tools = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read a resume file and extract text content.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {"type": "string"}
                },
                "required": ["filepath"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List files in a directory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {"type": "string"},
                    "extension": {"type": "string"}
                },
                "required": ["directory"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write content to a file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {"type": "string"},
                    "content": {"type": "string"}
                },
                "required": ["filepath", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_in_file",
            "description": "Search for a keyword inside a file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {"type": "string"},
                    "keyword": {"type": "string"}
                },
                "required": ["filepath", "keyword"]
            }
        }
    }
]


def handle_query(user_query: str):
    messages = [
        {
            "role": "system",
            "content": (
                "You are a file assistant. "
                "You MUST use the provided tools for any file-related task. "
                "Never make up file names."
            )
        },
        {"role": "user", "content": user_query}
    ]

    while True:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )

        message = response.choices[0].message

        # If the model wants to call a tool
        if message.tool_calls:
            messages.append(message)

            for tool_call in message.tool_calls:
                function_name = tool_call.function.name
                arguments = json.loads(tool_call.function.arguments)

                print(f"\n[Calling fs_tools.{function_name}]")
                print(f"[Arguments]: {arguments}")

                result = getattr(fs_tools, function_name)(**arguments)

                print(f"[Tool result]: {result}\n")

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result)
                })

            # Continue loop so model can call next tool
            continue

        # If no more tool calls, final answer
        return message.content


if __name__ == "__main__":
    while True:
        query = input(">> ")
        print(handle_query(query))