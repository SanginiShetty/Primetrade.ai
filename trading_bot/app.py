import os
from pprint import pformat

from flask import Flask, jsonify, request

from bot.client import get_client
from bot.logging_config import setup_logger
from bot.orders import place_order
from bot.validators import (
    normalize_symbol,
    validate_order_inputs,
    validate_order_type,
    validate_side,
)


app = Flask(__name__)
setup_logger()


HTML_PAGE = """
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Binance Futures Testnet Bot</title>
    <style>
      :root {
        --bg: #f2f6f7;
        --panel: #ffffff;
        --text: #0f172a;
        --muted: #475569;
        --brand: #0f766e;
        --brand-hover: #115e59;
        --danger: #b91c1c;
      }

      * { box-sizing: border-box; }

      body {
        margin: 0;
        font-family: "Segoe UI", Tahoma, sans-serif;
        color: var(--text);
        background: radial-gradient(circle at top right, #d1fae5 0%, var(--bg) 45%);
      }

      .wrap {
        max-width: 900px;
        margin: 28px auto;
        padding: 0 16px;
      }

      .panel {
        background: var(--panel);
        border-radius: 14px;
        box-shadow: 0 12px 32px rgba(15, 23, 42, 0.08);
        padding: 20px;
      }

      h1 {
        margin: 0 0 6px;
        font-size: 1.45rem;
      }

      p {
        margin: 0;
        color: var(--muted);
      }

      form {
        margin-top: 18px;
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 12px;
      }

      .field {
        display: flex;
        flex-direction: column;
        gap: 6px;
      }

      .field.full {
        grid-column: 1 / -1;
      }

      label {
        font-size: 0.9rem;
        color: var(--muted);
      }

      input, select, button {
        border: 1px solid #cbd5e1;
        border-radius: 10px;
        padding: 10px 12px;
        font-size: 0.95rem;
      }

      input:focus, select:focus {
        outline: none;
        border-color: var(--brand);
        box-shadow: 0 0 0 3px rgba(15, 118, 110, 0.15);
      }

      button {
        background: var(--brand);
        color: #fff;
        font-weight: 600;
        border: none;
        cursor: pointer;
      }

      button:hover { background: var(--brand-hover); }

      pre {
        margin-top: 16px;
        padding: 12px;
        border-radius: 10px;
        background: #0f172a;
        color: #e2e8f0;
        min-height: 140px;
        white-space: pre-wrap;
      }

      .error {
        color: var(--danger);
        margin-top: 10px;
      }

      @media (max-width: 760px) {
        form { grid-template-columns: 1fr; }
      }
    </style>
  </head>
  <body>
    <div class="wrap">
      <div class="panel">
        <h1>Binance Futures Testnet Bot</h1>
        <p>Hosted assignment UI for MARKET, LIMIT, and STOP_MARKET orders.</p>

        <form id="orderForm">
          <div class="field">
            <label for="symbol">Symbol</label>
            <input id="symbol" name="symbol" value="BTCUSDT" required />
          </div>

          <div class="field">
            <label for="side">Side</label>
            <select id="side" name="side">
              <option>BUY</option>
              <option>SELL</option>
            </select>
          </div>

          <div class="field">
            <label for="type">Order Type</label>
            <select id="type" name="type">
              <option>MARKET</option>
              <option>LIMIT</option>
              <option>STOP_MARKET</option>
            </select>
          </div>

          <div class="field">
            <label for="quantity">Quantity</label>
            <input id="quantity" name="quantity" value="0.002" required />
          </div>

          <div class="field full">
            <label for="price">Price (required for LIMIT/STOP_MARKET)</label>
            <input id="price" name="price" placeholder="e.g. 64000" />
          </div>

          <div class="field full">
            <button type="submit">Place Order</button>
          </div>
        </form>

        <div id="error" class="error"></div>
        <pre id="output">Ready</pre>
      </div>
    </div>

    <script>
      const form = document.getElementById("orderForm");
      const output = document.getElementById("output");
      const error = document.getElementById("error");

      form.addEventListener("submit", async (event) => {
        event.preventDefault();
        error.textContent = "";
        output.textContent = "Submitting order...";

        const payload = {
          symbol: form.symbol.value,
          side: form.side.value,
          type: form.type.value,
          quantity: form.quantity.value,
          price: form.price.value || null,
        };

        const response = await fetch("/order", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });

        const data = await response.json();
        if (!response.ok) {
          error.textContent = data.error || "Request failed";
          output.textContent = JSON.stringify(data, null, 2);
          return;
        }

        output.textContent = JSON.stringify(data, null, 2);
      });
    </script>
  </body>
</html>
"""


@app.get("/")
def index() -> str:
    return HTML_PAGE


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/order")
def order() -> tuple[dict, int] | dict:
    try:
        data = request.get_json(force=True, silent=False)
        symbol = normalize_symbol(data.get("symbol", ""))
        side = validate_side(data.get("side", ""))
        order_type = validate_order_type(data.get("type", ""))
        quantity, price = validate_order_inputs(order_type, str(data.get("quantity", "")), data.get("price"))

        client = get_client()
        response = place_order(client, symbol, side, order_type, quantity, price)

        return {
            "ok": True,
            "request": {
                "symbol": symbol,
                "side": side,
                "type": order_type,
                "quantity": str(quantity),
                "price": str(price) if price is not None else None,
            },
            "response": response,
            "summary": {
                "orderId": response.get("orderId"),
                "status": response.get("status"),
                "executedQty": response.get("executedQty"),
                "avgPrice": response.get("avgPrice", "0"),
            },
        }
    except Exception as exc:
        return {"ok": False, "error": str(exc), "hint": "Check symbol, quantity, price, and API credentials."}, 400


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    print(pformat({"host": "0.0.0.0", "port": port}))
    app.run(host="0.0.0.0", port=port, debug=False)