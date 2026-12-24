# Order book
Owner: WaiWai-Latent (Khwaish) | Validator: HemaAkshita-code
Language and version: Python 3.11 (Python 3.9+)
Run from this folder: `python3 book.py`
Input: `orders.txt`, one row per event (L, M or X), in arrival order
Output: REST, FILL, EXPIRE, CANCEL, REJECT lines, then OPEN for every order left
Tests: run `python3 ../../book.py` inside each folder in `tests/`, compare with its `expected.txt`
Limits: one stock, whole-rupee prices, positive whole-share quantities, well-formed rows only
Design: see DESIGN.md | Checks: see VALIDATION.md
