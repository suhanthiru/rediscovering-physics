import Physics.Progress

/-!
Apply the general information bound to the exact trial in the opening figure.
The domain includes all admissible rational collisions. The five concrete
rows are observations in that domain, not an enumeration of it.
-/

namespace Physics.Worked

open Physics.Progress
set_option maxHeartbeats 4000000

abbrev Coeff := Vec (Fin 6)
abbrev Change := Row (Fin 6)

def coeff (a b c d e f : Rat) : Coeff := fun i =>
  match i.val with
  | 0 => a
  | 1 => b
  | 2 => c
  | 3 => d
  | 4 => e
  | _ => f

/-- Coordinates u, v, u², v², u³, v³. j is the impulse per unit heavy mass. -/
def collision (u v j : Rat) : Change :=
  let a := u - 2*j
  let b := v + j
  observation [(0, a-u), (1, b-v), (2, a*a-u*u), (3, b*b-v*v),
               (4, a*a*a-u*u*u), (5, b*b*b-v*v*v)]

def allowed (w : Change) : Prop :=
  ∃ u v e j : Rat, u ≥ v ∧ 0 ≤ e ∧ e ≤ 1 ∧
    3*j = (1+e)*(u-v) ∧ w = collision u v j

def a := collision 4 2 (4/3)
def b := collision 6 3 2
def c := collision 6 (-2) (16/3)
def d := collision 5 4 (2/3)
def reply := collision 0 (-1) (1/3)

def allVectors : Space (Fin 6) := fun _ => True
def one := cut allVectors a
def two := cut one b
def three := cut two c
def training := cut three d
def finalFit := cut training reply

def energy := coeff 0 0 1 2 0 0
def momentum := coeff 1 2 0 0 0 0

/-- Each of the four restricted examples raises the rank. The vectors
are witnesses of independence, without any claim about the search order. -/
theorem restricted : Trace allowed allVectors training 4 := by
  refine .refute (x := coeff 0 0 0 0 0 1) (u := a) ?_ trivial ?_ ?_
  · exact ⟨4, 2, 1, 4/3, by decide +kernel, by decide +kernel, by decide +kernel, by decide +kernel, rfl⟩
  · decide +kernel
  refine .refute (x := coeff 8 0 0 3 0 0) (u := b) ?_ ?_ ?_ ?_
  · exact ⟨6, 3, 1, 2, by decide +kernel, by decide +kernel, by decide +kernel, by decide +kernel, rfl⟩
  · exact ⟨trivial, by decide +kernel⟩
  · decide +kernel
  refine .refute (x := coeff 208 0 (-65) 0 6 0) (u := c) ?_ ?_ ?_ ?_
  · exact ⟨6, -2, 1, 16/3, by decide +kernel, by decide +kernel, by decide +kernel, by decide +kernel, rfl⟩
  · exact ⟨⟨trivial, by decide +kernel⟩, by decide +kernel⟩
  · decide +kernel
  refine .refute (x := coeff 272 0 (-85) 0 (-11) (-40)) (u := d) ?_ ?_ ?_ ?_
  · exact ⟨5, 4, 1, 2/3, by decide +kernel, by decide +kernel, by decide +kernel, by decide +kernel, rfl⟩
  · exact ⟨⟨⟨trivial, by decide +kernel⟩, by decide +kernel⟩, by decide +kernel⟩
  · decide +kernel
  exact .stop _

theorem energy_fits : training energy :=
  ⟨⟨⟨⟨trivial, by decide +kernel⟩, by decide +kernel⟩, by decide +kernel⟩, by decide +kernel⟩

theorem residual : reply.eval energy = -2/3 := by decide +kernel

theorem counterexample : Trace allowed training finalFit 1 := by
  refine .refute (x := energy) (u := reply) ?_ energy_fits ?_ (.stop _)
  · exact ⟨0, -1, 0, 1/3, by decide +kernel, by decide +kernel, by decide +kernel, by decide +kernel, rfl⟩
  · decide +kernel

theorem momentum_law : laws allowed momentum := by
  intro w ok
  obtain ⟨u,v,e,j,_,_,_,_,rfl⟩ := ok
  change (u - 2*j-u)*1 + ((v+j-v)*2 + (_*0 + (_*0 + (_*0 + (_*0 + 0))))) = 0
  grind


theorem surviving_shape {x : Coeff} (h : finalFit x) :
    x 1 = 2 * x 0 ∧ x 2 = 0 ∧ x 3 = 0 ∧ x 4 = 0 ∧ x 5 = 0 := by
  obtain ⟨⟨⟨⟨_,ha⟩, hb⟩, hc⟩, hd⟩ := h.1
  have he := h.2
  simp only [a,b,c,d,reply,collision,observation,weighted] at ha hb hc hd he
  grind

theorem fitted : Spans finalFit [momentum] := by
  intro x
  have retain : ∀ y, laws allowed y → finalFit y :=
    fun _ hy => counterexample.retains hy (restricted.retains hy trivial)
  constructor
  · intro hx
    obtain ⟨h1, h2, h3, h4, h5⟩ := surviving_shape hx
    have clean : add zero (x 0) momentum = x := by
      funext i
      have cases : i = 0 ∨ i = 1 ∨ i = 2 ∨ i = 3 ∨ i = 4 ∨ i = 5 := by omega
      rcases cases with rfl|rfl|rfl|rfl|rfl|rfl
      · change 0 + x 0 * 1 = x 0
        grind
      · change 0 + x 0 * 2 = x 1
        grind
      · change 0 + x 0 * 0 = x 2
        grind
      · change 0 + x 0 * 0 = x 3
        grind
      · change 0 + x 0 * 0 = x 4
        grind
      · change 0 + x 0 * 0 = x 5
        grind
    exact clean ▸ (Span.addMem (x 0) .zeroMem (.gen (show momentum ∈ [momentum] by simp)))
  · intro hx
    apply retain
    intro w ok
    apply hx.vanishes
    intro g hg
    have eq : g = momentum := by simpa using hg
    rw [eq]
    exact momentum_law _ ok

/-- A single extra observation is both sufficient and necessary to
identify the complete space of laws in this six-column dictionary. -/
theorem one_is_optimal :
    finalFit = laws allowed ∧ Dim (laws allowed) 1 ∧
    ∀ extras, (∀ u ∈ extras, allowed u) →
      fitRows training extras = laws allowed → 1 ≤ extras.length := by
  have passes : ∀ g ∈ [momentum], laws allowed g := by
    intro g hg
    have eq : g = momentum := by simpa using hg
    rw [eq]
    exact momentum_law
  have result := optimal restricted counterexample fitted passes
  exact ⟨result.1, result.2.2.1, result.2.2.2⟩

end Physics.Worked
