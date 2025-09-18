import random


from tool.tool import generate_imm, select_registers 
from tool.tool import insert_data_reg

from global_state.global_state import GR_NUM, update_written_registers, update_recent_written_registers
from global_state.global_state import recent_written_registers
from global_state.global_state import enqueue_instruction,get_queue_tail_index

from global_state.global_state import slot1_queue
from slot1.alu_calculate import check_control

WAIT_TIMES = {
    "eqi": 1,  
    "eq": 1,  
}
def generate_eqi(cla_test = False):
    generate_compare_imm(mode = "eqi", cla_test = cla_test)

def generate_neqi(cla_test = False):
    generate_compare_imm(mode = "neqi", cla_test = cla_test)

def generate_gti(cla_test = False):
    generate_compare_imm(mode = "gti", cla_test = cla_test)

def generate_lti(cla_test = False):
    generate_compare_imm(mode = "lti", cla_test = cla_test)

def generate_gei(cla_test = False):
    generate_compare_imm(mode = "gei", cla_test = cla_test)

def generate_lei(cla_test = False):
    generate_compare_imm(mode = "lei", cla_test = cla_test)

def generate_eqiu(cla_test = False):
    generate_compare_imm(mode = "eqiu", cla_test = cla_test)

def generate_neqiu(cla_test = False):
    generate_compare_imm(mode = "neqiu", cla_test = cla_test)

def generate_ltiu(cla_test = False):
    generate_compare_imm(mode = "ltiu", cla_test = cla_test)

def generate_gtiu(cla_test = False):
    generate_compare_imm(mode = "gtiu", cla_test = cla_test)

def generate_geiu(cla_test = False):
    generate_compare_imm(mode = "geiu", cla_test = cla_test)

def generate_leiu(cla_test = False):
    generate_compare_imm(mode = "leiu", cla_test = cla_test)


def generate_eq(cla_test = False):
    generate_compare(mode = "eq", cla_test = cla_test)

def generate_neq(cla_test = False):
    generate_compare(mode = "neq", cla_test = cla_test)

def generate_gt(cla_test = False):
    generate_compare(mode = "gt", cla_test = cla_test)

def generate_lt(cla_test = False):
    generate_compare(mode = "lt", cla_test = cla_test)

def generate_ge(cla_test = False):
    generate_compare(mode = "ge", cla_test = cla_test)

def generate_le(cla_test = False):
    generate_compare(mode = "le", cla_test = cla_test)

def generate_gtu(cla_test = False):
    generate_compare(mode = "gtu", cla_test = cla_test)

def generate_ltu(cla_test = False):
    generate_compare(mode = "ltu", cla_test = cla_test)

def generate_geu(cla_test = False):
    generate_compare(mode = "geu", cla_test = cla_test)

def generate_leu(cla_test = False):
    generate_compare(mode = "leu", cla_test = cla_test)

def generate_equ(cla_test = False):
    generate_compare(mode = "equ", cla_test = cla_test)

def generate_nequ(cla_test = False):
    generate_compare(mode = "nequ", cla_test = cla_test)


def generate_compare_imm(mode = "eqi",cla_test = False):
    Rd = select_registers(
        mode="GR",
        method="RANDOM",
        used_regs = [key for key, value in recent_written_registers.items() if value > 1]
    )
    probability = 3

    #各种比较有对应概率使用相同的立即数,eqi和neqi使用相同立即数的概率为0.5
    if mode == "neqi" or mode == "eqi" or mode == "neqiu" or mode == "eqiu":
        probability = 1
    elif mode == "lti" or mode == "gti" or mode == "ltiu" or mode == "gtiu":
        probability = 3
    elif mode == "lei" or mode == "gei" or mode == "leiu" or mode == "geiu":
        probability = 2

    mode_random = random.randint(0, probability)
    imm9 = generate_imm(9, 0)
    instr = f"{mode} {Rd} {imm9}"

    if mode_random == 0:
        # 随机选择是否拓展
        mode_signed = random.choice(["signed", "unsigned"])
        insert_data_reg(Rd,imm9,WAIT_TIMES["eqi"],mode=mode_signed)
    else:
        # 取另一个立即数
        imm9 = generate_imm(9, 0)

        # 随机选择是否拓展
        mode_signed = random.choice(["signed", "unsigned"])
        insert_data_reg(Rd,imm9,WAIT_TIMES["eqi"],mode=mode_signed)

    update_written_registers([Rd], mode="write") #更新已经使用过的寄存器
    update_recent_written_registers([Rd], ttl=WAIT_TIMES["eqi"],allow_decrease=True)  # 设置倒计时
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0],cla_test=cla_test)
    # 读取控制寄存器，确认状态
    check_control()

def generate_compare(mode = "eq",cla_test = False):
    Rd = select_registers(
        mode="GR",
        method="RANDOM",
        used_regs = [key for key, value in recent_written_registers.items() if value > 1]
    )
    Rt = select_registers(
        mode="GR",
        method="RANDOM",
        used_regs = [key for key, value in recent_written_registers.items() if value > 1]
    )
    probability = 3

    #各种比较有对应概率使用相同的值,eq和neq使用相同值的概率为0.5
    if mode == "neq" or mode == "eq" or mode == "equ" or mode == "nequ":
        probability = 1
    elif mode == "lt" or mode == "gt" or mode == "ltu" or mode == "geu":
        probability = 3
    elif mode == "le" or mode == "ge" or mode == "leu" or mode == "geu":
        probability = 2

    mode_random = random.randint(0, probability)
    imm9 = generate_imm(9, 0)
    instr = f"{mode} {Rd} {Rt}"

    if mode_random == 0:
        # 随机选择是否拓展
        mode_signed = random.choice(["signed", "unsigned"])
        insert_data_reg(Rd,imm9,WAIT_TIMES["eq"],mode=mode_signed)

        mode_signed = random.choice(["signed", "unsigned"])
        insert_data_reg(Rt,imm9,WAIT_TIMES["eq"],mode=mode_signed)
    else:
        # 随机选择是否拓展
        mode_signed = random.choice(["signed", "unsigned"])
        insert_data_reg(Rd,imm9,WAIT_TIMES["eq"],mode=mode_signed)

        # 取另一个立即数
        imm9 = generate_imm(9, 0)
        mode_signed = random.choice(["signed", "unsigned"])
        insert_data_reg(Rt,imm9,WAIT_TIMES["eq"],mode=mode_signed)

    update_recent_written_registers([Rd], ttl=WAIT_TIMES["eqi"],allow_decrease=True)  # 设置倒计时
    update_written_registers([Rd], mode="write") #更新已经使用过的寄存器
    enqueue_instruction(slot_queue = slot1_queue,inst_str = instr,dep_list=[get_queue_tail_index(slot1_queue,1),0,0],cla_test = cla_test)
    # 读取控制寄存器，确认状态
    check_control()


