import os

from binance.client import Client
from dotenv import load_dotenv


load_dotenv()


def get_client() -> Client:
    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")

    if not api_key or not api_secret:
        raise EnvironmentError(
            "Missing API credentials. Set BINANCE_API_KEY and BINANCE_API_SECRET in .env"
        )

    client = Client(api_key, api_secret)

    # Binance Futures testnet endpoint.
    client.FUTURES_URL = "https://testnet.binancefuture.com/fapi"
    return client
