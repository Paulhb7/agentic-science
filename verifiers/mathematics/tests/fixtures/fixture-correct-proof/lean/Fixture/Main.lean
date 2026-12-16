import Fixture.Defs

/-- 25 = 3² + 4². A comment mentioning sorry, axiom or #eval is ignored by the scanner. -/
theorem Fixture.twentyfive_sum_two_squares : Fixture.IsSumOfTwoSquares 25 :=
  ⟨3, 4, by norm_num⟩
