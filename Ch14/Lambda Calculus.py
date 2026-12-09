from __future__ import annotations
from dataclasses import dataclass
from typing import Callable


# ==========================================
# 1. 語法定義 (Syntax)
# ==========================================

@dataclass(frozen=True)
class Var:
    index: int

@dataclass(frozen=True)
class Abs:
    body: Term

@dataclass(frozen=True)
class App:
    func: Term
    arg: Term

Term = Var | Abs | App


def pretty(term: Term) -> str:
    """將 de Bruijn Term 轉為易讀字串"""
    match term:
        case Var(n):
            return str(n)
        case Abs(body):
            return f"(λ. {pretty(body)})"
        case App(f, a):
            return f"({pretty(f)} {pretty(a)})"


# ==========================================
# 2. 重新命名與平行替換 (Rename & Parallel Subst)
# ==========================================

def lift_ren(rho: Callable[[int], int]) -> Callable[[int], int]:
    """進入 λ 時，將重新命名函數向上平移一格"""
    return lambda n: 0 if n == 0 else rho(n - 1) + 1


def rename(rho: Callable[[int], int], term: Term) -> Term:
    match term:
        case Var(n):
            return Var(rho(n))
        case Abs(body):
            return Abs(rename(lift_ren(rho), body))
        case App(f, a):
            return App(rename(rho, f), rename(rho, a))


def lift_subst(sigma: Callable[[int], Term]) -> Callable[[int], Term]:
    """進入 λ 時，將替換環境向上平移一格"""
    return lambda n: Var(0) if n == 0 else rename(lambda k: k + 1, sigma(n - 1))


def subst(sigma: Callable[[int], Term], term: Term) -> Term:
    match term:
        case Var(n):
            return sigma(n)
        case Abs(body):
            return Abs(subst(lift_subst(sigma), body))
        case App(f, a):
            return App(subst(sigma, f), subst(sigma, a))


def subst_top(s: Term, t: Term) -> Term:
    """β-reduction 專用：將 Var(0) 替換為 s，其餘自由變數索引減 1"""
    return subst(lambda n: s if n == 0 else Var(n - 1), t)


# ==========================================
# 3. 歸約引擎 (Normal-Order Full β-Reduction)
# ==========================================

def step_normal(term: Term) -> Term | None:
    """單步最左最外層（Normal-order）β-歸約，若已達正規式則回傳 None"""
    match term:
        case Var(_):
            return None
        case Abs(body):
            next_body = step_normal(body)
            return Abs(next_body) if next_body is not None else None
        case App(Abs(body), arg):
            return subst_top(arg, body)
        case App(f, a):
            next_f = step_normal(f)
            if next_f is not None:
                return App(next_f, a)
            next_a = step_normal(a)
            if next_a is not None:
                return App(f, next_a)
            return None


def eval_normal(term: Term, max_steps: int = 1000) -> tuple[Term, list[Term]]:
    """執行多步歸約，回傳 (最終結果, 推導過程)"""
    trace = [term]
    current = term
    for _ in range(max_steps):
        nxt = step_normal(current)
        if nxt is None:
            break
        trace.append(nxt)
        current = nxt
    return current, trace


# ==========================================
# 4. Church Numerals 編碼與驗證
# ==========================================

def church_num(n: int) -> Term:
    """建立 Church Numeral: λf. λx. f^n x"""
    body: Term = Var(0)
    for _ in range(n):
        body = App(Var(1), body)
    return Abs(Abs(body))


def to_int(term: Term) -> int | None:
    """將正規化後的 Church Numeral 解碼回 Python int"""
    match term:
        case Abs(Abs(body)):
            count = 0
            curr = body
            while isinstance(curr, App) and curr.func == Var(1):
                count += 1
                curr = curr.arg
            return count if curr == Var(0) else None
        case _:
            return None


# SUCC = λn. λf. λx. f (n f x)
SUCC = Abs(Abs(Abs(App(Var(1), App(App(Var(2), Var(1)), Var(0))))))

# ADD = λm. λn. λf. λx. m f (n f x)
ADD = Abs(Abs(Abs(Abs(
    App(App(Var(3), Var(1)), App(App(Var(2), Var(1)), Var(0)))
))))

# MUL = λm. λn. λf. m (n f)
MUL = Abs(Abs(Abs(
    App(Var(2), App(Var(1), Var(0)))
)))


if __name__ == "__main__":
    # 測試 1: SUCC 1 = 2（印出逐步推導）
    expr1 = App(SUCC, church_num(1))
    res1, trace1 = eval_normal(expr1)
    print("=== SUCC 1 推導過程 ===")
    for i, step in enumerate(trace1):
        print(f"Step {i}: {pretty(step)}")
    print(f"解碼結果: {to_int(res1)}\n")

    # 測試 2: 2 + 3 = 5
    expr2 = App(App(ADD, church_num(2)), church_num(3))
    res2, trace2 = eval_normal(expr2)
    print(f"=== 2 + 3 ===\n步數: {len(trace2) - 1}, 結果: {to_int(res2)} ({pretty(res2)})\n")

    # 測試 3: 2 * 3 = 6
    expr3 = App(App(MUL, church_num(2)), church_num(3))
    res3, trace3 = eval_normal(expr3)
    print(f"=== 2 * 3 ===\n步數: {len(trace3) - 1}, 結果: {to_int(res3)} ({pretty(res3)})")