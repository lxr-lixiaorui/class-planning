import math
import statistics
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

# 2. 生成单个P的7天星期收集数组（核心：按星期P+连续R天）
def get_weekly_collect_array(P, R):
    week_arr = [0] * 7
    start_idx = P - 1
    for i in range(R):
        pos = (start_idx + i) % 7
        week_arr[pos] = 1
    return week_arr

# 3. 模拟单个P的循环（计算UD/UZ/URest/CD/CZ/CRest）
def simulate_single_stream(P_start, R, N, S):
    current_P = P_start
    day = 0
    z_count = 0
    rest_count = 0
    state_map = {}
    
    while current_P not in state_map:
        state_map[current_P] = (day, z_count, rest_count)
        L = R + N + 1
        day += L
        z_count += 1
        
        next_P_candidate = (current_P + L) % 7
        next_P_candidate = 7 if next_P_candidate == 0 else next_P_candidate
        
        k = 0
        while True:
            P_test = (next_P_candidate + k) % 7
            P_test = 7 if P_test == 0 else P_test
            if P_test in S:
                break
            k += 1
        
        rest_count += k
        day += k
        current_P = P_test
    
    day_start, z_start, rest_start = state_map[current_P]
    UD = day_start
    UZ = z_start
    URest = rest_start
    CD = day - day_start
    CZ = z_count - z_start
    CRest = rest_count - rest_start
    return UD, UZ, URest, CD, CZ, CRest

# 4. 计算相对标准偏差
def compute_rsd(data):
    if not data:
        return 0.0
    mean = statistics.mean(data)
    if mean == 0:
        return 0.0
    stdev = statistics.stdev(data) if len(data) > 1 else 0.0
    return stdev / mean

def main():
    MAX_DAYS = 35  # 最大周期35天
    R_range = range(1, 6)
    N_range = range(4, 9)
    T_range = range(10, 51)
    
    table1 = []
    table2 = []
    
    # 生成35天的列名
    daily_cc_columns = [f"第{i}天CC" for i in range(1, MAX_DAYS+1)]
    
    print("正在计算所有参数组合，请稍候...")
    for R, N in product(R_range, N_range):
        S = get_optional_P(R, N)
        D = len(S)
        if D == 0:
            continue
        
        for T in T_range:
            if T % D != 0:
                continue
            per_P = T // D
            single_day_collect = 200 / R
            
            stream_info = {}
            all_weekly_arrays = [get_weekly_collect_array(P, R) for P in S]
            
            # 模拟所有P的循环参数
            for P in S:
                UD, UZ, URest, CD, CZ, CRest = simulate_single_stream(P, R, N, S)
                stream_info[P] = (UD, UZ, URest, CD, CZ, CRest)
            
            # 计算核心CC_data（7天周循环）
            CC_data = []
            for day_idx in range(7):
                total_flag = sum(arr[day_idx] for arr in all_weekly_arrays)
                total = total_flag * per_P * single_day_collect
                CC_data.append(round(total, 2))
            
            # 生成35天CC数据：前CD天有值，后面空值
            daily_cc_values = []
            cycle_length = stream_info[S[0]][3]  # 循环长度CD
            for i in range(MAX_DAYS):
                if i < cycle_length:
                    daily_cc_values.append(CC_data[i % 7])
                else:
                    daily_cc_values.append("")  # 超过循环长度，填空值
            
            # 计算CC指标
            CC_max = max([x for x in CC_data if x != ""])
            CC_min = min([x for x in CC_data if x != ""])
            CC_dev = round(compute_rsd(CC_data), 4)
            CD_first, CZ_first, CRest_first = stream_info[S[0]][3:]
            
            # 组装第一张表数据
            row1 = {
                '课程持续天数N': N,
                '集中资源天数R': R,
                '总人数T': T,
                '单循环时间长度CD': CD_first,
                '单循环转化次数CZ': CZ_first,
                '单循环休息天数CRest': CRest_first,
                '转化频率CZ/CD': round(CZ_first/CD_first, 4) if CD_first else 0,
                '休息频率CRest/CD': round(CRest_first/CD_first, 4) if CD_first else 0,
                '总资源收集最大值CC_max': CC_max,
                '总资源收集最小值CC_min': CC_min,
                '总资源收集相对标准偏差CC_dev': CC_dev
            }
            # 添加35天每日CC数据
            for col, val in zip(daily_cc_columns, daily_cc_values):
                row1[col] = val
            table1.append(row1)
            
            # 组装第二张表数据（无修改）
            for P in S:
                UD, UZ, URest, _, _, _ = stream_info[P]
                p_weekly = get_weekly_collect_array(P, R)
                UC_data_P = [x * per_P * single_day_collect for x in p_weekly[:UD]]
                UC_dev_P = round(compute_rsd(UC_data_P), 4)
                
                row2 = {
                    '课程持续天数N': N,
                    '集中资源天数R': R,
                    '总人数T': T,
                    '开始时间P': P,
                    '循环前时间长度UD_P': UD,
                    '循环前转化次数UZ_P': UZ,
                    '循环前休息天数URest_P': URest,
                    '循环前转化频率UZ_P/UD_P': round(UZ/UD, 4) if UD else 0,
                    '循环前休息频率URest_P/UD_P': round(URest/UD, 4) if UD else 0,
                    '循环前收集标准差UC_dev': UC_dev_P
                }
                table2.append(row2)
    
    # ===================== 写入CSV =====================
    # 第一张表表头：原表头 + 35天CC列
    table1_headers = [
        '课程持续天数N', '集中资源天数R', '总人数T', 
        '单循环时间长度CD', '单循环转化次数CZ', '单循环休息天数CRest',
        '转化频率CZ/CD', '休息频率CRest/CD',
        '总资源收集最大值CC_max', '总资源收集最小值CC_min',
        '总资源收集相对标准偏差CC_dev'
    ] + daily_cc_columns

    with open('table1_cycle_metrics_35.csv', 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=table1_headers)
        writer.writeheader()
        writer.writerows(table1)

    # 第二张表（无修改）
    table2_headers = [
        '课程持续天数N', '集中资源天数R', '总人数T', '开始时间P',
        '循环前时间长度UD_P', '循环前转化次数UZ_P', '循环前休息天数URest_P',
        '循环前转化频率UZ_P/UD_P', '循环前休息频率URest_P/UD_P', '循环前收集标准差UC_dev'
    ]
    with open('table2_pre_cycle_metrics_35.csv', 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=table2_headers)
        writer.writeheader()
        writer.writerows(table2)
    
    print("✅ 计算完成！已生成两个CSV文件：")
    print("1. table1_cycle_metrics.csv（含35天每日CC）")
    print("2. table2_pre_cycle_metrics.csv")

if __name__ == "__main__":
    main()