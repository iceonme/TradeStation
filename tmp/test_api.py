import sys
import os
sys.path.append(os.getcwd())
from console.utils.okx_api import OKXAPI
from datetime import datetime

api = OKXAPI(
    api_key="c354308e-303b-426c-8c25-35ed3feb31ad",
    api_secret="2570B2B1C3E8391A594E6A8D1490D600",
    passphrase="Tonghua9527_",
    is_demo=True
)

print(f"Testing OKX API (Simulated: {api.is_demo})...")
df = api.get_candles("ETH-USDT-SWAP", limit=5)
if df is not None:
    print("Market Data success:")
    print(df.tail(1))
else:
    print("Market Data failed.")

bal = api.get_balance("USDT")
print(f"Balance: {bal}")
