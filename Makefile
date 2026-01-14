# Phony targets
.PHONY: all clean
#做随机测试的时候的指令次数
INSTR_TIME ?= 1000
# 获取当前 Makefile 所在的目录（绝对路径）
MAKEFILE_PATH := $(abspath $(lastword $(MAKEFILE_LIST)))
MAKEFILE_DIR := $(dir $(MAKEFILE_PATH))

# 仿真的脚本文件夹，里面要有simulator_step13和log_level3.py
SIMULATOR_DIR := $(MAKEFILE_DIR)simulator/
#  SIM_CONFIG := -c qx320f034
SIM_CONFIG := -c cla
SIM := $(SIMULATOR_DIR:%/=%)/simulator_step13 $(SIM_CONFIG)

# 工具链目录
TOOLCHAIN_DIR := $(MAKEFILE_DIR)/toolchains/
REMOTE_DIR := $(MAKEFILE_DIR)/remote/

# 默认的测试指令名字和远程文件名字
DEFAULT_NAME := random
REMOTE_NAME  := random


# 默认执行，直接进行随机打包测试，指令次数为INSTR_TIME
random:
	$(MAKE) real_all instr_name=$(DEFAULT_NAME) instr_time=$(INSTR_TIME)

#执行all，要求输入测试指令名字和测试次数
all:
	@read -p "Please enter instruction name (instr_name): " instr_name; \
	read -p "Please enter instruction time (instr_time): " instr_time; \
	echo "Got instr_name=$$instr_name and instr_time=$$instr_time"; \
	$(MAKE) real_all instr_name="$$instr_name" instr_time="$$instr_time"

real_all:
	@echo "Processing with instr_name=$(instr_name) and instr_time=$(instr_time)"
	@(cd instr_generate && python3 main.py $(instr_name) $(instr_time))
	cp $(MAKEFILE_DIR)instr_generate/generate/$(instr_name).s $(MAKEFILE_DIR)test/
	cd $(MAKEFILE_DIR)
	./script/remote_start.sh $(MAKEFILE_DIR)test/$(instr_name).s $(MAKEFILE_DIR)instr_generate/txt/start2.s $(REMOTE_DIR)$(REMOTE_NAME).s
	./build.sh -t $(instr_name) -d $(TOOLCHAIN_DIR)
	$(SIM) ./tmp/$(instr_name).dat -l
	python3 $(SIMULATOR_DIR)log_level3.py $(MAKEFILE_DIR)simulator.log


.PHONY: remote 
remote:
	cp gr_trace.txt $(REMOTE_DIR) 
	@./script/upload.sh
	 

.PHONY: error
# 把当前的test里面的文件作为出错用例汇总到ERROR文件夹
error:
	@./script/copy_with_timestamp.sh


run:
	./build.sh -t random -d $(MAKEFILE_DIR)toolchains
	@$(SIM) ./tmp/random.dat -l
	@ ./script/remote_start.sh $(MAKEFILE_DIR)test/random.s $(MAKEFILE_DIR)instr_generate/txt/start2.s $(REMOTE_DIR)random.s
	python3 $(SIMULATOR_DIR)log_level3.py $(MAKEFILE_DIR)simulator.log
	cp gr_trace.txt $(REMOTE_DIR) 

clean:
	@echo "Cleaning up..."
	# Your clean commands here
	rm *.txt *.log memory
