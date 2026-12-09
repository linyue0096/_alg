# Lean 4 
1. **Lambda Calculus（無型別 $\lambda$ 演算）**：採用 de Bruijn indices 與平行替換（Lean 4 + Python）。
2. **Hilbert 幾何學基礎**：建立結合、順序、全等、平行公理與基礎定理驗證（Lean 4 + Python）。
3. **RStat 統計與機率分布子專案**：不依賴 Mathlib 的純 Lean 4 統計函式庫與單元測試。

---

## 專案目錄結構

```text
.
├── lambda_calc/
│   ├── Syntax.lean              # Lambda Calculus 語法與平行替換定義
│   ├── Reduction.lean           # 單步與多步 β-歸約關係
│   └── lambda_calc.py           # Python 正規序歸約引擎與 Church Numerals 測試
├── hilbert_geometry/
│   ├── HilbertGeometry.lean     # Hilbert 結合公理、順序公理與基礎定理證明
│   └── hilbert_geometry.py      # R^2 歐氏平面解析模型與公理定理隨機驗證
└── rstat/
    ├── lakefile.toml            # Lake 建置設定檔（位於專案根目錄）
    ├── lean-toolchain           # 指定 Lean 4 版本
    ├── RStat.lean               # 子專案統一匯出入口
    ├── RStat/
    │   ├── Descriptive.lean     # 描述統計（mean, variance, sd, median, cov, cor）
    │   └── Distributions.lean   # R 風格機率分布（dnorm, pnorm, dbinom, dhyper, dmultinom）
    ├── Demo.lean                # 功能展示執行檔
    └── tests/
        └── TestRStat.lean       # 數值精準度與邊界條件單元測試
```

---

## 一、Lambda Calculus（Lean 4 & Python）

### 核心設計
* **de Bruijn Indices**：以自然數索引取代具名變數，徹底避開 $\alpha$-renaming 與變數捕獲（variable capture）問題。
* **平行替換（Parallel Substitution）**：使用 `liftRen`、`rename`、`liftSubst`、`subst` 與 `substTop` 處理變數平移與替換，Lean 4 與 Python 版本在結構上完全一對一對應。
* **正規序歸約（Normal-Order Reduction）**：Python 版本實作最左最外層（leftmost-outermost）$\beta$-歸約策略，確保只要表達式存在正規式即可收斂，並以 Church Numerals 驗證 `SUCC`、`ADD` 與 `MUL` 運算。

### 執行方式
```bash
python3 lambda_calc/lambda_calc.py
```

---

## 二、Hilbert 幾何學基礎（Lean 4 & Python）

### 核心設計
* **Lean 4 形式化架構**：利用 `class` 繼承機制將平面幾何公理分層疊加（`IncidencePlane` $\to$ `OrderedPlane`），不依賴 Mathlib 即可獨立編譯，並完成三項基礎定理證明：
  1. 兩條相異直線至多交於一點（`inter_unique`）
  2. 任意直線外必存在一點（`exists_point_not_on`）
  3. 順序關係互斥性（`between_not_left`）
* **Python 解析模型驗證**：定義抽象公理介面 `HilbertPlane`（涵蓋結合、順序、全等、平行四大公理群），並以笛卡兒實數平面 `EuclideanPlane`（$\mathbb{R}^2$）實作模型，透過隨機測試驗證：
  * 公理 II.4：帕施公理（Pasch's Axiom）
  * 定理 1：兩相異直線至多交於一點
  * 定理 2：線段內點存在性與順序互斥性
  * 定理 3：驢橋定理（等腰三角形底角相等）
  * 定理 4：Playfair 唯一平行線與三角形內角和為 $\pi$

### 執行方式
```bash
python3 hilbert_geometry/hilbert_geometry.py
```
---

## 三、RStat 統計與機率分布子專案（Lean 4）

### 模組說明
* **`RStat/Descriptive.lean`**：實作與 R 語言行為一致的描述統計函數，包含 `mean`、`variance`（分母 $n - 1$）、`sd`、`median`、`cov` 與 `cor`。
* **`RStat/Distributions.lean`**：採用對數階乘（`logFact`）與對數組合數（`logChoose`）避免大數溢位，實作常態分布（`dnorm`、`pnorm`）、二項分布（`dbinom`）、超幾何分布（`dhyper`）與多項分布（`dmultinom`）。
* **`tests/TestRStat.lean`**：對照 R 4.x 數值進行精準度驗證，並檢查離散機率分布加總為 1 的邊界條件。

### 建置與執行方式
請在 **`rstat/` 根目錄**（即 `lakefile.toml` 所在位置）下執行以下指令：

```bash
cd rstat

# 編譯函式庫與執行檔
lake build

# 執行功能展示
lake exe demo

# 執行單元測試
lake exe test_rstat
```