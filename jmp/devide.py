import random
from typing import Tuple
from config.config import JmpConfig

# ======================
# 全局宏定义
# ======================

# 函数名称列表（可在此处修改）
START_PART = JmpConfig.START_PART
FINISH_PART = JmpConfig.FINISH_PART
MAIN_PART = JmpConfig.MAIN_PART
FUNCTION_PART = JmpConfig.FUNCTION_PART

FUNCTION = JmpConfig.FUNCTION
FUNCTION_NAMES = [f"{FUNCTION_PART}_{name}" for name in FUNCTION]

FUNCTION_RUN_TIMES = JmpConfig.FUNCTION_RUN_TIMES

# 内存布局顺序（可在此处修改）
# 选项: "start", "finish", "main", "function"
MEMORY_LAYOUT_ORDER = JmpConfig.MEMORY_LAYOUT_ORDER

# 全局指令映射
instruction_map = {}

# 比例常量（可在此处修改）
START_MIN_PERCENT = JmpConfig.START_MIN_PERCENT
START_MAX_PERCENT = JmpConfig.START_MAX_PERCENT
FINISH_MIN_PERCENT = JmpConfig.FINISH_MIN_PERCENT
FINISH_MAX_PERCENT = JmpConfig.FINISH_MAX_PERCENT
MAIN_MIN_PERCENT = JmpConfig.MAIN_MIN_PERCENT
FUNCTION_MIN_PERCENT = JmpConfig.FUNCTION_MIN_PERCENT  # 每个函数最小占用比例
FUNCTION_MAX_PERCENT = JmpConfig.FUNCTION_MAX_PERCENT    # 每个函数最大占用比例
FUNCTION_TOTAL_MAX_PERCENT = JmpConfig.FUNCTION_TOTAL_MAX_PERCENT

# ======================;
# 核心函数1：生成指令映射
# ======================

