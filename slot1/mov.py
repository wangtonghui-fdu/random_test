

from tool.tool import generate_imm, select_registers 
from global_state.global_state import GR_NUM, update_written_registers, update_recent_written_registers
from global_state.global_state import recent_written_registers
from global_state.global_state import enqueue_instruction,get_queue_tail_index,nop

from global_state.global_state import slot1_queue
from config.config import RegConfig

# 寄存器数量
GR_NUM = RegConfig.GR_NUM
OFF_NUM = RegConfig.OFF_NUM
BAR_NUM = RegConfig.BAR_NUM
MR_NUM = RegConfig.MR_NUM

# 所有寄存器集合
GR  = [f"GR{i}" for i in range(GR_NUM)]
OFF = [f"OFF{i}" for i in range(OFF_NUM)]
BAR = [f"BAR{i}" for i in range(BAR_NUM)]
MR  = [f"MR{i}" for i in range(MR_NUM)]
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



#检验是否写入OFF,BAR,MR寄存器的函数，因为这三种寄存器不会打印报告，所以移出重新看看
def insert_movg2g(reg,cla_test = False):
    if reg in MR or reg in BAR or reg in OFF:
        Rs = reg 
        Rd = select_registers(
            mode="GR",
            method="RANDOM",
            used_regs = [key for key, value in recent_written_registers.items() if value > 1]
        )
        update_written_registers([Rd], mode="write") #更新已经使用过的寄存器
        update_recent_written_registers([Rd], ttl=WAIT_TIMES["movg2g"],allow_decrease=True)  # 设置倒计时
        instr = f"movg2g {Rd} {Rs}"
        enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0],cla_test=cla_test)
# === 以下是每种 MOV 指令的处理函数 ===

#
def generate_movigh(mode="ALL",cla_test = False): 
    Rd = select_registers(
        mode=mode,
        method="RANDOM",
        used_regs = [key for key, value in recent_written_registers.items() if value > 1]
    )
    update_written_registers([Rd], mode="write") #更新已经使用过的寄存器
    update_recent_written_registers([Rd], ttl=WAIT_TIMES["movigh"],allow_decrease=True)  # 设置倒计时

    imm16 = generate_imm(bits=16, low_zero=0)
    instr = f"movigh {Rd} {imm16}"
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0],cla_test=cla_test)

    imm16 = generate_imm(bits=16, low_zero=0)
    instr = f"movigl {Rd} {imm16}"
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0],cla_test=cla_test)

    insert_movg2g(Rd)

         

def generate_movigl(cla_test = False):
    generate_movigh(cla_test=cla_test)

def generate_moviglz(cla_test = False):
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

    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0],cla_test=cla_test)

    insert_movg2g(Rd)



def generate_moviglx(cla_test = False):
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
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0],cla_test=cla_test)

    insert_movg2g(Rd)


def generate_movg2c(cla_test = False):
    Rs = update_written_registers([],"read","GR")  # 读取一个通用寄存器
    if Rs is None:
        generate_movigh("GR")
        Rs= update_written_registers([],"read","GR")  # 读取一个通用寄存器

    instr = f"movg2c {Rs}"
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0],cla_test=cla_test)

    Rd = select_registers(
        mode="GR",
        method="RANDOM",
        reg_type="",
        index=0,
        used_regs = [key for key, value in recent_written_registers.items() if value > 1]
    )
    nop(1,5)
    instr = f"movc2g {Rd}"
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0],cla_test=cla_test)

def generate_movg2g(cla_test = False):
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
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0],cla_test=cla_test)

    insert_movg2g(Rd)

def generate_movc2g():
    generate_movg2c()
