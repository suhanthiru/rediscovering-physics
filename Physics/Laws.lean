import Std

/-!
Human-readable conservation and defect identities, over exact rationals.
The scalars are arbitrary, so step sizes, forces and expansion factors can
change at every step. No integration-error or floating-point assumption.
-/
namespace Physics

/-- V is terrain volume, C cumulative bank cut and D cumulative loose deposit. -/
theorem excavation (V C D q r : Rat) :
    V - q + r*q + (C+q) - (D+r*q) = V + C - D := by
  grind

/-- Spillage is precisely the defect of this observable. -/
theorem excavation_loss (V C D q r loss : Rat) :
    (V - q + r*q - loss + (C+q) - (D+r*q)) - (V+C-D) = -loss := by
  grind

/-- A central kick and a drift along the updated velocity preserve x v − y u. -/
theorem angular_momentum (x y u v k h : Rat) :
    (x+h*(u-k*x))*(v-k*y) - (y+h*(v-k*y))*(u-k*x) = x*v-y*u := by
  grind

/-- Updating position from the old velocity multiplies angular momentum. -/
theorem explicit_euler_defect (x y u v k h : Rat) :
    (x+h*u)*(v-k*y) - (y+h*v)*(u-k*x) - (x*v-y*u) = h*k*(x*v-y*u) := by
  grind

/-- Masses 1 and 2. Momentum is independent of restitution. -/
theorem momentum (u v j : Rat) : (u-2*j) + 2*(v+j) = u + 2*v := by
  grind

/-- Twice the kinetic energy. For a nontrivial approach the sign is
determined by e²−1. Multiplication by three avoids rounded division. -/
theorem kinetic_defect (u v j e : Rat) (impact : 3*j=(1+e)*(u-v)) :
    3*((u-2*j)^2 + 2*(v+j)^2 - (u^2+2*v^2)) = 2*(e^2-1)*(u-v)^2 := by
  grind

theorem elastic_energy (u v j : Rat) (elastic : 3*j=2*(u-v)) :
    (u-2*j)^2 + 2*(v+j)^2 = u^2+2*v^2 := by
  grind

/-- A directed chain of cells with specified incoming and outgoing flows.
Its length is arbitrary. On a ring, the two boundary terms coincide. -/
def netChange (incoming : Rat) : List Rat → Rat
  | [] => 0
  | f :: rest => incoming - f + netChange f rest

def exitFlow (incoming : Rat) : List Rat → Rat
  | [] => incoming
  | f :: rest => exitFlow f rest

theorem flux_balance (incoming : Rat) (flows : List Rat) :
    netChange incoming flows = incoming - exitFlow incoming flows := by
  induction flows generalizing incoming with
  | nil =>
    rw [netChange, exitFlow]
    grind
  | cons f rest ih =>
    rw [netChange, exitFlow, ih]
    grind

theorem closed_ring (incoming : Rat) (flows : List Rat)
    (periodic : exitFlow incoming flows = incoming) :
    netChange incoming flows = 0 := by
  rw [flux_balance, periodic]
  grind

/-- A one-step law composes even when the control changes every step. -/
theorem rollout {State Action : Type} (f : State → Action → State)
    (law : State → Rat) (step : ∀ s a, law (f s a) = law s)
    (s : State) (actions : List Action) :
    law (actions.foldl f s) = law s := by
  induction actions generalizing s with
  | nil => rfl
  | cons a rest ih =>
    rw [List.foldl_cons, ih, step]

end Physics
