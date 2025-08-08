# tool.py
import random

def select_registers(mode, method, reg_type=None, index=None, used_regs=None):
    """
    随机或指定选择一个寄存器，避免重复使用 used_regs 中的寄存器（仅 RANDOM 模式）。

    参数：
        mode:       使用的寄存器类别（"GR"、"OFF"、"BAR"、"MR"、"ALL"）
        method:     "RANDOM" 或 "FIXED"
        reg_type:   当 method="FIXED" 时使用，如 "GR"（返回 GR+index 的寄存器）
        index:      当 method="FIXED" 时使用的编号（int）
        used_regs:  已使用寄存器列表，仅 RANDOM 时使用

    返回：
        一个寄存器名（如 "GR5"）
    """
    if used_regs is None:
        used_regs = []

    # 所有寄存器集合
    GR  = [f"GR{i}" for i in range(32)]
    OFF = [f"OFF{i}" for i in range(4)]
    BAR = [f"BAR{i}" for i in range(4)]
    MR  = [f"MR{i}" for i in range(4)]

    # 根据 mode 决定允许选择的集合
    if mode == "GR":
        available_regs = GR
    elif mode == "OFF":
        available_regs = OFF
    elif mode == "BAR":
        available_regs = BAR
    elif mode == "MR":
        available_regs = MR
    elif mode == "ALL":
        available_regs = GR + OFF + BAR + MR
    else:
        raise ValueError("mode 应为 'GR'、'OFF'、'BAR'、'MR' 或 'ALL'")

    if method == "FIXED":
        if reg_type is None or index is None:
            raise ValueError("FIXED 模式下必须提供 reg_type 和 index")
        
        # 检查 index 合法性
        if reg_type == "GR" and 0 <= index < 32:
            return f"GR{index}"
        elif reg_type == "OFF" and 0 <= index < 4:
            return f"OFF{index}"
        elif reg_type == "BAR" and 0 <= index < 4:
            return f"BAR{index}"
        elif reg_type == "MR" and 0 <= index < 4:
            return f"MR{index}"
        else:
            raise IndexError(f"索引 {index} 对应 {reg_type} 寄存器超出范围")

    elif method == "RANDOM":
        # 过滤掉 used_regs 中已用寄存器
        filtered_regs = [reg for reg in available_regs if reg not in used_regs]
        if not filtered_regs:
            raise RuntimeError("没有可用的寄存器可供选择")
        return random.choice(filtered_regs)

    else:
        raise ValueError("method 应为 'RANDOM' 或 'FIXED'")

def generate_imm(bits: int, low_zero: int) -> str:
    """
    生成一个随机立即数，满足指定总位数，并确保低位为0的位数。
    返回小写十六进制字符串，如 '0x0040'
    """
    if bits <= 0 or bits > 32:
        raise ValueError("bits 必须在 1 到 32 位之间")
    if low_zero < 0 or low_zero > bits:
        raise ValueError("low_zero 不能大于 bits")

    usable_bits = bits - low_zero
    value = random.randint(0, (1 << usable_bits) - 1)
    value <<= low_zero

    # 小写十六进制格式
    hex_str = f"0x{value:0{(bits + 3) // 4}x}"
    return hex_str
if __name__ == "__main__":
    # 测试代码放这里
    print("测试立即数生成：")
    for i in range(10):
        print(generate_imm(14, 0))
