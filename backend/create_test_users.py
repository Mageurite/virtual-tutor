from models.user import db, User, UserProfile
from flask import Flask
import os

# 创建Flask应用实例
app = Flask(__name__)

# 配置数据库
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(app.root_path, 'db', 'users.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 初始化数据库
db.init_app(app)

# 确保数据库存在
with app.app_context():
    # 检查数据库中是否已有这些用户
    existing_tutor = User.query.filter_by(email='a').first()
    existing_student = User.query.filter_by(email='b').first()
    
    # 如果用户不存在，则创建
    if not existing_tutor:
        # 创建tutor用户
        tutor_user = User(
            email='a',
            role='tutor',
            status='active'  # 设置为active以便可以立即使用
        )
        tutor_user.set_password('a')  # 设置密码
        
        # 创建对应的UserProfile
        tutor_profile = UserProfile(
            username='a',
            full_name='Tutor A',
            bio='This is a test tutor account',
            avatar_url=None
        )
        tutor_user.profile = tutor_profile
        
        # 添加到数据库
        db.session.add(tutor_user)
        print("Created tutor user with email: a, password: a")
    else:
        print("Tutor user with email 'a' already exists")
    
    if not existing_student:
        # 创建student用户
        student_user = User(
            email='b',
            role='student',
            status='active'  # 设置为active以便可以立即使用
        )
        student_user.set_password('b')  # 设置密码
        
        # 创建对应的UserProfile
        student_profile = UserProfile(
            username='b',
            full_name='Student B',
            bio='This is a test student account',
            avatar_url=None
        )
        student_user.profile = student_profile
        
        # 添加到数据库
        db.session.add(student_user)
        print("Created student user with email: b, password: b")
    else:
        print("Student user with email 'b' already exists")
    
    # 提交更改
    db.session.commit()
    print("Database operations completed successfully")