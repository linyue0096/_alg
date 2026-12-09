from collections import deque

def hadlock_routing(grid, start, target):
    """
    grid: 2D 矩陣 (0: 可繞線空間, 1: 金屬阻擋層/障礙物)
    start: 起始引腳座標 (r, c)
    target: 目標引腳座標 (r, c)
    """
    rows, cols = len(grid), len(grid[0])
    
    def manhattan(p1, p2):
        return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])

    # 記錄到達每個網格的最小 detour number
    detour_cost = {start: 0}
    # 記錄父節點以回溯路徑
    parent = {start: None}
    
    # 雙端佇列進行 0-1 BFS
    dq = deque([start])

    while dq:
        curr = dq.popleft()
        
        if curr == target:
            # 回溯還原繞線路徑
            path = []
            node = curr
            while node:
                path.append(node)
                node = parent[node]
            return path[::-1], detour_cost[target]

        curr_dist = manhattan(curr, target)
        r, c = curr

        # 四向網格移動 (上, 下, 左, 右)
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            nxt = (nr, nc)

            # 檢查邊界與障礙物 (DRC 阻擋)
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 0:
                nxt_dist = manhattan(nxt, target)
                
                # 若距離變小則 detour cost + 0，否則 + 1
                edge_cost = 0 if nxt_dist < curr_dist else 1
                new_cost = detour_cost[curr] + edge_cost

                if new_cost < detour_cost.get(nxt, float('inf')):
                    detour_cost[nxt] = new_cost
                    parent[nxt] = curr
                    
                    # 0-1 BFS 核心邏輯
                    if edge_cost == 0:
                        dq.appendleft(nxt)  # 優先往目標推進
                    else:
                        dq.append(nxt)      # 遇障礙需繞路者排後處理

    return None, -1  # 無法連通

# 測試電路網格 (0: 空白, 1: 障礙 Blockage)
chip_grid = [
    [0, 0, 0, 0, 0, 0, 0],
    [0, 1, 1, 1, 1, 1, 0],
    [0, 1, 0, 0, 0, 1, 0],
    [0, 1, 0, 1, 0, 1, 0],
    [0, 0, 0, 1, 0, 0, 0]
]

pin_source = (2, 2)
pin_target = (0, 6)

path, detours = hadlock_routing(chip_grid, pin_source, pin_target)

print(f"繞線路徑長度: {len(path) - 1}")
print(f"偏離次數 (Detours): {detours}")
print("連線座標路徑:", path)