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

ADDR_RANGE = 16 #地址范围的2进制位数
OFF_RANGE = 4 #storeo和loado指令的访问步长
WAIT_TIMES = {
    "load": 1,
    "store": 5,

    "loadu": 1,
    "storeu": 5,

    "loado16": 1,
    "loado32": 1,
    "storeo16": 1,
    "storeo32": 1,

    "loadi8": 1,
    "loadi16": 1,
    "loadi32": 1,
    "storei8": 1,
    "storei16": 1,
    "storei32": 1,

    "loadui8": 1,
    "loadui16": 1,
    "loadui32": 1,
    "storeui8": 1,
    "storeui16": 1,
    "storeui32": 1,
}
#不同访存宽度对应的基地址低位为0的位数
LOW_ZERO = {
    8 : 0,
    16 : 1,
    32 : 2,
}

def insert_data_reg(reg, imm,wait_times = 1):
    imm_hex = f"{int(imm, 16):08X}" 
    high_bits = imm_hex[:4] 
    low_bits = imm_hex[4:] 
    high_part = f"0x{high_bits}"
    low_part = f"0x{low_bits}"

    update_written_registers([reg], mode="write") #更新已经使用过的寄存器
    update_recent_written_registers([reg], ttl=wait_times,allow_decrease=True)  # 设置倒计时
    instr = f"movigl {reg} {low_part}"
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(queue = slot1_queue,slot=1),0,0])
    
    instr = f"movigh {reg} {high_part}"
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(queue = slot1_queue,slot=1),0,0])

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
        insert_data_reg(Rd,imm32,0)
    Rs = select_registers(
        mode="GR",
        method="RANDOM",
        reg_type="",
        index=0,
        used_regs = [key for key, value in recent_written_registers.items() if value > 1]
    )
    return (Rd,Rs)

     

def handle_slot3_instr(instr_name: str):
    """
    MOV 指令分发函数，根据 instr_name 调用对应子函数
    支持 random - 随机选择一个指令执行
    其他无效指令将静默忽略
    """
    instr_name = instr_name.lower()
    store_instr_map = {
         "store8": generate_store8,
         "store16": generate_store16,
         "store32": generate_store32,

         "storeu8": generate_storeu8,
         "storeu16": generate_storeu16,
         "storeu32": generate_storeu32,

         "storeo16": generate_storeo16,
         "storeo32": generate_storeo32,

         "storei8": generate_storei8,
         "storei16": generate_storei16,
         "storei32": generate_storei32,

        "storeui8": generate_storeui8,
        "storeui16": generate_storeui16,
        "storeui32": generate_storeui32,
        "random": None,  # 特殊标记
        "random3": None  # 特殊标记
    }

    if instr_name == "random" or instr_name == "random3":
        # 创建随机选择池（排除 random 自身）
        choices = [key for key in store_instr_map.keys() if key != "random" and key != "random3"]
        # 随机选择一个指令并执行
        store_instr_map[random.choice(choices)]()
    elif instr_name in store_instr_map:
        store_instr_map[instr_name]()  # 执行指定指令
    # 其他情况静默不执行

#===== store函数========#
#bit_width调宽度8,16,32
#store
def generate_store8():
     generate_store(8)

def generate_store16():
     generate_store(16)

def generate_store32():
     generate_store(32)

#storeu
def generate_storeu8():
     generate_storeu(8)

def generate_storeu16():
     generate_storeu(16)

def generate_storeu32():
     generate_storeu(32)

#storei
def generate_storei8():
     generate_storei(8)

def generate_storei16():
     generate_storei(16)

def generate_storei32():
     generate_storei(16)

#storeui
def generate_storeui8():
     generate_storeui(8)

def generate_storeui16():
     generate_storeui(16)

def generate_storeui32():
     generate_storei(16)

def generate_storeo16():
     generate_storeo(16)

def generate_storeo32():
     generate_storeo(32)

#核心store代码
def generate_store(bit_width):
    Rd,Rs = distribute_reg()

    #给Rs寄存器赋地址基值;
    low_zero = LOW_ZERO[bit_width]  #低位为0的数

    imm16 = generate_imm(bits=ADDR_RANGE, low_zero=low_zero)
    insert_data_reg(Rs,imm16,WAIT_TIMES["store"])
     
    #偏移量
    imm9 = generate_imm(bits=9, low_zero=0)
    slot1_tail = get_queue_tail_index(slot1_queue,1)

    instr = f"store{bit_width} {Rd} {Rs} {imm9}"
#      instr = f"store16 {Rd} {Rs} {imm9} {slot1_tail}"  #调试用
    enqueue_instruction(slot_queue = slot3_queue,inst_str = instr,dep_list=[slot1_tail,0,get_queue_tail_index(queue = slot3_queue,slot = 3)])


