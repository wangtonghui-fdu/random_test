import random


from tool.tool import distribute_reg, generate_imm, select_registers 
from tool.tool import insert_data_reg
from tool.tool import select_pairs
from tool.tool import check_control,insert_control 

from global_state.global_state import update_written_registers, update_recent_written_registers
from global_state.global_state import recent_written_registers,written_registers
from global_state.global_state import enqueue_instruction,get_queue_tail_index

from global_state.global_state import slot1_queue
from slot1.mov import generate_movigh

WAIT_TIMES = {
    "add": 1,  
    "not": 1,
}


def generate_add(cla_test = False):
    generate_alu_reg(mode = "add", cla_test=cla_test)

def generate_addc(cla_test = False):
    generate_alu_reg(mode = "addc", cla_test=cla_test)

def generate_sub(cla_test = False):
    generate_alu_reg(mode = "sub", cla_test=cla_test)

def generate_subc(cla_test = False):
    generate_alu_reg(mode = "subc", cla_test=cla_test)

def generate_mul32(cla_test = False):
    generate_alu_reg(mode = "mul32", cla_test=cla_test)

def generate_mulu32(cla_test = False):
    generate_alu_reg(mode = "mulu32", cla_test=cla_test)

def generate_mul64(cla_test = False):
    generate_alu_reg(mode = "mul64", cla_test=cla_test)

def generate_mulu64(cla_test = False):
    generate_alu_reg(mode = "mulu64", cla_test=cla_test)

def generate_and(cla_test = False):
    generate_alu_reg(mode = "and", cla_test=cla_test)

def generate_or(cla_test = False):
    generate_alu_reg(mode = "or", cla_test=cla_test)

def generate_xor(cla_test = False):
    generate_alu_reg(mode = "xor", cla_test=cla_test)

def generate_max(cla_test = False):
    generate_alu_reg(mode = "max", cla_test=cla_test)

def generate_min(cla_test = False):
    generate_alu_reg(mode = "min", cla_test=cla_test)

def generate_sra64(cla_test = False):
    generate_alu_reg(mode = "sra", cla_test=cla_test)

def generate_sl64(cla_test = False):
    generate_alu_reg(mode = "sl", cla_test=cla_test)

def generate_srl64(cla_test = False):
    generate_alu_reg(mode = "srl", cla_test=cla_test)


#reg是三个寄存器的指令
def generate_alu_reg(mode = "add",cla_test = False):
    if mode not in ["sra","sl","srl"]:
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


    #随机选择是否测试进位
    is_carry = random.choice([True,False])
    has_carry = mode == "addc" or mode == "subc"  #指令允许处理进位
    if is_carry and has_carry:
        insert_control()

    instr = f"{mode} {Rd} {Rs} {Rt}" 
    update_written_registers([Rd], mode="write") #更新已经使用过的寄存器
    update_recent_written_registers([Rd], ttl=WAIT_TIMES["add"],allow_decrease=True)  # 设置倒计时
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0],cla_test=cla_test)

    # 检查进位是否被设置
    if mode in ["addc","add","subc","sub","sra","sl","srl"]:
        check_control()
def generate_not(cla_test = False):
    generate_alu_reg_2(mode = "not", cla_test=cla_test)

def generate_abs(cla_test = False):
    generate_alu_reg_2(mode = "abs", cla_test=cla_test)

def generate_cbw(cla_test = False):
    generate_alu_reg_2(mode = "cbw", cla_test=cla_test)

def generate_chw(cla_test = False):
    generate_alu_reg_2(mode = "chw", cla_test=cla_test)

def generate_neg64(cla_test = False):
    generate_alu_reg_2(mode = "neg64", cla_test=cla_test)

def generate_sat64(cla_test = False):
    generate_alu_reg_2(mode = "sat64", cla_test=cla_test)

# 使用两个寄存器的指令
def generate_alu_reg_2(mode = "not",cla_test = False):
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
                insert_control("0x0000")
            elif random_check_control == 1:
                insert_control("0x2000")
            elif random_check_control == 2:
                insert_control("0x3000")
            
            
            

    instr = f"{mode} {Rd} {Rs}" 
    update_written_registers([Rd], mode="write") #更新已经使用过的寄存器
    update_recent_written_registers([Rd], ttl=WAIT_TIMES["not"],allow_decrease=True)  # 设置倒计时
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0],cla_test=cla_test)

def generate_test(cla_test = False):
    Rs,Rt = distribute_reg(reg1_set=True,reg1_bits=32,reg2_set=True,reg2_bits=5)
    instr = f"test {Rs} {Rt}"
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0],cla_test=cla_test)
    check_control()

