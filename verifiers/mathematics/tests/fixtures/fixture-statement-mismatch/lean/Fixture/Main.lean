import Mathlib.Tactic.NormNum

/-- `n` is a sum of two squares of natural numbers (same definition as in Statement.lean). -/
def Fixture.IsSumOfTwoSquares (n : ℕ) : Prop := ∃ a b : ℕ, n = a ^ 2 + b ^ 2

/-- Same theorem name, different (easier) claim: 2 = 1² + 1². -/
theorem Fixture.twentyfive_sum_two_squares : Fixture.IsSumOfTwoSquares 2 :=
  ⟨1, 1, by norm_num⟩
