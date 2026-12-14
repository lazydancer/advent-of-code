#!/usr/bin/env python3
"""Advent of Code 2026, day 3, both parts, solved by a neural network with hand-set weights.

Puzzle: a map of trees (#) and ground (.). Count the squares whose four corners
are all trees. Any size, only the corners matter, and squares may overlap or
share trees. Part 1 counts squares lined up with the grid, part 2 also counts
tilted ones.

Same rule as days 1 and 2: the answer has to come out of a network's forward
pass. Ordinary code only parses the map and runs the layers, every layer is a
standard one (embedding, 2D convolution, ReLU, sum pooling, linear) and no
weight is learned.

Describe a square by its top edge as a step (a, b): a columns across and b
rows down. From a corner at (row, col) = (0, 0) the four corners are

    (0, 0),   (b, a),   (a + b, a - b),   (a, -b)

Each square's four edges are rotations of each other and exactly one of them
has a >= 1 and b >= 0, so those shapes count every square once. b = 0 is the
grid-aligned square of side a (part 1); b > 0 is tilted (part 2). On a map of
size n the square's bounding box, a + b, is at most n - 1, which gives
1 + 2 + ... + (n - 1) shapes. The network:
    1. embed the map as one channel: 1 for a tree, 0 for ground
    2. a 2D convolution with one output channel per shape (a, b): weight 1 on
       its four corners, 0 everywhere else, bias -3. After a ReLU it is 1
       exactly where all four corners are trees: relu(1 + 1 + 1 + 1 - 3) = 1,
       and anything less gives 0. This is day 2's AND gate with four inputs.
    3. sum-pool each channel over every position: the squares of each shape
    4. a linear layer, shapes -> 2: part 1 has weight 1 on the b = 0 channels
       and 0 on the rest, part 2 has weight 1 on every channel

Three things about how it runs, none of which change the answer:
  - a channel's kernel is as big as its square and all but four weights are
    zero, so kernels are stored as their non-zero taps, (dy, dx, weight)
  - with zero padding, any position whose square runs off the map reads
    ground there and gives relu(<= 3 - 3) = 0, so the code only evaluates
    positions where the whole kernel fits (a 'valid' convolution)
  - each channel is pooled as soon as it is computed, so only one map is in
    memory at a time

Usage: python3 day03_network.py [input.txt]    (no file: runs the puzzle's examples)
"""
import sys

EXAMPLES = [                                          # (part, expected, map)
    (1, 1, '#...#\n.....\n.....\n.....\n#...#'),
    (1, 1, '.#..#\n.....\n.....\n.#..#\n.....'),
    (1, 1, '.....\n.....\n.##..\n.##..\n.....'),
    (1, 1, '#.###\n.##.#\n##.##\n.#.#.\n.##.#'),
    (1, 2, '#..#\n.##.\n.##.\n#..#'),
    (1, 2, '#...#\n.....\n..#.#\n.....\n#.#.#'),
    (1, 2, '#...#..\n.......\n..#...#\n.......\n#...#..\n.......\n..#...#'),
    (1, 2, '.##..\n.##.#\n.....\n#.##.\n..##.'),
    (1, 5, '#.#.#\n.....\n#.#.#\n.....\n#.#.#'),
    (1, 30, '#####\n#####\n#####\n#####\n#####'),
    (2, 1, '#...#\n.....\n.....\n.....\n#...#'),
    (2, 1, '.#...\n....#\n.....\n#....\n...#.'),
    (2, 1, '..#..\n.....\n#...#\n.....\n..#..'),
    (2, 1, '....#..\n.......\n#......\n.......\n......#\n.......\n..#....'),
    (2, 6, '#..#..#\n.......\n.......\n#..#..#\n.......\n.......\n#..#..#'),
    (2, 6, '..#....\n....#..\n.#....#\n...#...\n#....#.\n..#....\n....#..'),
    (2, 5, '#.###\n.##.#\n##.##\n.#.#.\n.##.#'),
    (2, 196, '\n'.join(['#######'] * 7)),
]


def relu(v):
    return [max(0.0, x) for x in v]


def linear(weights, bias, v):
    """y = W v + b, with W given as a list of rows."""
    return [sum(w * x for w, x in zip(row, v)) + b for row, b in zip(weights, bias)]


def embed(text):
    """Embedding layer: each cell becomes one channel, 1.0 for a tree and 0.0 for ground."""
    return [[1.0 if c == '#' else 0.0 for c in line] for line in text.split()]


def conv2d_channel(taps, bias, grid):
    """One output channel of a 2D convolution, out = sum of w * grid[y + dy][x + dx] + bias,
    at every position where all the taps land on the map."""
    dys, dxs = [dy for dy, _, _ in taps], [dx for _, dx, _ in taps]
    rows = range(-min(dys), len(grid) - max(dys))
    cols = range(-min(dxs), len(grid[0]) - max(dxs))
    return [[sum(w * grid[y + dy][x + dx] for dy, dx, w in taps) + bias for x in cols] for y in rows]


def sum_pool(rows):
    return sum(sum(row) for row in rows)


def weights(size):
    """The hand-set weights: a four-corner kernel per square shape, and the readout."""
    shapes = [(s - b, b) for s in range(1, size) for b in range(s)]           # (a, b), a + b = s
    kernels = [[(0, 0, 1.0), (b, a, 1.0), (a + b, a - b, 1.0), (a, -b, 1.0)] for a, b in shapes]
    bias = [-3.0] * len(kernels)
    readout = [[1.0 if b == 0 else 0.0 for a, b in shapes],                   # part 1: upright only
               [1.0] * len(shapes)]                                           # part 2: every shape
    return kernels, bias, readout


def network(text):
    x = embed(text)                                                 # layer 1
    kernels, bias, readout = weights(max(len(x), len(x[0])))

    pooled = []
    for taps, b in zip(kernels, bias):
        out = conv2d_channel(taps, b, x)                            # layer 2: four-corner AND
        pooled.append(sum_pool([relu(row) for row in out]))         # layer 3: squares of this shape
    return linear(readout, [0.0, 0.0], pooled)                      # layer 4: part 1, part 2


def main():
    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            part_1, part_2 = network(f.read())
        print(f'part 1: {round(part_1)}')
        print(f'part 2: {round(part_2)}')
        return
    for i, (part, expected, grid) in enumerate(EXAMPLES, 1):
        answer = round(network(grid)[part - 1])
        print(f'part {part} example {i}: {answer}')
        assert answer == expected, (grid, answer, expected)
    print(f'matches all {len(EXAMPLES)} example answers')


if __name__ == '__main__':
    main()
