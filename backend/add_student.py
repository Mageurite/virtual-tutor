from app import create_app
from models.user import User, UserProfile, db
from datetime import datetime, UTC

# Create Flask app instance for DB context
app = create_app()

def main():
    """直接创建一个学生用户并输出邮箱密码"""
    with app.app_context():
        # 设置学生信息
        email = "student1@test.com"
        password = "student123"
        
        # 检查用户是否已存在
        if User.query.filter_by(email=email).first():
            print(f"用户已存在: {email}")
            print(f"密码: {password}")
            return
        
        # 创建User对象（学生角色）
        user = User(
            email=email,
            role="student",
            status="active",  # 设置为active状态，可以直接登录
            created_at=datetime.now(UTC),
        )
        user.set_password(password)
        db.session.add(user)
        db.session.flush()  # 确保user.id可用于profile外键
        
        # 创建关联的UserProfile
        profile = UserProfile(
            user_id=user.id,
            username=email.split("@")[0],
            full_name="测试学生",
            phone="",
            avatar_url="/workspace/bowen/static/avatars/default.jpg",
            bio="测试学生账户"
        )
        db.session.add(profile)
        db.session.commit()
        
        print("=" * 50)
        print("学生用户创建成功！")
        print("=" * 50)
        print(f"邮箱: {email}")
        print(f"密码: {password}")
        print("=" * 50)

if __name__ == "__main__":
    main()

