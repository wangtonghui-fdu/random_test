#!/bin/bash

# FTP 多文件上传脚本
# 用法：./upload.sh
set -e

LOCAL_FILES=(
    "./remote/random.s"
    "./remote/gr_trace.txt"
)
#  REMOTE_PATH="/home/wukaifeng/Desktop/qx_c2000/assember_linux/test_list/random_test"
#  REMOTE_PATH="/home/wukaifeng/Desktop/cla/qx_c2000/assember_linux/test_list/random_test"
#  REMOTE_PATH="/home/wukaifeng/Desktop/cla/qx_c2000/assember_linux/test_list/random_test"
#  REMOTE_PATH="/home/wukaifeng/Desktop/049/qx_c2000/assember_linux/test_list/random_test"

REMOTE_PATH="/home/wukaifeng/Desktop/cla/cla_autotest_039"
# FTP 服务器配置
#  FTP_SERVER="10.18.30.199"
#  FTP_PORT="71"

FTP_SERVER="10.18.30.191"
FTP_PORT="21"

# 定义凭据文件路径
CREDENTIALS_FILE="/home/kaifeng/extra/Downloads/lab_project/random_test/config/ftp.txt"

# 函数：安全读取凭据
safe_read_credentials() {
    # 尝试从文件读取凭据
    if [[ -r "$CREDENTIALS_FILE" ]]; then
        # 读取用户名和密码
        read -r FTP_USER < "$CREDENTIALS_FILE"
        IFS= read -r FTP_PASS < <(sed -n '2p' "$CREDENTIALS_FILE" 2>/dev/null)
        
        # 验证凭据有效性
        if [[ -n "$FTP_USER" && -n "$FTP_PASS" ]]; then
            echo "已从 $CREDENTIALS_FILE 读取凭据"
            return 0
        fi
    fi
    
    # 如果文件读取失败，要求用户输入
    echo -n "输入FTP用户名: "
    IFS= read -r FTP_USER
    
    echo -n "输入FTP密码: "
    IFS= read -rs FTP_PASS
    echo ""
    
}

# 创建凭据文件（如果不存在）
if [[ ! -f "$CREDENTIALS_FILE" ]]; then
    touch "$CREDENTIALS_FILE"
    chmod 600 "$CREDENTIALS_FILE"
fi

# 调用安全读取凭据函数
safe_read_credentials

# 上传状态跟踪
UPLOAD_SUCCESS=true

for LOCAL_FILE in "${LOCAL_FILES[@]}"; do
    # 检查本地文件是否存在
    if [ ! -f "$LOCAL_FILE" ]; then
        echo "错误: 本地文件 $LOCAL_FILE 不存在!"
        UPLOAD_SUCCESS=false
        continue
    fi

    FILENAME=$(basename "$LOCAL_FILE")
    
    # FTP 上传命令
    ftp -n "$FTP_SERVER" "$FTP_PORT" <<EOF
user "$FTP_USER" "$FTP_PASS"
binary
cd "$REMOTE_PATH"
put "$LOCAL_FILE" "$FILENAME"
quit
EOF

    # 检查上传结果
    if [ $? -ne 0 ]; then
        echo "错误: 文件 $FILENAME 上传失败!"
        UPLOAD_SUCCESS=false
    else
        echo "已成功上传: $FILENAME -> $REMOTE_PATH"
    fi
done

# 清除内存中的密码
unset FTP_PASS

# 最终状态检查
if $UPLOAD_SUCCESS; then
    echo "所有文件上传成功完成!"
    exit 0
else
    echo "警告: 部分文件上传失败!"
    exit 1
fi
