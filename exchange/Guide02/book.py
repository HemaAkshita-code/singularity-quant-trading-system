import sys


def main():
    book = {}      # id -> [side, price, remaining_shares], insertion order = arrival order
    seen = set()   # every L/M order ID ever accepted

    try:
        source = open("orders.txt", encoding="utf-8-sig")
    except FileNotFoundError:
        sys.exit("Missing orders.txt")

    with source:
        for row in source:
            if not row.strip():
                continue
            parts = row.split()
            kind = parts[0]
            if kind not in ("L", "M", "X") or len(parts) < 2:
                sys.exit(f"Bad row: {row.strip()}")

            oid = parts[1]

            if kind == "X":
                if oid in book:
                    print("CANCEL", oid, book[oid][2])
                    del book[oid]
                else:
                    print("REJECT", oid)
                continue

            if len(parts) != 5:
                sys.exit(f"Bad row: {row.strip()}")

            side = parts[2]
            price = int(parts[3])
            left = int(parts[4])

            if oid in seen:
                print("REJECT", oid)
                continue
            seen.add(oid)

            sign = 1 if side == "B" else -1

            while left > 0:
                opposite = [k for k, v in book.items() if v[0] != side]
                if not opposite:
                    break

                # min keeps earliest order on equal price -> FIFO tie-break
                best = min(opposite, key=lambda k: sign * book[k][1])
                rest_price = book[best][1]
                available = book[best][2]

                # Limit price boundary
                if kind == "L" and sign * rest_price > sign * price:
                    break

                size = min(left, available)
                print("FILL", oid, best, rest_price, size)
                left -= size
                book[best][2] -= size
                if book[best][2] == 0:
                    del book[best]

            if left > 0 and kind == "L":
                book[oid] = [side, price, left]
                print("REST", oid, price, left)
            elif left > 0:
                print("EXPIRE", oid, left)

    for oid, (side, price, qty) in book.items():
        print("OPEN", oid, side, price, qty)


if __name__ == "__main__":
    main()
