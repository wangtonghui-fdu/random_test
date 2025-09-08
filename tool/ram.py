# 假设宏定义如下（使用十六进制形式）
import random
from config.config import MemoryConfig

RAM_START = MemoryConfig.RAM_START
RAM_END = MemoryConfig.RAM_END

BANK_NUM = MemoryConfig.BANK_NUM
DATA_BLOCK_SIZE = MemoryConfig.DATA_BLOCK_SIZE
DATA_BLOCK = {
    "FLASH": [MemoryConfig.PERIPH_START, MemoryConfig.PERIPH_END],
    "RAM": (0,0),
}

def calc_data_region(instruction_count: int):
    """
    根据指令数量计算被指令占用的块数，并返回允许 data 存放的地址范围（首尾地址）
    """
    INSN_SIZE = 4  # 每条指令 4 字节
    total_ram_bytes = BANK_NUM * DATA_BLOCK_SIZE

    # 计算指令总大小（字节）
    insn_bytes = instruction_count * INSN_SIZE + RAM_START

    # 计算占用了多少个块（向上取整）
    used_blocks = (insn_bytes + DATA_BLOCK_SIZE - 1) // DATA_BLOCK_SIZE

    if used_blocks >= BANK_NUM:
        return 0 , 0

    # 可用的首块 index = used_blocks
    data_start_addr = used_blocks * DATA_BLOCK_SIZE
    data_end_addr = total_ram_bytes - 1

    print(f"指令共 {instruction_count} 条，占用 {used_blocks} 个块")
    print(f"可用于 data 的地址范围：0x{data_start_addr:08X} ~ 0x{data_end_addr:08X}")

    return data_start_addr, data_end_addr

def generate_memory_imm(bit_width, low_zero = 0,need_base=True,imm_width=9,MR = 0):
    # 获取地址范围
    if DATA_BLOCK["RAM"] == (0,0):
        addr_start, addr_end = DATA_BLOCK["FLASH"]
    else:
        addr_start, addr_end = DATA_BLOCK["RAM"]

    # 生成 imm_base，并确保其低位有 low_zero 个 0
    imm_base = 0
    imm = 0
    # 只有在需要基地址时才生成 
    if need_base == True:
        imm_base = random.randint(addr_start, addr_end - 2 * MR)
        imm_base = (imm_base >> low_zero) << low_zero  # 强制低位清零
        # 生成二进制立即数 imm
        imm = random.randint(0, 2 ** imm_width - 1)

    # 检查是否在有效范围内
    offset = 0 
    if bit_width == 8:
        offset = 0 
    elif bit_width == 16:
        offset = 1
    elif bit_width == 32:
        offset = 2 

    while imm_base + (imm << offset) > addr_end or imm_base + (imm << offset) < addr_start:
        if need_base == True:
            imm = random.randint(0, 2 ** imm_width - 1)  
        else:
            if addr_start >> offset > 2 ** imm_width - 1:
                return "0x0000","0x0000" 
            imm = random.randint((addr_start >> offset), min((addr_end >> offset), 2 ** imm_width - 1))  

    return f"0x{imm_base:X}", f"0x{imm:0{(imm_width + 3) // 4}X}"


