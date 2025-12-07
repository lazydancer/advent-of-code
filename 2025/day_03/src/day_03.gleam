import gleam/int
import gleam/list
import gleam/string
import simplifile

pub fn main() -> Int {
  let assert Ok(input) = simplifile.read(from: "input.txt")
  let batteries = parse_batteries(input)

  batteries
  |> solve
  |> echo

  batteries
  |> solve_part2
  |> echo
}

pub fn parse_batteries(input: String) -> List(String) {
  input
  |> string.split("\n")
  |> list.filter(fn(x) { !string.is_empty(x) })
  |> list.map(fn(x) { string.trim(x) })
}

pub fn solve(batteries: List(String)) -> Int {
  batteries
  |> list.map(maximize_joltage)
  |> int.sum
}

pub fn maximize_joltage(battery: String) -> Int {
  let numbers =
    battery
    |> string.to_graphemes
    |> list.filter_map(int.parse)

  find_max(numbers, 0)
}

fn find_max(battery: List(Int), current_max: Int) -> Int {
  case battery {
    [first, ..rest] if rest != [] -> {
      let assert Ok(max_rest) = list.max(rest, int.compare)
      let potential = first * 10 + max_rest

      find_max(rest, int.max(current_max, potential))
    }
    _ -> current_max
  }
}

pub fn solve_part2(batteries: List(String)) -> Int {
  batteries
  |> list.map(fn(battery) {
    let digits =
      battery
      |> string.to_graphemes
      |> list.filter_map(int.parse)

    max_k_digit_number(digits, 12)
  })
  |> int.sum
}

fn max_k_digit_number(digits: List(Int), k: Int) -> Int {
  let len = list.length(digits)
  let removable = len - k

  let #(stack, remaining) =
    list.fold(digits, #([], removable), fn(state, digit) {
      let #(stack, remaining) = state

      let #(new_stack, new_remaining) = pop_smaller(stack, remaining, digit)
      #([digit, ..new_stack], new_remaining)
    })

  let kept_digits =
    stack
    |> list.drop(remaining)
    |> list.reverse()

  // digits to int
  list.fold(kept_digits, 0, fn(acc, digit) { acc * 10 + digit })
}

fn pop_smaller(
  stack: List(Int),
  remaining: Int,
  digit: Int,
) -> #(List(Int), Int) {
  case stack {
    [top, ..rest] if remaining > 0 && top < digit ->
      pop_smaller(rest, remaining - 1, digit)
    _ -> #(stack, remaining)
  }
}
