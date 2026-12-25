# First Tool-Using AI: Product Price Lookup

A minimal Python script demonstrating how an LLM calls a local function (`get_product_price`) to read from a local JSON file (`products.json`) and answer user questions with grounded data.

## Setup & Run

1. Install the SDK:
   ```bash
   pip install openai
   ```
2. Set your API key:
   ```bash
   export OPENAI_API_KEY="your-api-key-here"
   ```
3. Run the script:
   ```bash
   python app.py
   ```

## How the Tool-Use Loop Works

An AI model cannot directly read your local files—it can only generate text. The tool-use loop bridges that gap in 5 steps:

1. **User Prompt + Tool Schema:** The script sends the user's question (`"How much is the keyboard, and is it in stock?"`) along with a JSON schema describing `get_product_price` and what argument it expects (`product_key`).
2. **Model Requests a Tool Call:** Instead of guessing the price, the model recognizes it needs external data and responds with a structured `tool_call` requesting `get_product_price(product_key="keyboard")`.
3. **Local Execution:** Our Python script catches that request, runs the real `get_product_price()` function against `products.json`, and gets back `{"name": "Mechanical Keyboard TKL", "price": 119.0, "currency": "EUR", "in_stock": false}`.
4. **Return Tool Output to Model:** The script appends the function's output to the conversation history with `role: "tool"` and the matching `tool_call_id`, then sends the updated conversation back to the model.
5. **Final Grounded Response:** Now that the model has the exact data from the file, it writes a natural-language answer for the user (e.g., *"The Mechanical Keyboard TKL costs €119.00, and it is currently out of stock."*).
