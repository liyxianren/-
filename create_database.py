#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pymysql
import sys

# 数据库连接配置
DB_CONFIG = {
    'host': 'hkg1.clusters.zeabur.com',
    'port': 30700,
    'user': 'root',
    'password': 'cx7i4pd2kD9Cs8ujmG5M13Lbe6QoXg0J',
    'database': 'zeabur',
    'charset': 'utf8mb4'
}

# SQL建表语句
CREATE_TABLES_SQL = [
    """
    CREATE TABLE IF NOT EXISTS family_expenses (
        id INT AUTO_INCREMENT PRIMARY KEY,
        date DATE NOT NULL COMMENT '记账日期',
        category VARCHAR(50) NOT NULL COMMENT '支出类别(房租/用餐/日用品等)',
        amount DECIMAL(10,2) NOT NULL COMMENT '金额',
        description TEXT COMMENT '支出描述',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
    ) COMMENT='家庭共同支出记录表'
    """,
    
    """
    CREATE TABLE IF NOT EXISTS yuyu_expenses (
        id INT AUTO_INCREMENT PRIMARY KEY,
        date DATE NOT NULL COMMENT '记账日期',
        category VARCHAR(50) NOT NULL COMMENT '支出类别(购物/交通/用餐/娱乐等)',
        amount DECIMAL(10,2) NOT NULL COMMENT '金额',
        description TEXT COMMENT '支出描述',
        month VARCHAR(7) NOT NULL COMMENT '月份(YYYY-MM格式)',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
        INDEX idx_month (month),
        INDEX idx_date (date),
        INDEX idx_category (category)
    ) COMMENT='宇宇个人支出记录表'
    """,
    
    """
    CREATE TABLE IF NOT EXISTS xinxin_expenses (
        id INT AUTO_INCREMENT PRIMARY KEY,
        date DATE NOT NULL COMMENT '记账日期',
        category VARCHAR(50) NOT NULL COMMENT '支出类别(购物/交通/用餐/娱乐等)',
        amount DECIMAL(10,2) NOT NULL COMMENT '金额',
        description TEXT COMMENT '支出描述',
        month VARCHAR(7) NOT NULL COMMENT '月份(YYYY-MM格式)',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
        INDEX idx_month (month),
        INDEX idx_date (date),
        INDEX idx_category (category)
    ) COMMENT='欣欣个人支出记录表'
    """
]

def create_database_tables():
    """连接数据库并创建表"""
    connection = None
    try:
        # 连接数据库
        print("正在连接数据库...")
        connection = pymysql.connect(**DB_CONFIG)
        cursor = connection.cursor()
        
        print("数据库连接成功!")
        
        # 创建表
        for i, sql in enumerate(CREATE_TABLES_SQL, 1):
            print(f"正在创建第 {i} 个表...")
            cursor.execute(sql)
            print(f"第 {i} 个表创建成功!")
        
        # 提交事务
        connection.commit()
        print("\n所有表创建完成!")
        
        # 验证表是否创建成功
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        print("\n当前数据库中的表:")
        for table in tables:
            print(f"- {table[0]}")
            
    except pymysql.Error as e:
        print(f"数据库错误: {e}")
        if connection:
            connection.rollback()
        sys.exit(1)
        
    except Exception as e:
        print(f"程序错误: {e}")
        sys.exit(1)
        
    finally:
        if connection:
            connection.close()
            print("\n数据库连接已关闭")

if __name__ == "__main__":
    print("=== 记账网站数据库表创建工具 ===")
    print("即将创建以下表:")
    print("1. family_expenses - 家庭记账表")
    print("2. yuyu_expenses - 宇宇个人支出表") 
    print("3. xinxin_expenses - 欣欣个人支出表")
    print()
    
    create_database_tables()