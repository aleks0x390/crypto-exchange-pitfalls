# crypto-exchange-pitfalls

Five bugs that quietly lose money in crypto trading bots, each reproduced in one small Python script.
Standard library only: no API keys, no network, no exchange account. Run any of them with `python <file>`.

| # | Script | What goes wrong | Article |
|---|---|---|---|
| 01 | [`contracts_vs_coins.py`](contracts_vs_coins.py) | Same `amount`, 100x different position: contract sizes differ per exchange (OKX BTC contract = 0.01 BTC). | [write-up](https://dev.to/aleks0x390/i-wanted-5000-of-btc-and-bought-48-worth-what-ccxt-wont-tell-you-about-contracts-cm2) |
| 02 | [`timeout_double_entry.py`](timeout_double_entry.py) | A lost response plus a naive retry opens the position twice. Fix: client order id + lookup. | [write-up](https://dev.to/aleks0x390/timeouterror-doesnt-mean-the-order-failed-how-a-bot-opens-the-same-position-twice-17k5) |
| 03 | [`silent_websocket.py`](silent_websocket.py) | The socket is open, no errors, and the order book is a minute old. Fix: a staleness watchdog. | write-up coming |
| 04 | [`risk_sizing_fees.py`](risk_sizing_fees.py) | "Risk / stop distance" ignores fees: you plan to lose $50 and lose $61. | [write-up](https://vc.ru/crypto/3346061-planiroval-poteryat-50-poteryal-61-chto-zabyvaet-formula-risk-delit-na-stop) |
| 05 | [`paper_fill_vs_book.py`](paper_fill_vs_book.py) | Filling at last price hides ~7 bps per trade. Walk the book and charge the taker fee. | [write-up](https://vc.ru/crypto/3348235-vash-bektest-vret-na-7-bazisnyh-punktov-za-sdelku-chego-ne-vidit-ispolnenie-po-poslednei-cene) |

Articles 4 and 5 are in Russian for now; English versions will follow.

## Why these five

They don't raise errors. The exchange accepts the order, the logs look fine, and the problem only shows up in the balance:

1. **Contracts vs coins.** `create_order(amount=...)` means contracts on derivatives, and every exchange sizes a contract differently.
2. **Timeouts.** `TimeoutError` means "unknown", not "failed". Retrying blindly doubles the position.
3. **Silent WebSocket.** A connection can stay open and stop sending updates. Without a staleness check the bot trades on an old book.
4. **Risk sizing.** Fees are charged on the full position value, twice, so a tight stop loses more than planned.
5. **Paper fills.** Simulators that fill at the last price ignore the book and the fee, and overstate the edge.

## Using it in real code

The scripts show each problem and the fix in plain Python. If you want these fixes built in, they are handled in
[bytx](https://github.com/byttrade-org/bytx), a typed async Python SDK for crypto exchanges built on ccxt
(orders sized in the base coin, client-id lookup after timeouts, order-book watchdogs, fee-aware risk sizing, paper trading on the live book).
Disclosure: I contribute to bytx. Its license is source-available; the scripts in this repo are MIT.

Found another pitfall or a mistake? Issues and PRs are welcome.

Not financial advice.
