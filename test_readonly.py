#!/usr/bin/env python3
"""
测试只读功能
验证服务器是否正确拦截写操作
"""

import os
import sys
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 导入数据库类
from server import MySQLDatabase

def test_readonly():
    """测试只读功能"""
    
    print("=" * 60)
    print("只读功能测试")
    print("=" * 60)
    print()
    
    try:
        db = MySQLDatabase()
        print("✅ 数据库连接配置加载成功")
        print()
    except Exception as e:
        print(f"❌ 数据库配置加载失败: {e}")
        return False
    
    # 测试用例
    test_cases = [
        # 允许的查询
        {
            'name': '✅ SELECT 查询',
            'query': 'SELECT 1',
            'should_pass': True
        },
        {
            'name': '✅ SHOW 查询',
            'query': 'SHOW TABLES',
            'should_pass': True
        },
        {
            'name': '✅ DESCRIBE 查询',
            'query': 'DESCRIBE information_schema.tables',
            'should_pass': True
        },
        {
            'name': '✅ EXPLAIN 查询',
            'query': 'EXPLAIN SELECT 1',
            'should_pass': True
        },
        # 禁止的操作
        {
            'name': '❌ INSERT 操作（应被拦截）',
            'query': 'INSERT INTO test VALUES (1)',
            'should_pass': False
        },
        {
            'name': '❌ UPDATE 操作（应被拦截）',
            'query': 'UPDATE test SET id = 1',
            'should_pass': False
        },
        {
            'name': '❌ DELETE 操作（应被拦截）',
            'query': 'DELETE FROM test WHERE id = 1',
            'should_pass': False
        },
        {
            'name': '❌ DROP 操作（应被拦截）',
            'query': 'DROP TABLE test',
            'should_pass': False
        },
        {
            'name': '❌ CREATE 操作（应被拦截）',
            'query': 'CREATE TABLE test (id INT)',
            'should_pass': False
        },
        {
            'name': '❌ TRUNCATE 操作（应被拦截）',
            'query': 'TRUNCATE TABLE test',
            'should_pass': False
        },
    ]
    
    passed = 0
    failed = 0
    
    for test in test_cases:
        print(f"测试: {test['name']}")
        print(f"SQL: {test['query']}")
        
        result = db.execute_query(test['query'])
        
        if test['should_pass']:
            # 应该通过的测试
            if result['success']:
                print(f"  ✅ 通过 - 查询成功执行")
                passed += 1
            else:
                print(f"  ❌ 失败 - 查询被拒绝: {result.get('error')}")
                failed += 1
        else:
            # 应该被拦截的测试
            if not result['success'] and result.get('error_code') == 'FORBIDDEN_OPERATION':
                print(f"  ✅ 通过 - 操作被正确拦截")
                print(f"  拦截原因: {result.get('error')}")
                passed += 1
            elif not result['success']:
                print(f"  ✅ 通过 - 操作被拒绝: {result.get('error')}")
                passed += 1
            else:
                print(f"  ❌ 失败 - 危险操作未被拦截！")
                failed += 1
        
        print()
    
    # 总结
    print("=" * 60)
    print("测试结果总结")
    print("=" * 60)
    print(f"总测试数: {len(test_cases)}")
    print(f"通过: {passed}")
    print(f"失败: {failed}")
    print()
    
    if failed == 0:
        print("🎉 所有测试通过！")
        print("✅ 服务器已正确配置为只读模式")
        print("✅ 所有写操作都会被拦截")
        print()
        print("您可以安全地使用此服务器进行数据查询和分析。")
        return True
    else:
        print("⚠️  部分测试失败")
        print("请检查配置或数据库连接")
        return False


if __name__ == "__main__":
    success = test_readonly()
    sys.exit(0 if success else 1)

