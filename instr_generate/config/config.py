"""
内存地址配置文件
定义不同内存区域的起始和结束地址
"""
#  BASE_PC = 0x00000418 # 程序计数器初始地址
BASE_PC = 0x00030428 # 程序计数器初始地址
#  BASE_PC = 0x00000168 # 程序计数器初始地址
class TestConfig:
    """
    测试配置类
    用于存储测试相关的配置参数
    这个class相当于控制台
    """


    """
    # 是否扩展测试范围,扩展测试范围后，加载存储指令的地址写入会不止用mov指令
    """
    EXPANDED_TEST_SCOPE = True 
#      EXPANDED_TEST_SCOPE = False

    """
    # 是否增强旁路测试,开启之后偶尔会输出非法指令
    """
    INCREASE_BYPASS_TEST = True 
#      INCREASE_BYPASS_TEST = False

    """
    # 是否启用权重模式,权重模式开启后，类似storeo这种单次测试会占用大量空间的指令会减少输出频率
    """
#      WEIGHT_MODE = True 
    WEIGHT_MODE = False

    """
    # 开启指令打包,关闭之后不生成超长指令字
    """
    PACKED_INSTR = True 
#      PACKED_INSTR = False

    """
    # 开始控制流测试,关闭之后不会测试jump和call类指令
    """
    TEST_JMP_CALL = True ;
#      TEST_JMP_CALL = False 

    """
    # CLA测试,开启后槽2也能放部分槽0的指令
    """
#      TEST_CLA = True;
    TEST_CLA = False

    """
    #后端仿真,开启后会用另一个start文件
    """

#      BACK_END_TEST = True
    BACK_END_TEST = False

    """
    # 每一个需要的地方都打印CR,关闭后打印CR的频率降低
    """
    CR_PRINT = True
#      CR_PRINT = False

    """
    # 专门测试带CR的指令,关闭后不专门测试带CR的指令,打开后建议CR_PRINT也打开
    """
#      CR_MODEL = True
    CR_MODEL = False
    """
    # fpu测试
    """
#      FPU_TEST = True
    FPU_TEST = False

    """
    # tmu测试
    """
#      TMU_TEST = True
    TMU_TEST = False

    """
    # I2C测试
    """
#      I2C_TEST = True
    I2C_TEST = False

    """
    # 模拟真实,开启后，生成的测试更接近实际函数
    """
    REAL_TEST = True
#      REAL_TEST = False


    """
    # s0双写回和s1打包，关闭后禁止s0双写回和s1打包(针对034这种没有s0双写回硬件的架构,还有377的bug)
    """
#      DOUBLE_WB_PACK = True 
    DOUBLE_WB_PACK = False




class JmpConfig:
    """
    # 最少每多少条指令执行一次函数调用(指令多的时候最好不要调到低于500，要不然可能会跑到卡死) 
    # 最多每多少条指令执行一次函数调用
    """

    CALL_MAX_FREQUENCY = 300
    CALL_MIN_FREQUENCY = 400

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

    # FUNCTION = ["ALU", "MEM", "IO", "BRANCH", "LOAD_STORE"]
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


    # 输出调试数据
#      JMP_DEBUG = True
    JMP_DEBUG = False

class ClaConfig:
     CLA_NOT_SUPPORT_JMP = [
        "sjmp",
        "sjc",
        "sjnc",
     ] 

     CLA_NOT_SUPPORT_CALL= [
        "scall",
        "scallr",
     ]

     CLA_NOT_SUPPORT_RET = [
        "sret",
     ]
              
     CLA_NOT_SUPPORT_MOV = [
        "moviglz",
        "moviglx",
     ]
    
     CLA_NOT_SUPPORT_LOAD = [
        "loadi8",
        "loadi16",
        "loadi32",
     ]

     CLA_NOT_SUPPORT_STORE = [
        "storei8",
        "storei16",
        "storei32",
     ]

     CLA_NOT_SUPPORT_ALU = [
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
        "equ",
        "nequ",

        "mul32",
        "mul64",
        "mulu32",
        "mulu64",

        "mac16",
        "mac32",
        "mac64",
        "macu",
        "macu16",
        "macu32",
        "macu64",
     ]

     CLA_NOT_SUPPORT_FPU = [
        "none",
     ]

     CLA_SUPPORT_SLOT3 = [
        "fsmul",
        "fsdiv",
        "fsmac",
        "fsadd",
        "fssub",
        "fsmax",
        "fsmin",

        "fseinv",
        "fseisqrt",
        "fssqrt",
        "fsabs",
        "fcvtsf",
        "fcvtfs",
        "fcvtsu",
        "fcvtus",

#          "fseq",
#          "fsgt",
#          "fslt",
#          "fsge",
#          "fsle"
     ] 



class RegConfig:
    """
    寄存器数量
    """
    # 各种寄存器数量
    GR_NUM = 30 # GR31是返回寄存器，不能用来随机分配，如果后续需要用栈指针分配内存，GR30也不能分配出去
    BAR_NUM = 4
    MR_NUM = 4 
    OFF_NUM = 4 

class MemoryConfig:
    """
    内存地址范围配置类
    用于硬件模块的内存区域划分
    """
    # RAM内存地址范围（377配置）
#      RAM_START = 0x0000_0000# RAM起始地址
    RAM_START = 0x0000_0000# RAM起始地址
    RAM_END   = 0x0007_FFFF# RAM结束地址

    BANK_NUM = 16          # RAM分区数量
    DATA_BLOCK_SIZE = 0x8000  # 数据块大小
    
    
    # FLASH内存地址范围
#      PERIPH_START = 0x3000_0000 
#      PERIPH_END   = 0x301F_FFFF 


    # 034配置 
#      RAM_START = 0x0000_0000# RAM起始地址
#      RAM_END   = 0x0000_FFFF# RAM结束地址

#      BANK_NUM = 4          # RAM分区数量
#      DATA_BLOCK_SIZE = 0x4000 # 数据块大小
    
    
    # FLASH内存地址范围
    PERIPH_START = 0x3000_0000 
    PERIPH_END   = 0x3007_FFFF 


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
    # 单指令写回两个寄存器的指令 
    S1_DOUBLE_WB_INSTR = ["sat64","srl64","sl64","sra64","neg64","mac16","macu16","mac32"] 
    S2_DOUBLE_WB_INSTR = ["loado16","loado32","loadu8","loadu16","loadu32"]

    S1_DELAY_SLOT = ["call","callr","jmp","jmpr","jc","jnc"]

