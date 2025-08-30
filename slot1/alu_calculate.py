import random


from tool.tool import distribute_reg, generate_imm, select_registers 
from tool.tool import insert_data_reg
from tool.tool import select_pairs
from global_state.global_state import nop

from global_state.global_state import GR_NUM, update_written_registers, update_recent_written_registers
from global_state.global_state import recent_written_registers,written_registers
from global_state.global_state import enqueue_instruction,get_queue_tail_index

from global_state.global_state import slot1_queue
from config.config import RegConfig
from slot1.mov import generate_movigh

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
    "add": 1,  
    "not": 1,
}

def generate_addi(): 
    generate_alu_imm(mode = "addi") 

def generate_addic(): 
    generate_alu_imm(mode = "addic") 

def generate_subi():
    generate_alu_imm(mode = "subi")

def generate_subic():
    generate_alu_imm(mode = "subic")

def generate_sli():
    generate_alu_imm(mode = "sli")

def generate_srli():
    generate_alu_imm(mode = "srli")

def generate_srai():
    generate_alu_imm(mode = "srai")


def generate_add():
    generate_alu_reg(mode = "add")

def generate_addc():
    generate_alu_reg(mode = "addc")

def generate_sub():
    generate_alu_reg(mode = "sub")

def generate_subc():
    generate_alu_reg(mode = "subc")

def generate_mul32():
    generate_alu_reg(mode = "mul32")

def generate_mulu32():
    generate_alu_reg(mode = "mulu32")

def generate_mul64():
    generate_alu_reg(mode = "mul64")

def generate_mulu64():
    generate_alu_reg(mode = "mulu64")

def generate_and():
    generate_alu_reg(mode = "and")

def generate_or():
    generate_alu_reg(mode = "or")

def generate_xor():
    generate_alu_reg(mode = "xor")

def generate_max():
    generate_alu_reg(mode = "max")

def generate_min():
    generate_alu_reg(mode = "min")

def generate_sra64():
    generate_alu_reg(mode = "sra")

def generate_sl64():
    generate_alu_reg(mode = "sl")

def generate_srl64():
    generate_alu_reg(mode = "srl")



#reg是三个寄存器的指令
def generate_alu_reg(mode = "add"):
    if mode in ["add","addc","sub","subc","and","or","xor","max","min","mul32","mulu32"]:
        Rs,Rt = distribute_reg(reg1_set=True,reg2_set=True,reg1_bits=32,reg2_bits=32)
        Rd = select_registers(mode="GR",method="RANDOM",reg_type="",used_regs=recent_written_registers)
    else:
        Rs = select_pairs(mode="read",used_regs=written_registers,require_even=True)[0]
        Rd = select_pairs(mode="write",used_regs=written_registers,require_even=True)[0]
        random_check_control = random.randint(0,3)
        Rt = select_registers(mode="GR",method="RANDOM",reg_type="",used_regs=recent_written_registers)

        if random_check_control == 0:
            #Rt为0的时候，CF会被设置为0
            imm = "0x0000"
        else:
            imm = generate_imm(32,0)

        insert_data_reg(reg = Rt,imm = imm,wait_times = 1)
        check_control()


    #随机选择是否测试进位
    is_carry = random.choice([True,False])
    has_carry = mode == "addc" or mode == "subc"  #指令允许处理进位
    if is_carry and has_carry:
        insert_control()

    instr = f"{mode} {Rd} {Rs} {Rt}" 
    update_written_registers([Rd], mode="write") #更新已经使用过的寄存器
    update_recent_written_registers([Rd], ttl=WAIT_TIMES["add"],allow_decrease=True)  # 设置倒计时
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0])

    # 检查进位是否被设置
    if mode == "sl" or mode == "sra" or mode == "srl":
        check_control()

def generate_not():
    generate_alu_reg_2(mode = "not")

def generate_abs():
    generate_alu_reg_2(mode = "abs")

def generate_cbw():
    generate_alu_reg_2(mode = "cbw")

def generate_chw():
    generate_alu_reg_2(mode = "chw")

def generate_neg64():
    generate_alu_reg_2(mode = "neg64")

def generate_sat64():
    generate_alu_reg_2(mode = "sat64")

# 使用两个寄存器的指令
def generate_alu_reg_2(mode = "not"):
    if mode in ["not","abs","cbw","chw","neg"]:
        Rs = distribute_reg(reg1_set=True,reg1_bits=32)[0]
        Rd = select_registers(mode="GR",method="RANDOM",reg_type="",used_regs=recent_written_registers)
    else:
        Rs = select_pairs(mode="read",used_regs=written_registers,require_even=True)[0]
        Rd = select_pairs(mode="write",used_regs=written_registers,require_even=True)[0]
        # 设置OVF溢出标志位
        if mode == "sat64":
            random_check_control = random.randint(0,2)
            if random_check_control == 0:
                insert_control("0x00000000")
            elif random_check_control == 1:
                insert_control("0x00002000")
            elif random_check_control == 2:
                insert_control("0x00003000")
            
            
            

    instr = f"{mode} {Rd} {Rs}" 
    update_written_registers([Rd], mode="write") #更新已经使用过的寄存器
    update_recent_written_registers([Rd], ttl=WAIT_TIMES["not"],allow_decrease=True)  # 设置倒计时
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0])

