import Mathlib.Tactic.NormNum

/-- `n` is a sum of two squares of natural numbers (same definition as in Statement.lean). -/
def Fixture.IsSumOfTwoSquares (n : ℕ) : Prop := ∃ a b : ℕ, n = a ^ 2 + b ^ 2

def s : String := "--" #eval IO.println "this would run during elaboration"

theorem Fixture.twentyfive_sum_two_squares : Fixture.IsSumOfTwoSquares 25 :=
  ⟨3, 4, by norm_num⟩
