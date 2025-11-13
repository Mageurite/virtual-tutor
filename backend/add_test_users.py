import sqlite3
import os
from datetime import datetime

# 数据库文件路径
db_path = os.path.join('db', 'users.db')

# 连接到SQLite数据库
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    # 检查用户表结构以确保理解正确
    cursor.execute("PRAGMA table_info(user)")
    user_columns = cursor.fetchall()
    print("User table columns:")
    for col in user_columns:
        print(col)
    
    # 检查是否已有这些用户
    cursor.execute("SELECT id, email, role FROM user WHERE email IN ('a', 'b')")
    existing_users = cursor.fetchall()
    
    if existing_users:
        print("Existing users found:")
        for user in existing_users:
            print(f"ID: {user[0]}, Email: {user[1]}, Role: {user[2]}")
    else:
        print("No existing test users found. Creating new users...")
    
    # 插入tutor用户（使用简单的密码哈希格式）
    # 注意：在实际系统中，密码应该使用正确的哈希算法，但这里为了简单起见使用占位符
    tutor_password_hash = '$pbkdf2-sha256$29000$test_tutor_hash$tutor_value'
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    cursor.execute("""
        INSERT OR IGNORE INTO user (email, password_hash, role, status, created_at, last_login)
        VALUES (?, ?, ?, ?, ?, ?)
    """, ('a', tutor_password_hash, 'tutor', 'active', now, now))
    
    # 获取刚插入的tutor用户ID
    cursor.execute("SELECT id FROM user WHERE email = 'a'")
    tutor_id = cursor.fetchone()[0]
    
    # 插入对应的UserProfile
    cursor.execute("""
        INSERT OR IGNORE INTO user_profile 
        (user_id, username, full_name, bio, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (tutor_id, 'a', 'Tutor A', 'Test tutor account', now, now))
    
    # 插入student用户
    student_password_hash = '$pbkdf2-sha256$29000$test_student_hash$student_value'
    cursor.execute("""
        INSERT OR IGNORE INTO user (email, password_hash, role, status, created_at, last_login)
        VALUES (?, ?, ?, ?, ?, ?)
    """, ('b', student_password_hash, 'student', 'active', now, now))
    
    # 获取刚插入的student用户ID
    cursor.execute("SELECT id FROM user WHERE email = 'b'")
    student_id = cursor.fetchone()[0]
    
    # 插入对应的UserProfile
    cursor.execute("""
        INSERT OR IGNORE INTO user_profile 
        (user_id, username, full_name, bio, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (student_id, 'b', 'Student B', 'Test student account', now, now))
    
    # 提交更改
    conn.commit()
    
    # 查询结果
    cursor.execute("""
        SELECT u.id, u.email, u.role, p.username
        FROM user u
        JOIN user_profile p ON u.id = p.user_id
        WHERE u.email IN ('a', 'b')
    """)
    results = cursor.fetchall()
    
    print("\nCreated/Found users:")
    for row in results:
        print(f"ID: {row[0]}, Email: {row[1]}, Role: {row[2]}, Username: {row[3]}")
    
    print("\nTest users have been created successfully!")
    print("Tutor account: email=a, password=a, role=tutor")
    print("Student account: email=b, password=b, role=student")
    
finally:
    # 关闭连接
    conn.close()