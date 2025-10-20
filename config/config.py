"""
内存地址配置文件
定义不同内存区域的起始和结束地址
"""
BASE_PC = 0x00000418 # 程序计数器初始地址
class TestConfig:
    """
    测试配置类
    用于存储测试相关的配置参数
    """
#      EXPANDED_TEST_SCOPE = False# 是否扩展测试范围
    EXPANDED_TEST_SCOPE = True # 是否扩展测试范围

    INCREASE_BYPASS_TEST = True # 是否增强旁路测试

    WEIGHT_MODE = True # 是否启用权重模式

    PACKED_INSTR = True # 开启指令打包

    TEST_JMP_CALL = True # 开始控制流测试
#      TEST_JMP_CALL = False 

#      TEST_CLA = True # CLA测试
    TEST_CLA = False # CLA测试

    BACK_END_TEST = True  #后端仿真
#      BACK_END_TEST = False #后端仿真

class JmpConfig:
    FUNCTION_RUN_TIMES = 1
# 每多少条指令执行一次函数调用(指令多的时候最好不要调到低于500，要不然可能会跑到卡死) 
    CALL_FREQUENCY = 2000

    HIGH_ADDR = "_HIGH_ADDR"
    LOW_ADDR = "_LOW_ADDR"

    # ======================
    # 全局宏定义
    # ======================

    # 函数名称列表（可在此处修改）

    START_PART = "initial"
    FINISH_PART = "finish"
    MAIN_PART = "first"
    FUNCTION_PART = "function"

#      FUNCTION = ["ALU", "MEM", "IO", "BRANCH", "LOAD_STORE"]
    FUNCTION = ["alu", "mem", "io", "branch", "load_store"]
    FUNCTION_NAMES = [f"function_{name}" for name in FUNCTION]

    # 内存布局顺序（可在此处修改）
    # 选项: START_PART,FUNCTION_PART,MAIN_PART,FINISH_END
    MEMORY_LAYOUT_ORDER = [START_PART,FUNCTION_PART,MAIN_PART,FINISH_PART]
    
    # 全局指令映射
    instruction_map = {}

    # 比例常量（可在此处修改）
    START_MIN_PERCENT = 0.03
    START_MAX_PERCENT = 0.05
    FINISH_MIN_PERCENT = 0.03
    FINISH_MAX_PERCENT = 0.05
    MAIN_MIN_PERCENT = 0.4
    FUNCTION_MIN_PERCENT = 0.05  # 每个函数最小占用比例
    FUNCTION_MAX_PERCENT = 0.1    # 每个函数最大占用比例
    FUNCTION_TOTAL_MAX_PERCENT = 0.6


    # 开始调试
    JMP_DEBUG = True

class ClaConfig:
     CAL_NOT_SUPPORT_JMP = [
        "sjmp",
        "sjc",
        "sjnc",
     ] 

     CAL_NOT_SUPPORT_CALL = [
        "scall",
        "scallr",
     ]

     CAL_NOT_SUPPORT_RET = [
        "sret",
     ]
              
     CAL_NOT_SUPPORT_MOV = [
        "moviglz",
        "moviglx",
     ]
    
     CAL_NOT_SUPPORT_LOAD = [
        "loadi8",
        "loadi16",
        "loadi32",
     ]

     CAL_NOT_SUPPORT_STORE = [
        "storei8",
        "storei16",
        "storei32",
     ]

     CAL_NOT_SUPPORT_ALU = [
        "neg64",
        "sat64",
        "sra64",
        "srai",
        "sl64",
        "sli",
        "srl64",
        "srli",

        "select",
        "setc",

        "subic",
        "subi",

        "gtiu",
        "ltiu",
        "geiu",
        "leiu",
        "eqiu",
        "neqiu",

        "mac16",
        "mac32",
        "mac64",
        "macu",
        "macu16",
        "macu32",
        "macu64",
     ]

     CAL_NOT_SUPPORT_FPU = [
        "none",
     ]

class RegConfig:
    """
    寄存器数量
    """
    # 各种寄存器数量
    GR_NUM = 30
    BAR_NUM = 4
    MR_NUM = 4 
    OFF_NUM = 4 
    

class MemoryConfig:
    """
    内存地址范围配置类
    用于硬件模块的内存区域划分
    """
    
    # RAM内存地址范围（32位系统示例）
#      RAM_START = 0x0000_0000# RAM起始地址
    RAM_START = 0x0004_0000# RAM起始地址
    RAM_END   = 0x000B_FFFF# RAM结束地址（1GB容量）

    BANK_NUM = 24          # RAM分区数量
    DATA_BLOCK_SIZE = 0x8000  # 数据块大小
    
    # ROM内存地址范围
    ROM_START = 0x8000_0000  # ROM起始地址
    ROM_END   = 0x8FFF_FFFF  # ROM结束地址（256MB容量）
    
    # FLASH内存地址范围
    PERIPH_START = 0x3000_0000 
    PERIPH_END   = 0x301F_FFFF 



    @staticmethod
    def get_range(name: str) -> tuple:
        """
        通过名称获取地址范围
        用法示例：start, end = MemoryConfig.get_range('RAM')
        
        参数：
            name: 区域名称（如'RAM'、'ROM'等）
        
        返回：
            包含起始和结束地址的元组(start, end)
        
        异常：
            AttributeError: 当指定名称的区域不存在时抛出
        """
        return (
            getattr(MemoryConfig, f"{name}_START"),
            getattr(MemoryConfig, f"{name}_END")
        )

class Double_WB_instr:
    S1_DOUBLE_WB_INSTR = ["sat64","srl64","sl64","sra64","neg64","mac16","macu16","mac32"] 
    S2_DOUBLE_WB_INSTR = ["loado16","loado32","loadu8","loadu16","loadu32"]

