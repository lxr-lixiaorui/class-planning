import csv
from itertools import product

# 1. 计算可选起始日P集合（约束：首尾课非周五六）
def get_optional_P(R, N):
    S = []
    for P in range(1, 8):
        c1 = (P + R) % 7
        c1_week = 7 if c1 == 0 else c1
        if c1_week in {5, 6}:
            continue
        c2 = (P + R + N - 1) % 7
        c2_week = 7 if c2 == 0 else c2
        if c2_week in {5, 6}:
            continue
        S.append(P)
    return S

# 2. 模拟单个P的循环，返回参数 + 循环内状态序列
def simulate_single_stream_with_states(P_start, R, N, S):
    current_P = P_start
    day = 0
    z_count = 0
    rest_count = 0
    state_map = {}
    full_states = []
    
    while current_P not in state_map:
        state_map[current_P] = day
        
        # --- 阶段1：R天收集资源 (R) ---
        for _ in range(R):
            full_states.append('R')
            day += 1
        
        # --- 阶段2：N天上课 (C) ---
        for _ in range(N):
            full_states.append('C')
            day += 1
        
        # --- 阶段3：1天转化 (Z) ---
        full_states.append('Z')
        day += 1
        z_count += 1
        
        # --- 阶段4：计算并填充休息天 (X) ---
        next_P_candidate = (current_P + R + N + 1) % 7
        next_P_candidate = 7 if next_P_candidate == 0 else next_P_candidate
        
        k = 0
        while True:
            P_test = (next_P_candidate + k) % 7
            P_test = 7 if P_test == 0 else P_test
            if P_test in S:
                break
            k += 1
        
        for _ in range(k):
            full_states.append('X')
            day += 1
            rest_count += 1
        
        current_P = P_test
    
    # 提取循环参数
    day_start = state_map[current_P]
    CD = day - day_start
    CZ = z_count - (full_states[:day_start].count('Z'))
    CRest = rest_count - (full_states[:day_start].count('X'))
    
    # 提取循环内的状态序列
    cycle_states = full_states[day_start:day]
    
    return CD, CZ, CRest, cycle_states

def main():
    MAX_STATE_COLS = 42
    R_range = range(1, 6)
    N_range = range(4, 9)
    
    table_data = []
    
    # 生成42列状态的列名
    state_columns = [f"S_{i}" for i in range(1, MAX_STATE_COLS + 1)]
    
    print("正在计算所有排期状态（按星期位置对齐），请稍候...")
    for R, N in product(R_range, N_range):
        S = get_optional_P(R, N)
        if not S:
            continue
        
        for P in S:
            CD, CZ, CRest, cycle_states = simulate_single_stream_with_states(P, R, N, S)
            
            # ===================== 核心修正：按P的位置填充 =====================
            # 初始化42列全为空值
            state_values = [""] * MAX_STATE_COLS
            
            # 计算起始索引：P=1 -> index 0 (S_1), P=7 -> index 6 (S_7)
            start_idx = P - 1
            
            # 填充状态：从start_idx开始，填CD个
            for i in range(CD):
                current_idx = start_idx + i
                if current_idx < MAX_STATE_COLS: # 防止越界（虽然P+CD-1 <=7+35-1=41 <=42）
                    state_values[current_idx] = cycle_states[i]
            
            # 组装数据行
            row = {
                '课程持续天数N': N,
                '集中资源天数R': R,
                '起始日P': P,
                '单循环时间长度CD': CD,
                '单循环转化次数CZ': CZ,
                '单循环休息天数CRest': CRest,
                '转化频率CZ/CD': round(CZ / CD, 4) if CD != 0 else 0,
                '休息频率CRest/CD': round(CRest / CD, 4) if CD != 0 else 0
            }
            # 添加42列状态
            for col, val in zip(state_columns, state_values):
                row[col] = val
            table_data.append(row)
    
    # ===================== 写入CSV =====================
    headers = [
        '课程持续天数N', '集中资源天数R', '起始日P',
        '单循环时间长度CD', '单循环转化次数CZ', '单循环休息天数CRest',
        '转化频率CZ/CD', '休息频率CRest/CD'
    ] + state_columns

    with open('排期周期性质.csv', 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(table_data)
    
    print("✅ 计算完成！已生成文件：排期周期性质.csv")
    print("📌 说明：状态从起始日P对应的列开始填充（P=1从S_1开始，P=7从S_7开始）")

if __name__ == "__main__":
    main()