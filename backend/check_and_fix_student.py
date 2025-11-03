from app import create_app
from models.user import User, UserProfile, db

app = create_app()

def main():
    """检查并修复学生用户密码"""
    with app.app_context():
        email = "student1@test.com"
        password = "student123"
        
        user = User.query.filter_by(email=email).first()
        if not user:
            print(f"用户不存在: {email}")
            return
        
        print(f"找到用户: {email}")
        print(f"角色: {user.role}")
        print(f"状态: {user.status}")
        
        # 测试当前密码
        if user.check_password(password):
            print("✓ 密码正确！")
        else:
            print("✗ 密码不正确，正在重置...")
            user.set_password(password)
            user.status = "active"  # 确保状态是active
            db.session.commit()
            print("✓ 密码已重置为: student123")
        
        # 再次验证
        if user.check_password(password):
            print("=" * 50)
            print("登录信息确认：")
            print(f"邮箱: {email}")
            print(f"密码: {password}")
            print("=" * 50)
        else:
            print("错误：密码重置失败！")

if __name__ == "__main__":
    main()

