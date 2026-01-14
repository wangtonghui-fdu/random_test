```
1.目录
.
├── build.sh
├── config
├── ERROR
├── instr_generate
├── Makefile
├── py_simulator
├── README.md
├── remote
├── script
├── simulator
├── test
├── tmp
└── toolchains
build.sh 连接脚本
config 配置文件目录，可以把自己的ftp账号密码放在里面
ERROR 测试错误用例存放处
instr_generate 指令生成器
Makefile
py_simulator 暂时无用目录，未来可以加入简单的纯逻辑仿真器
README.md
remote 用ftp上传到远程服务器上的内容
script 辅助脚本
simulator 仿真器存放处
test 测试用例文件
tmp 汇编生成文件库
toolchains 工具链库

2.Makefile指令说明
    a. make：进行随机生成测试用例并测试，生成用例的数量在Makefile中定义
    b. make run: 对test/random.s 用例进行测试
    c. make all: 输入指令和内容进行测试，用于测试单条指令，因为基本没用过所以没怎么维护
    d. make remote: 把remote文件夹里面的内容上传到目标文件夹
    e. make error：把目前测试的用例和结果存到ERROR里面，会按照当前的日期时间进行命名，
                   同时要求输入错误梗概
    f. make clean：清理

3.script脚本说明
script/copy_with_timestamp.sh :错误用例处理脚本
script/remote_start.sh 把test/random.s 文件的开头替换成前仿支持的开头，并存到remote文件里面
script/upload.sh : 上传文件脚本,请自行修改里面的远程文件路径,第一次使用会创建config/ftp.txt文件，
                   可以在里面第一行输入用户名，第二行输入密码，这样脚本就不需要每次都读取
```
