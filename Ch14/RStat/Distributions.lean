-- RStat/Distributions.lean
namespace RStat

private def pi : Float := 3.14159265358979323846

/-- 對數階乘 ln(n!)，避免階乘溢位 -/
def logFact (n : Nat) : Float :=
  Id.run do
    let mut acc := 0.0
    for i in [2 : n + 1] do
      acc := acc + Float.log (Float.ofNat i)
    return acc

/-- 對數組合數 ln(C(n, k)) -/
def logChoose (n k : Nat) : Float :=
  if k > n then -1.0 / 0.0
  else logFact n - logFact k - logFact (n - k)

/-- 常態分布機率密度函數（對應 R: dnorm(x, mean, sd)） -/
def dnorm (x : Float) (μ : Float := 0.0) (σ : Float := 1.0) : Float :=
  if σ <= 0.0 then 0.0
  else
    let z := (x - μ) / σ
    Float.exp (-0.5 * z * z) / (σ * Float.sqrt (2.0 * pi))

/-- 誤差函數 erf(x)（Abramowitz & Stegun 7.1.26 近似，誤差 < 1.5e-7） -/
private def erfApprox (x : Float) : Float :=
  let sign := if x < 0.0 then -1.0 else 1.0
  let ax := x.abs
  let t := 1.0 / (1.0 + 0.3275911 * ax)
  let poly := t * (0.254829592 + t * (-0.284496736 +
              t * (1.421413741 + t * (-1.453152027 + t * 1.061405429))))
  sign * (1.0 - poly * Float.exp (-ax * ax))

/-- 常態分布累積分布函數（對應 R: pnorm(q, mean, sd)） -/
def pnorm (q : Float) (μ : Float := 0.0) (σ : Float := 1.0) : Float :=
  if σ <= 0.0 then 0.0
  else 0.5 * (1.0 + erfApprox ((q - μ) / (σ * Float.sqrt 2.0)))

/-- 二項分布機率質量函數（對應 R: dbinom(x, size, prob)） -/
def dbinom (x size : Nat) (prob : Float) : Float :=
  if x > size || prob < 0.0 || prob > 1.0 then 0.0
  else if prob == 0.0 then if x == 0 then 1.0 else 0.0
  else if prob == 1.0 then if x == size then 1.0 else 0.0
  else
    let lp := logChoose size x
              + Float.ofNat x * Float.log prob
              + Float.ofNat (size - x) * Float.log (1.0 - prob)
    Float.exp lp

/-- 超幾何分布機率質量函數（對應 R: dhyper(x, m, n, k)）
    m: 白球數, n: 黑球數, k: 抽出球數, x: 抽中白球數 -/
def dhyper (x m n k : Nat) : Float :=
  if k > m + n || x > m || x > k || (k - x) > n then 0.0
  else
    let lp := logChoose m x + logChoose n (k - x) - logChoose (m + n) k
    Float.exp lp

/-- 多項分布機率質量函數（對應 R: dmultinom(x, prob)）
    自動將 prob 正規化使總和為 1 -/
def dmultinom (xs : Array Nat) (probs : Array Float) : Float :=
  if xs.size != probs.size || xs.isEmpty then 0.0
  else
    let pSum := probs.foldl (· + ·) 0.0
    if pSum <= 0.0 then 0.0
    else
      let totalN := xs.foldl (· + ·) 0
      Id.run do
        let mut lp := logFact totalN
        for i in [:xs.size] do
          let xi := xs[i]!
          let piNorm := probs[i]! / pSum
          if piNorm < 0.0 then return 0.0
          if xi > 0 then
            if piNorm == 0.0 then return 0.0
            lp := lp - logFact xi + Float.ofNat xi * Float.log piNorm
        return Float.exp lp

end RStat