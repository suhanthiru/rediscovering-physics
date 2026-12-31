import Std

/-!
Rational certificates for two disjoint levels in two coordinate boxes.
The separate QF_NRA check works over reals. No floating-point operations
or assumptions about the physical origin of these vectors enter here.
-/
namespace Physics

/-- A bound at both endpoints bounds the linear function on the segment. -/
theorem endpoint {a b x y M : Rat} (hx : a ≤ x ∧ x ≤ b)
    (ha : a*y ≤ M) (hb : b*y ≤ M) : x*y ≤ M := by
  rcases (Rat.le_total (a := 0) (b := y)) with pos | neg
  · exact Rat.le_trans (Rat.mul_le_mul_of_nonneg_right hx.2 pos) hb
  · have h := Rat.mul_le_mul_of_nonneg_right hx.1 (show 0 ≤ -y by grind)
    grind

/-- A bilinear product reaches its maximum at a corner. -/
theorem rectangle {a b c d x y M : Rat} (hx : a ≤ x ∧ x ≤ b) (hy : c ≤ y ∧ y ≤ d)
    (corner : a*c ≤ M ∧ a*d ≤ M ∧ b*c ≤ M ∧ b*d ≤ M) : x*y ≤ M := by
  apply endpoint hx
  · rw [Rat.mul_comm]
    apply endpoint hy <;> grind
  · rw [Rat.mul_comm]
    apply endpoint hy <;> grind

structure Vec where
  x : Rat
  y : Rat
  u : Rat
  v : Rat

def Vec.L (s : Vec) := s.x*s.v - s.y*s.u
def close (x a e : Rat) := a-e ≤ x ∧ x ≤ a+e
def within (s a : Vec) (e : Rat) :=
  close s.x a.x e ∧ close s.y a.y e ∧ close s.u a.u e ∧ close s.v a.v e

def corners (a b e M : Rat) :=
  (a-e)*(b-e) ≤ M ∧ (a-e)*(b+e) ≤ M ∧ (a+e)*(b-e) ≤ M ∧ (a+e)*(b+e) ≤ M

instance (a b e M : Rat) : Decidable (corners a b e M) := by
  unfold corners
  infer_instance

theorem separate {s t a b : Vec} {e p q r w : Rat}
    (hs : within s a e) (ht : within t b e)
    (hp : corners (-a.x) a.v e p) (hq : corners a.y a.u e q)
    (hr : corners b.x b.v e r) (hw : corners (-b.y) b.u e w)
    (gap : p+q+r+w < 0) : t.L < s.L := by
  rcases hs with ⟨hx,hy,hu,hv⟩
  rcases ht with ⟨gx,gy,gu,gv⟩
  have hnx : close (-s.x) (-a.x) e := by unfold close at *; grind
  have gny : close (-t.y) (-b.y) e := by unfold close at *; grind
  have xp := rectangle hnx hv hp
  have xq := rectangle hy hu hq
  have xr := rectangle gx gv hr
  have xw := rectangle gny gu hw
  unfold Vec.L
  grind

end Physics
