# tool.py
import random

from global_state.global_state import update_written_registers, update_recent_written_registers
from global_state.global_state import recent_written_registers
from global_state.global_state import enqueue_instruction,get_queue_tail_index

from global_state.global_state import slot1_queue,slot2_queue,slot3_queue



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


def insert_data_reg(reg, imm,wait_times = 1,slot2_wait = False,slot3_wait = False):
    """
    将立即数 imm 插入到寄存器 reg 中，分为高低两部分。
    imm 应为小写十六进制字符串，如 '0x0040'
    wait_times 是限制写回寄存器下次调用的时间，防止过早访问没有写回的寄存器，
    slot2_wait 和 slot3_wait 控制是否等待当前 slot2 和 slot3 的指令队列。
    """

    imm_hex = f"{int(imm, 16):08X}" 
    high_bits = imm_hex[:4] 
    low_bits = imm_hex[4:] 
    high_part = f"0x{high_bits}"
    low_part = f"0x{low_bits}"

    update_written_registers([reg], mode="write") #更新已经使用过的寄存器
    update_recent_written_registers([reg], ttl=wait_times,allow_decrease=True)  # 设置倒计时
    instr = f"movigl {reg} {low_part}"

    slot2_tail = 0
    slot3_tail = 0
    if slot2_wait:
        slot2_tail = get_queue_tail_index(queue = slot2_queue,slot=2)
    if slot3_wait:
        slot3_tail = get_queue_tail_index(queue = slot3_queue,slot=3)

    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(queue = slot1_queue,slot=1),slot2_tail,slot3_tail])
    
    instr = f"movigh {reg} {high_part}"
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(queue = slot1_queue,slot=1),slot2_tail,slot3_tail])

def distribute_reg():
    Rd = update_written_registers(reg_list = None,mode = "read",reg_type="GR") 
    if Rd == None:
        Rd = select_registers(
            mode="GR",
            method="RANDOM",
            reg_type="",
            index=0,
            used_regs = [key for key, value in recent_written_registers.items() if value > 1]
        )
        #给Rd寄存器赋存入地址的值
        imm32 = generate_imm(bits=32, low_zero=0)
        insert_data_reg(Rd,imm32,wait_times=5,slot2_wait=True,slot3_wait=True)
    Rs = select_registers(
        mode="GR",
        method="RANDOM",
        reg_type="",
        index=0,
        #避免rs和rd寄存器相同
        used_regs = [key for key, value in recent_written_registers.items() if value > 1] + [Rd]
    )
    return (Rd,Rs)

#store数据进入某地址的函数
def store_data(data_reg,imm, base_reg = None,bit_width = 32):
    Rd = data_reg
    Rs = base_reg
    if base_reg == None:
        instr = f"storei{bit_width} {Rd} {imm}"
    else:
        instr = f"store{bit_width} {Rd} {Rs} {imm}"

    slot1_tail = get_queue_tail_index(slot1_queue,1)
    enqueue_instruction(slot_queue = slot3_queue,inst_str = instr,dep_list=[slot1_tail,0,get_queue_tail_index(queue = slot3_queue,slot = 3)])

