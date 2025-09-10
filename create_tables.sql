-- 创建记账网站数据库表

-- 家庭记账表
CREATE TABLE family_expenses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    date DATE NOT NULL COMMENT '记账日期',
    category VARCHAR(50) NOT NULL COMMENT '支出类别(房租/用餐/日用品等)',
    amount DECIMAL(10,2) NOT NULL COMMENT '金额',
    description TEXT COMMENT '支出描述',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) COMMENT='家庭共同支出记录表';

-- 宇宇个人支出表
CREATE TABLE yuyu_expenses (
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
) COMMENT='宇宇个人支出记录表';

-- 欣欣个人支出表
CREATE TABLE xinxin_expenses (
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
) COMMENT='欣欣个人支出记录表';