def generate_testi(cla_test = False):
    Rs = distribute_reg(reg1_set=True,reg1_bits=32)[0]
    imm5 = generate_imm(5,0)
    instr = f"testi {Rs} {imm5}"
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0],cla_test=cla_test)
    check_control()

def generate_bclr(cla_test = False):
    Rs = distribute_reg(reg1_set=True,reg1_bits=32)[0]
    imm5 = generate_imm(5,0)
    instr = f"bclr {Rs} {imm5}"
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0],cla_test=cla_test)

def generate_select(cla_test = False):
    Rs,Rt = distribute_reg(reg1_set=True,reg1_bits=32,reg2_set=True,reg2_bits=32)
    Rd = select_registers(mode="GR",method="RANDOM",reg_type="",used_regs=recent_written_registers)
    random_check_control = random.randint(0,1)
    if random_check_control == 0: 
        insert_control("0x0010")

    instr = f"select {Rd} {Rs} {Rt}"
    update_written_registers([Rd], mode="write") #更新已经使用过的寄存器
    update_recent_written_registers([Rd], ttl=WAIT_TIMES["add"],allow_decrease=True)  # 设置倒计时
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0],cla_test=cla_test)
    
def generate_setc(cla_test = False):
    Rd = select_registers(mode="GR",method="RANDOM",reg_type="",used_regs=recent_written_registers)
    instr = f"setc {Rd}"
    random_check_control = random.randint(0,1)
    if random_check_control == 0: 
        insert_control("0x0010")
    update_written_registers([Rd], mode="write") #更新已经使用过的寄存器
    update_recent_written_registers([Rd], ttl=WAIT_TIMES["add"],allow_decrease=True)  # 设置倒计时
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0],cla_test=cla_test)

def generate_bfext(cla_test = False):
    generate_bf(mode = "bfext", cla_test=cla_test)

def generate_bfextu(cla_test = False):
    generate_bf(mode = "bfextu", cla_test=cla_test)

def generate_bfst(cla_test = False):
    generate_bf(mode = "bfst", cla_test=cla_test)

def generate_bf(mode = "bfext",cla_test = False):
    Rs = distribute_reg(reg1_set=True,reg1_bits=32)[0]
    imm1 = generate_imm(5,0)
    imm2 = generate_imm(5,0,min=1)
    Rd = select_registers(mode="GR",method="RANDOM",reg_type="",used_regs=recent_written_registers)

    instr = f"{mode} {Rd} {Rs} {imm1} {imm2}"

    update_written_registers([Rd], mode="write") #更新已经使用过的寄存器
    update_recent_written_registers([Rd], ttl=WAIT_TIMES["add"],allow_decrease=True)  # 设置倒计时
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0],cla_test=cla_test)

def generate_addi(cla_test = False): 
    generate_alu_imm(mode = "addi", cla_test=cla_test) 

def generate_addic(cla_test = False): 
    generate_alu_imm(mode = "addic", cla_test=cla_test) 

def generate_subi(cla_test = False):
    generate_alu_imm(mode = "subi", cla_test=cla_test)

def generate_subic(cla_test = False):
    generate_alu_imm(mode = "subic", cla_test=cla_test)

def generate_sli(cla_test = False):
    generate_alu_imm(mode = "sli", cla_test=cla_test)

def generate_srli(cla_test = False):
    generate_alu_imm(mode = "srli", cla_test=cla_test)

def generate_srai(cla_test = False):
    generate_alu_imm(mode = "srai", cla_test=cla_test)

#imm是两个寄存器加一个操作数的指令
def generate_alu_imm(mode = "addi",cla_test = False): 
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
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0],cla_test=cla_test)

    # 检查进位是否被设置
    check_control()
def generate_mac16(cla_test = False):
    generate_mac(mode = "mac16", cla_test=cla_test)

def generate_macu16(cla_test = False):
    generate_mac(mode = "macu16", cla_test=cla_test)

def generate_mac32(cla_test = False):
    generate_mac(mode = "mac32", cla_test=cla_test)

def generate_macu32(cla_test = False):
    generate_mac(mode = "macu32", cla_test=cla_test)

def generate_mac64(cla_test = False):
    generate_mac(mode = "mac64", cla_test=cla_test)

def generate_macu64(cla_test = False):
    generate_mac(mode = "macu64", cla_test=cla_test)

def generate_mac(mode = "mac16",cla_test = False):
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
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0],cla_test = cla_test)

