import day_01
import gleeunit
import gleeunit/should

pub fn main() -> Nil {
  gleeunit.main()
}

pub fn part_one_test() {
  let input = "L68\nL30\nR48\nL5\nR60\nL55\nL1\nL99\nR14\nL82"
  let moves = day_01.parse_moves(input)
  let result = day_01.count_landings(moves)
  should.equal(result, 3)
}

pub fn part_two_test() {
  let input = "L68\nL30\nR48\nL5\nR60\nL55\nL1\nL99\nR14\nL82"
  let moves = day_01.parse_moves(input)
  let result = day_01.count_crossings(moves)
  should.equal(result, 6)
}
