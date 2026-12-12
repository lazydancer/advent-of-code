#!/usr/bin/env python3
"""Advent of Code 2026, day 1, both parts, solved by a neural network with hand-set weights.

Puzzle: count how often each container ID appears. Part 1 multiplies the three
most frequent IDs, part 2 the three least frequent.

The rule for this challenge: the answer has to come out of a network's forward
pass. Ordinary code only parses the numbers and runs the layers. Every layer is
a standard one (one-hot embedding, sum pooling, linear, ReLU, log, exp) and no
weight is learned. Comparisons are built from ReLU alone:

    max(a, b) = b + relu(a - b)
    step(x)   = relu(x + 1) - relu(x)    1 when x >= 0, else 0, for whole numbers

The network, layer by layer:
    1. one-hot embed each ID into a vector of size V (the largest ID + 1)
    2. sum-pool over the list: a histogram of counts per ID
    3. three times: max-reduce the histogram (a tree of ReLU max units), take
       step(count - max) as a one-hot "winner", read its ID with a linear layer
       whose weights are 0, 1, 2, ... V-1, then subtract BIG * winner so the
       next round can't pick it again
    4. log each of the three IDs, sum them with a linear layer, then exp

Part 2 runs the same layer 3 on a different score. "Least common" is "most
common" of the negated counts, but IDs that never appear have count 0 and must
not win, so first a presence mask is built from the same step unit:

    present = step(count - 1)                      1 for IDs in the list
    score   = BIG * present - count                BIG - count if present, else 0

Every present ID scores at least 1 and every absent one scores 0, so the
largest score is the least common ID that actually appears.

That is one ReLU layer and one linear layer on top of the histogram, so both
parts share layers 1-2 and differ only in the head that feeds layer 3.

Usage: python3 day01_network.py [input.txt]    (no file: runs the puzzle's example)
"""
import math
import sys

EXAMPLE = [57, 57, 55, 57, 76, 78, 57, 45, 43, 78, 43, 76, 43, 78, 57, 45, 57, 76, 43, 43, 76]
EXAMPLE_ANSWERS = (186276, 193050)


def relu(v):
    return [max(0.0, x) for x in v]


def linear(weights, bias, v):
    """y = W v + b, with W given as a list of rows."""
    return [sum(w * x for w, x in zip(row, v)) + b for row, b in zip(weights, bias)]


def one_hot(ids, size):
    """Embedding layer: each ID becomes a row with a single 1."""
    return [[1.0 if j == i else 0.0 for j in range(size)] for i in ids]


def sum_pool(rows):
    return [sum(col) for col in zip(*rows)]


def max_reduce(v):
    """A tree of ReLU max units: max(a, b) = b + relu(a - b), halving each level."""
    while len(v) > 1:
        if len(v) % 2:
            v = v + [v[-1]]
        a, b = v[0::2], v[1::2]
        v = [y + r for y, r in zip(b, relu([x - y for x, y in zip(a, b)]))]
    return v[0]


def step(v):
    """1 where x >= 0, else 0, for whole-number inputs, from two ReLUs."""
    return [p - q for p, q in zip(relu([x + 1 for x in v]), relu(v))]


def top_three(scores, size, big):
    """Layer 3: three rounds of max, one-hot winner, read ID, knock out."""
    read_id = [[float(j) for j in range(size)]]             # linear layer: one-hot -> ID value
    top = []
    for _ in range(3):
        peak = max_reduce(scores)
        winner = step([c - peak for c in scores])
        if sum(winner) != 1:
            raise ValueError('no single winner for a top-three place (a tie, or fewer than three distinct IDs)')
        top.append(linear(read_id, [0.0], winner)[0])
        scores = [c - big * w for c, w in zip(scores, winner)]
    return top


def product(ids):
    """Layer 4: multiply as a sum of logs."""
    logs = [math.log(x) for x in ids]
    return math.exp(linear([[1.0, 1.0, 1.0]], [0.0], logs)[0])


def network(ids):
    size = max(ids) + 1
    big = len(ids) + 1                                      # more than any count

    counts = sum_pool(one_hot(ids, size))                   # layers 1-2: the histogram

    most = top_three(counts, size, big)                     # part 1: rank the counts as they are

    present = step([c - 1 for c in counts])                 # part 2: mask out IDs that never appear,
    scores = [big * p - c for c, p in zip(counts, present)]         # then rank BIG - count
    least = top_three(scores, size, big)

    return (most, product(most)), (least, product(least))


def main():
    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            ids = [int(tok) for tok in f.read().split()]
    else:
        ids = EXAMPLE
    parts = network(ids)
    for n, ((picked, value), label) in enumerate(zip(parts, ('most', 'least')), 1):
        answer = round(value)
        print(f'part {n}: three {label} common IDs: {[int(t) for t in picked]}, answer: {answer}')
        if value > 2 ** 53:
            print('  warning: the product is past exact float range; check it with integer maths')
        if ids is EXAMPLE:
            assert answer == EXAMPLE_ANSWERS[n - 1], answer
            print(f'  matches the example answer {EXAMPLE_ANSWERS[n - 1]}')

if __name__ == '__main__':
    main()
