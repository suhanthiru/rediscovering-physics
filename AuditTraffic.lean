import Physics.Traffic
open Physics.Ring

/-- Export the kernel-checked model's 64 inputs for comparison with Python. -/
def main : IO Unit := do
  for s in List.finRange 64 do
    let (n,j,k) := key s
    let r := representative (key s)
    IO.println s!"{s.val},{(step true s).val},{(step false s).val},{n},{j},{k},{r.val},{distance s}"
