import json
import os
from openai import OpenAI

# Initialize client (set OPENAI_API_KEY in your environment)
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# 1. Define the local function (the tool)
def get_product_price(product_key: str) -> str:
    """Look up a product's price and stock status from products.json."""
    with open("products.json", "r", encoding="utf-8") as f:
        products = json.load(f)

    item = products.get(product_key.lower().strip())
    if not item:
        return json.dumps({"error": f"Product '{product_key}' not found."})
    return json.dumps(item)

# 2. Describe the tool schema so the AI knows when and how to call it
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_product_price",
            "description": "Look up the price, currency, and stock status of a product from the local catalog.",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_key": {
                        "type": "string",
                        "description": "The product key to look up, e.g., 'laptop', 'mouse', 'keyboard', or 'monitor'."
                    }
                },
                "required": ["product_key"]
            }
        }
    }
]

def run_agent(user_prompt: str):
    messages = [{"role": "user", "content": user_prompt}]

    # Step 1: Send the prompt + tool definitions to the model
    print(f"User: {user_prompt}\n")
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        tools=tools,
        tool_choice="auto"
    )

    assistant_message = response.choices[0].message
    messages.append(assistant_message)

    # Step 2: Check if the model decided to call a tool
    if assistant_message.tool_calls:
        for tool_call in assistant_message.tool_calls:
            func_name = tool_call.function.name
            func_args = json.loads(tool_call.function.arguments)
            print(f"[Tool Call Requested] {func_name}({func_args})")

            # Step 3: Execute the local Python function
            if func_name == "get_product_price":
                result = get_product_price(**func_args)
                print(f"[Tool Output] {result}\n")

                # Step 4: Send the tool result back to the model
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result
                })

        # Step 5: Model reads the tool output and generates the final answer
        final_response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages
        )
        print(f"AI: {final_response.choices[0].message.content}")
    else:
        print(f"AI: {assistant_message.content}")

if __name__ == "__main__":
    run_agent("How much is the keyboard, and is it in stock?")
