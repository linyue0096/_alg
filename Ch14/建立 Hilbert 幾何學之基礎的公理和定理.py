# hilbert_geometry.py
from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass
import math
import random

EPS = 1e-9


# ==========================================
# 1. 抽象公理介面 (Hilbert Axioms I - IV)
# ==========================================

class HilbertPlane(ABC):
    """Hilbert 平面幾何抽象介面：定義點、線與四大公理群的原始謂詞"""

    # --- Group I: 結合公理 (Incidence) ---
    @abstractmethod
    def on(self, P, l) -> bool:
        """點 P 是否在直線 l 上"""

    @abstractmethod
    def line_through(self, A, B):
        """I.1 & I.2: 通過兩相異點 A, B 的唯一直線"""

    @abstractmethod
    def intersect(self, l1, l2):
        """兩直線的交點；若平行或重合則回傳 None"""

    def collinear(self, A, B, C) -> bool:
        """三點共線定義"""
        if A == B or B == C or A == C:
            return True
        l = self.line_through(A, B)
        return self.on(C, l)

    # --- Group II: 順序公理 (Order) ---
    @abstractmethod
    def between(self, A, B, C) -> bool:
        """Between(A, B, C): 點 B 嚴格介於 A 與 C 之間"""

    @abstractmethod
    def extend_beyond(self, A, B):
        """II.2: 延長公理，回傳一點 C 使 Between(A, B, C)"""

    # --- Group III: 全等公理 (Congruence) ---
    @abstractmethod
    def cong_seg(self, A, B, C, D) -> bool:
        """線段全等: AB ≅ CD"""

    @abstractmethod
    def cong_ang(self, A, B, C, D, E, F) -> bool:
        """角全等: ∠ABC ≅ ∠DEF"""

    # --- Group IV: 平行公理 (Parallel) ---
    @abstractmethod
    def parallel_through(self, P, l):
        """IV (Playfair): 過線外一點 P 的唯一平行線"""


# ==========================================
# 2. 具體模型實作：笛卡兒實數平面 (R^2)
# ==========================================

@dataclass(frozen=True)
class Point:
    x: float
    y: float

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Point):
            return False
        return math.isclose(self.x, other.x, abs_tol=EPS) and \
               math.isclose(self.y, other.y, abs_tol=EPS)


@dataclass(frozen=True)
class Line:
    """正規化直線方程 ax + by + c = 0，滿足 a^2 + b^2 = 1 且符號唯一"""
    a: float
    b: float
    c: float

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Line):
            return False
        return (math.isclose(self.a, other.a, abs_tol=EPS) and
                math.isclose(self.b, other.b, abs_tol=EPS) and
                math.isclose(self.c, other.c, abs_tol=EPS))


class EuclideanPlane(HilbertPlane):
    """以 R^2 實作 HilbertPlane，驗證公理系統的一致性 (Consistency)"""

    def on(self, P: Point, l: Line) -> bool:
        return abs(l.a * P.x + l.b * P.y + l.c) < EPS

    def line_through(self, A: Point, B: Point) -> Line:
        if A == B:
            raise ValueError("I.1 要求兩點必須相異")
        a = A.y - B.y
        b = B.x - A.x
        c = A.x * B.y - B.x * A.y
        norm = math.hypot(a, b)
        a, b, c = a / norm, b / norm, c / norm
        # 正規化符號以確保直線表示唯一
        if a < -EPS or (abs(a) <= EPS and b < -EPS):
            a, b, c = -a, -b, -c
        return Line(a, b, c)

    def intersect(self, l1: Line, l2: Line) -> Point | None:
        det = l1.a * l2.b - l2.a * l1.b
        if abs(det) < EPS:
            return None
        x = (l1.b * l2.c - l2.b * l1.c) / det
        y = (l2.a * l1.c - l1.a * l2.c) / det
        return Point(x, y)

    def between(self, A: Point, B: Point, C: Point) -> bool:
        if A == B or B == C or A == C:
            return False
        if not self.collinear(A, B, C):
            return False
        # 向量 (B - A) 與 (C - B) 同向，代表 B 嚴格介於 A, C 之間
        dot = (B.x - A.x) * (C.x - B.x) + (B.y - A.y) * (C.y - B.y)
        return dot > EPS

    def extend_beyond(self, A: Point, B: Point) -> Point:
        if A == B:
            raise ValueError("延長公理要求 A ≠ B")
        return Point(B.x + (B.x - A.x), B.y + (B.y - A.y))

    def dist(self, A: Point, B: Point) -> float:
        return math.hypot(A.x - B.x, A.y - B.y)

    def angle(self, A: Point, B: Point, C: Point) -> float:
        if A == B or C == B:
            raise ValueError("角的兩邊不可退化為零向量")
        ux, uy = A.x - B.x, A.y - B.y
        vx, vy = C.x - B.x, C.y - B.y
        cos_val = (ux * vx + uy * vy) / (math.hypot(ux, uy) * math.hypot(vx, vy))
        cos_val = max(-1.0, min(1.0, cos_val))
        return math.acos(cos_val)

    def cong_seg(self, A: Point, B: Point, C: Point, D: Point) -> bool:
        return math.isclose(self.dist(A, B), self.dist(C, D), abs_tol=EPS)

    def cong_ang(self, A: Point, B: Point, C: Point,
                 D: Point, E: Point, F: Point) -> bool:
        return math.isclose(self.angle(A, B, C), self.angle(D, E, F), abs_tol=EPS)

    def parallel_through(self, P: Point, l: Line) -> Line:
        if self.on(P, l):
            raise ValueError("平行公理要求點 P 不在直線 l 上")
        c = -(l.a * P.x + l.b * P.y)
        return Line(l.a, l.b, c)


