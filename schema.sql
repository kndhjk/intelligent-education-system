-- ============================================================
-- 智能教育辅助系统 - 数据库建表脚本
-- Database Schema for Intelligent Education Assistance System
-- ============================================================
-- 运行方式: mysql -u root -p < schema.sql
-- ============================================================

CREATE DATABASE IF NOT EXISTS test DEFAULT CHARSET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE test;

-- ----------------------------
-- 学生登录表
-- ----------------------------
CREATE TABLE IF NOT EXISTS students (
    stuid VARCHAR(20) PRIMARY KEY COMMENT '学号/学生ID',
    password VARCHAR(100) NOT NULL COMMENT '登录密码'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='学生登录账户表';

-- ----------------------------
-- 学生基本信息表
-- ----------------------------
CREATE TABLE IF NOT EXISTS stuinfo (
    stuid VARCHAR(20) PRIMARY KEY COMMENT '学号',
    nickname VARCHAR(50) COMMENT '姓名/昵称',
    identicalcard VARCHAR(20) COMMENT '身份证号',
    gender VARCHAR(10) COMMENT '性别',
    birthday DATE COMMENT '生日',
    UNIQUE KEY idx_stuid (stuid)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='学生基本信息表';

-- ----------------------------
-- 考试信息表
-- ----------------------------
CREATE TABLE IF NOT EXISTS examinfo (
    id INT AUTO_INCREMENT PRIMARY KEY,
    stuid VARCHAR(20) COMMENT '学号',
    name VARCHAR(50) COMMENT '姓名',
    id_card VARCHAR(20) COMMENT '身份证号',
    exam_number VARCHAR(50) COMMENT '考号',
    gender VARCHAR(10) COMMENT '性别',
    birthday DATE COMMENT '生日',
    photo LONGBLOB COMMENT '头像照片',
    introduction TEXT COMMENT '个人介绍',
    UNIQUE KEY idx_stuid_exam (stuid)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='考试信息表（含照片）';

-- ----------------------------
-- 成绩主表
-- ----------------------------
CREATE TABLE IF NOT EXISTS stuinfo_main (
    id INT AUTO_INCREMENT PRIMARY KEY,
    stuid VARCHAR(20) COMMENT '学号',
    subject VARCHAR(50) COMMENT '科目',
    score FLOAT COMMENT '分数',
    exam_date DATE COMMENT '考试日期',
    exam_location VARCHAR(100) COMMENT '考场信息',
    INDEX idx_stuid (stuid),
    INDEX idx_subject (subject),
    INDEX idx_exam_date (exam_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='学生成绩主表';

-- ----------------------------
-- 教师表
-- ----------------------------
CREATE TABLE IF NOT EXISTS teacher (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL COMMENT '教师用户名',
    password VARCHAR(100) NOT NULL COMMENT '登录密码',
    nickname VARCHAR(50) COMMENT '姓名'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='教师账户表';

-- ----------------------------
-- 公共聊天消息表（师生均可发送）
-- ----------------------------
CREATE TABLE IF NOT EXISTS chat_messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    message TEXT COMMENT '消息内容',
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '发送时间',
    nickname VARCHAR(50) COMMENT '发送者昵称',
    stuid VARCHAR(20) COMMENT '学号（学生发送时填写）',
    tid INT COMMENT '教师ID（教师发送时填写）',
    INDEX idx_timestamp (timestamp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='公共聊天消息表';

-- ----------------------------
-- AI交互记录表
-- ----------------------------
CREATE TABLE IF NOT EXISTS ai_interactions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_message TEXT COMMENT '用户提问',
    ai_response TEXT COMMENT 'AI回复',
    username VARCHAR(50) COMMENT '提问教师用户名',
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '交互时间',
    INDEX idx_timestamp (timestamp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='AI(GPT)交互记录表';

-- ----------------------------
-- AI作业表
-- ----------------------------
CREATE TABLE IF NOT EXISTS ai_homework (
    id INT AUTO_INCREMENT PRIMARY KEY,
    class VARCHAR(20) COMMENT '班级标识（学号前8位）',
    stuname VARCHAR(50) COMMENT '学生姓名（或"全班"）',
    user_question TEXT COMMENT '用户输入的问题',
    ai_generated_question TEXT COMMENT 'AI生成的问题及参考答案',
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '生成时间',
    INDEX idx_class (class),
    INDEX idx_stuname (stuname)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='AI智能作业表';

-- ----------------------------
-- 学生答案表
-- ----------------------------
CREATE TABLE IF NOT EXISTS student_answers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(20) COMMENT '学生学号',
    question_id INT COMMENT '对应题目ID（ai_homework.id）',
    answer TEXT COMMENT '学生提交的答案',
    correction_comment TEXT COMMENT '教师批改意见',
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '提交时间',
    INDEX idx_student_id (student_id),
    INDEX idx_question_id (question_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='学生作业答案表';

-- ----------------------------
-- 聊天组表
-- ----------------------------
CREATE TABLE IF NOT EXISTS newchat (
    id INT AUTO_INCREMENT PRIMARY KEY,
    chat_name VARCHAR(100) COMMENT '聊天组名称',
    student_stuid VARCHAR(20) COMMENT '学生学号',
    group_type VARCHAR(20) COMMENT '组类型：one-to-one / group',
    sender_type VARCHAR(50) COMMENT '创建者（教师用户名）',
    INDEX idx_student (student_stuid),
    INDEX idx_group_type (group_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='师生一对一/群聊组管理表';

-- ----------------------------
-- 师生聊天消息表
-- ----------------------------
CREATE TABLE IF NOT EXISTS student_chat_messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    stuid VARCHAR(20) COMMENT '学生学号',
    chat_name VARCHAR(100) COMMENT '所属聊天组名称',
    message TEXT COMMENT '文本消息',
    message_image LONGBLOB COMMENT '图片消息',
    sender_type VARCHAR(50) COMMENT '发送者（教师用户名，为空表示学生发送）',
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '发送时间',
    INDEX idx_chat_name (chat_name),
    INDEX idx_stuid (stuid)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='师生私聊消息表';

-- ============================================================
-- 初始测试数据（可选，取消注释后执行）
-- ============================================================

-- INSERT INTO students (stuid, password) VALUES ('2210512406', 'password123');
-- INSERT INTO stuinfo (stuid, nickname, identicalcard, gender, birthday)
--   VALUES ('2210512406', '张三', '430000000000000000', '男', '2001-01-01');
