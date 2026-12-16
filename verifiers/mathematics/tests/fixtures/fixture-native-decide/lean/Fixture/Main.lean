import Mathlib.Tactic.NormNum

/-- `n` is a sum of two squares of natural numbers (same definition as in Statement.lean). -/
def Fixture.IsSumOfTwoSquares (n : ℕ) : Prop := ∃ a b : ℕ, n = a ^ 2 + b ^ 2

theorem Fixture.twentyfive_sum_two_squares : Fixture.IsSumOfTwoSquares 25 :=
  ⟨3, 4, by native_decide⟩
