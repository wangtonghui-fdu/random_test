import random
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 产生三个槽指令的函数(为了命名方便，这里是从1开始命名槽，1对应前端的0)
from slot1.slot1 import handle_slot1_instr
from slot1.slot1 import alu_calculate_instr_map,alu_compare_instr_map,mov_instr_map
from load_store.load_store import handle_slot2_instr
from load_store.load_store import handle_slot3_instr
from fpu.fpu import handle_fpu_instr 

# devide_instr 函数用于分配指令空间，划分函数和函数调用点
from jmp.devide import devide_instr
from jmp.jmp import check_jmp,START_SIGN,HIGH_ADDR,LOW_ADDR
from config.config import ClaConfig,Double_WB_instr

# 是否启动CLA测试的定义
CLA_NOT_SUPPORT_ALU = ClaConfig.CLA_NOT_SUPPORT_ALU
CLA_NOT_SUPPORT_MOV = ClaConfig.CLA_NOT_SUPPORT_MOV
CLA_NOT_SUPPORT_SLOT1 = CLA_NOT_SUPPORT_MOV + CLA_NOT_SUPPORT_ALU

# 暂时屏蔽双写回的函数打
S1_DOUBLE_WB_INSTR = Double_WB_instr.S1_DOUBLE_WB_INSTR
S2_DOUBLE_WB_INSTR = Double_WB_instr.S2_DOUBLE_WB_INSTR
S1_DELAY_SLOT = Double_WB_instr.S1_DELAY_SLOT

slot1_instr_map = {**mov_instr_map, **alu_compare_instr_map, **alu_calculate_instr_map}
cla_instr_map = [key for key in slot1_instr_map if key not in CLA_NOT_SUPPORT_SLOT1]
CLA_SUPPORT_SLOT3 = ClaConfig.CLA_SUPPORT_SLOT3



# 队列
from global_state.global_state import MARK_SIGN, print_reg, slot1_queue, slot2_queue, slot3_queue
from global_state.global_state import return_instr_count

from tool.tool import format_imm
from tool.ram import calc_data_region
from tool.ram import DATA_BLOCK

from config.config import BASE_PC
from config.config import TestConfig,JmpConfig

PACKED_INSTR = TestConfig.PACKED_INSTR
TEST_JMP_CALL = TestConfig.TEST_JMP_CALL
TEST_BACK_END = TestConfig.BACK_END_TEST
TEST_CLA = TestConfig.TEST_CLA
FPU_TEST = TestConfig.FPU_TEST
DOUBLE_WB_PACK = TestConfig.DOUBLE_WB_PACK

#划分时调用的函数的名字
FUNCTION_NAMES = JmpConfig.FUNCTION_NAMES
START_PART = JmpConfig.START_PART
FINISH_PART = JmpConfig.FINISH_PART

OUTPUT_DIR = "generate"

# 不同测试内容的头文件 
# 普通测试 
TEMPLATE_FILE = os.path.join("txt", "start.s")
# 带有控制流指令的测试 
TEMPLATE_FILE_JMP = os.path.join("txt", "start_jmp.s")
# 后仿测试 
TEMPLATE_FILE_BACK_END = os.path.join("txt", "start_backend.s")


def can_dequeue(entry, s1_head, s2_head, s3_head, slot,cla = False):
    """判断 entry 是否可以排出，slot 表示当前槽，依赖必须被其他槽满足"""
    d1, d2, d3 = entry["dep"]

    if slot == 1:
        if not cla:
            return (s2_head >= d2 or s2_head == 0 ) and (s3_head >= d3 or s3_head == 0)
        else:
            return (s1_head > d1 + 1) and (s2_head > d2 or s2_head == 0 ) and (s3_head > d3 or s3_head == 0)
    elif slot == 2:
        return (s1_head >= d1) and (s3_head >= d3)
    elif slot == 3:
        return (s1_head >= d1) and (s2_head >= d2)
    else:
        raise ValueError("slot 参数必须为 1, 2 或 3")

def main():
    if len(sys.argv) != 3:
        print("用法: python main.py <文件名（不含路径）> <数量>")
        sys.exit(1)

    output_name = sys.argv[1]

