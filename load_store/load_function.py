

from tool.tool import select_registers 
from tool.tool import distribute_reg,store_data,insert_data_reg
from tool.ram import generate_memory_imm
from global_state.global_state import update_written_registers,update_recent_written_registers,update_slot_rely
from global_state.global_state import recent_written_registers
from global_state.global_state import enqueue_instruction,get_queue_tail_index

from global_state.global_state import slot1_queue,slot2_queue,slot3_queue
from config.config import TestConfig

#测试规模
TEST_SCALE = not TestConfig.EXPANDED_TEST_SCOPE

from config.config import RegConfig


# 寄存器数量
GR_NUM = RegConfig.GR_NUM
BAR_NUM = RegConfig.BAR_NUM
MR_NUM = RegConfig.MR_NUM
OFF_NUM = RegConfig.OFF_NUM

# 所有寄存器集合
GR  = [f"GR{i}" for i in range(GR_NUM)]
OFF = [f"OFF{i}" for i in range(OFF_NUM)]
BAR = [f"BAR{i}" for i in range(BAR_NUM)]
MR  = [f"MR{i}" for i in range(MR_NUM)]
# Define macro parameters for each function's waiting time

ADDR_RANGE = 16 #地址范围的2进制位数
OFF_RANGE = 4 #storeo和loado指令的访问步长
WAIT_TIMES = {
    "load": 5,
    "store": 5,

    "loadu": 5,
    "storeu": 5,

    "loado": 5,
    "storeo": 5,

    "loadi": 5,
    "storei": 5,

    "loadui": 5,
    "storeui": 5,
}
#不同访存宽度对应的基地址低位为0的位数
LOW_ZERO = {
    8 : 0,
    16 : 1,
    32 : 2,
}

#load核心函数
def generate_load(bit_width): 
    Rd,Rs = distribute_reg()
    #给Rs寄存器赋地址基值;
    low_zero = LOW_ZERO[bit_width]  #低位为0的数

    immbase,imm9 = generate_memory_imm(bit_width=bit_width,low_zero=low_zero)
    insert_data_reg(Rs,immbase,WAIT_TIMES["load"],slot2_wait=True,slot3_wait=True,use_mov=TEST_SCALE)  #将地址基值存入Rs寄存器
    #偏移量
    
    store_data(base_reg=Rs,data_reg=Rd,imm=imm9,bit_width=bit_width)
    Rd = select_registers(
        mode="GR",
        method="RANDOM",
        reg_type="",
        index=0,
        used_regs = [key for key, value in recent_written_registers.items() if value > 1]
    )
    instr = f"load{bit_width} {Rd} {Rs} {imm9}"
    slot1_tail = get_queue_tail_index(slot1_queue)
    slot3_tail = get_queue_tail_index(slot3_queue)
    enqueue_instruction(slot_queue = slot2_queue,inst_str = instr,dep_list=[slot1_tail,get_queue_tail_index(queue = slot2_queue),slot3_tail])

    slot2_tail = get_queue_tail_index(slot2_queue)
    update_written_registers([Rd], mode="write",slot_rely=[0,slot2_tail,0]) #更新已经使用过的寄存器
    update_recent_written_registers([Rd], ttl=WAIT_TIMES["load"],allow_decrease=True)  # 设置倒计时

def generate_loadu(bit_width): 
    Rd,Rs = distribute_reg()
    #给Rs寄存器赋地址基值;
    low_zero = LOW_ZERO[bit_width]  #低位为0的数


    immbase,imm9 = generate_memory_imm(bit_width=bit_width,low_zero=low_zero)

    insert_data_reg(Rs,immbase,WAIT_TIMES["loadu"],slot2_wait=True,slot3_wait=True,use_mov=TEST_SCALE)
    store_data(base_reg=Rs,data_reg=Rd,imm=imm9,bit_width=bit_width)

    Rd = select_registers(
        mode="GR",
        method="RANDOM",
        reg_type="",
        index=0,
        used_regs = [key for key, value in recent_written_registers.items() if value > 1]
    )

    instr = f"loadu{bit_width} {Rd} {Rs} {imm9}"
    slot1_tail = get_queue_tail_index(slot1_queue)
    slot3_tail = get_queue_tail_index(slot3_queue)
    enqueue_instruction(slot_queue = slot2_queue,inst_str = instr,dep_list=[slot1_tail,get_queue_tail_index(queue = slot2_queue),slot3_tail])

    slot2_tail = get_queue_tail_index(slot2_queue)
    update_written_registers([Rd], mode="write",slot_rely=[0,slot2_tail,0]) #更新已经使用过的寄存器
    update_recent_written_registers([Rd], ttl=WAIT_TIMES["load"],allow_decrease=True)  # 设置倒计时

def generate_loadi(bit_width): 
    Rd,_ = distribute_reg()

    #偏移量
    imm15 = generate_memory_imm(bit_width=bit_width,low_zero=0,need_base=False,imm_width=15)[1]
    if imm15 == "0x0000":
        return None
    
    store_data(data_reg=Rd,imm=imm15,bit_width=bit_width)
    Rd = select_registers(
        mode="GR",
        method="RANDOM",
        reg_type="",
        index=0,
        used_regs = [key for key, value in recent_written_registers.items() if value > 1]
    )

    instr = f"loadi{bit_width} {Rd} {imm15}"
    slot3_tail = get_queue_tail_index(slot3_queue)
    enqueue_instruction(slot_queue = slot2_queue,inst_str = instr,dep_list=[0,get_queue_tail_index(queue = slot2_queue),slot3_tail])

    slot2_tail = get_queue_tail_index(slot2_queue)
    update_written_registers([Rd], mode="write",slot_rely=[0,slot2_tail,0]) #更新已经使用过的寄存器
    update_recent_written_registers([Rd], ttl=WAIT_TIMES["load"],allow_decrease=True)  # 设置倒计时

def generate_loadui(bit_width): 
    Rd,_ = distribute_reg()

    #偏移量
    imm15 = generate_memory_imm(bit_width=bit_width,low_zero=0,need_base=False,imm_width=15)[1]
    if imm15 == "0x0000":
        return None
    
    store_data(data_reg=Rd,imm=imm15,bit_width=bit_width)
    Rd = select_registers(
        mode="GR",
        method="RANDOM",
        reg_type="",
        index=0,
        used_regs = [key for key, value in recent_written_registers.items() if value > 1]
    )

    instr = f"loadui{bit_width} {Rd} {imm15}"
    slot3_tail = get_queue_tail_index(slot3_queue)
    enqueue_instruction(slot_queue = slot2_queue,inst_str = instr,dep_list=[0,get_queue_tail_index(queue = slot2_queue),slot3_tail])

    slot2_tail = get_queue_tail_index(slot2_queue)
    update_written_registers([Rd], mode="write",slot_rely=[0,slot2_tail,0]) #更新已经使用过的寄存器
    update_recent_written_registers([Rd], ttl=WAIT_TIMES["load"],allow_decrease=True)  # 设置倒计时
