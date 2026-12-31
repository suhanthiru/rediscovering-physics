import Physics.Worked
open Physics.Worked

/- Export exact residual rows from the formal model for comparison with
the archived trial. Probing the six unit vectors fixes each linear row. -/
def encode (r : Rat) : String := s!"{r.num}/{r.den}"

def main : IO Unit := do
  let columns := List.finRange 6
  for row in [a, b, c, d, reply] do
    let entries := columns.map fun i =>
      encode (row.eval (fun j => if i = j then 1 else 0))
    IO.println (String.intercalate "," entries)
  for vector in [energy, momentum] do
    IO.println (String.intercalate "," (columns.map fun i => encode (vector i)))
  IO.println (encode (reply.eval energy))
