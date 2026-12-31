import Std

/-!
A six-cell automaton. The six bits from most to least significant are a through f.
Classify *all* conserved observables, with an arbitrary codomain, by exhibiting
one recurrent representative per class. No polynomial assumption is needed.
-/
namespace Physics.Ring

abbrev State := Fin 64

def bit (s : State) (n : Nat) : Nat := (s.val / 2^n) % 2

def cell (left self right : Nat) : Nat :=
  if self == 0 then left else right

def step (closed : Bool) (s : State) : State :=
  let a := bit s 5
  let b := bit s 4
  let c := bit s 3
  let d := bit s 2
  let e := bit s 1
  let f := bit s 0
  let code :=
    32 * cell (if closed then f else 0) a b +
    16 * cell a b c + 8 * cell b c d + 4 * cell c d e +
    2 * cell d e f + cell e f (if closed then a else 0)
  ⟨code % 64, Nat.mod_lt _ (by decide)⟩

def key (s : State) : Nat × Nat × Nat :=
  let a := bit s 5
  let b := bit s 4
  let c := bit s 3
  let d := bit s 2
  let e := bit s 1
  let f := bit s 0
  let n := a+b+c+d+e+f
  let j := a*d + b*e + c*f + a*b*c + b*c*d + c*d*e + d*e*f + e*f*a + f*a*b + a*c*e + b*d*f
  let k := a*d*b*e + a*d*c*f + b*e*c*f
  (n,j,k)

def representative : Nat × Nat × Nat → State
  | (0,0,0) => 0
  | (1,0,0) => 1
  | (2,0,0) => 5
  | (2,1,0) => 9
  | (3,1,0) => 21
  | (4,3,0) => 23
  | (4,2,1) => 27
  | (5,6,1) => 31
  | (6,11,3) => 63
  | _ => 0

/-- An untrusted path length for each state. The kernel checks every entry. -/
def distance (s : State) : Nat :=
  [0,0,1,6,2,0,1,2,3,0,1,2,2,2,3,6,4,4,1,2,2,0,3,0,3,3,1,0,2,4,5,0,
   5,5,5,3,2,3,1,1,3,1,1,1,2,1,5,1,4,2,2,2,2,2,2,2,3,3,3,3,4,4,5,0].getD s.val 0

def walk (closed : Bool) : Nat → State → State
  | 0, s => s
  | n+1, s => walk closed n (step closed s)

set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

theorem key_preserved : ∀ s, key (step true s) = key s := by
  decide +kernel

theorem reaches_representative :
    ∀ s, walk true (distance s) s = representative (key s) := by
  decide +kernel

theorem open_drains : ∀ s, walk false 11 s = 0 := by
  decide +kernel

theorem walk_const {α : Type} {f : State → α} {closed : Bool}
    (h : ∀ s, f (step closed s) = f s) (n : Nat) (s : State) :
    f (walk closed n s) = f s := by
  induction n generalizing s with
  | zero => rfl
  | succ n ih => rw [walk, ih, h]

/-- Every invariant factors through (N,J,K), even for non-numerical outputs. -/
theorem classify {α : Type} (f : State → α) :
    (∀ s, f (step true s) = f s) ↔
    (∀ s t, key s = key t → f s = f t) := by
  constructor
  · intro h s t eq
    rw [← walk_const h (distance s) s, ← walk_const h (distance t) t,
        reaches_representative, reaches_representative, eq]
  · intro h s
    exact h _ _ (key_preserved s)

theorem classify_open {α : Type} (f : State → α) :
    (∀ s, f (step false s) = f s) ↔ (∀ s, f s = f 0) := by
  constructor
  · intro h s
    rw [← walk_const h 11 s, open_drains]
  · intro h s
    exact (h _).trans (h _).symm

/-- N and J alone determine K. The degree-four direction is useful for
    linear independence, but adds no information beyond this pair. -/
theorem quartic_identity : ∀ s : State,
    let (n,j,k) := key s
    24*k + 12*n*j = 24*j + n*(n-1)*(n-1)*(n-2) := by
  decide +kernel

def pair (s : State) := ((key s).1, (key s).2.1)

theorem pair_complete (s t : State) (h : pair s = pair t) : key s = key t := by
  have hs := quartic_identity s
  have ht := quartic_identity t
  unfold pair at h
  cases hx : key s with
  | mk n u =>
    cases u with
    | mk j k =>
      cases hy : key t with
      | mk m v =>
        cases v with
        | mk l w =>
          rw [hx, hy] at h
          rw [hx] at hs
          rw [hy] at ht
          simp only [Prod.mk.injEq] at h
          obtain ⟨rfl, rfl⟩ := h
          have : k = w := by omega
          rw [this]

theorem classify_pair {α : Type} (f : State → α) :
    (∀ s, f (step true s) = f s) ↔
    (∀ s t, pair s = pair t → f s = f t) := by
  constructor
  · exact fun h s t eq => (classify f).mp h s t (pair_complete s t eq)
  · intro h s
    apply h
    unfold pair
    rw [key_preserved]

/-- All multilinear polynomials through degree two. Individual squares can be
    absorbed into the corresponding linear term because the inputs are bits. -/
def quadratic (z : Rat) (l : Nat → Rat) (m : Nat → Nat → Rat) (s : State) : Rat :=
  let x := fun i => (bit s i : Rat)
  let cross := fun i j => m i j * x i * x j
  z + l 5 * x 5 + l 4 * x 4 + l 3 * x 3 + l 2 * x 2 + l 1 * x 1 + l 0 * x 0 +
  cross 5 4 + cross 5 3 + cross 5 2 + cross 5 1 + cross 5 0 +
  cross 4 3 + cross 4 2 + cross 4 1 + cross 4 0 +
  cross 3 2 + cross 3 1 + cross 3 0 + cross 2 1 + cross 2 0 + cross 1 0

theorem no_quadratic_separator (z : Rat) (l : Nat → Rat) (m : Nat → Nat → Rat)
    (h : ∀ s, quadratic z l m (step true s) = quadratic z l m s) :
    quadratic z l m 36 = quadratic z l m 40 := by
  have eq := (classify_pair _).mp h
  have h₃ := eq 52 56 (by decide +kernel)
  have h₂ := eq 20 24 (by decide +kernel)
  have h₁ := eq 8 4 (by decide +kernel)
  clear h eq
  have v52 : (52 : State).val = 52 := rfl
  have v56 : (56 : State).val = 56 := rfl
  have v20 : (20 : State).val = 20 := rfl
  have v24 : (24 : State).val = 24 := rfl
  have v8 : (8 : State).val = 8 := rfl
  have v4 : (4 : State).val = 4 := rfl
  have v36 : (36 : State).val = 36 := rfl
  have v40 : (40 : State).val = 40 := rfl
  simp [quadratic, bit, v52, v56, v20, v24, v8, v4, v36, v40] at h₃ h₂ h₁ ⊢
  grind

/-- 100100 and 101000 have two particles, but only the first pair is opposite. -/
theorem cubic_separator :
    (∀ s, (pair (step true s)).2 = (pair s).2) ∧
    (pair 36).1 = (pair 40).1 ∧ (pair 36).2 ≠ (pair 40).2 := by
  refine ⟨?_, by decide +kernel⟩
  intro s
  unfold pair
  rw [key_preserved]

end Physics.Ring
