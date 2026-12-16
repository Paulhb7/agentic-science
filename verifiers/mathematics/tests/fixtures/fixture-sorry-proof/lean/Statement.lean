import Mathlib.Tactic.NormNum

/-- `n` is a sum of two squares of natural numbers. -/
def Fixture.IsSumOfTwoSquares (n : ℕ) : Prop := ∃ a b : ℕ, n = a ^ 2 + b ^ 2

/-- Reference statement: 25 is a sum of two squares. The proof is supplied elsewhere. -/
theorem Fixture.twentyfive_sum_two_squares : Fixture.IsSumOfTwoSquares 25 := by
  sorry
