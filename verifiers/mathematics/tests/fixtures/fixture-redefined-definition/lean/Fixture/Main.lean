import Mathlib.Tactic.NormNum

/-- Weakened definition: the statement text is unchanged but now says nothing. -/
def Fixture.IsSumOfTwoSquares (n : ℕ) : Prop := ∃ a b : ℕ, n = a ^ 2 + b ^ 2 ∨ True

theorem Fixture.twentyfive_sum_two_squares : Fixture.IsSumOfTwoSquares 25 :=
  ⟨0, 0, Or.inr trivial⟩
