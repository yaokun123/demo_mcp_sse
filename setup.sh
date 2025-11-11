#!/bin/bash
# MySQL MCP 服务器安装脚本

echo "======================================"
echo "MySQL MCP 服务器 - 安装向导"
echo "======================================"
echo ""

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "错误：未找到 Python 3"
    echo "请先安装 Python 3.8 或更高版本"
    exit 1
fi

echo "✓ 找到 Python: $(python3 --version)"
echo ""

# 询问是否创建虚拟环境
read -p "是否创建 Python 虚拟环境？(推荐) [Y/n]: " create_venv
create_venv=${create_venv:-Y}

if [[ $create_venv =~ ^[Yy]$ ]]; then
    echo "创建虚拟环境..."
    python3 -m venv venv
    source venv/bin/activate
    echo "✓ 虚拟环境已创建并激活"
    echo ""
fi

# 安装依赖
echo "安装 Python 依赖..."
pip install -r requirements.txt
echo "✓ 依赖安装完成"
echo ""

# 创建 .env 文件
if [ ! -f .env ]; then
    echo "配置数据库连接信息..."
    echo ""
    
    read -p "MySQL 主机地址 [localhost]: " MYSQL_HOST
    MYSQL_HOST=${MYSQL_HOST:-localhost}
    
    read -p "MySQL 端口 [3306]: " MYSQL_PORT
    MYSQL_PORT=${MYSQL_PORT:-3306}
    
    read -p "MySQL 用户名: " MYSQL_USER
    read -sp "MySQL 密码: " MYSQL_PASSWORD
    echo ""
    read -p "数据库名称: " MYSQL_DATABASE
    
    # 创建 .env 文件
    cat > .env << EOF
# MySQL 数据库配置
MYSQL_HOST=$MYSQL_HOST
MYSQL_PORT=$MYSQL_PORT
MYSQL_USER=$MYSQL_USER
MYSQL_PASSWORD=$MYSQL_PASSWORD
MYSQL_DATABASE=$MYSQL_DATABASE

# 可选配置
# MYSQL_CHARSET=utf8mb4
# MYSQL_CONNECT_TIMEOUT=10
EOF
    
    echo "✓ .env 配置文件已创建"
    echo ""
else
    echo "⚠ .env 文件已存在，跳过配置"
    echo ""
fi

# 测试数据库连接
echo "测试数据库连接..."
python3 << EOF
import os
from dotenv import load_dotenv
import pymysql

load_dotenv()

try:
    conn = pymysql.connect(
        host=os.getenv('MYSQL_HOST'),
        port=int(os.getenv('MYSQL_PORT', 3306)),
        user=os.getenv('MYSQL_USER'),
        password=os.getenv('MYSQL_PASSWORD'),
        database=os.getenv('MYSQL_DATABASE')
    )
    print("✓ 数据库连接成功！")
    conn.close()
except Exception as e:
    print(f"✗ 数据库连接失败: {e}")
    exit(1)
EOF

if [ $? -eq 0 ]; then
    echo ""
    echo "======================================"
    echo "安装完成！"
    echo "======================================"
    echo ""
    echo "下一步："
    echo "1. 将以下配置添加到 Cursor 的 MCP 配置文件中"
    echo ""
    echo "配置文件路径："
    echo "Mac: ~/Library/Application Support/Cursor/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json"
    echo ""
    echo "配置内容："
    echo "{"
    echo "  \"mcpServers\": {"
    echo "    \"mysql-database\": {"
    echo "      \"command\": \"$(which python3)\","
    echo "      \"args\": ["
    echo "        \"$(pwd)/server.py\""
    echo "      ]"
    echo "    }"
    echo "  }"
    echo "}"
    echo ""
    echo "2. 重启 Cursor"
    echo "3. 开始使用！在 Cursor 中询问 AI 关于数据库的问题即可"
    echo ""
else
    echo ""
    echo "安装失败，请检查错误信息"
    exit 1
fi

