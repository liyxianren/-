from flask import Flask, render_template, request, jsonify, redirect, url_for, session, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
from datetime import datetime, date, timedelta
from functools import wraps
import os

app = Flask(__name__)

# 数据库配置
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:cx7i4pd2kD9Cs8ujmG5M13Lbe6QoXg0J@hkg1.clusters.zeabur.com:30700/zeabur?charset=utf8mb4&connect_timeout=60&read_timeout=60&write_timeout=60'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'pool_pre_ping': True,
    'pool_recycle': 300,
    'pool_timeout': 20,
    'max_overflow': 0,
    'echo': False
}
app.config['SECRET_KEY'] = 'ly_zx_couple_accounting_2024_secret_key'

db = SQLAlchemy(app)

# 用户身份映射
USER_MAPPING = {
    'ly': {
        'name': '宇宇',
        'table': 'yuyu_expenses',
        'avatar': '👨‍💻'
    },
    'zx': {
        'name': '欣欣', 
        'table': 'xinxin_expenses',
        'avatar': '👩‍🎨'
    }
}

# 数据库模型
class FamilyExpense(db.Model):
    __tablename__ = 'family_expenses'
    
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False, default=date.today)
    category = db.Column(db.String(50), nullable=False)
    amount = db.Column(db.Numeric(10,2), nullable=False)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class YuyuExpense(db.Model):
    __tablename__ = 'yuyu_expenses'
    
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False, default=date.today)
    category = db.Column(db.String(50), nullable=False)
    amount = db.Column(db.Numeric(10,2), nullable=False)
    description = db.Column(db.Text)
    month = db.Column(db.String(7), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __init__(self, **kwargs):
        super(YuyuExpense, self).__init__(**kwargs)
        if self.date and not self.month:
            self.month = self.date.strftime('%Y-%m')

class XinxinExpense(db.Model):
    __tablename__ = 'xinxin_expenses'
    
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False, default=date.today)
    category = db.Column(db.String(50), nullable=False)
    amount = db.Column(db.Numeric(10,2), nullable=False)
    description = db.Column(db.Text)
    month = db.Column(db.String(7), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __init__(self, **kwargs):
        super(XinxinExpense, self).__init__(**kwargs)
        if self.date and not self.month:
            self.month = self.date.strftime('%Y-%m')

# 装饰器：需要登录验证
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_identity' not in session:
            return redirect(url_for('login_page'))
        return f(*args, **kwargs)
    return decorated_function

# 获取当前用户对应的表模型
def get_user_table_model(user_identity):
    if user_identity == 'ly':
        return YuyuExpense
    elif user_identity == 'zx':
        return XinxinExpense
    else:
        return None

# 静态文件路由
@app.route('/css/<path:filename>')
def serve_css(filename):
    return send_from_directory('css', filename)

# 用户密码映射
USER_PASSWORDS = {
    'ly': 'ly',  # 宇宇的密码
    'zx': 'zx'   # 欣欣的密码
}

# 路由
@app.route('/login')
@app.route('/login.html')
def login_page():
    return send_from_directory('.', 'login_simple.html')

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    identity = data.get('identity')
    password = data.get('password')
    
    if not identity or not password:
        return jsonify({
            'success': False,
            'message': '请提供用户名和密码'
        }), 400
    
    if identity not in USER_MAPPING:
        return jsonify({
            'success': False,
            'message': '无效的身份标识'
        }), 400
    
    # 验证密码
    if USER_PASSWORDS.get(identity) != password:
        return jsonify({
            'success': False,
            'message': '密码错误'
        }), 401
    
    # 保存用户身份到session
    session['user_identity'] = identity
    session['user_name'] = USER_MAPPING[identity]['name']
    session['user_avatar'] = USER_MAPPING[identity]['avatar']
    
    return jsonify({
        'success': True,
        'message': '登录成功',
        'user_name': USER_MAPPING[identity]['name'],
        'user_avatar': USER_MAPPING[identity]['avatar']
    })

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login_page'))

@app.route('/')
@login_required
def index():
    return send_from_directory('.', 'index.html')

# 获取用户信息API
@app.route('/api/user/info')
@login_required
def get_user_info():
    return jsonify({
        'identity': session['user_identity'],
        'name': session['user_name'],
        'avatar': session['user_avatar']
    })

# 收入记录API
@app.route('/api/income/add', methods=['POST'])
@login_required
def add_income():
    try:
        data = request.get_json()
        user_identity = session['user_identity']
        user_name = session['user_name']
        
        # 数据验证
        if not data.get('amount') or float(data['amount']) <= 0:
            return jsonify({'success': False, 'message': '收入金额必须大于0'}), 400
        
        if not data.get('category'):
            return jsonify({'success': False, 'message': '请选择收入类型'}), 400
            
        if not data.get('date'):
            return jsonify({'success': False, 'message': '请选择日期'}), 400
        
        # 根据用户身份选择对应的表
        TableModel = get_user_table_model(user_identity)
        if not TableModel:
            return jsonify({'success': False, 'message': '无效的用户身份'}), 400
        
        # 解析日期
        record_date = datetime.strptime(data['date'], '%Y-%m-%d').date()
        
        # 创建收入记录（使用负数表示收入，便于统计）
        income_record = TableModel(
            date=record_date,
            category=f"income_{data['category']}",  # 收入类型前缀
            amount=-float(data['amount']),  # 负数表示收入
            description=f"[收入] {data.get('description', '').strip()}",
            month=record_date.strftime('%Y-%m')  # 明确设置月份
        )
        
        db.session.add(income_record)
        db.session.commit()
        
        return jsonify({
            'success': True, 
            'message': f'{user_name}收入记录添加成功！💰 +¥{data["amount"]}',
            'amount': float(data['amount']),
            'category': data['category'],
            'date': data['date'],
            'type': 'income'
        })
        
    except ValueError as e:
        db.session.rollback()
        print(f"收入记录验证错误: {e}")
        return jsonify({'success': False, 'message': '日期格式错误或金额无效'}), 400
    except Exception as e:
        db.session.rollback()
        print(f"收入记录添加失败: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': f'添加失败：{str(e)}'}), 500

# 支出记录API
@app.route('/api/expense/add', methods=['POST'])
@login_required
def add_expense():
    try:
        data = request.get_json()
        user_identity = session['user_identity']
        user_name = session['user_name']
        
        # 数据验证
        if not data.get('amount') or float(data['amount']) <= 0:
            return jsonify({'success': False, 'message': '支出金额必须大于0'}), 400
        
        if not data.get('category'):
            return jsonify({'success': False, 'message': '请选择支出类型'}), 400
            
        if not data.get('date'):
            return jsonify({'success': False, 'message': '请选择日期'}), 400
        
        # 根据用户身份选择对应的表
        TableModel = get_user_table_model(user_identity)
        if not TableModel:
            return jsonify({'success': False, 'message': '无效的用户身份'}), 400
        
        # 解析日期
        record_date = datetime.strptime(data['date'], '%Y-%m-%d').date()
        
        # 获取分类中文名
        category_name = get_category_name(data['category'])
        
        # 创建支出记录（正数表示支出）
        expense_record = TableModel(
            date=record_date,
            category=data['category'],
            amount=float(data['amount']),
            description=data.get('description', '').strip(),
            month=record_date.strftime('%Y-%m')  # 明确设置月份
        )
        
        db.session.add(expense_record)
        db.session.commit()
        
        return jsonify({
            'success': True, 
            'message': f'{user_name}支出记录添加成功！💸 {category_name} -¥{data["amount"]}',
            'amount': float(data['amount']),
            'category': data['category'],
            'category_name': category_name,
            'date': data['date'],
            'type': 'expense'
        })
        
    except ValueError as e:
        return jsonify({'success': False, 'message': '日期格式错误或金额无效'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'添加失败：{str(e)}'}), 500

# 存款记录API  
@app.route('/api/savings/add', methods=['POST'])
@login_required
def add_savings():
    try:
        data = request.get_json()
        user_identity = session['user_identity']
        user_name = session['user_name']
        
        # 数据验证
        if not data.get('amount') or float(data['amount']) <= 0:
            return jsonify({'success': False, 'message': '存款金额必须大于0'}), 400
        
        if not data.get('category'):
            return jsonify({'success': False, 'message': '请选择存款类型'}), 400
            
        if not data.get('date'):
            return jsonify({'success': False, 'message': '请选择日期'}), 400
        
        # 根据用户身份选择对应的表
        TableModel = get_user_table_model(user_identity)
        if not TableModel:
            return jsonify({'success': False, 'message': '无效的用户身份'}), 400
        
        # 解析日期
        record_date = datetime.strptime(data['date'], '%Y-%m-%d').date()
        
        # 获取存款类型中文名
        savings_category_map = {
            'monthly_savings': '月度存款',
            'emergency_fund': '应急基金',
            'goal_savings': '目标储蓄',
            'investment': '投资理财',
            'fixed_deposit': '定期存款',
            'other': '其他存款'
        }
        category_name = savings_category_map.get(data['category'], data['category'])
        
        # 创建存款记录（使用负数表示存款，便于统计）
        savings_record = TableModel(
            date=record_date,
            category=f"savings_{data['category']}",  # 存款类型前缀
            amount=-float(data['amount']),  # 负数表示存款
            description=f"[存款] {data.get('description', '').strip()}",
            month=record_date.strftime('%Y-%m')  # 明确设置月份
        )
        
        db.session.add(savings_record)
        db.session.commit()
        
        return jsonify({
            'success': True, 
            'message': f'{user_name}存款记录添加成功！🏦 {category_name} +¥{data["amount"]}',
            'amount': float(data['amount']),
            'category': data['category'],
            'category_name': category_name,
            'date': data['date'],
            'type': 'savings'
        })
        
    except ValueError as e:
        return jsonify({'success': False, 'message': '日期格式错误或金额无效'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'添加失败：{str(e)}'}), 500

# 家庭记账API（两人通用）
@app.route('/api/family/add', methods=['POST'])
@login_required
def add_family_expense():
    try:
        data = request.get_json()
        user_name = session['user_name']
        
        # 创建家庭支出记录
        family_expense = FamilyExpense(
            date=datetime.strptime(data['date'], '%Y-%m-%d').date(),
            category=data['category'],
            amount=float(data['amount']),
            description=f"[{user_name}记录] {data.get('description', '')}"
        )
        
        db.session.add(family_expense)
        db.session.commit()
        
        return jsonify({
            'success': True, 
            'message': f'{user_name}添加家庭支出成功！🏠',
            'amount': data['amount'],
            'category': data['category']
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'添加失败：{str(e)}'}), 500

# 统计相关API
@app.route('/api/stats')
@login_required 
def get_stats():
    try:
        current_month = datetime.now().strftime('%Y-%m')
        current_date = datetime.now().date()
        user_identity = session['user_identity']
        
        # 根据用户身份获取对应的表模型
        UserTable = get_user_table_model(user_identity)
        if not UserTable:
            return jsonify({'error': '无效用户身份'}), 400
        
        # 获取当前用户的当月支出统计
        user_month_expenses = db.session.query(db.func.sum(UserTable.amount)).filter(
            UserTable.month == current_month,
            UserTable.amount > 0
        ).scalar() or 0
        
        # 获取当前用户的今日支出统计
        user_today_expenses = db.session.query(db.func.sum(UserTable.amount)).filter(
            UserTable.date == current_date,
            UserTable.amount > 0
        ).scalar() or 0
        
        # 获取当前用户的收入统计
        user_income = abs(db.session.query(db.func.sum(UserTable.amount)).filter(
            UserTable.month == current_month,
            UserTable.amount < 0,
            UserTable.category.like('income_%')
        ).scalar() or 0)
        
        # 获取当前用户的存款统计
        user_savings = abs(db.session.query(db.func.sum(UserTable.amount)).filter(
            UserTable.month == current_month,
            UserTable.amount < 0,
            UserTable.category.like('savings_%')
        ).scalar() or 0)
        
        # 获取家庭支出（本月）
        family_total = db.session.query(db.func.sum(FamilyExpense.amount)).filter(
            db.func.date_format(FamilyExpense.date, '%Y-%m') == current_month
        ).scalar() or 0
        
        return jsonify({
            'current_user': {
                'today_expenses': float(user_today_expenses),
                'month_expenses': float(user_month_expenses),
                'income': float(user_income),
                'savings': float(user_savings)
            },
            'family': {
                'expenses': float(family_total)
            },
            'month': current_month,
            'date': current_date.strftime('%Y-%m-%d')
        })
    except Exception as e:
        print(f"获取统计数据失败: {e}")
        current_month = datetime.now().strftime('%Y-%m')
        return jsonify({
            'current_user': {
                'today_expenses': 0,
                'month_expenses': 0,
                'income': 0,
                'savings': 0
            },
            'family': {
                'expenses': 0
            },
            'month': current_month,
            'date': datetime.now().date().strftime('%Y-%m-%d'),
            'error': '数据库连接失败'
        }), 500

# 获取近一周支出趋势
@app.route('/api/expense-trend')
@login_required
def get_expense_trend():
    try:
        user_identity = session['user_identity']
        UserTable = get_user_table_model(user_identity)
        if not UserTable:
            return jsonify({'error': '无效用户身份'}), 400
        
        # 获取过去7天的数据
        from datetime import timedelta
        today = datetime.now().date()
        week_ago = today - timedelta(days=6)
        
        # 查询过去7天每天的支出
        daily_expenses = []
        for i in range(7):
            day = week_ago + timedelta(days=i)
            day_total = db.session.query(db.func.sum(UserTable.amount)).filter(
                UserTable.date == day,
                UserTable.amount > 0
            ).scalar() or 0
            
            # 获取当天的支出详情
            day_records = db.session.query(UserTable).filter(
                UserTable.date == day,
                UserTable.amount > 0
            ).all()
            
            details = []
            for record in day_records:
                category_name = get_category_name(record.category)
                details.append(f"{category_name}¥{record.amount}")
            
            daily_expenses.append({
                'date': day.strftime('%Y-%m-%d'),
                'display_date': day.strftime('%m/%d') if day != today else '今天',
                'amount': float(day_total),
                'details': ', '.join(details) if details else '无支出'
            })
        
        return jsonify({
            'week_data': daily_expenses,
            'week_average': sum(day['amount'] for day in daily_expenses) / 7
        })
    except Exception as e:
        print(f"获取支出趋势失败: {e}")
        return jsonify({
            'week_data': [],
            'week_average': 0,
            'error': '数据库连接失败'
        }), 500

# 获取月度存款趋势（2024年数据）
@app.route('/api/savings-trend')
@login_required
def get_savings_trend():
    try:
        user_identity = session['user_identity']
        print(f"[DEBUG] 存款趋势API - 当前用户: {user_identity}")
        UserTable = get_user_table_model(user_identity)
        if not UserTable:
            return jsonify({'error': '无效用户身份'}), 400
        
        current_year = datetime.now().year
        current_month = datetime.now().month
        
        # 获取当前年份每月的存款数据
        monthly_savings = []
        for month in range(1, 13):  # 1月到12月
            month_str = f"{current_year}-{month:02d}"
            month_savings = abs(db.session.query(db.func.sum(UserTable.amount)).filter(
                UserTable.month == month_str,
                UserTable.amount < 0,
                UserTable.category.like('savings_%')
            ).scalar() or 0)
            
            monthly_savings.append({
                'month': f"{month}月",
                'amount': float(month_savings)
            })
        
        # 计算当前月存款
        current_month_str = f"{current_year}-{current_month:02d}"
        current_month_savings = abs(db.session.query(db.func.sum(UserTable.amount)).filter(
            UserTable.month == current_month_str,
            UserTable.amount < 0,
            UserTable.category.like('savings_%')
        ).scalar() or 0)
        
        print(f"[DEBUG] 用户 {user_identity} 当月存款: {current_month_savings}")
        
        # 计算上月存款（用于计算增长率）
        if current_month > 1:
            last_month = current_month - 1
            last_month_year = current_year
        else:
            last_month = 12
            last_month_year = current_year - 1
            
        last_month_str = f"{last_month_year}-{last_month:02d}"
        last_month_savings = abs(db.session.query(db.func.sum(UserTable.amount)).filter(
            UserTable.month == last_month_str,
            UserTable.amount < 0,
            UserTable.category.like('savings_%')
        ).scalar() or 0)
        
        # 计算增长率
        growth_rate = 0
        if last_month_savings > 0:
            growth_rate = ((current_month_savings - last_month_savings) / last_month_savings) * 100
        elif current_month_savings > 0:
            growth_rate = 100  # 从0开始的话就是100%增长
        
        # 找到最高存款月份
        highest_month = max(monthly_savings, key=lambda x: x['amount']) if monthly_savings else {'month': '无', 'amount': 0}
        
        total_savings = sum(month['amount'] for month in monthly_savings)
        avg_savings = total_savings / 12 if monthly_savings else 0
        
        # 计算平均增长率（简化计算：最后三个月的平均增长）
        avg_growth_rate = 0
        if len(monthly_savings) >= 3:
            recent_months = [m['amount'] for m in monthly_savings[-3:]]
            if recent_months[0] > 0:
                avg_growth_rate = ((recent_months[-1] - recent_months[0]) / recent_months[0]) * 100 / 3
        
        return jsonify({
            'monthly_data': monthly_savings,
            'current_month_savings': float(current_month_savings),
            'last_month_savings': float(last_month_savings),
            'growth_rate': round(growth_rate, 1),
            'avg_growth_rate': round(avg_growth_rate, 1),
            'highest_month': highest_month,
            'total_savings': total_savings,
            'average_savings': avg_savings,
            'goal_progress': (total_savings / 50000) * 100 if total_savings > 0 else 0  # 假设目标5万
        })
    except Exception as e:
        print(f"获取存款趋势失败: {e}")
        return jsonify({
            'monthly_data': [],
            'current_month_savings': 0,
            'last_month_savings': 0,
            'growth_rate': 0,
            'avg_growth_rate': 0,
            'highest_month': {'month': '无', 'amount': 0},
            'total_savings': 0,
            'average_savings': 0,
            'goal_progress': 0,
            'error': '数据库连接失败'
        }), 500

# 获取支出明细API
@app.route('/api/expense/details')
@login_required
def get_expense_details():
    try:
        user_identity = session['user_identity']
        UserTable = get_user_table_model(user_identity)
        if not UserTable:
            return jsonify({'error': '无效用户身份'}), 400
        
        # 获取查询参数
        month = request.args.get('month', datetime.now().strftime('%Y-%m'))
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 50))
        
        print(f"[DEBUG] 获取支出明细 - 用户: {user_identity}, 月份: {month}")
        
        # 查询该月的所有支出记录
        query = db.session.query(UserTable).filter(
            UserTable.month == month,
            UserTable.amount > 0  # 只查询支出，不包括收入和存款
        ).order_by(UserTable.date.desc(), UserTable.created_at.desc())
        
        # 分页
        total = query.count()
        records = query.offset((page - 1) * per_page).limit(per_page).all()
        
        # 按日期分组
        daily_expenses = {}
        for record in records:
            date_str = record.date.strftime('%Y-%m-%d')
            if date_str not in daily_expenses:
                daily_expenses[date_str] = {
                    'date': date_str,
                    'display_date': format_display_date(record.date),
                    'total_amount': 0,
                    'records': []
                }
            
            daily_expenses[date_str]['total_amount'] += float(record.amount)
            daily_expenses[date_str]['records'].append({
                'id': record.id,
                'category': record.category,
                'category_name': get_category_name(record.category),
                'amount': float(record.amount),
                'description': record.description or '',
                'time': record.created_at.strftime('%H:%M') if record.created_at else ''
            })
        
        # 转换为列表并排序
        daily_list = list(daily_expenses.values())
        daily_list.sort(key=lambda x: x['date'], reverse=True)
        
        # 计算月度统计
        month_total = sum(day['total_amount'] for day in daily_list)
        category_stats = {}
        
        for day in daily_list:
            for record in day['records']:
                category = record['category_name']
                if category not in category_stats:
                    category_stats[category] = 0
                category_stats[category] += record['amount']
        
        return jsonify({
            'daily_expenses': daily_list,
            'month_total': month_total,
            'category_stats': category_stats,
            'total_records': total,
            'current_page': page,
            'per_page': per_page,
            'month': month
        })
        
    except Exception as e:
        print(f"获取支出明细失败: {e}")
        return jsonify({
            'daily_expenses': [],
            'month_total': 0,
            'category_stats': {},
            'error': '获取数据失败'
        }), 500

