#!/usr/bin/env python3
"""
MySQL MCP 服务器
允许 Cursor AI 查询和分析 MySQL 数据库
"""

import os
import json
import asyncio
import sys
from typing import Optional, Any
from dotenv import load_dotenv
import pymysql
from pymysql.cursors import DictCursor

# 加载环境变量
load_dotenv()

# 导入 MCP SDK
try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import Tool, TextContent
except ImportError:
    print("错误：无法导入 mcp 模块。请运行：pip install mcp", file=sys.stderr)
    sys.exit(1)


class MySQLDatabase:
    """MySQL 数据库连接管理器"""
    
    def __init__(self):
        """初始化数据库连接配置"""
        self.config = {
            'host': os.getenv('MYSQL_HOST', 'localhost'),
            'port': int(os.getenv('MYSQL_PORT', 3306)),
            'user': os.getenv('MYSQL_USER'),
            'password': os.getenv('MYSQL_PASSWORD'),
            'database': os.getenv('MYSQL_DATABASE'),
            'charset': os.getenv('MYSQL_CHARSET', 'utf8mb4'),
            'connect_timeout': int(os.getenv('MYSQL_CONNECT_TIMEOUT', 10)),
            'cursorclass': DictCursor
        }
        
        # 验证必需的配置
        if not all([self.config['user'], self.config['password'], self.config['database']]):
            raise ValueError("缺少必需的数据库配置。请检查 .env 文件")
    
    def get_connection(self):
        """创建并返回数据库连接"""
        try:
            connection = pymysql.connect(**self.config)
            return connection
        except pymysql.Error as e:
            raise Exception(f"数据库连接失败: {str(e)}")
    
    def execute_query(self, query: str, params: Optional[tuple] = None) -> dict:
        """
        执行 SQL 查询（仅支持只读操作）
        
        Args:
            query: SQL 查询语句（只允许 SELECT、SHOW、DESCRIBE、EXPLAIN 等只读操作）
            params: 查询参数（用于参数化查询）
        
        Returns:
            包含查询结果的字典
        """
        # 只读操作白名单
        ALLOWED_OPERATIONS = ['SELECT', 'SHOW', 'DESCRIBE', 'DESC', 'EXPLAIN']
        
        # 禁止的写操作黑名单
        FORBIDDEN_OPERATIONS = [
            'INSERT', 'UPDATE', 'DELETE', 'DROP', 'CREATE', 'ALTER', 
            'TRUNCATE', 'RENAME', 'REPLACE', 'GRANT', 'REVOKE',
            'CALL', 'EXECUTE', 'DO', 'LOAD', 'LOCK', 'UNLOCK'
        ]
        
        # 检查查询类型
        query_upper = query.strip().upper()
        query_first_word = query_upper.split()[0] if query_upper else ''
        
        # 检查是否是禁止的操作
        for forbidden in FORBIDDEN_OPERATIONS:
            if query_first_word.startswith(forbidden):
                return {
                    'success': False,
                    'error': f'禁止执行 {forbidden} 操作。此服务器仅支持只读查询。',
                    'error_code': 'FORBIDDEN_OPERATION'
                }
        
        # 检查是否是允许的操作
        is_allowed = any(query_first_word.startswith(allowed) for allowed in ALLOWED_OPERATIONS)
        
        if not is_allowed:
            return {
                'success': False,
                'error': f'不支持的查询类型。仅允许以下操作: {", ".join(ALLOWED_OPERATIONS)}',
                'error_code': 'UNSUPPORTED_OPERATION'
            }
        
        connection = None
        try:
            connection = self.get_connection()
            with connection.cursor() as cursor:
                cursor.execute(query, params)
                results = cursor.fetchall()
                return {
                    'success': True,
                    'data': results,
                    'row_count': len(results),
                    'columns': [desc[0] for desc in cursor.description] if cursor.description else []
                }
        except pymysql.Error as e:
            return {
                'success': False,
                'error': str(e),
                'error_code': e.args[0] if e.args else None
            }
        finally:
            if connection:
                connection.close()
    
    def list_databases(self) -> dict:
        """列出所有数据库"""
        return self.execute_query("SHOW DATABASES")
    
    def list_tables(self, database: Optional[str] = None) -> dict:
        """
        列出指定数据库的所有表
        
        Args:
            database: 数据库名称（可选，默认使用配置的数据库）
        """
        if database:
            query = f"SHOW TABLES FROM `{database}`"
        else:
            query = "SHOW TABLES"
        return self.execute_query(query)
    
    def describe_table(self, table_name: str, database: Optional[str] = None) -> dict:
        """
        查看表结构
        
        Args:
            table_name: 表名
            database: 数据库名称（可选）
        """
        if database:
            query = f"DESCRIBE `{database}`.`{table_name}`"
        else:
            query = f"DESCRIBE `{table_name}`"
        return self.execute_query(query)
    
    def get_table_info(self, table_name: str, database: Optional[str] = None) -> dict:
        """
        获取表的详细信息（包括创建语句、索引等）
        
        Args:
            table_name: 表名
            database: 数据库名称（可选）
        """
        db_prefix = f"`{database}`." if database else ""
        
        # 获取表结构
        structure = self.describe_table(table_name, database)
        
        # 获取创建表语句
        create_table = self.execute_query(f"SHOW CREATE TABLE {db_prefix}`{table_name}`")
        
        # 获取索引信息
        indexes = self.execute_query(f"SHOW INDEX FROM {db_prefix}`{table_name}`")
        
        # 获取表状态信息
        status = self.execute_query(f"SHOW TABLE STATUS LIKE '{table_name}'")
        
        return {
            'success': True,
            'table_name': table_name,
            'structure': structure.get('data', []),
            'create_statement': create_table.get('data', [{}])[0].get('Create Table', '') if create_table.get('data') else '',
            'indexes': indexes.get('data', []),
            'status': status.get('data', [{}])[0] if status.get('data') else {}
        }


