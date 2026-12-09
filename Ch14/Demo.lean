-- Demo.lean
import RStat

open RStat

def main : IO Unit := do
  let xs := #[2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0]
  let ys := #[1.0, 2.0, 3.0, 3.5, 4.0, 5.0, 6.5, 8.0]

  IO.println "=== RStat 描述統計 ==="
  IO.println s!"mean   = {mean xs}"
  IO.println s!"var    = {variance xs}"
  IO.println s!"sd     = {sd xs}"
  IO.println s!"median = {median xs}"
  IO.println s!"cor    = {cor xs ys}"

  IO.println "\n=== RStat 機率分布 ==="
  IO.println s!"dnorm(0)                 = {dnorm 0.0}"
  IO.println s!"pnorm(1.96)              = {pnorm 1.96}"
  IO.println s!"dbinom(3, 10, 0.5)       = {dbinom 3 10 0.5}"
  IO.println s!"dhyper(2, 5, 10, 4)      = {dhyper 2 5 10 4}"
  IO.println s!"dmultinom([2,3,1], ...)  = {dmultinom #[2, 3, 1] #[0.2, 0.5, 0.3]}"