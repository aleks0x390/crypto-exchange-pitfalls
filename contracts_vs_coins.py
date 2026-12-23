# contracts_vs_coins.py — crypto-exchange-pitfalls #01
# Write-up: https://dev.to/aleks0x390/i-wanted-5000-of-btc-and-bought-48-worth-what-ccxt-wont-tell-you-about-contracts-cm2
# Run: python contracts_vs_coins.py  (standard library only, no keys, no network)

"""Same code, three exchanges: you want $5,000 of BTC. No keys, no network."""
import math

PRICE, WANT_USD = 68_000, 5_000
MARKETS = {                 # contractSize and amount step as returned by ccxt load_markets()
    'okx':     {'contractSize': 0.01, 'step': 0.01,  'inverse': False},
    'binance': {'contractSize': 1,    'step': 0.001, 'inverse': False},
    'bybit':   {'contractSize': 1,    'step': 0.001, 'inverse': False},
}

def floor_step(x, step):
    return math.floor(x / step + 1e-9) * step

def to_contracts(m, usd, price):
    size = m['contractSize'] or 1
    if m.get('inverse'):
        return usd / size
    return usd / price / size

naive = WANT_USD / PRICE                       # 0.0735 "BTC" sent as amount
print(f'want ${WANT_USD:,} of BTC at {PRICE:,}  ->  naive amount = {naive:.4f}\n')
print(f"{'exchange':<9}{'contractSize':>13}{'naive order buys':>18}{'correct amount':>16}{'buys':>9}")
for name, m in MARKETS.items():
    sent = floor_step(naive, m['step'])
    got = sent * m['contractSize'] * PRICE
    right = floor_step(to_contracts(m, WANT_USD, PRICE), m['step'])
    ok = right * m['contractSize'] * PRICE
    print(f"{name:<9}{m['contractSize']:>13}{'$' + format(got, ',.0f'):>18}{right:>16.3f}{'$' + format(ok, ',.0f'):>9}")
