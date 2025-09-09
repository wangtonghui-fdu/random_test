"""
内存地址配置文件
定义不同内存区域的起始和结束地址
"""
BASE_PC = 0x00000414 # 程序计数器初始地址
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
#      RAM_START = 0x000A_0000# RAM起始地址
    RAM_START = 0x0000_0000# RAM起始地址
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

