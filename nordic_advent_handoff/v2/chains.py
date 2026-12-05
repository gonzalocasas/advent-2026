"""Group the 24 house boards into four plug-in chains with the least cable.

Each chain gets its own fused 5 V, GND and data line from the base board, so
the old clusters no longer fix the data order. Cable runs follow X/Y under the
deck from a board's OUT hole to the next board's IN hole.
"""
import csv
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOLES = ROOT / "wiring/wire-holes.csv"
BAY = (521, 88, 658, 158)          # service bay, from study/harness.py
CHAINS, MIN_LEN, MAX_LEN = 4, 6, 6  # 6 houses x 3 pixels x 80 mA = 1.44 A per 2 A fuse
DROP = 2 * 25                       # down through the deck and back up, per link


def load_holes():
    holes = {}
    for row in csv.DictReader(HOLES.open()):
        holes[(int(row["house_id"]), row["slot"])] = (float(row["x_mm"]), float(row["y_mm"]))
    return holes


def bay_distance(point):
    x, y = point
    dx = max(BAY[0] - x, 0, x - BAY[2])
    dy = max(BAY[1] - y, 0, y - BAY[3])
    return dx + dy


def link(holes, a, b):
    (x1, y1), (x2, y2) = holes[(a, "OUT")], holes[(b, "IN")]
    return abs(x1 - x2) + abs(y1 - y2) + DROP


def chain_cost(holes, chain):
    feed = bay_distance(holes[(chain[0], "IN")]) + DROP / 2
    return feed + sum(link(holes, a, b) for a, b in zip(chain, chain[1:]))


def total(holes, chains):
    return sum(chain_cost(holes, c) for c in chains)


def anneal(holes, seed, steps=200_000):
    rng = random.Random(seed)
    houses = sorted({h for h, _ in holes})
    rng.shuffle(houses)
    chains = [houses[i::CHAINS] for i in range(CHAINS)]
    cost = total(holes, chains)
    best, best_cost = [c[:] for c in chains], cost
    for step in range(steps):
        temp = 400 * (1 - step / steps) + 1
        new = [c[:] for c in chains]
        a = rng.randrange(CHAINS)
        move = rng.random()
        if move < 0.4:  # reverse a run inside a chain
            i, j = sorted(rng.sample(range(len(new[a]) + 1), 2))
            new[a][i:j] = reversed(new[a][i:j])
        elif move < 0.7:  # swap two houses anywhere
            b = rng.randrange(CHAINS)
            i, j = rng.randrange(len(new[a])), rng.randrange(len(new[b]))
            new[a][i], new[b][j] = new[b][j], new[a][i]
        else:  # move one house to another chain
            b = rng.randrange(CHAINS)
            if a == b or len(new[a]) <= MIN_LEN or len(new[b]) >= MAX_LEN:
                continue
            house = new[a].pop(rng.randrange(len(new[a])))
            new[b].insert(rng.randrange(len(new[b]) + 1), house)
        new_cost = total(holes, new)
        if new_cost < cost or rng.random() < math.exp((cost - new_cost) / temp):
            chains, cost = new, new_cost
            if cost < best_cost:
                best, best_cost = [c[:] for c in chains], cost
    return best, best_cost


def main():
    holes = load_holes()
    old = [[1, 2, 6, 15, 14, 13], [16, 17, 18, 5, 4, 3],
           [7, 19, 20, 21, 9, 8], [10, 11, 12, 24, 23, 22]]
    results = [anneal(holes, seed) for seed in range(8)]
    chains, cost = min(results, key=lambda r: r[1])
    chains.sort(key=lambda c: holes[(c[0], "IN")][0])
    report = {
        "old_clusters_mm": round(total(holes, old)),
        "optimized_mm": round(cost),
        "chains": [{"houses": c,
                    "feed_mm": round(bay_distance(holes[(c[0], "IN")]) + DROP / 2),
                    "links_mm": [round(link(holes, a, b)) for a, b in zip(c, c[1:])]}
                   for c in chains],
    }
    json.dump(report, sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
