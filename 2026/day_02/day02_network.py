#!/usr/bin/env python3
"""Advent of Code 2026, day 2, both parts, solved by neural networks with hand-set weights.

Puzzle: waypoints repeat r o y g b v forever and the robot starts on red. Each
letter of the program sends it forward to the next waypoint of that colour (a
full lap of 6 if it is already on that colour). Sum the distances.

The rule from day 1 still holds: the answer has to come out of a network's
forward pass. Ordinary code only parses the letters and runs the layers. Every
layer is a standard one (one-hot embedding, 1D convolution, ReLU, linear, sum
pooling) and no weight is learned.

The map is fixed and repeats every 6 waypoints, so after each move the robot
stands on the colour it was just sent to. A move's distance therefore depends
only on two letters, the previous instruction and this one:

    d(a, b) = ((b - a - 1) mod 6) + 1        a 6 x 6 table, 1 to 6

The network, layer by layer:
    1. one-hot embed each letter into 6 channels, with an r in front for the
       starting waypoint
    2. a 1D convolution, kernel size 2, 36 output channels, one per pair
       (a, b): weight 1 on channel a of the earlier letter and on channel b of
       the later one, bias -1. After a ReLU only the channel for the pair
       that actually occurs is 1: relu(1 + 1 - 1) = 1, anything else <= 0.
       This is an AND gate made from a ReLU.
    3. a linear layer, 36 -> 1, whose weights are the distance table: it reads
       the distance of each move
    4. sum-pool over the moves: the total distance

Part 2: rearrange the letters so every move goes as far as possible (same
colour first for 6, else one colour behind for 5, and so on). The greedy rule
uses up the colour it is on, then steps back to the nearest colour left, so it
makes one backward lap r -> v -> b -> g -> y -> o and never returns. Every move
is 6 except the backward steps, which add up to how far back the last colour
is:

    answer = 6N - (6 - m)       m = lowest non-red colour present (o = 1 ... v = 5)

The order of the input no longer matters, only the counts. 6 - m is the number
of k in 1..5 for which some colour from o up to colour k is present, so:
    1. one-hot embed each letter into 6 channels (no r in front this time)
    2. sum-pool: the count of each colour
    3. a linear layer, 6 -> 11, then ReLU: N, and for k = 1..5 the running
       total P_k = n_o + ... + n_k twice, with bias 0 and bias -1
    4. a linear layer, 11 -> 1: 6 relu(N) - sum_k (relu(P_k) - relu(P_k - 1)).
       Each bracket is the step gadget, 1 if P_k >= 1 and 0 if P_k = 0

Usage: python3 day02_network.py [input.txt]    (no file: runs the puzzle's examples)
"""
import sys

COLOURS = 'roygbv'
EXAMPLES = {'obbvb': 16, 'roygbv': 11, 'vbgyor': 30, 'vvvvvv': 35}
EXAMPLES_2 = {'rybryb': 32, 'vrvbvg': 33, 'groovyyoyo': 55, 'roygbvroygbvroygbv': 103}


def relu(v):
    return [max(0.0, x) for x in v]


def linear(weights, bias, v):
    """y = W v + b, with W given as a list of rows."""
    return [sum(w * x for w, x in zip(row, v)) + b for row, b in zip(weights, bias)]


def one_hot(ids, size):
    """Embedding layer: each letter becomes a row with a single 1."""
    return [[1.0 if j == i else 0.0 for j in range(size)] for i in ids]


def conv1d(kernel, bias, rows):
    """kernel[out][tap][in]: each output row reads len(kernel[0]) neighbouring input rows."""
    k = len(kernel[0])
    return [[sum(w * x for tap, row in zip(taps, rows[t:t + k]) for w, x in zip(tap, row)) + b
             for taps, b in zip(kernel, bias)]
            for t in range(len(rows) - k + 1)]


def sum_pool(rows):
    return [sum(col) for col in zip(*rows)]


def weights():
    """The hand-set weights: a pair detector per (a, b), and the distance table."""
    pairs = [(a, b) for a in range(6) for b in range(6)]
    kernel = [[[1.0 if j == a else 0.0 for j in range(6)],          # tap 0: the earlier letter
               [1.0 if j == b else 0.0 for j in range(6)]]          # tap 1: the later letter
              for a, b in pairs]
    bias = [-1.0] * len(pairs)
    distance = [[float((b - a - 1) % 6 + 1) for a, b in pairs]]      # linear layer: pair -> steps
    return kernel, bias, distance


def network(program):
    ids = [0] + [COLOURS.index(c) for c in program]                 # the robot starts on red
    kernel, bias, distance = weights()

    x = one_hot(ids, 6)                                             # layer 1
    pairs = [relu(row) for row in conv1d(kernel, bias, x)]          # layer 2: one-hot pair per move
    steps = [linear(distance, [0.0], row) for row in pairs]         # layer 3: distance per move
    return sum_pool(steps)[0]                                       # layer 4: total


def weights_2():
    """Part 2: N and the running totals P_1..P_5 (each twice, biases 0 and -1), then the readout."""
    hidden_w, hidden_b, out_w = [[1.0] * 6], [0.0], [6.0]           # relu(N), weight 6
    for k in range(1, 6):
        row = [1.0 if 1 <= j <= k else 0.0 for j in range(6)]      # P_k = n_o + ... + n_k
        hidden_w += [row, row]
        hidden_b += [0.0, -1.0]                                     # relu(P_k), relu(P_k - 1)
        out_w += [-1.0, 1.0]                                        # minus the step
    return hidden_w, hidden_b, [out_w]


def network_2(program):
    ids = [COLOURS.index(c) for c in program]
    hidden_w, hidden_b, out_w = weights_2()

    counts = sum_pool(one_hot(ids, 6))                              # layers 1-2: colour counts
    hidden = relu(linear(hidden_w, hidden_b, counts))               # layer 3: N and the steps' halves
    return linear(out_w, [0.0], hidden)[0]                          # layer 4: 6N - shortfall


def main():
    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            program = ''.join(c for c in f.read() if c in COLOURS)
        print(f'part 1: {round(network(program))}')
        print(f'part 2: {round(network_2(program))}')
        return
    for net, examples in ((network, EXAMPLES), (network_2, EXAMPLES_2)):
        for program, expected in examples.items():
            answer = round(net(program))
            print(f'{program}: {answer}')
            assert answer == expected, (program, answer, expected)
    print('matches all eight example answers')


if __name__ == '__main__':
    main()
