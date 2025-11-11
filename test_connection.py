#!/usr/bin/env python3
"""
测试 MySQL 数据库连接
用于验证数据库配置是否正确
"""

import os
import sys
from dotenv import load_dotenv
import pymysql

def test_connection():
    """测试数据库连接"""
    
    # 加载环境变量
    load_dotenv()
    
    # 获取配置
    config = {
        'host': os.getenv('MYSQL_HOST', 'localhost'),
        'port': int(os.getenv('MYSQL_PORT', 3306)),
        'user': os.getenv('MYSQL_USER'),
        'password': os.getenv('MYSQL_PASSWORD'),
        'database': os.getenv('MYSQL_DATABASE'),
    }
    
    print("=" * 50)
    print("MySQL 数据库连接测试")
    print("=" * 50)
    print()
    
    # 检查必需的配置
    if not config['user'] or not config['password'] or not config['database']:
        print("❌ 错误：缺少必需的数据库配置")
        print()
        print("请确保 .env 文件包含以下配置：")
        print("  - MYSQL_USER")
        print("  - MYSQL_PASSWORD")
        print("  - MYSQL_DATABASE")
        print()
        print("您可以复制 .env.example 为 .env 并填入正确的值")
        return False
    
    # 显示配置（隐藏密码）
    print("数据库配置：")
    print(f"  主机: {config['host']}")
    print(f"  端口: {config['port']}")
    print(f"  用户: {config['user']}")
    print(f"  密码: {'*' * len(config['password'])}")
    print(f"  数据库: {config['database']}")
    print()
    
    # 尝试连接
    print("正在连接数据库...")
    try:
        connection = pymysql.connect(
            host=config['host'],
            port=config['port'],
            user=config['user'],
            password=config['password'],
            database=config['database'],
            connect_timeout=10
        )
        
        print("✅ 数据库连接成功！")
        print()
        
        # 获取服务器信息
        with connection.cursor() as cursor:
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()[0]
            print(f"MySQL 版本: {version}")
            
            cursor.execute("SELECT DATABASE()")
            db = cursor.fetchone()[0]
            print(f"当前数据库: {db}")
            
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
            print(f"表数量: {len(tables)}")
            
            if tables:
                print()
                print("数据库中的表：")
                for table in tables[:10]:  # 只显示前 10 个表
                    print(f"  - {table[0]}")
                if len(tables) > 10:
                    print(f"  ... 还有 {len(tables) - 10} 个表")
        
        connection.close()
        print()
        print("=" * 50)
        print("✅ 测试通过！数据库配置正确")
        print("=" * 50)
        print()
        print("下一步：")
        print("1. 配置 Cursor MCP（参考 CURSOR_CONFIG.md）")
        print("2. 重启 Cursor")
        print("3. 开始使用！")
        print()
        return True
        
    except pymysql.Error as e:
        print(f"❌ 数据库连接失败")
        print()
        print(f"错误信息: {str(e)}")
        print()
        print("可能的原因：")
        print("1. 数据库服务未启动")
        print("2. 用户名或密码错误")
        print("3. 数据库不存在")
        print("4. 主机地址或端口错误")
        print("5. 防火墙阻止连接")
        print()
        print("请检查以上问题并重试")
        return False
        
    except Exception as e:
        print(f"❌ 发生未知错误: {str(e)}")
        return False


if __name__ == "__main__":
    success = test_connection()
    sys.exit(0 if success else 1)

