import os

basedir = os.path.abspath(os.path.dirname(__file__))

class Config:
    """Application configuration settings."""

    # ===== Basic settings =====
    SECRET_KEY = ' '  # Flask secret key (should be changed in production)
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(basedir, 'db', 'users.db')}"  # SQLite DB path
    SQLALCHEMY_TRACK_MODIFICATIONS = False  # Disable modification tracking to save resources

    # ===== JWT settings =====
    JWT_SECRET_KEY = " "     # Secret key for signing JWTs
    JWT_ACCESS_TOKEN_EXPIRES = 18000       # Token expiry time (in seconds) - 5 hours
    JWT_COOKIE_CSRF_PROTECT = False        # Disable CSRF protection for JWT cookies

    REDIS_TOKEN_TTL_SECONDS = 18000        # TTL for storing JWT token in Redis (in seconds)

    # ===== Email settings =====
    MAIL_SERVER = "smtp.gmail.com"      # SMTP server address
    MAIL_PORT = 587                         # SMTP port (587 for TLS)
    MAIL_USE_TLS = True                     # Use TLS for email sending
    MAIL_USE_SSL = False
    MAIL_USERNAME = "xiay5818@gmail.com"   # SMTP account username
    MAIL_PASSWORD = " "         # SMTP account password
    MAIL_DEFAULT_SENDER = ("TutorNet", "xiay5818@gmail.com")  # Default sender name and email
    MAIL_SUPPRESS_SEND = False