import requests
import json

base = "http://localhost:8203/api"
email = "student1@test.com"
password = "student123"

print("=" * 50)
print("测试登录API")
print("=" * 50)
print(f"邮箱: {email}")
print(f"密码: {password}")
print(f"API地址: {base}/login")
print("=" * 50)

try:
    resp = requests.post(f"{base}/login", json={
        "email": email,
        "password": password
    }, timeout=5)
    
    print(f"状态码: {resp.status_code}")
    print(f"响应头: {dict(resp.headers)}")
    print(f"响应内容: {resp.text}")
    
    if resp.status_code == 200:
        try:
            data = resp.json()
            print(f"JSON响应: {json.dumps(data, indent=2)}")
            if "token" in data:
                print("✓ 登录成功！获得token")
            else:
                print("⚠ 登录成功但没有token")
        except:
            print("响应不是JSON格式")
    else:
        try:
            error = resp.json()
            print(f"错误信息: {error}")
        except:
            print(f"错误响应: {resp.text}")
            
except requests.exceptions.ConnectionError:
    print("✗ 连接失败：后端服务可能没有运行")
    print("  请确保后端服务在 http://localhost:8203 运行")
except requests.exceptions.Timeout:
    print("✗ 请求超时")
except Exception as e:
    print(f"✗ 发生错误: {e}")

print("=" * 50)