# 这段代码是分配内存区的，因为芯片上指令和数据使用的是一块RAM
# 所以在生成指令之前，要先计算占用内存大小，然后数据访问要避开这一块
    try:
        count= int(sys.argv[2])
        DATA_BLOCK["RAM"] = calc_data_region(count)
        if DATA_BLOCK["RAM"] != (0,0):
            start_addr = hex(DATA_BLOCK["RAM"][0])
            end_addr = hex(DATA_BLOCK["RAM"][1])
            print(f"数据区分配为: RAM[{start_addr} ~ {end_addr}]")
        else:
            start_addr = hex(DATA_BLOCK["FLASH"][0])
            end_addr = hex(DATA_BLOCK["FLASH"][1])
            print("RAM无可用空间，所有数据将放在外设区")
            print(f"数据区分配为: FLASH[{start_addr} ~ {end_addr}]")
    except ValueError:
        print("错误：数量必须是整数")
        sys.exit(1)

    # 这里是分配函数空间的指令，如果要测试jump指令 
    if TEST_JMP_CALL:
         devide_instr(count)

    # === 生成每一轮指令，并写入队列 ===
    instr_count = 0  # 重置指令计数器
    while instr_count < count:
        # 每一个地方都要检查是否触发控制流的插入
        for _ in range(random.randint(1,4)):
            if check_jmp(instr_count,TEST_JMP_CALL):
                continue
            handle_slot1_instr(output_name)
            instr_count = return_instr_count()  # 获取当前指令数量

        if check_jmp(instr_count,TEST_JMP_CALL):
            continue
        handle_slot2_instr(output_name)
        instr_count = return_instr_count()  # 获取当前指令数量

        if check_jmp(instr_count,TEST_JMP_CALL):
            continue
        handle_slot3_instr(output_name)
        instr_count = return_instr_count()  # 获取当前指令数量

        if check_jmp(instr_count,TEST_JMP_CALL):
            continue

        if FPU_TEST:
            handle_fpu_instr(output_name)
            instr_count = return_instr_count()  # 获取当前指令数量


        



    print(f"\n已生成 {instr_count} 条指令")
    print_reg()
    if TEST_CLA:
        print(f"\n测试CLA,部分指令不参与测试")
         


    os.makedirs(OUTPUT_DIR, exist_ok=True)
    output_path = os.path.join(OUTPUT_DIR, f"{output_name}.s")
#      output_path = os.path.join(OUTPUT_DIR, f"random.s")

    # 排出指令,写入汇编 
    with open(output_path, "w") as f:
        print("open file to write")
        # 写入模板内容
        if not TEST_JMP_CALL and not TEST_BACK_END:
            if os.path.exists(TEMPLATE_FILE):
                with open(TEMPLATE_FILE, "r") as start_file:
                    f.write(start_file.read())
                    f.write("\n\n")
        elif TEST_JMP_CALL:
            if os.path.exists(TEMPLATE_FILE_JMP):
                with open(TEMPLATE_FILE_JMP, "r") as start_file:
                    f.write(start_file.read())
                    f.write("\n\n")
        elif TEST_BACK_END:
            if os.path.exists(TEMPLATE_FILE_BACK_END):
                with open(TEMPLATE_FILE_BACK_END, "r") as start_file:
                    f.write(start_file.read())
                    f.write("\n\n")

        global slot1_count, slot2_count, slot3_count
        write_line = 0        # 超长指令字行计数器
        command_num = 0       # 指令计数器,分割号之间为空不算指令
        total_count = 0        # 总指令计数器（包括nop）
        in_nop_sequence = False # 标记是否处于nop序列中

        s1_head = 0
        s2_head = 0
        s3_head = 0
        s1_delay_slot = 0
        function_now = " "

        while slot1_queue or slot2_queue or slot3_queue:
            s1 = "" 
            s2 = "" 
            s3 = "" 

            s1_pop = False
            s2_pop = False
            s3_pop = False
            s1_slot3_pop = False
            s1_double_pack = True

            if slot1_queue and can_dequeue(slot1_queue[0], s1_head, s2_head, s3_head, 1):
                entry = slot1_queue.pop(0)
                s1 = entry["inst"]
                s1_pop = True

                if s1 in START_SIGN:
                    f.write(f"\n{s1}:\n")
                    function_now = f"{s1}"
                    total_count = 0
                    s1_head += 1
                    continue

                elif s1 in MARK_SIGN:
                    f.write(f"\n{s1}:\n")
                    total_count = 0
                    s1_head += 1
                    continue


                #防止双写回寄存器和load槽双写回冲突
                elif s1.split()[0] in S1_DOUBLE_WB_INSTR:

                    s1_double_pack = DOUBLE_WB_PACK
                    command_num += 1


                elif s1.endswith(HIGH_ADDR) or s1.endswith(LOW_ADDR):
                    function = s1.split()[2]
                    mov = s1.split()[0]
                    Rd = s1.split()[1]

                    command_num += 1
                    if s1.endswith(HIGH_ADDR):
                        function = function.replace(HIGH_ADDR,"")
                        addr = START_SIGN[function]
                        addr = format_imm(imm=addr,src_width=32)
                        high_bits = addr[:4] 
                        s1 = f"{mov} {Rd} 0x{high_bits}"
                    else:
                        function = function.replace(LOW_ADDR,"")
                        addr = START_SIGN[function]
                        addr = format_imm(imm=addr,src_width=32)
                        low_bits = addr[4:] 
                        f.write(f"\n# call {function}\n")
                        s1 = f"{mov} {Rd} 0x{low_bits}"
                else:
                    command_num += 1

                if s1.split()[0] in S1_DELAY_SLOT:
                    s1_delay_slot = 3

            # s1双写回的时候，槽2暂时不放东西
            if slot2_queue and can_dequeue(slot2_queue[0], s1_head, s2_head, s3_head, 2):
