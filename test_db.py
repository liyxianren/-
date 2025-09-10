#!/usr/bin/env python3
"""
数据库测试脚本 - 检查数据库连接和表结构
"""

from app import app, db, YuyuExpense, XinxinExpense, FamilyExpense
from datetime import datetime, date

def test_database():
    """测试数据库连接和基本操作"""
    with app.app_context():
        try:
            print("🔍 测试数据库连接...")
            
            # 创建所有表
            db.create_all()
            print("✅ 数据库表创建/验证成功")
            
            # 测试添加一条记录
            test_record = YuyuExpense(
                date=date.today(),
                category='test',
                amount=100.0,
                description='测试记录',
                month=date.today().strftime('%Y-%m')
            )
            
            db.session.add(test_record)
            db.session.commit()
            print("✅ 测试记录添加成功")
            
            # 查询记录
            records = db.session.query(YuyuExpense).filter(
                YuyuExpense.category == 'test'
            ).all()
            print(f"✅ 查询到 {len(records)} 条测试记录")
            
            # 删除测试记录
            for record in records:
                db.session.delete(record)
            db.session.commit()
            print("✅ 测试记录清理完成")
            
            print("🎉 数据库测试通过！")
            
        except Exception as e:
            print(f"❌ 数据库测试失败: {e}")
            import traceback
            traceback.print_exc()

if __name__ == '__main__':
    test_database()