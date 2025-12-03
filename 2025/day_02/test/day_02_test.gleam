import day_02.{generate_repeats}
import gleeunit
import gleeunit/should

pub fn main() -> Nil {
  gleeunit.main()
}

// gleeunit test functions end in `_test`
pub fn hello_world_test() {
  let name = "Joe"
  let greeting = "Hello, " <> name <> "!"

  assert greeting == "Hello, Joe!"
}

pub fn standard_case_test() {
  // Seed 12, limit 3435
  // 12 repeated is 1212. Next is 121212 (too big).
  generate_repeats(12, 3435)
  |> should.equal([1212])
}

pub fn multiple_results_test() {
  // Seed 5, limit 6000
  // 55, 555, 5555 are all <= 6000
  generate_repeats(5, 6000)
  |> should.equal([55, 555, 5555])
}

pub fn exact_limit_match_test() {
  // Seed 12, limit 121212
  // Should include 1212 and 121212
  generate_repeats(12, 121_212)
  |> should.equal([1212, 121_212])
}

pub fn limit_too_small_test() {
  // Seed 12, limit 10
  // Even the first repeat (1212) is > 10. Should return empty list.
  generate_repeats(12, 10)
  |> should.equal([])
}

pub fn single_digit_seed_test() {
  // Seed 1, limit 115
  // 11, 111
  generate_repeats(1, 115)
  |> should.equal([11, 111])
}

pub fn large_seed_test() {
  // Seed 12345, limit 999999999
  // 1234512345 (10 digits) is > limit (9 digits) ? No wait.
  // 12345 repeated is 1234512345 (value ~1.2 billion).
  // If limit is 100,000,000, it should be empty.
  generate_repeats(12_345, 100_000_000)
  |> should.equal([])
}
