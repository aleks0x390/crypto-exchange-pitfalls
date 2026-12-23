# paper_fill_vs_book.py — crypto-exchange-pitfalls #05
# Write-up: https://vc.ru/crypto/3348235-vash-bektest-vret-na-7-bazisnyh-punktov-za-sdelku-chego-ne-vidit-ispolnenie-po-poslednei-cene
# Run: python paper_fill_vs_book.py  (standard library only, no keys, no network)

"""Fill at last price vs walking the book, for a $5,000 order. No keys, no network."""
class PaperBook:
    def __init__(self, bids, asks, taker=0.0005):
        self.bids = [list(l) for l in bids]
        self.asks = [list(l) for l in asks]
        self.taker = taker

    def market(self, side, size):
        levels = self.asks if side == 'buy' else self.bids
        cost, left = 0.0, size
        for lvl in levels:
            take = min(lvl[1], left)
            cost += take * lvl[0]
            lvl[1] -= take
            left -= take
            if left <= 1e-12:
                break
        if left > 1e-12:
            raise ValueError('not enough liquidity')
        levels[:] = [l for l in levels if l[1] > 1e-12]
        return cost / size, cost * self.taker

LAST = 50.00
BIDS = [(49.99, 40), (49.98, 100)]
ASKS = [(50.00, 30), (50.01, 60), (50.04, 120)]

avg, fee = PaperBook(BIDS, ASKS).market('buy', 100)
print(f'last price               {LAST:.2f}')
print(f'average fill, 100 coins  {avg:.3f}   (order value ${avg * 100:,.2f})')
print(f'taker fee 0.05%          ${fee:.2f}')
print(f'cost vs last price       {(avg - LAST + fee / 100) / LAST * 1e4:.1f} bps one way '
      f'= ${(avg - LAST) * 100 + fee:.2f}\n')

print('order value   book walk    + fee     total')
for size in (30, 50, 100, 200):
    avg, fee = PaperBook(BIDS, ASKS).market('buy', size)
    walk = (avg - LAST) / LAST * 1e4
    print(f'${size * LAST:>8,.0f}   {walk:6.1f} bps   5.0 bps  {walk + fee / size / LAST * 1e4:5.1f} bps')

book = PaperBook(BIDS, ASKS)
print('\ntwo $2,500 orders in a row on the same book:')
for i in (1, 2):
    avg, fee = book.market('buy', 50)
    print(f'  buy 50 coins #{i}: average {avg:.3f}')
