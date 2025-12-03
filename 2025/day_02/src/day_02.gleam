import gleam/int
import gleam/list
import gleam/set
import gleam/string
import simplifile

pub type Range {
  Range(min: Int, max: Int)
}

pub fn main() {
  let assert Ok(input) = simplifile.read(from: "input.txt")

  input
  |> parse_ranges
  |> solve_part_one
  |> echo

  input
  |> parse_ranges
  |> solve_part_two
  |> echo
}

fn parse_ranges(input: String) -> List(Range) {
  input
  |> string.trim
  |> string.split(on: ",")
  |> list.map(fn(raw_range) {
    let assert Ok(#(a, b)) = string.split_once(raw_range, on: "-")
    let assert Ok(min) = int.parse(a)
    let assert Ok(max) = int.parse(b)

    Range(min:, max:)
  })
  |> list.sort(fn(a, b) { int.compare(a.min, b.min) })
}

fn solve_part_one(ranges: List(Range)) -> Int {
  let search_limit = calculate_search_limit(ranges)

  list.range(0, search_limit)
  |> list.map(fn(n) {
    let s = int.to_string(n)
    let assert Ok(num) = int.parse(s <> s)
    num
  })
  |> list.filter(fn(num) {
    list.any(ranges, fn(range) { num >= range.min && num <= range.max })
  })
  |> int.sum()
}

fn solve_part_two(ranges: List(Range)) -> Int {
  let assert Ok(last_range) = list.last(ranges)
  let limit = last_range.max

  let search_limit = calculate_search_limit(ranges)
  list.range(1, search_limit)
  |> list.flat_map(generate_repeats(_, limit))
  |> set.from_list
  |> set.fold(from: 0, with: fn(current_sum, num) {
    let is_valid =
      list.any(ranges, fn(range) { num >= range.min && num <= range.max })
    case is_valid {
      True -> current_sum + num
      False -> current_sum
    }
  })
}

fn calculate_search_limit(ranges: List(Range)) -> Int {
  let assert Ok(last_range) = list.last(ranges)
  let max = last_range.max

  let str = int.to_string(max)
  let len = string.length(str)

  let digits_to_keep = { len + 1 } / 2

  let assert Ok(limit) =
    str
    |> string.slice(0, digits_to_keep)
    |> int.parse

  limit
}

pub fn generate_repeats(seed: Int, limit: Int) -> List(Int) {
  let seed_str = int.to_string(seed)
  let seed_len = string.length(seed_str)

  let limit_len = string.length(int.to_string(limit))
  let max_repeats = { limit_len / seed_len } + 1

  list.range(2, max_repeats)
  |> list.map(fn(count) {
    seed_str
    |> list.repeat(count)
    |> string.concat
  })
  |> list.map(int.parse)
  |> list.filter_map(fn(res) {
    case res {
      Ok(n) if n <= limit -> Ok(n)
      _ -> Error(Nil)
    }
  })
}
