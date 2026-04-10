#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库初始化脚本
运行此脚本前请确保：
1. MySQL 已安装并运行
2. pymysql 已安装: pip install pymysql
3. 已创建数据库用户和密码
"""

import pymysql

def run_schema():
    """执行建表脚本"""
    
    # ========== 请根据本地环境修改以下配置 ==========
    HOST = 'localhost'
    USER = 'root'
    PASSWORD = 'mmmmmm'  # 修改为你的MySQL密码
    DATABASE = 'test'
    # ==============================================
    
    # 读取并执行 schema.sql
    with open('schema.sql', 'r', encoding='utf-8') as f:
        sql_content = f.read()
    
    # 分割SQL语句（按 ; 分割，去除注释）
    statements = []
    for line in sql_content.split('\n'):
        line = line.strip()
        if line.startswith('--') or not line:
            continue
        statements.append(line)
    
    # 连接数据库（不带 database 参数，先创建数据库）
    try:
        conn = pymysql.connect(host=HOST, user=USER, password=PASSWORD, charset='utf8mb4')
        cursor = conn.cursor()
        
        # 执行 SQL 文件中的每条语句
        current_statement = ''
        for line in statements:
            current_statement += line + ' '
            if line.endswith(';'):
                try:
                    cursor.execute(current_statement.strip())
                    conn.commit()
                except Exception as e:
                    print(f"执行失败: {current_statement[:80]}...")
                    print(f"错误: {e}")
                current_statement = ''
        
        print("✅ 数据库初始化成功！")
        
        # 验证表是否创建成功
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        print(f"\n已创建的表 ({len(tables)} 个):")
        for table in tables:
            print(f"  - {table[0]}")
        
        cursor.close()
        conn.close()
        
    except pymysql.Error as e:
        print(f"❌ 数据库连接失败: {e}")
        print("\n请检查:")
        print("1. MySQL 服务是否正在运行")
        print("2. 用户名/密码是否正确")
        print("3. 配置文件中的 HOST/USER/PASSWORD 是否正确")

def add_test_data():
    """添加测试数据"""
    try:
        conn = pymysql.connect(host='localhost', user='root', 
                              password='mmmmmm', database='test', charset='utf8mb4')
        cursor = conn.cursor()
        
        # 检查是否已有数据
        cursor.execute("SELECT COUNT(*) FROM students")
        count = cursor.fetchone()[0]
        
        if count > 0:
            print(f"\n数据库中已有 {count} 条学生记录，跳过测试数据添加")
            return
        
        # 添加测试学生账户
        test_students = [
            ('2210512401', 'pass123'),
            ('2210512402', 'pass123'),
            ('2210512403', 'pass123'),
        ]
        
        for stuid, password in test_students:
            cursor.execute("INSERT INTO students (stuid, password) VALUES (%s, %s)", 
                          (stuid, password))
        
        # 添加测试成绩
        import random
        from datetime import date, timedelta
        
        subjects = ['数学', '语文', '英语', '物理', '化学', '历史', '地理']
        start_date = date(2024, 1, 1)
        
        for stuid, _ in test_students:
            for i, subject in enumerate(subjects):
                exam_date = start_date + timedelta(days=i*30)
                score = round(random.uniform(60, 100), 1)
                cursor.execute(
                    "INSERT INTO stuinfo_main (stuid, subject, score, exam_date, exam_location) "
                    "VALUES (%s, %s, %s, %s, %s)",
                    (stuid, subject, score, exam_date, f'考场{i+1}01')
                )
        
        conn.commit()
        print(f"\n✅ 添加了 {len(test_students)} 名测试学生的数据")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ 添加测试数据失败: {e}")

if __name__ == '__main__':
    print("=" * 50)
    print("智能教育辅助系统 - 数据库初始化")
    print("=" * 50)
    
    run_schema()
    add_test_data()
    
    print("\n下一步:")
    print("1. 修改代码中的数据库连接配置")
    print("2. 运行: python main.py")
