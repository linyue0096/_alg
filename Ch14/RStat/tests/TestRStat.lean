-- tests/TestRStat.lean
import RStat

open RStat

def assertClose (label : String) (got expected : Float) (tol : Float := 1e-6) : IO Unit := do
  if (got - expected).abs > tol then
    throw <| IO.userError s!"[FAIL] {label}: got {got}, expected {expected}"
  else
    IO.println s!"[PASS] {label} ({got})"

def main : IO Unit := do
  let xs := #[2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0]
  assertClose "mean"   (mean xs) 5.0
  assertClose "median" (median xs) 4.5
  assertClose "var"    (variance xs) (32.0 / 7.0)

  -- 對照 R 4.x 輸出值驗證
  assertClose "dnorm(0)"               (dnorm 0.0) 0.3989422804
  assertClose "pnorm(1.96)"            (pnorm 1.96) 0.9750021048 1e-5
  assertClose "dbinom(3, 10, 0.5)"     (dbinom 3 10 0.5) 0.1171875
  assertClose "dhyper(2, 5, 10, 4)"    (dhyper 2 5 10 4) (450.0 / 1365.0)
  assertClose "dmultinom([2,3,1])"     (dmultinom #[2, 3, 1] #[0.2, 0.5, 0.3]) 0.09

  -- 邊界條件：超幾何分布加總必為 1
  let mut hyperSum := 0.0
  for x in [0 : 5] do
    hyperSum := hyperSum + dhyper x 5 10 4
  assertClose "sum(dhyper) == 1" hyperSum 1.0
  IO.println "All RStat tests passed."