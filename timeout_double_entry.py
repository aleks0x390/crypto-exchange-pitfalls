# timeout_double_entry.py — crypto-exchange-pitfalls #02
# Write-up: https://dev.to/aleks0x390/timeouterror-doesnt-mean-the-order-failed-how-a-bot-opens-the-same-position-twice-17k5
# Run: python timeout_double_entry.py  (standard library only, no keys, no network)

"""A lost response plus a naive retry opens two positions. No keys, no network."""
import asyncio, uuid

class Timeout(Exception): pass

class FakeExchange:
    """Accepts every order; loses the response to the first request."""
    def __init__(self): self.orders, self.calls = [], 0
    async def create_order(self, symbol, side, amount, client_id=None):
        self.calls += 1
        if client_id and any(o['client_id'] == client_id for o in self.orders):
            raise ValueError('duplicate client_id')
        order = {'id': len(self.orders) + 1, 'symbol': symbol, 'side': side,
                 'amount': amount, 'client_id': client_id}
        self.orders.append(order)                 # the exchange HAS the order
        if self.calls == 1:
            raise Timeout()                       # ...but the response is lost
        return order
    async def find(self, client_id):
        return next((o for o in self.orders if o['client_id'] == client_id), None)
    def position(self): return sum(o['amount'] for o in self.orders)

async def naive_buy(ex, symbol, amount):
    for attempt in range(3):
        try:
            return await ex.create_order(symbol, 'buy', amount)
        except Timeout:
            print(f'  attempt {attempt + 1}: TimeoutError -> retry')

async def safe_buy(ex, symbol, amount):
    cid = uuid.uuid4().hex                        # before sending
    try:
        return await ex.create_order(symbol, 'buy', amount, client_id=cid)
    except Timeout:
        print(f'  TimeoutError -> lookup by client_id {cid[:8]}')
        order = await ex.find(cid)
        if order:
            print(f"  found order #{order['id']}, no retry")
            return order
        raise

async def main():
    for fn in (naive_buy, safe_buy):
        ex = FakeExchange()
        print(f'{fn.__name__}: signal = buy 0.0735 BTC (~$5,000)')
        await fn(ex, 'BTC/USDT', 0.0735)
        print(f'  orders on exchange: {len(ex.orders)}, position: {ex.position():.4f} BTC (~${ex.position() * 68_000:,.0f})\n')

asyncio.run(main())
