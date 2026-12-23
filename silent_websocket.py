# silent_websocket.py — crypto-exchange-pitfalls #03
# Run: python silent_websocket.py  (standard library only, no keys, no network)

"""An open connection that stops sending updates. No keys, no network."""
import asyncio, random, time

class FakeFeed:
    """Sends `alive` updates, then goes quiet without closing."""
    def __init__(self, alive): self.alive, self.price = alive, 68_000.0
    async def watch_order_book(self):
        if self.alive <= 0:
            await asyncio.sleep(3600)             # connected, but silent
        self.alive -= 1
        await asyncio.sleep(0.2)
        self.price += random.choice((-0.5, 0.5))
        return {'bids': [[self.price - 0.5, 1.0]], 'asks': [[self.price + 0.5, 1.0]],
                'timestamp': time.time() * 1000}

async def order_book_stream(connect, max_silence=2.0):
    delay = 1
    while True:
        feed = connect()
        try:
            while True:
                book = await asyncio.wait_for(feed.watch_order_book(), timeout=max_silence)
                if book['bids'][0][0] >= book['asks'][0][0]:
                    raise RuntimeError('crossed book')
                delay = 1
                yield book
        except (asyncio.TimeoutError, RuntimeError) as e:
            print(f'{clock()}  reconnect: {type(e).__name__} (silence > {max_silence}s), wait {delay}s')
            await asyncio.sleep(delay)
            delay = min(delay * 2, 30)

T0 = time.time()
def clock(): return f'{time.time() - T0:5.1f}s'

async def main():
    random.seed(7)
    lives = iter((4, 3, 3))                       # updates before each silence
    n = 0
    async for book in order_book_stream(lambda: FakeFeed(next(lives))):
        n += 1
        print(f"{clock()}  bid {book['bids'][0][0]:.1f}  ask {book['asks'][0][0]:.1f}")
        if n == 10: break

asyncio.run(main())
