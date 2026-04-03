import threading
import tkinter as tk
from tkinter import ttk

from bot.client import get_client
from bot.logging_config import setup_logger
from bot.orders import place_order
from bot.validators import (
    normalize_symbol,
    validate_order_inputs,
    validate_order_type,
    validate_side,
)


class TradingBotUI:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Binance Futures Testnet - Trading Bot")
        self.root.geometry("760x520")
        self.root.minsize(700, 480)

        setup_logger()

        self.symbol_var = tk.StringVar(value="BTCUSDT")
        self.side_var = tk.StringVar(value="BUY")
        self.order_type_var = tk.StringVar(value="MARKET")
        self.quantity_var = tk.StringVar(value="0.002")
        self.price_var = tk.StringVar(value="")
        self.status_var = tk.StringVar(value="Ready")

        self._build_layout()
        self._on_order_type_change()

    def _build_layout(self) -> None:
        container = ttk.Frame(self.root, padding=16)
        container.pack(fill=tk.BOTH, expand=True)

        title = ttk.Label(
            container,
            text="Binance Futures Testnet Order Panel",
            font=("Segoe UI", 15, "bold"),
        )
        title.pack(anchor="w", pady=(0, 12))

        form = ttk.Frame(container)
        form.pack(fill=tk.X)

        ttk.Label(form, text="Symbol").grid(row=0, column=0, sticky="w", padx=(0, 10), pady=6)
        ttk.Entry(form, textvariable=self.symbol_var, width=18).grid(row=0, column=1, sticky="w", pady=6)

        ttk.Label(form, text="Side").grid(row=0, column=2, sticky="w", padx=(18, 10), pady=6)
        self.side_combo = ttk.Combobox(
            form,
            textvariable=self.side_var,
            values=["BUY", "SELL"],
            state="readonly",
            width=12,
        )
        self.side_combo.grid(row=0, column=3, sticky="w", pady=6)

        ttk.Label(form, text="Order Type").grid(row=1, column=0, sticky="w", padx=(0, 10), pady=6)
        self.order_type_combo = ttk.Combobox(
            form,
            textvariable=self.order_type_var,
            values=["MARKET", "LIMIT", "STOP_MARKET"],
            state="readonly",
            width=18,
        )
        self.order_type_combo.grid(row=1, column=1, sticky="w", pady=6)
        self.order_type_combo.bind("<<ComboboxSelected>>", lambda _evt: self._on_order_type_change())

        ttk.Label(form, text="Quantity").grid(row=1, column=2, sticky="w", padx=(18, 10), pady=6)
        ttk.Entry(form, textvariable=self.quantity_var, width=14).grid(row=1, column=3, sticky="w", pady=6)

        ttk.Label(form, text="Price").grid(row=2, column=0, sticky="w", padx=(0, 10), pady=6)
        self.price_entry = ttk.Entry(form, textvariable=self.price_var, width=18)
        self.price_entry.grid(row=2, column=1, sticky="w", pady=6)

        self.price_hint = ttk.Label(
            form,
            text="For LIMIT/STOP_MARKET only",
            foreground="#666666",
        )
        self.price_hint.grid(row=2, column=2, columnspan=2, sticky="w", padx=(18, 0), pady=6)

        button_row = ttk.Frame(container)
        button_row.pack(fill=tk.X, pady=(14, 8))

        self.submit_btn = ttk.Button(button_row, text="Place Order", command=self._submit_order)
        self.submit_btn.pack(side=tk.LEFT)

        ttk.Button(button_row, text="Clear Output", command=self._clear_output).pack(side=tk.LEFT, padx=8)

        ttk.Label(button_row, textvariable=self.status_var, foreground="#005a9e").pack(side=tk.RIGHT)

        ttk.Label(container, text="Output", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(10, 6))
        self.output = tk.Text(container, height=15, wrap="word", font=("Consolas", 10))
        self.output.pack(fill=tk.BOTH, expand=True)
        self.output.insert("end", "UI loaded. Enter details and click 'Place Order'.\n")
        self.output.configure(state="disabled")

    def _append_output(self, message: str) -> None:
        self.output.configure(state="normal")
        self.output.insert("end", message + "\n")
        self.output.see("end")
        self.output.configure(state="disabled")

    def _clear_output(self) -> None:
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.configure(state="disabled")
        self.status_var.set("Ready")

    def _on_order_type_change(self) -> None:
        needs_price = self.order_type_var.get().strip().upper() in {"LIMIT", "STOP_MARKET"}
        self.price_entry.configure(state="normal")
        if needs_price:
            self.price_hint.configure(text="Price is required for this order type")
        else:
            self.price_hint.configure(text="Optional for MARKET (ignored if provided)")

    def _submit_order(self) -> None:
        self.submit_btn.configure(state="disabled")
        self.status_var.set("Submitting...")
        self._append_output("Submitting order...")
        threading.Thread(target=self._submit_order_worker, daemon=True).start()

    def _submit_order_worker(self) -> None:
        try:
            symbol = normalize_symbol(self.symbol_var.get())
            side = validate_side(self.side_var.get())
            order_type = validate_order_type(self.order_type_var.get())

            price_input = self.price_var.get().strip() or None
            quantity, price = validate_order_inputs(order_type, self.quantity_var.get().strip(), price_input)

            client = get_client()
            order = place_order(client, symbol, side, order_type, quantity, price)

            lines = [
                "Order placed successfully",
                f"Symbol: {symbol}",
                f"Side: {side}",
                f"Type: {order_type}",
                f"Order ID: {order.get('orderId')}",
                f"Status: {order.get('status')}",
                f"Executed Qty: {order.get('executedQty')}",
                f"Avg Price: {order.get('avgPrice', 'N/A')}",
                "-" * 50,
            ]
            self.root.after(0, lambda: self._on_submit_done(True, "\n".join(lines)))
        except Exception as exc:
            error_message = f"Error: {exc}\n{'-' * 50}"
            self.root.after(0, lambda msg=error_message: self._on_submit_done(False, msg))

    def _on_submit_done(self, ok: bool, message: str) -> None:
        self._append_output(message)
        self.status_var.set("Success" if ok else "Failed")
        self.submit_btn.configure(state="normal")


def main() -> None:
    root = tk.Tk()
    style = ttk.Style(root)
    if "clam" in style.theme_names():
        style.theme_use("clam")
    TradingBotUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()