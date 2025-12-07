import gleam/int
import gleam/list
import gleam/string
import simplifile

pub fn main() {
  let assert Ok(contents) = simplifile.read(from: "input.txt")
  let moves = parse_moves(contents)

  let part_one = count_landings(moves)
  echo part_one

  let part_two = count_crossings(moves)
  echo part_two
}

pub fn parse_moves(input: String) -> List(Int) {
  input
  |> string.split(on: "\n")
  |> list.filter(fn(x) { !string.is_empty(x) })
  |> list.map(fn(line) {
    let assert Ok(#(direction, number_str)) = string.pop_grapheme(line)
    let assert Ok(amount) = int.parse(number_str)
    case direction {
      "R" -> amount
      "L" -> -amount
      _ -> panic as "Unexpected direction letter"
    }
  })
}

pub fn count_landings(moves: List(Int)) -> Int {
  let inital_state = #(50, 0)

  let #(_, zero_hits) =
    list.fold(moves, inital_state, fn(state, move) {
      let #(current_val, zeros_seen) = state

      let raw_val = current_val + move
      let new_val = wrap(raw_val, 100)

      let new_zeros_seen = case new_val {
        0 -> zeros_seen + 1
        _ -> zeros_seen
      }

      #(new_val, new_zeros_seen)
    })

  zero_hits
}

pub fn count_crossings(moves: List(Int)) -> Int {
  let initial_state = #(50, 0)

  let #(_, total_clicks) =
    list.fold(moves, initial_state, fn(state, move) {
      let #(current_pos, clicks) = state
      let end_pos = current_pos + move

      let assert Ok(upper) =
        int.floor_divide(int.max(current_pos, end_pos), 100)
      let assert Ok(lower) =
        int.floor_divide(int.min(current_pos, end_pos) - 1, 100)
      let count = upper - lower

      let actual_crossings = case current_pos {
        0 -> count - 1
        _ -> count
      }

      let new_pos = wrap(end_pos, 100)
      #(new_pos, clicks + actual_crossings)
    })

  total_clicks
}

// Helper: Standard mathematical modulo that handles negatives
fn wrap(n: Int, max: Int) -> Int {
  let remainder = n % max
  case remainder < 0 {
    True -> remainder + max
    False -> remainder
  }
}
