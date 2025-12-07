import day_03.{parse_batteries, solve, solve_part2}
import gleeunit

pub fn main() -> Nil {
  gleeunit.main()
}

// gleeunit test functions end in `_test`
pub fn hello_world_test() {
  let name = "Joe"
  let greeting = "Hello, " <> name <> "!"

  assert greeting == "Hello, Joe!"
}

pub fn four_battery_test() {
  let input =
    "987654321111111
    811111111111119
    234234234234278
    818181911112111"

  input
  |> parse_batteries
  |> solve
  |> echo
}

pub fn part_2_test() {
  let input =
    "987654321111111
    811111111111119
    234234234234278
    818181911112111"
    |> parse_batteries
    |> solve_part2
    |> echo
}