# 创建 MCP 服务器实例
server = Server("mysql-mcp-server")
db = MySQLDatabase()


@server.list_tools()
async def list_tools() -> list[Tool]:
    """
    列出所有可用的工具
    """
    return [
        Tool(
            name="execute_query",
            description="执行只读 SQL 查询语句。仅支持 SELECT、SHOW、DESCRIBE、EXPLAIN 等查询操作。不允许 INSERT、UPDATE、DELETE 等修改数据的操作。",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "要执行的 SQL 查询语句"
                    },
                    "params": {
                        "type": "array",
                        "description": "查询参数（可选，用于参数化查询）",
                        "items": {
                            "type": "string"
                        }
                    }
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="list_databases",
            description="列出 MySQL 服务器上的所有数据库",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="list_tables",
            description="列出指定数据库中的所有表",
            inputSchema={
                "type": "object",
                "properties": {
                    "database": {
                        "type": "string",
                        "description": "数据库名称（可选，默认使用配置的数据库）"
                    }
                }
            }
        ),
        Tool(
            name="describe_table",
            description="查看表的结构（字段名、类型、键等）",
            inputSchema={
                "type": "object",
                "properties": {
                    "table_name": {
                        "type": "string",
                        "description": "表名"
                    },
                    "database": {
                        "type": "string",
                        "description": "数据库名称（可选）"
                    }
                },
                "required": ["table_name"]
            }
        ),
        Tool(
            name="get_table_info",
            description="获取表的详细信息，包括结构、索引、创建语句和状态信息",
            inputSchema={
                "type": "object",
                "properties": {
                    "table_name": {
                        "type": "string",
                        "description": "表名"
                    },
                    "database": {
                        "type": "string",
                        "description": "数据库名称（可选）"
                    }
                },
                "required": ["table_name"]
            }
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """
    处理工具调用
    
    Args:
        name: 工具名称
        arguments: 工具参数
    
    Returns:
        工具执行结果
    """
    try:
        if name == "execute_query":
            query = arguments.get("query")
            params = arguments.get("params")
            if params:
                params = tuple(params)
            result = db.execute_query(query, params)
            
        elif name == "list_databases":
            result = db.list_databases()
            
        elif name == "list_tables":
            database = arguments.get("database")
            result = db.list_tables(database)
            
        elif name == "describe_table":
            table_name = arguments.get("table_name")
            database = arguments.get("database")
            result = db.describe_table(table_name, database)
            
        elif name == "get_table_info":
            table_name = arguments.get("table_name")
            database = arguments.get("database")
            result = db.get_table_info(table_name, database)
            
        else:
            result = {
                "success": False,
                "error": f"未知的工具: {name}"
            }
        
        # 格式化结果为 JSON 字符串
        result_text = json.dumps(result, ensure_ascii=False, indent=2, default=str)
        
        return [TextContent(
            type="text",
            text=result_text
        )]
        
    except Exception as e:
        error_result = {
            "success": False,
            "error": str(e),
            "tool": name
        }
        return [TextContent(
            type="text",
            text=json.dumps(error_result, ensure_ascii=False, indent=2)
        )]


async def main():
    """启动 MCP 服务器"""
    try:
        # 验证数据库连接
        print("正在验证数据库连接...", file=sys.stderr)
        test_conn = db.get_connection()
        test_conn.close()
        print("数据库连接成功！", file=sys.stderr)
        
        # 启动服务器
        print("启动 MySQL MCP 服务器...", file=sys.stderr)
        async with stdio_server() as (read_stream, write_stream):
            await server.run(
                read_stream,
                write_stream,
                server.create_initialization_options()
            )
    except Exception as e:
        print(f"服务器启动失败: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    # 运行服务器
    asyncio.run(main())