def devide_instr(instr_num: int):
    """
    生成指令映射并存储在全局变量中
    
    参数:
        instr_num: 总指令数
    """
    global instruction_map
    
    # 1. 计算各部分大小
    start_size = random.randint(int(instr_num * START_MIN_PERCENT), int(instr_num * START_MAX_PERCENT))
    finish_size = random.randint(int(instr_num * FINISH_MIN_PERCENT), int(instr_num * FINISH_MAX_PERCENT))
    
    # 2. 计算剩余指令数
    remaining = instr_num - start_size - finish_size
    
    # 3. 计算函数部分总大小（不超过剩余的60%）
    max_function_total = min(int(remaining * FUNCTION_TOTAL_MAX_PERCENT), 
                            len(FUNCTION_NAMES) * int(instr_num * FUNCTION_MAX_PERCENT))
    function_total = random.randint(0, max_function_total)
    
    # 4. 计算main部分大小（至少40%）
    main_size = max(int(instr_num * MAIN_MIN_PERCENT), remaining - function_total)
    
    # 5. 调整函数总大小
    function_total = remaining - main_size
    
    # 6. 为每个函数分配大小（确保每个函数至少占用最小比例）
    function_sizes = {}
    remaining_function = function_total
    
    # 首先为每个函数分配最小大小
    min_size_per_function = max(1, int(instr_num * FUNCTION_MIN_PERCENT))
    for name in FUNCTION_NAMES:
        function_sizes[name] = min_size_per_function
        remaining_function -= min_size_per_function
    
    # 如果剩余空间不足，调整最小大小
    if remaining_function < 0:
        # 按比例缩减每个函数的最小大小
        scale_factor = function_total / (min_size_per_function * len(FUNCTION_NAMES))
        min_size_per_function = max(1, int(min_size_per_function * scale_factor))
        for name in FUNCTION_NAMES:
            function_sizes[name] = min_size_per_function
        remaining_function = function_total - (min_size_per_function * len(FUNCTION_NAMES))
    
    # 为每个函数分配剩余空间（除了最后一个）
    for name in FUNCTION_NAMES[:-1]:
        if remaining_function <= 0:
            break
            
        # 计算该函数可分配的最大大小
        max_size = min(int(instr_num * FUNCTION_MAX_PERCENT) - function_sizes[name], remaining_function)
        if max_size > 0:
            # 随机分配额外大小
            extra_size = random.randint(0, max_size)
            function_sizes[name] += extra_size
            remaining_function -= extra_size
    
    # 最后一个函数获得所有剩余空间
    if remaining_function > 0:
        function_sizes[FUNCTION_NAMES[-1]] += remaining_function
    
    # 7. 计算索引（按照内存布局顺序）
    current_index = 0
    
    # 按照内存布局顺序分配索引
    for section in MEMORY_LAYOUT_ORDER:
        if section == START_PART:
            instruction_map[START_PART] = current_index
            instruction_map[f"{START_PART}_end"] = current_index + start_size - 1
            current_index += start_size
        elif section == FINISH_PART:
            instruction_map[FINISH_PART] = current_index
            instruction_map[f"{FINISH_PART}_end"] = current_index + finish_size - 1
            current_index += finish_size
        elif section == MAIN_PART:
            instruction_map[MAIN_PART] = current_index
            instruction_map[f"{MAIN_PART}_end"] = current_index + main_size - 1
            current_index += main_size
        elif section == FUNCTION_PART:
            for name in FUNCTION_NAMES:
                size = function_sizes[name]
                if size > 0:
                    instruction_map[name] = current_index
                    instruction_map[f"{name}_end"] = current_index + size - 1
                    current_index += size
    
    # 8. 在main部分生成调用点（按顺序排列）
    main_start = instruction_map[MAIN_PART]
    main_end = instruction_map[f"{MAIN_PART}_end"]
    main_size = main_end - main_start + 1
    
    # 确保每个函数至少有一个调用点
    call_points = []  # 存储所有调用点（索引，函数名）
    
    # 为每个函数生成第一个调用点
    for name in FUNCTION_NAMES:
        if name in instruction_map:  # 只考虑存在的函数
            # 在main部分随机位置生成调用点
            call_index = random.randint(main_start, main_end)
            call_points.append((call_index, name))
    
    # 添加额外的调用点
    max_extra_calls = min(main_size // 10, len(FUNCTION_NAMES) * FUNCTION_RUN_TIMES)
    for _ in range(max_extra_calls):
        name = random.choice(FUNCTION_NAMES)
        if name in instruction_map:  # 只考虑存在的函数
            call_index = random.randint(main_start, main_end)
            call_points.append((call_index, name))
    
    # 按指令索引排序调用点
    call_points.sort(key=lambda x: x[0])
    
    # 为每个调用点分配唯一名称并存储到instruction_map
    call_count = {}
    for _, (call_index, name) in enumerate(call_points):
        # 更新调用计数
        call_count[name] = call_count.get(name, 0) + 1
        
        # 为第一个调用点使用简单名称
        if call_count[name] == 1:
            key = f"call_{name}"
        else:
            key = f"call_{name}_{call_count[name]}"
        
        instruction_map[key] = call_index
    
    # 打印开始和结束部分（调试用）
    print_start_end_info(instr_num)

# ======================
# 核心函数2：检查并标记点
# ======================
def check_and_mark_point(instr_num: int) -> Tuple[str, bool]:
    """
    检查当前指令数是否超过某个点，找出所有被超过的点中指令索引最小的点，
    标记为已使用并返回该点名称和True
    
    参数:
        instr_num: 当前指令数
    
    返回:
        (点名称, 是否触发) 元组
    """
    global instruction_map
    
    # 定义检查顺序（按执行顺序）
    point_order = [
        START_PART, f"{START_PART}_end",
        *FUNCTION_NAMES,
        *[f"{name}_end" for name in FUNCTION_NAMES],
        MAIN_PART, f"{MAIN_PART}_end",
        FINISH_PART, f"{FINISH_PART}_end",
        *[key for key in instruction_map if key.startswith("call_")]
    ]
    
    # 找出所有被超过且未使用的点
    candidate_points = []
    
    for point in point_order:
        # 跳过不存在的点
        if point not in instruction_map:
            continue
            
        # 检查是否已使用
        if f"used_{point}" in instruction_map:
            continue
            
        # 检查当前指令数是否超过该点
        if instr_num >= instruction_map[point]:
            candidate_points.append((point, instruction_map[point]))
    
    # 如果没有符合条件的点
    if not candidate_points:
        return "", False
    
    # 找出指令索引最小的点
    min_point = min(candidate_points, key=lambda x: x[1])
    point_name = min_point[0]
    
    # 标记为已使用
    instruction_map[f"used_{point_name}"] = True
    
    # 返回点名称和触发标志
    return point_name, True

# ======================
# 内置调试函数：打印开始和结束部分信息
# ======================

def print_start_end_info(total_instructions: int):
    """
    打印开始和结束部分的信息（调试用）
    
    参数:
        total_instructions: 总指令数
    """
    global instruction_map
    
    print("\n===== 开始和结束部分信息 =====")
    print(f"内存布局顺序: {MEMORY_LAYOUT_ORDER}")
    
    # start部分
    start = instruction_map[START_PART]
    start_end = instruction_map[f"{START_PART}_end"]
    start_size = start_end - start + 1
    print(f"{START_PART}: [{start}-{start_end}] ({start_size}条指令, {start_size/total_instructions*100:.1f}%)")
    
    # finish部分
    finish = instruction_map[FINISH_PART]
    finish_end = instruction_map[f"{FINISH_PART}_end"]
    finish_size = finish_end - finish + 1
    print(f"{FINISH_PART}: [{finish}-{finish_end}] ({finish_size}条指令, {finish_size/total_instructions*100:.1f}%)")
    
    # main部分
    main = instruction_map[MAIN_PART]
    main_end = instruction_map[f"{MAIN_PART}_end"]
    main_size = main_end - main + 1
    print(f"{MAIN_PART}: [{main}-{main_end}] ({main_size}条指令, {main_size/total_instructions*100:.1f}%)")
    
    # 函数部分
    print("\n函数部分:")
    for name in FUNCTION_NAMES:
        if name in instruction_map:
            func_start = instruction_map[name]
            func_end = instruction_map[f"{name}_end"]
            func_size = func_end - func_start + 1
            print(f"{name}: [{func_start}-{func_end}] ({func_size}条指令, {func_size/total_instructions*100:.1f}%)")
    
    # 调用点（按顺序排列）
    print("\n调用点（按指令索引排序）:")
    call_points = []
    for key, value in instruction_map.items():
        if key.startswith("call_"):
            # 提取函数名称
            parts = key.split("_")
            function_name = "_".join(parts[1:-1]) if len(parts) > 2 else parts[1]
            call_points.append((value, key, function_name))
    
    # 按指令索引排序
    call_points.sort(key=lambda x: x[0])
    
    # 打印调用点
    for index, key, function_name in call_points:
        print(f"指令 {index}: {key} (调用 {function_name})")
    
    print("=" * 40)

