import random


from tool.tool import generate_imm, select_registers 
from global_state.global_state import update_written_registers, update_recent_written_registers
from global_state.global_state import recent_written_registers
from global_state.global_state import enqueue_instruction,get_queue_tail_index,nop

from global_state.global_state import slot1_queue,slot2_queue,slot3_queue

# 所有寄存器集合
GR  = [f"GR{i}" for i in range(32)]
OFF = [f"OFF{i}" for i in range(4)]
BAR = [f"BAR{i}" for i in range(4)]
MR  = [f"MR{i}" for i in range(4)]
# Define macro parameters for each function's waiting time

WAIT_TIMES = {
    "movigh": 1,  
    "movigl": 1,  
    "moviglz": 1,  
    "moviglx": 1,  
    "movg2c": 1,  
    "movg2g": 1,  
    "movc2g": 1,  
}

def handle_slot1_instr(instr_name: str):
    """
    MOV 指令分发函数，根据 instr_name 调用对应子函数
    支持 random - 随机选择一个指令执行
    其他无效指令将静默忽略
    """
    instr_name = instr_name.lower()
    mov_instr_map = {
        "movigh": generate_movigh,
        "movigl": generate_movigl,
        "moviglz": generate_moviglz,
        "moviglx": generate_moviglx,
        "movg2c": generate_movg2c,
        "movg2g": generate_movg2g,
        "movc2g": generate_movc2g,
        "random": None,  # 特殊标记
        "random1": None  # 特殊标记
    }

    if instr_name == "random" or instr_name == "random1":
        # 创建随机选择池（排除 random 自身）
        choices = [key for key in mov_instr_map.keys() if key != "random" and key != "random1"]
        # 随机选择一个指令并执行
        mov_instr_map[random.choice(choices)]()
    elif instr_name in mov_instr_map:
        mov_instr_map[instr_name]()  # 执行指定指令
    # 其他情况静默不执行


#检验是否写入OFF,BAR,MR寄存器的函数，因为这三种寄存器不会打印报告，所以移出重新看看
def insert_movg2g(reg):
    if reg in MR or reg in BAR or reg in OFF:
        Rs = reg 
        Rd = select_registers(
            mode="GR",
            method="RANDOM",
            reg_type="",
            index=0,
            used_regs = [key for key, value in recent_written_registers.items() if value > 1]
        )
        update_written_registers([Rd], mode="write") #更新已经使用过的寄存器
        update_recent_written_registers([Rd], ttl=WAIT_TIMES["movg2g"],allow_decrease=True)  # 设置倒计时
        instr = f"movg2g {Rd} {Rs}"
        enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0])
# === 以下是每种 MOV 指令的处理函数 ===

#
def generate_movigh(mode="ALL"): 
    Rd = select_registers(
        mode=mode,
        method="RANDOM",
        reg_type="",
        index=0,
        used_regs = [key for key, value in recent_written_registers.items() if value > 1]
    )
    update_written_registers([Rd], mode="write") #更新已经使用过的寄存器
    update_recent_written_registers([Rd], ttl=WAIT_TIMES["movigh"],allow_decrease=True)  # 设置倒计时

    imm16 = generate_imm(bits=16, low_zero=0)
    instr = f"movigl {Rd} {imm16}"
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0])

    imm16 = generate_imm(bits=16, low_zero=0)
    instr = f"movigh {Rd} {imm16}"
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0])

    insert_movg2g(Rd)

         

def generate_movigl():
    generate_movigh()

def generate_moviglz():
    Rd = select_registers(
        mode="ALL",
        method="RANDOM",
        reg_type="",
        index=0,
        used_regs = [key for key, value in recent_written_registers.items() if value > 1]
    )
    update_written_registers([Rd], mode="write") #更新已经使用过的寄存器
    update_recent_written_registers([Rd], ttl=WAIT_TIMES["moviglz"],allow_decrease=True)  # 设置倒计时

    imm16 = generate_imm(bits=16, low_zero=0)
    instr = f"moviglz {Rd} {imm16}"
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0])

    insert_movg2g(Rd)



def generate_moviglx():
    Rd = select_registers(
        mode="ALL",
        method="RANDOM",
        reg_type="",
        index=0,
        used_regs = [key for key, value in recent_written_registers.items() if value > 1]
    )
    update_written_registers([Rd], mode="write") #更新已经使用过的寄存器
    update_recent_written_registers([Rd], ttl=WAIT_TIMES["moviglx"],allow_decrease=True)  # 设置倒计时

    imm16 = generate_imm(bits=16, low_zero=0)
    instr = f"moviglx {Rd} {imm16}"
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0])

    insert_movg2g(Rd)


def generate_movg2c():
    Rs = update_written_registers([],"read","GR")  # 读取一个通用寄存器
    if Rs is None:
        generate_movigh("GR")
        Rs= update_written_registers([],"read","GR")  # 读取一个通用寄存器

    instr = f"movg2c {Rs}"
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0])

    Rd = select_registers(
        mode="GR",
        method="RANDOM",
        reg_type="",
        index=0,
        used_regs = [key for key, value in recent_written_registers.items() if value > 1]
    )
    nop(1,5)
    instr = f"movc2g {Rd}"
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0])

def generate_movg2g():
    Rs = update_written_registers([],"read") 
    if Rs is None:
        generate_movigh()
        Rs = update_written_registers([],"read") 

    Rd = select_registers(
        mode="ALL",
        method="RANDOM",
        reg_type="",
        index=0,
        used_regs = [key for key, value in recent_written_registers.items() if value > 1]
    )
    update_written_registers([Rd], mode="write") #更新已经使用过的寄存器
    update_recent_written_registers([Rd], ttl=WAIT_TIMES["movg2g"],allow_decrease=True)  # 设置倒计时

    instr = f"movg2g {Rd} {Rs}"
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0])

    insert_movg2g(Rd)

def generate_movc2g():
    generate_movg2c()
