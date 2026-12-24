# Validation log
Validator: HemaAkshita-code | Date: 2026-12-24 | Commit: final Week 1 commit
Language and version: Python 3.11   Run command: `python3 book.py`

| Case | My prediction | What the program printed | Pass/Fail |
|------|---------------|--------------------------|-----------|
| Ten events (main folder) | Matches expected.txt | Matches expected.txt | Pass |
| tests/empty | Market buy expires 3 | EXPIRE J 3 | Pass |
| tests/no_cross | No cross, both rest | REST A 103 5; REST B 102 2; OPEN A S 103 5; OPEN B B 102 2 | Pass |
| tests/fifo | Earliest Z fills first | REST Z 100 3; REST A 100 1; FILL C Z 100 2; FILL D Z 100 1; FILL D A 100 1 | Pass |
| tests/levels | C hits best bid B@100, rests 2@99 | REST A 98 3; REST B 100 1; FILL C B 100 1; REST C 99 2; OPEN A B 98 3; OPEN C S 99 2 | Pass |
| tests/cancel | K cancels, then rejects | REST K 95 4; CANCEL K 4; REJECT K; REJECT Q; REJECT K | Pass |
| tests/sweep | C sweeps A then B, expires 1 | REST A 100 1; REST B 103 2; FILL C A 100 1; FILL C B 103 2; EXPIRE C 1 | Pass |
| tests/my_test | Sell M1 expires, A rests | REST A 105 4; EXPIRE M1 3; OPEN A S 105 4 | Pass |

Problems found, the fix commit, and the rerun: None.
Not checked yet: None.
Signed: HemaAkshita-code