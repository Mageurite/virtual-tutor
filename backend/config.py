import os
from dotenv import load_dotenv

load_dotenv()  # 保留

basedir = os.path.abspath(os.path.dirname(__file__))

def as_bool(v, default=False):
    if v is None:
        return default
    return str(v).strip().lower() in {"1", "true", "yes", "y", "on"}

class Config:
    """Application configuration settings."""

    # ===== Basic settings =====
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret")  # 用 env；开发期给一个安全但显眼的默认
    BASEDIR = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(BASEDIR, 'instance', 'app.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ===== JWT settings =====
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-jwt-secret")
    JWT_ACCESS_TOKEN_EXPIRES = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES", "18000"))
    JWT_COOKIE_CSRF_PROTECT = as_bool(os.getenv("JWT_COOKIE_CSRF_PROTECT"), False)

    REDIS_TOKEN_TTL_SECONDS = int(os.getenv("REDIS_TOKEN_TTL_SECONDS", "18000"))

    # ===== Email settings =====
    MAIL_SERVER = os.getenv("MAIL_SERVER", "")              # 不给假主机名
    MAIL_PORT = int(os.getenv("MAIL_PORT", "0"))            # 0 让错误更显眼
    MAIL_USE_TLS = as_bool(os.getenv("MAIL_USE_TLS"), False)
    MAIL_USE_SSL = as_bool(os.getenv("MAIL_USE_SSL"), False)
    MAIL_USERNAME = os.getenv("MAIL_USERNAME", "")
    MAIL_PASSWORD = os.getenv("MAIL_PASSWORD", "")
    # 既兼容只给地址，也兼容 "Name <addr>" 形式
    MAIL_DEFAULT_SENDER = os.getenv("MAIL_DEFAULT_SENDER", "")