def generate_storeu(bit_width):
    Rd,Rs = distribute_reg()

    #给Rs寄存器赋地址基值;
    low_zero = LOW_ZERO[bit_width]  #低位为0的数

    imm16 = generate_imm(bits=ADDR_RANGE, low_zero=low_zero)
    insert_data_reg(Rs,imm16,WAIT_TIMES["storeu"])
     
    #偏移量
    imm9 = generate_imm(bits=9, low_zero=0)
    slot1_tail = get_queue_tail_index(slot1_queue,1)

    instr = f"storeu{bit_width} {Rd} {Rs} {imm9}"
#      instr = f"store16 {Rd} {Rs} {imm9} {slot1_tail}"  #调试用
    enqueue_instruction(slot_queue = slot3_queue,inst_str = instr,dep_list=[slot1_tail,0,get_queue_tail_index(queue = slot3_queue,slot = 3)])

def generate_storei(bit_width):
    Rd,_ = distribute_reg()
     
    #偏移量
    imm16 = generate_imm(bits=16, low_zero=0)

#      slot1_tail = get_queue_tail_index(slot1_queue,1)
    instr = f"storei{bit_width} {Rd} {imm16}"
#      instr = f"store16 {Rd} {Rs} {imm9} {slot1_tail}"  #调试用
    enqueue_instruction(slot_queue = slot3_queue,inst_str = instr,dep_list=[0,0,get_queue_tail_index(queue = slot3_queue,slot = 3)])

def generate_storeui(bit_width):
    Rd,_ = distribute_reg()
     
    #偏移量
    imm16 = generate_imm(bits=16, low_zero=0)

#      slot1_tail = get_queue_tail_index(slot1_queue,1)
    instr = f"storeui{bit_width} {Rd} {imm16}"
#      instr = f"store16 {Rd} {Rs} {imm9} {slot1_tail}"  #调试用
    enqueue_instruction(slot_queue = slot3_queue,inst_str = instr,dep_list=[0,0,get_queue_tail_index(queue = slot3_queue,slot = 3)])

def generate_storeo(bit_width):
    Rd,Rs = distribute_reg()
    #给Rs寄存器赋地址基值;
    low_zero = LOW_ZERO[bit_width]  #低位为0的数
    imm = generate_imm(bits=ADDR_RANGE, low_zero=low_zero)
    immOFF = generate_imm(bits=OFF_RANGE, low_zero=low_zero)

    insert_data_reg(Rs,imm,WAIT_TIMES["storeu"])
    
    offset_number = random.randint(-5, 5)
    access_number = random.randint(10,20)

    immBar = hex(int(imm,16) + offset_number * int(immOFF,16))
    immMR = hex(access_number * int(immOFF,16))

    register_number = random.randint(0, 3)
    BAR = f"BAR{register_number}" 
    OFF = f"OFF{register_number}" 
    MR = f"MR{register_number}" 

    insert_data_reg(BAR,immBar,access_number)
    insert_data_reg(MR,immMR,access_number)
    insert_data_reg(OFF,immOFF,access_number)
    instr = f"storeo{bit_width} {Rd} {Rs} {BAR}"
    slot1_tail = get_queue_tail_index(slot1_queue,1)
    for _ in range(access_number):
        enqueue_instruction(slot_queue = slot3_queue,inst_str = instr,dep_list=[slot1_tail,0,get_queue_tail_index(queue = slot3_queue,slot = 3)])
    

     






def handle_slot2_instr(instr_name: str):
    """
    MOV 指令分发函数，根据 instr_name 调用对应子函数
    支持 random - 随机选择一个指令执行
    其他无效指令将静默忽略
    """
    instr_name = instr_name.lower()
    load_instr_map = {
        "load8": generate_load8,
        "load16": generate_load16,
#          "load32": 1,

#          "loadu8": 1,
#          "loadu16": 1,
#          "loadu32": 1,

#          "loado16": 1,
#          "loado32": 1,

#          "loadi8": 1,
#          "loadi16": 1,
#          "loadi32": 1,

#          "loadui8": 1,
#          "loadui16": 1,
#          "loadui32": 1,
        "random": None,  # 特殊标记
        "random2": None  # 特殊标记
    }

    if instr_name == "random":
        # 创建随机选择池（排除 random 自身）
        choices = [key for key in load_instr_map.keys() if key != "random"]
        # 随机选择一个指令并执行
        load_instr_map[random.choice(choices)]()
    elif instr_name in load_instr_map:
        load_instr_map[instr_name]()  # 执行指定指令
    # 其他情况静默不执行



def generate_load8(): 
    print("hello")     

def generate_load16(): 
    print("hello")     