# 辅助函数：格式化显示日期
def format_display_date(date):
    today = datetime.now().date()
    yesterday = today - timedelta(days=1)
    
    if date == today:
        return f"今天 {date.strftime('%m/%d')}"
    elif date == yesterday:
        return f"昨天 {date.strftime('%m/%d')}"
    else:
        weekdays = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
        weekday = weekdays[date.weekday()]
        return f"{weekday} {date.strftime('%m/%d')}"

# 辅助函数：获取分类中文名
def get_category_name(category):
    category_map = {
        'food': '餐饮',
        'transport': '交通',
        'entertainment': '娱乐',
        'shopping': '购物',
        'household': '日用品',
        'medical': '医疗',
        'education': '教育',
        'rent': '房租',
        'other': '其他'
    }
    return category_map.get(category, category)

def create_tables_safely():
    """安全地创建数据库表，带重试机制"""
    import time
    max_retries = 3
    retry_delay = 5
    
    for attempt in range(max_retries):
        try:
            with app.app_context():
                # 测试数据库连接 (SQLAlchemy 2.0+ 语法)
                with db.engine.connect() as connection:
                    connection.execute(text('SELECT 1'))
                # 创建表
                db.create_all()
                print("数据库连接成功，表创建完成！")
                return True
        except Exception as e:
            print(f"数据库连接失败 (尝试 {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                print(f"等待 {retry_delay} 秒后重试...")
                time.sleep(retry_delay)
            else:
                print("数据库连接失败，应用将继续运行但可能无法正常工作")
                return False

if __name__ == '__main__':
    # 启用详细的错误日志
    import logging
    logging.basicConfig(level=logging.INFO)
    
    # 尝试创建数据库表
    create_tables_safely()
    
    print("启动Flask应用在 http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)