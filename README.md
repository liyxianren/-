# 小情侣记账

一个面向情侣共同理财场景的轻量级 Web 记账应用。项目使用 Flask 提供页面、会话登录和 JSON API，以 MySQL 保存两位用户的个人收支及家庭共同支出数据。

## 主要功能

- 双身份登录与会话校验
- 分别记录收入、支出和存款
- 记录家庭共同支出
- 查看当日支出、本月支出、收入、存款与家庭支出汇总
- 查看近 7 天支出和存款趋势
- 按日期查看收支明细
- 面向手机浏览器的响应式界面

## 技术栈

| 层级 | 技术 |
| --- | --- |
| 后端 | Python、Flask |
| 数据访问 | Flask-SQLAlchemy、PyMySQL |
| 数据库 | MySQL |
| 前端 | HTML、CSS、原生 JavaScript |

依赖版本以 [`requirements.txt`](./requirements.txt) 为准。

## 项目结构

```text
.
├── app.py                 # Flask 应用、数据模型、登录逻辑和 API
├── index.html             # 记账主界面
├── login_simple.html      # 当前登录页面
├── login.html             # 另一版登录页面
├── css/                   # 页面样式
├── requirements.txt       # Python 依赖
├── create_database.py     # MySQL 建表脚本
├── create_tables.sql      # 建表 SQL
├── test_db.py             # 数据库连接及读写检查脚本
└── about_sql.md           # 当前数据库连接说明（含敏感信息，见安全提示）
```

## 本地运行

### 1. 获取代码

由于仓库名为 `-`，建议克隆时指定一个便于使用的本地目录名：

```bash
git clone https://github.com/liyxianren/-.git couple-expense-tracker
cd couple-expense-tracker
```

### 2. 创建虚拟环境并安装依赖

macOS / Linux：

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Windows PowerShell：

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. 准备 MySQL

应用使用以下三张表：

- `yuyu_expenses`：用户一的个人收支记录
- `xinxin_expenses`：用户二的个人收支记录
- `family_expenses`：家庭共同支出记录

仓库提供 `create_tables.sql` 与 `create_database.py` 两种建表方式。当前版本的数据库连接信息直接写在源码和脚本中；运行前应先更换并妥善管理这些配置，不要继续使用仓库中已经公开的凭据。

### 4. 启动应用

```bash
python app.py
```

默认访问地址：

```text
http://localhost:5000
```

应用启动时会尝试检查并创建数据库表。

## 主要接口

| 方法 | 路径 | 作用 |
| --- | --- | --- |
| GET | `/login` | 登录页面 |
| POST | `/login` | 身份与密码验证 |
| GET | `/logout` | 清除会话并退出 |
| GET | `/api/user/info` | 获取当前用户信息 |
| POST | `/api/income/add` | 新增收入 |
| POST | `/api/expense/add` | 新增支出 |
| POST | `/api/savings/add` | 新增存款 |
| POST | `/api/family/add` | 新增家庭共同支出 |
| GET | `/api/stats` | 获取汇总统计 |
| GET | `/api/expense-trend` | 获取近 7 天支出趋势 |
| GET | `/api/savings-trend` | 获取近 7 天存款趋势 |
| GET | `/api/expense/details` | 获取指定日期的明细 |

除登录接口外，业务接口均依赖有效的 Flask 会话。

## 数据约定

个人记录共用支出表结构：

- 正数表示支出
- `income_*` 分类的负数表示收入
- `savings_*` 分类的负数表示存款
- `month` 字段采用 `YYYY-MM` 格式，供月度查询使用

家庭共同支出单独保存在 `family_expenses` 表中。

## 安全提示

> [!WARNING]
> 当前公开仓库中存在明文数据库连接凭据、应用密钥和简单登录凭据。公开后应视为已经泄露。

建议在继续部署前优先完成以下处理：

1. 立即轮换数据库密码及相关凭据。
2. 删除文档和源码中的明文敏感信息，并清理 Git 历史中的旧值。
3. 使用环境变量或密钥管理服务提供数据库地址、密码和 Flask 密钥。
4. 关闭生产环境的 Flask 调试模式。
5. 将登录密码改为安全的哈希存储与校验方式。

本 README 仅记录当前项目的实际状态，未对应用代码或配置进行修改。

## 当前状态

项目目前适合作为个人使用或学习用途的原型。公开部署前请先完成上面的安全整改，并补充自动化测试、生产部署配置和正式的身份认证机制。
