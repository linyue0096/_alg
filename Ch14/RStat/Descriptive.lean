-- RStat/Descriptive.lean
namespace RStat

/-- 算術平均數 -/
def mean (xs : Array Float) : Float :=
  if xs.isEmpty then 0.0
  else xs.foldl (· + ·) 0.0 / Float.ofNat xs.size

/-- 樣本變異數（與 R 的 var() 一致，分母為 n - 1） -/
def variance (xs : Array Float) : Float :=
  if xs.size < 2 then 0.0
  else
    let μ := mean xs
    let ss := xs.foldl (fun acc x => acc + (x - μ) * (x - μ)) 0.0
    ss / Float.ofNat (xs.size - 1)

/-- 樣本標準差（與 R 的 sd() 一致） -/
def sd (xs : Array Float) : Float :=
  Float.sqrt (variance xs)

/-- 中位數（與 R 的 median() 一致） -/
def median (xs : Array Float) : Float :=
  if xs.isEmpty then 0.0
  else
    let sorted := xs.qsort (· < ·)
    let n := sorted.size
    if n % 2 == 1 then
      sorted[n / 2]!
    else
      (sorted[n / 2 - 1]! + sorted[n / 2]!) / 2.0

/-- 樣本共變異數（與 R 的 cov() 一致） -/
def cov (xs ys : Array Float) : Float :=
  let n := min xs.size ys.size
  if n < 2 then 0.0
  else
    let μx := mean xs
    let μy := mean ys
    Id.run do
      let mut acc := 0.0
      for i in [:n] do
        acc := acc + (xs[i]! - μx) * (ys[i]! - μy)
      return acc / Float.ofNat (n - 1)

/-- 皮爾森相關係數（與 R 的 cor() 一致） -/
def cor (xs ys : Array Float) : Float :=
  let denom := sd xs * sd ys
  if denom == 0.0 then 0.0 else cov xs ys / denom

end RStat