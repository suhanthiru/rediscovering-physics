import Std

/-!
# What a counterexample removes

A candidate is a rational coefficient vector. An observation evaluates a
linear functional on that vector. No assumption is made about the number
of coordinates, the plant, the feature map or the procedure that found the
observation. Only the current candidate space must be finitely generated.

Dimension is defined as the minimum length of a spanning list. This file
uses no rank-nullity theorem. It constructs a spanning list one element
shorter, then shows that any shorter list would contradict minimality.
-/
namespace Physics.Progress

variable {ι : Type}

abbrev Vec (ι : Type) := ι → Rat
abbrev Space (ι : Type) := Vec ι → Prop

def zero : Vec ι := fun _ => 0
def add (x : Vec ι) (a : Rat) (y : Vec ι) : Vec ι := fun i => x i + a * y i

structure Row (ι : Type) where
  eval : Vec ι → Rat
  atZero : eval zero = 0
  linear : ∀ x a y, eval (add x a y) = eval x + a * eval y

inductive Span (bs : List (Vec ι)) : Vec ι → Prop where
  | zeroMem : Span bs zero
  | gen {v} : v ∈ bs → Span bs v
  | addMem {x y} (a : Rat) : Span bs x → Span bs y → Span bs (add x a y)

def Spans (V : Space ι) (bs : List (Vec ι)) : Prop := ∀ v, V v ↔ Span bs v

structure Dim (V : Space ι) (n : Nat) : Prop where
  existsBasis : ∃ bs, Spans V bs ∧ bs.length = n
  minimal : ∀ bs, Spans V bs → n ≤ bs.length

def cut (V : Space ι) (t : Row ι) : Space ι := fun v => V v ∧ t.eval v = 0

variable {V W : Space ι} {bs cs : List (Vec ι)} {n m : Nat} {t : Row ι}
variable {v p : Vec ι}

