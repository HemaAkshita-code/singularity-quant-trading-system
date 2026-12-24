# Order book design
Owner: WaiWai-Latent (Khwaish) | Validator: HemaAkshita-code / nandini-kokkirapati

## Inputs
- Each row in `orders.txt` is one event in arrival order:
  - `L id B|S price qty` — limit order. `B` = buy, `S` = sell. Whole-rupee positive integer price, positive whole-share quantity.
  - `M id B|S 0 qty` — market order. `0` is only a placeholder and never traded at.
  - `X id` — cancel any remaining shares of resting order `id`.
- IDs are short names (e.g., A, B, C). Once an ID is used by an `L`/`M` order it can never be reused; reusing it prints `REJECT id`.
- A bad row is any non-blank line that is not `L`, `M`, or `X`, or is missing fields/non-integer values; the program exits with an error.

## How the book is stored
After event 4 (`L D B 99 6`):
- **Asks (sellers), best first:** ₹101: `B(3), C(5)` (B ahead of C by FIFO), then ₹102: `A(4)`.
- **Bids (buyers), best first:** ₹99: `D(6)`.

Orders are kept in a dictionary/list in strict arrival order.
- **Best price lookup:** scan the opposite side; for a buyer pick the lowest ask, for a seller pick the highest bid. Only replace the current pick on a *strictly* better price, so equal prices keep the earliest order (FIFO).
- **Cancel by ID:** dictionary lookup / scan by ID; if active, remove and print `CANCEL id qty`, otherwise `REJECT id`.

## Why this structure
- Considered heaps + per-price FIFO queues (faster `O(1)` best-price lookup for huge books), but scanning is simple and directly preserves FIFO tie-breaking for these small test folders.
- Finding best price scans up to `N` resting orders per fill (`O(N)` per fill, `O(N²)` worst-case for `N` orders).

## Matching rules
- Incoming order trades while it has shares left and the opposite side has a resting order that respects the limit:
  - Limit buy trades if `resting_ask_price <= buy_limit_price`.
  - Limit sell trades if `resting_bid_price >= sell_limit_price`.
  - Market buy/sell trades against any opposite resting order.
- At the same price, **earliest arrival wins (price-time priority / FIFO)**.
- Every fill executes at the **resting order's price**, never the incoming order's limit.
- Fill quantity = `min(incoming_left, resting_left)`. Remove resting order if its quantity reaches 0.
- Leftover of a **limit order** rests in the book (`REST id price left`).
- Leftover of a **market order** expires immediately (`EXPIRE id left`).

## Cancels and bad input
- Unknown ID → `REJECT id`.
- Already filled / already cancelled → `REJECT id`.
- Reused ID on a new `L`/`M` order → `REJECT id` (all seen IDs tracked permanently).
- Empty book:
  - Market order → `EXPIRE id qty`.
  - Limit order → `REST id price qty`.

## What Week 2 has to add
- TCP server exchanging `new_order` / `cancel` JSON messages (one per line, Contract 2) and returning `ack`, `fill`, `book_update`.
- Separate matching engine from network code.
- Input validation before touching the book: reject zero/negative quantities, bad prices, malformed JSON.
- Integer tick prices (paise/ticks) instead of whole-rupee decimals.
- Faster price-level structures (heaps/maps + FIFO deques) for 6,000-step sessions and 50+ bot simulations.