def generate_test():
    Rs,Rt = distribute_reg(reg1_set=True,reg1_bits=32,reg2_set=True,reg2_bits=5)
    instr = f"test {Rs} {Rt}"
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0])
    check_control()

def generate_testi():
    Rs = distribute_reg(reg1_set=True,reg1_bits=32)[0]
    imm5 = generate_imm(5,0)
    instr = f"testi {Rs} {imm5}"
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0])
    check_control()

def generate_bclr():
    Rs = distribute_reg(reg1_set=True,reg1_bits=32)[0]
    imm5 = generate_imm(5,0)
    instr = f"bclr {Rs} {imm5}"
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0])

def generate_select():
    Rs,Rt = distribute_reg(reg1_set=True,reg1_bits=32,reg2_set=True,reg2_bits=32)
    Rd = select_registers(mode="GR",method="RANDOM",reg_type="",used_regs=recent_written_registers)
    random_check_control = random.randint(0,1)
    if random_check_control == 0: 
        insert_control("0x00f0")

    instr = f"select {Rd} {Rs} {Rt}"
    update_written_registers([Rd], mode="write") #更新已经使用过的寄存器
    update_recent_written_registers([Rd], ttl=WAIT_TIMES["add"],allow_decrease=True)  # 设置倒计时
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0])
    
def generate_setc():
    Rd = select_registers(mode="GR",method="RANDOM",reg_type="",used_regs=recent_written_registers)
    instr = f"setc {Rd}"
    random_check_control = random.randint(0,1)
    if random_check_control == 0: 
        insert_control("0x00f0")
    update_written_registers([Rd], mode="write") #更新已经使用过的寄存器
    update_recent_written_registers([Rd], ttl=WAIT_TIMES["add"],allow_decrease=True)  # 设置倒计时
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0])

def generate_bfext():
    generate_bf(mode = "bfext")

def generate_bfextu():
    generate_bf(mode = "bfextu")

def generate_bfst():
    generate_bf(mode = "bfst")

def generate_bf(mode = "bfext"):
    Rs = distribute_reg(reg1_set=True,reg1_bits=32)[0]
    imm1 = generate_imm(5,0)
    imm2 = generate_imm(5,0)
    Rd = select_registers(mode="GR",method="RANDOM",reg_type="",used_regs=recent_written_registers)

    instr = f"{mode} {Rd} {Rs} {imm1} {imm2}"

    update_written_registers([Rd], mode="write") #更新已经使用过的寄存器
    update_recent_written_registers([Rd], ttl=WAIT_TIMES["add"],allow_decrease=True)  # 设置倒计时
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0])
    

#imm是两个寄存器加一个操作数的指令
def generate_alu_imm(mode = "addi"): 
    #正常接收这个函数是Rd赋值，但是这里我们需要一个赋值过的Rs寄存器
    Rs,Rd = distribute_reg()
    imm11 = generate_imm(11,0)
    imm6 = generate_imm(6,0)

    if mode == "sli" or mode == "srai" or mode == "srli":
        imm = imm6
    else:
        imm = imm11


    #是否测试进位
    is_carry = random.choice([True,False])
    has_carry = mode == "addic" or mode == "subic"  #指令允许处理进位
    if is_carry and has_carry:
        insert_control()

    instr = f"{mode} {Rd} {Rs} {imm}"

    update_written_registers([Rd], mode="write") #更新已经使用过的寄存器
    update_recent_written_registers([Rd], ttl=WAIT_TIMES["add"],allow_decrease=True)  # 设置倒计时
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0])

    # 检查进位是否被设置
    if mode == "sli" or mode == "srai" or mode == "srli":
        check_control()

def generate_mac16():
    generate_mac(mode = "mac16")

def generate_macu16():
    generate_mac(mode = "macu16")

def generate_mac32():
    generate_mac(mode = "mac32")

def generate_macu32():
    generate_mac(mode = "macu32")

def generate_mac64():
    generate_mac(mode = "mac64")

def generate_macu64():
    generate_mac(mode = "macu64")

def generate_mac(mode = "mac16"):
    Rs,Rt = distribute_reg(reg1_set=True,reg2_set=True,reg1_bits=32,reg2_bits=32)
    if mode == "mac16" or mode == "macu16":
        # 这里要求Rd有值，所以设置为read
        Rd = select_pairs(mode="read",used_regs=written_registers)[0]
    else:
        Rd = update_written_registers([],"read","GR")  # 读取一个通用寄存器
        if Rs is None:
            generate_movigh("GR")
            Rd= update_written_registers([],"read","GR")  # 读取一个通用寄存器

    instr = f"{mode} {Rd} {Rs} {Rt}"
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0])

def insert_control(num = "0x0001"):
    #插入一个进位1到GR中
    Rd = select_registers(mode="GR",method="RANDOM",reg_type="",used_regs=recent_written_registers)
    insert_data_reg(reg = Rd,imm = num,wait_times = 1,slot2_wait = True,slot3_wait = True,mode = "unsigned")
    instr = f"movg2c {Rd}"
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0])
    
def check_control():
    #检查进位是否被设置
    nop(1,5)

    Rd = select_registers(mode="GR",method="RANDOM",reg_type="",used_regs=recent_written_registers)
    instr = f"movc2g {Rd}"
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0])
    update_recent_written_registers([Rd], ttl=WAIT_TIMES["add"],allow_decrease=True)  # 设置倒计时