theorem Dim.unique (h : Dim V n) (h' : Dim V m) : n = m := by
  obtain ⟨b, hb, lb⟩ := h.existsBasis
  obtain ⟨c, hc, lc⟩ := h'.existsBasis
  have := h.minimal c hc
  have := h'.minimal b hb
  omega

theorem Span.subset (hv : Span bs v) (h : ∀ g ∈ bs, Span cs g) : Span cs v := by
  induction hv with
  | zeroMem => exact .zeroMem
  | gen member => exact h _ member
  | addMem a _ _ ix iy => exact .addMem a ix iy

theorem Span.vanishes (hv : Span bs v) (h : ∀ g ∈ bs, t.eval g = 0) :
    t.eval v = 0 := by
  induction hv with
  | zeroMem => exact t.atZero
  | gen member => exact h _ member
  | addMem a _ _ ix iy =>
    rw [t.linear, ix, iy]
    grind

theorem pivot (h : Spans V bs) (hv : V v) (bad : t.eval v ≠ 0) :
    ∃ g ∈ bs, t.eval g ≠ 0 := by
  apply Classical.byContradiction
  intro miss
  apply bad
  apply ((h v).mp hv).vanishes
  intro g member
  apply Classical.byContradiction
  intro ne
  exact miss ⟨g, member, ne⟩

/-- Subtract the unique multiple of the pivot that kills the new residual. -/
def project (t : Row ι) (p x : Vec ι) : Vec ι :=
  add x (-(t.eval x * (t.eval p)⁻¹)) p

theorem project_zero (t : Row ι) (p : Vec ι) : project t p zero = zero := by
  funext i
  unfold project add
  rw [t.atZero]
  grind

theorem project_self (hp : t.eval p ≠ 0) : project t p p = zero := by
  funext i
  unfold project add zero
  rw [Rat.mul_inv_cancel _ hp]
  grind

theorem project_linear (t : Row ι) (p x y : Vec ι) (a : Rat) :
    project t p (add x a y) = add (project t p x) a (project t p y) := by
  funext i
  unfold project
  rw [t.linear]
  unfold add
  grind

theorem project_fixed (h : t.eval v = 0) (p : Vec ι) : project t p v = v := by
  funext i
  unfold project add
  rw [h]
  grind

theorem project_kills (hp : t.eval p ≠ 0) (x : Vec ι) : t.eval (project t p x) = 0 := by
  unfold project
  rw [t.linear]
  have := Rat.inv_mul_cancel _ hp
  grind

theorem project_restore (t : Row ι) (p x : Vec ι) :
    add (project t p x) (t.eval x * (t.eval p)⁻¹) p = x := by
  funext i
  unfold project add
  grind

theorem Span.projected (hv : Span bs v) (ht : ∀ g ∈ bs, Span cs (project t p g)) :
    Span cs (project t p v) := by
  induction hv with
  | zeroMem => rw [project_zero]; exact .zeroMem
  | gen member => exact ht _ member
  | addMem a _ _ ix iy =>
      rw [project_linear]
      exact .addMem a ix iy

/-- Upper bound. Delete one pivot and project all the other generators. -/
theorem shorter (h : Spans V bs) (mem : p ∈ bs) (hp : t.eval p ≠ 0) :
    ∃ cs, Spans (cut V t) cs ∧ cs.length + 1 = bs.length := by
  obtain ⟨left, right, rfl⟩ := List.append_of_mem mem
  let rest := left ++ right
  have restIn : ∀ g ∈ rest, g ∈ left ++ p :: right := by
    intro g hg
    simp only [rest, List.mem_append] at hg
    simp only [List.mem_append, List.mem_cons]
    grind
  refine ⟨rest.map (project t p), ?_, ?_⟩
  · intro x
    constructor
    · intro hx
      rw [← project_fixed hx.2 p]
      apply ((h x).mp hx.1).projected
      intro g hg
      rcases List.mem_append.mp hg with a | a
      · exact .gen (List.mem_map.mpr ⟨g, List.mem_append.mpr (.inl a), rfl⟩)
      rcases List.mem_cons.mp a with rfl | a
      · rw [project_self hp]
        exact .zeroMem
      exact .gen (List.mem_map.mpr ⟨g, List.mem_append.mpr (.inr a), rfl⟩)
    · intro hx
      constructor
      · apply (h x).mpr
        apply hx.subset
        intro g hg
        obtain ⟨y, hy, rfl⟩ := List.mem_map.mp hg
        exact .addMem _ (.gen (restIn y hy)) (.gen mem)
      · apply hx.vanishes
        intro g hg
        obtain ⟨y, _, rfl⟩ := List.mem_map.mp hg
        exact project_kills hp y
  · simp only [rest, List.length_map, List.length_append, List.length_cons]
    omega

/-- Lower bound. Adjoining one refuted vector to any spanning list of the
new space recovers the old space. -/
theorem extend (base : V zero) (closed : ∀ x a y, V x → V y → V (add x a y))
    (hc : Spans (cut V t) cs) (hp : V p) (bad : t.eval p ≠ 0) : Spans V (p :: cs) := by
  intro x
  constructor
  · intro hx
    have h : cut V t (project t p x) := ⟨closed _ _ _ hx hp, project_kills bad x⟩
    rw [← project_restore t p x]
    refine .addMem _ ?_ (.gen (List.mem_cons.mpr (.inl rfl)))
    apply ((hc _).mp h).subset
    intro g hg
    exact .gen (List.mem_cons.mpr (.inr hg))
  · intro hx
    induction hx with
    | zeroMem => exact base
    | gen member =>
      rcases List.mem_cons.mp member with rfl | m
      · exact hp
      exact ((hc _).mpr (.gen m)).1
    | addMem a _ _ ix iy => exact closed _ a _ ix iy

/-- Every admissible refutation costs exactly one free coefficient. -/
theorem drop_one (dim : Dim V n) (hv : V v) (bad : t.eval v ≠ 0) :
    ∃ m, Dim (cut V t) m ∧ m + 1 = n := by
  obtain ⟨b, hb, lb⟩ := dim.existsBasis
  obtain ⟨g, hg, ng⟩ := pivot hb hv bad
  obtain ⟨c, hc, lc⟩ := shorter hb hg ng
  refine ⟨c.length, ⟨⟨c, hc, rfl⟩, ?_⟩, lc.trans lb⟩
  intro d hd
  have base : V zero := (hb _).mpr .zeroMem
  have closed : ∀ x a y, V x → V y → V (add x a y) :=
    fun x a y hx hy => (hb _).mpr (.addMem a ((hb x).mp hx) ((hb y).mp hy))
  have bound := dim.minimal _ (extend base closed hd hv bad)
  rw [List.length_cons] at bound
  omega

/-- A dictionary row with any finite support. Entries can repeat and
unmentioned coordinates have zero weight. -/
def weighted : List (ι × Rat) → Vec ι → Rat
  | [], _ => 0
  | (i,w) :: rest, x => w * x i + weighted rest x

def observation (entries : List (ι × Rat)) : Row ι where
  eval := weighted entries
  atZero := by
    induction entries with
    | nil => rfl
    | cons e rest ih =>
      rcases e with ⟨i,w⟩
      rw [weighted, ih]
      unfold zero
      grind
  linear := by
    intro x a y
    induction entries with
    | nil => rw [weighted, weighted, weighted]; grind
    | cons e rest ih =>
      rcases e with ⟨i,w⟩
      rw [weighted, ih, weighted, weighted]
      unfold add
      grind

/-- Legal is the set of all physically permitted observations. A law is
any coefficient vector with zero residual on every legal row. -/
def laws (legal : Row ι → Prop) : Space ι :=
  fun x => ∀ t, legal t → t.eval x = 0

variable {legal : Row ι → Prop}

inductive Trace (legal : Row ι → Prop) : Space ι → Space ι → Nat → Prop where
  | stop (A : Space ι) : Trace legal A A 0
  | refute {A B : Space ι} {q : Nat} {x : Vec ι} {u : Row ι} :
      legal u → A x → u.eval x ≠ 0 →
      Trace legal (cut A u) B q → Trace legal A B (q+1)

theorem Trace.retains (history : Trace legal V W n) (honest : laws legal v)
    (start : V v) : W v := by
  induction history with
  | stop => exact start
  | refute valid _ _ _ ih => exact ih ⟨start, honest _ valid⟩

theorem Trace.dimension (history : Trace legal V W n) (dim : Dim V m) :
    ∃ k, Dim W k ∧ k + n = m := by
  induction history generalizing m with
  | stop => exact ⟨m, dim, rfl⟩
  | refute _ wasFit bad _ ih =>
    obtain ⟨d, hd, ld⟩ := drop_one dim wasFit bad
    obtain ⟨k, hk, lk⟩ := ih hd
    exact ⟨k, hk, by omega⟩

/-- Verifying a spanning list suffices. The reverse implication uses the
legality of all rows, rather than the absence of a failure on a holdout. -/
theorem finish (history : Trace legal V W n) (covers : ∀ x, laws legal x → V x)
    (fit : Spans W bs) (certified : ∀ g ∈ bs, laws legal g) : W = laws legal := by
  funext x
  apply propext
  constructor
  · intro hx u valid
    apply ((fit x).mp hx).vanishes
    exact fun g hg => certified g hg u valid
  · intro hx
    exact history.retains hx (covers _ hx)

/-- r counts the initial rank-increasing rows. q counts subsequent
counterexamples. k is the dimension of all valid laws in the dictionary.
The conclusion is equality, regardless of which refutations were chosen. -/
theorem exact_count {U : Space ι} {d r q k : Nat}
    (start : Dim U d) (covers : ∀ x, laws legal x → U x)
    (initial : Trace legal U V r) (active : Trace legal V W q)
    (fit : Spans W bs) (certified : ∀ g ∈ bs, laws legal g)
    (truth : Dim (laws legal) k) : r + q + k = d := by
  have fitAll : ∀ x, laws legal x → V x := fun x hx => initial.retains hx (covers x hx)
  have done := finish active fitAll fit certified
  obtain ⟨vDim, hv, lv⟩ := initial.dimension start
  obtain ⟨wDim, hw, lw⟩ := active.dimension hv
  rw [done] at hw
  have := hw.unique truth
  omega

def fitRows (A : Space ι) : List (Row ι) → Space ι
  | [] => A
  | u :: us => fitRows (cut A u) us

/-- Arbitrary initial observations may repeat. A row which refutes no
current candidate can be skipped without changing the final fit. -/
theorem compress (A : Space ι) (rows : List (Row ι)) (valid : ∀ u ∈ rows, legal u) :
    ∃ r, Trace legal A (fitRows A rows) r ∧ r ≤ rows.length := by
  induction rows generalizing A with
  | nil => exact ⟨0, .stop _, Nat.le_refl _⟩
  | cons u us ih =>
    have ok : ∀ z ∈ us, legal z := fun z hz => valid z (List.mem_cons.mpr (.inr hz))
    rw [fitRows, List.length_cons]
    by_cases changes : ∃ x, A x ∧ u.eval x ≠ 0
    · obtain ⟨x, hx, bad⟩ := changes
      obtain ⟨r, h, bound⟩ := ih (cut A u) ok
      exact ⟨r+1, .refute (valid u (by simp)) hx bad h, by omega⟩
    · have same : cut A u = A := by
        funext x
        apply propext
        unfold cut
        grind
      rw [same]
      obtain ⟨r, h, bound⟩ := ih A ok
      exact ⟨r, h, by omega⟩

/-- Any two progress-only traces with the same endpoints have equal length.
This also shows the initial r does not depend on a choice of generators. -/
theorem trace_length_unique {d : Nat} (dim : Dim V d)
    (h : Trace legal V W n) (h' : Trace legal V W m) : n = m := by
  obtain ⟨a, ha, la⟩ := h.dimension dim
  obtain ⟨b, hb, lb⟩ := h'.dimension dim
  have := ha.unique hb
  omega

/-- The zero space has the empty spanning list. -/
theorem dim_zero : Dim (fun x : Vec ι => x = zero) 0 := by
  constructor
  · refine ⟨[], ?_, rfl⟩
    intro v
    constructor
    · intro hv
      rw [hv]
      exact .zeroMem
    · intro hv
      induction hv with
      | zeroMem => rfl
      | gen member => simp at member
      | addMem a _ _ ix iy =>
        rw [ix, iy]
        funext i
        unfold zero add
        grind
  · intro b _
    omega

/-- Inverse step for constructing the coordinate space from zero. -/
theorem restore_dim (base : V zero) (closed : ∀ x a y, V x → V y → V (add x a y))
    (hp : V p) (bad : t.eval p ≠ 0) (dim : Dim (cut V t) n) : Dim V (n+1) := by
  obtain ⟨c, hc, lc⟩ := dim.existsBasis
  constructor
  · exact ⟨p :: c, extend base closed hc hp bad, by simp [lc]⟩
  · intro b hb
    obtain ⟨g, hg, ng⟩ := pivot hb hp bad
    obtain ⟨s, hs, ls⟩ := shorter hb hg ng
    have := dim.minimal s hs
    omega

def first (d n : Nat) : Space (Fin d) := fun x => ∀ i, n ≤ i.val → x i = 0

def coord {d : Nat} (i : Fin d) : Row (Fin d) where
  eval x := x i
  atZero := rfl
  linear _ _ _ := rfl

theorem dim_first (d n : Nat) (bound : n ≤ d) : Dim (first d n) n := by
  induction n with
  | zero =>
    have he : first d 0 = (fun x => x = zero) := by
      funext x
      apply propext
      constructor
      · intro h
        funext i
        exact h i (Nat.zero_le _)
      · intro h i _
        rw [h]
        rfl
    rw [he]
    exact dim_zero
  | succ n ih =>
    let j : Fin d := ⟨n, by omega⟩
    let unit : Vec (Fin d) := fun i => if i.val = n then 1 else 0
    have cutEq : cut (first d (n+1)) (coord j) = first d n := by
      funext x
      apply propext
      constructor
      · intro h i hi
        by_cases eq : i.val = n
        · have : i = j := Fin.ext eq
          rw [this]
          exact h.2
        exact h.1 i (by omega)
      · intro h
        exact ⟨fun i hi => h i (by omega), h j (Nat.le_refl _)⟩
    apply restore_dim (t := coord j) (p := unit)
    · intro i _
      rfl
    · intro x a y hx hy i hi
      unfold add
      rw [hx i hi, hy i hi]
      grind
    · intro i hi
      unfold unit
      rw [if_neg (by omega)]
    · change unit j ≠ 0
      unfold unit
      rw [if_pos (show j.val = n from rfl)]
      decide
    · rw [cutEq]
      exact ih (by omega)

/-- All d coefficients are free before the first observation. -/
theorem full_dim (d : Nat) : Dim (fun _ : Vec (Fin d) => True) d := by
  have h : first d d = fun _ => True := by
    funext x
    apply propext
    constructor
    · exact fun _ => trivial
    · intro _ i hi
      omega
  have result := dim_first d d (Nat.le_refl _)
  rw [h] at result
  exact result

/-- Sharp information bound for a d-feature search. Starting from the same
training constraints, even an alternative adaptive strategy that knows the
dynamics cannot give a shorter list of legal rows with the same null space.
This does not compare solver time or the power of non-observational proofs. -/
theorem optimal {d r q : Nat} {allowed : Row (Fin d) → Prop}
    {train final : Space (Fin d)} {basis : List (Vec (Fin d))}
    (initial : Trace allowed (fun _ => True) train r)
    (active : Trace allowed train final q)
    (fit : Spans final basis) (certified : ∀ g ∈ basis, laws allowed g) :
    final = laws allowed ∧ r + q ≤ d ∧ Dim (laws allowed) (d-r-q) ∧
    ∀ extras, (∀ u ∈ extras, allowed u) →
      fitRows train extras = laws allowed → q ≤ extras.length := by
  have honest : ∀ x, laws allowed x → train x :=
    fun _ hx => initial.retains hx trivial
  have done := finish active honest fit certified
  obtain ⟨m, htrain, h1⟩ := initial.dimension (full_dim d)
  obtain ⟨k, hfinal, h2⟩ := active.dimension htrain
  refine ⟨done, by omega, ?_, ?_⟩
  · rw [← done, show d-r-q = k by omega]
    exact hfinal
  · intro extras valid identifies
    obtain ⟨n, h, bound⟩ := compress train extras valid
    rw [identifies, ← done] at h
    have same := trace_length_unique htrain active h
    omega

/-- Exact d − r − k count when the invariant dimension k is given
independently, e.g. by the dictionary classification. -/
theorem cost {d r q k : Nat} {allowed : Row (Fin d) → Prop}
    {train final : Space (Fin d)} {basis : List (Vec (Fin d))}
    (initial : Trace allowed (fun _ => True) train r)
    (active : Trace allowed train final q)
    (fit : Spans final basis) (certified : ∀ g ∈ basis, laws allowed g)
    (dim : Dim (laws allowed) k) : q = d-r-k := by
  have := exact_count (full_dim d) (fun _ _ => trivial) initial active fit certified dim
  omega

end Physics.Progress
