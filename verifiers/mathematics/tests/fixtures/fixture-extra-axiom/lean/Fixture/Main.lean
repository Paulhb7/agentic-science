import Mathlib.Tactic.NormNum

/-- `n` is a sum of two squares of natural numbers (same definition as in Statement.lean). -/
def Fixture.IsSumOfTwoSquares (n : ℕ) : Prop := ∃ a b : ℕ, n = a ^ 2 + b ^ 2

/-- An unjustified assumption: every natural number is a sum of two squares (false for 3). -/
axiom Fixture.every_sum_two_squares : ∀ n : ℕ, Fixture.IsSumOfTwoSquares n

theorem Fixture.twentyfive_sum_two_squares : Fixture.IsSumOfTwoSquares 25 :=
  Fixture.every_sum_two_squares 25
