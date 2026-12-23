# risk_sizing_fees.py — crypto-exchange-pitfalls #04
# Write-up: https://vc.ru/crypto/3346061-planiroval-poteryat-50-poteryal-61-chto-zabyvaet-formula-risk-delit-na-stop
# Run: python risk_sizing_fees.py  (standard library only, no keys, no network)

"""Risk / stop distance ignores fees. No keys, no network."""
import math

def risk_size(risk, entry, stop, fee=0.00055, slippage_bps=0,
              step=0.001, min_size=0.001, contract_size=1):
    k = slippage_bps / 1e4
    long = stop < entry
    e = entry * (1 + k) if long else entry * (1 - k)
    x = stop * (1 - k) if long else stop * (1 + k)
    loss = abs(e - x) + fee * (e + x)
    units = risk / loss / contract_size
    units = math.floor(units / step + 1e-9) * step
    if units < min_size:
        raise ValueError('the minimum order risks more than planned')
    return round(units, 10), round(units * contract_size * loss, 2)

entry, stop, fee, risk = 68_000, 67_660, 0.00055, 50
naive = risk / abs(entry - stop)
loss_per_btc = abs(entry - stop) + fee * (entry + stop)
print(f'naive size      {naive:.4f} BTC   real loss ${naive * loss_per_btc:.2f}  (planned ${risk})')
print(f'correct size    {risk / loss_per_btc:.4f} BTC   real loss ${risk:.2f}')
print()
print('risk_size(50, 68000, 67660)                 ->', risk_size(50, 68_000, 67_660))
print('risk_size(50, 68000, 67660, slippage_bps=5) ->', risk_size(50, 68_000, 67_660, slippage_bps=5))
print('risk_size(50, 68000, 68340)  # short        ->', risk_size(50, 68_000, 68_340))
print()
print('stop distance   fees on top of planned loss')
for pct in (5, 2, 1, 0.5, 0.25):
    s = entry * (1 - pct / 100)
    print(f'{pct:>8}%       {fee * (entry + s) / (entry - s) * 100:5.1f}%')