# ==========================================
# 3. 公理與經典定理驗證套件
# ==========================================

def rand_point() -> Point:
    return Point(random.uniform(-10, 10), random.uniform(-10, 10))


def rand_noncollinear_triangle(plane: EuclideanPlane) -> tuple[Point, Point, Point]:
    while True:
        A, B, C = rand_point(), rand_point(), rand_point()
        if not plane.collinear(A, B, C):
            return A, B, C


def verify_axioms_and_theorems(trials: int = 200) -> None:
    plane = EuclideanPlane()
    random.seed(42)

    # --- 驗證公理 II.4：帕施公理 (Pasch's Axiom) ---
    for _ in range(trials):
        A, B, C = rand_noncollinear_triangle(plane)
        # 在線段 AB 上取一內點 P
        t = random.uniform(0.1, 0.9)
        P = Point(A.x + t * (B.x - A.x), A.y + t * (B.y - A.y))
        assert plane.between(A, P, B)

        # 過 P 作一條不通過 A, B, C 的隨機直線 l
        while True:
            Q = rand_point()
            if Q == P:
                continue
            l = plane.line_through(P, Q)
            if not (plane.on(A, l) or plane.on(B, l) or plane.on(C, l)):
                break

        inter_ac = plane.intersect(l, plane.line_through(A, C))
        inter_bc = plane.intersect(l, plane.line_through(B, C))
        hits_ac = inter_ac is not None and plane.between(A, inter_ac, C)
        hits_bc = inter_bc is not None and plane.between(B, inter_bc, C)
        assert hits_ac != hits_bc, "違反帕施公理：直線必須且僅能穿過 AC 或 BC 其中之一"
    print(f"[PASS] 公理 II.4（帕施公理）通過 {trials} 次隨機驗證")

    # --- 定理 1：兩相異直線至多交於一點 ---
    for _ in range(trials):
        A, B, C = rand_noncollinear_triangle(plane)
        l1 = plane.line_through(A, B)
        l2 = plane.line_through(A, C)
        P = plane.intersect(l1, l2)
        assert P == A, "定理 1 失敗：交點不唯一"
    print(f"[PASS] 定理 1（兩相異直線至多交於一點）通過 {trials} 次驗證")

    # --- 定理 2：任意相異兩點間必存在一點 (順序公理推論) ---
    for _ in range(trials):
        A, B = rand_point(), rand_point()
        if A == B:
            continue
        mid = Point((A.x + B.x) / 2, (A.y + B.y) / 2)
        assert plane.between(A, mid, B)
        assert plane.between(B, mid, A)          # II.1a 對稱性
        assert not plane.between(B, A, mid)      # II.3 互斥性
    print(f"[PASS] 定理 2（線段內點存在性與順序互斥性）通過 {trials} 次驗證")

    # --- 定理 3：驢橋定理 (Pons Asinorum - 等腰三角形底角相等) ---
    for _ in range(trials):
        A = rand_point()
        r = random.uniform(1.0, 10.0)
        theta1 = random.uniform(0, 2 * math.pi)
        delta = random.uniform(0.2, math.pi - 0.2)
        B = Point(A.x + r * math.cos(theta1), A.y + r * math.sin(theta1))
        C = Point(A.x + r * math.cos(theta1 + delta), A.y + r * math.sin(theta1 + delta))
        assert plane.cong_seg(A, B, A, C)
        assert plane.cong_ang(A, B, C, A, C, B), "驢橋定理失敗"
    print(f"[PASS] 定理 3（驢橋定理：AB ≅ AC ⇒ ∠ABC ≅ ∠ACB）通過 {trials} 次驗證")

    # --- 定理 4：平行公理推論（內錯角相等 & 三角形內角和 = π） ---
    for _ in range(trials):
        A, B, C = rand_noncollinear_triangle(plane)
        ang_sum = plane.angle(B, A, C) + plane.angle(A, B, C) + plane.angle(A, C, B)
        assert math.isclose(ang_sum, math.pi, abs_tol=EPS)

        # 過 C 作 AB 的唯一平行線，驗證不相交
        l_ab = plane.line_through(A, B)
        l_par = plane.parallel_through(C, l_ab)
        assert plane.on(C, l_par) and plane.intersect(l_ab, l_par) is None
    print(f"[PASS] 定理 4（Playfair 平行線與三角形內角和 = π）通過 {trials} 次驗證")


if __name__ == "__main__":
    verify_axioms_and_theorems()