#                  if s1_double_pack or not slot2_queue[0]["inst"].split()[0] in S2_DOUBLE_WB_INSTR:
                if s1_double_pack:
                    entry = slot2_queue.pop(0)
                    s2_pop = True
                    command_num += 1
                    s2 = entry["inst"]


            if slot3_queue and can_dequeue(slot3_queue[0], s1_head, s2_head, s3_head, 3):
                entry = slot3_queue.pop(0)
                s3_pop = True
                command_num += 1
                s3 = entry["inst"]
            else:
                if TEST_CLA and s1_delay_slot == 0 and slot1_queue and can_dequeue(slot1_queue[0], s1_head, s2_head, s3_head, 1,cla=TEST_CLA):
                    entry = slot1_queue[0]
                    first_part = entry["inst"].split(" ")[0]
                    # CLA的槽2只支持FPU和STORE 
                    if first_part in CLA_SUPPORT_SLOT3:
                        slot1_queue.pop(0);
                        s1_slot3_pop = True
                        command_num += 1
                        s3 = entry["inst"]

            # 增加排出
            if s1_pop:
                 s1_head +=1

            if s2_pop:
                 s2_head +=1
    
            if s3_pop:
                 s3_head +=1

            if s1_slot3_pop:
                 s1_head +=1

            if s1_delay_slot:
                s1_delay_slot -= 1

            # 这部分用于优化换行,方便手动查看
            # 判断当前指令组是否包含nop
            total_count += 1
    
            # 检测当前是否包含nop
            current_is_nop = (s1 == "nop") or (s2 == "nop") or (s3 == "nop")
            pc = command_num * 4 + BASE_PC
    
            if current_is_nop:
                in_nop_sequence = True
            else:
                if in_nop_sequence:
                    # nop序列刚结束，检查是否需要换行
                    if total_count >= 4:
                        f.write("\n")  # 写入换行符
                        # 写入8位十六进制地址
                        f.write(f"#pc = 0x{pc:08X} {function_now}\n")
                        total_count = 0
                    in_nop_sequence = False
                else:
                    # 正常非nop指令
                    if total_count >= 4:
                        f.write("\n")
                        # 写入8位十六进制地址
                        f.write(f"#pc = 0x{pc:08X} {function_now}\n")
                        total_count = 0
            if PACKED_INSTR:
                f.write(f"{s1}|{s2}|{s3}\n")
                write_line += 1
            else:
                if s1 != "":
                    f.write(f"{s1}||\n")
                    write_line += 1
                if s2 != "":
                    f.write(f"|{s2}|\n")
                    write_line += 1
                if s3 != "":
                    f.write(f"||{s3}\n")
                    write_line += 1


#              f.write(f"{s1} {s1_head}|{s2} {s2_head}|{s3} {s3_head}\n") # 调试用,用于查看头索引,跟踪依赖
    if not PACKED_INSTR:
        print(f"未开启指令打包\n")

    print(f"共{write_line}行超长指令字，写入 {output_path}")

if __name__ == "__main__":
    main()


