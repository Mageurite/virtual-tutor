# 获取JWT令牌说明

## 🎯 为什么需要JWT令牌？

JWT令牌用于认证Backend API请求。如果你想测试完整的端到端流程（包括Backend Chat API），需要先获取JWT令牌。

**注意**: 如果只测试LLM服务，不需要JWT令牌。

## 🚀 方法1：使用自动化脚本（推荐）

我已经为你创建了一个自动获取JWT令牌的脚本。

### 交互式获取

```bash
cd latency_tests
python get_jwt_token.py
```

然后按提示输入：
- 邮箱
- 密码
- Backend URL（默认: http://localhost:8203）

成功后，令牌会：
1. 显示在屏幕上
2. 自动保存到 `.jwt_token` 文件

### 命令行方式

```bash
python get_jwt_token.py your-email@example.com your-password
```

或指定Backend URL:

```bash
python get_jwt_token.py your-email@example.com your-password http://localhost:8203
```

## 🔧 方法2：使用curl命令

### 基本登录

```bash
curl -X POST http://localhost:8203/api/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "your-email@example.com",
    "password": "your-password"
  }'
```

### 提取令牌（Linux/Mac）

```bash
# 登录并提取令牌
TOKEN=$(curl -s -X POST http://localhost:8203/api/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "your-email@example.com",
    "password": "your-password"
  }' | jq -r '.token')

# 显示令牌
echo $TOKEN

# 保存到文件
echo $TOKEN > .jwt_token
```

### Windows PowerShell

```powershell
# 登录
$response = Invoke-RestMethod -Uri "http://localhost:8203/api/login" `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"email":"your-email@example.com","password":"your-password"}'

# 显示令牌
$token = $response.token
Write-Host $token

# 保存到文件
$token | Out-File -FilePath .jwt_token -Encoding utf8
```

## 🌐 方法3：使用浏览器（前端）

1. 打开前端应用（通常是 http://localhost:3000）
2. 登录你的账号
3. 打开浏览器开发者工具（F12）
4. 进入 **Network** (网络) 标签
5. 找到 `/api/auth/login` 请求
6. 查看 **Response** (响应)，复制 `token` 字段的值

或者从 **Application** 标签：
1. 打开 **Application** 标签
2. 在左侧找到 **Local Storage** 或 **Session Storage**
3. 查找存储的token

## 📝 方法4：使用Python脚本

```python
import requests

# 登录获取令牌
response = requests.post(
    "http://localhost:8203/api/login",
    json={
        "email": "your-email@example.com",
        "password": "your-password"
    }
)

if response.status_code == 200:
    token = response.json()['token']
    print(f"JWT Token: {token}")
    
    # 保存到文件
    with open('.jwt_token', 'w') as f:
        f.write(token)
else:
    print(f"登录失败: {response.status_code}")
    print(response.text)
```

## 💡 如何使用获取的令牌

### 在延迟测试中使用

#### 方法1：交互式输入

```bash
python test_e2e_latency.py
# 当提示时，粘贴令牌
```

#### 方法2：从环境变量

```bash
# 设置环境变量
export JWT_TOKEN=$(cat .jwt_token)

# 或手动设置
export JWT_TOKEN="your-jwt-token-here"

# 然后在代码中读取
# token = os.getenv('JWT_TOKEN')
```

#### 方法3：从文件读取

令牌已保存在 `.jwt_token` 文件中，可以在测试脚本中自动读取：

```python
with open('.jwt_token', 'r') as f:
    token = f.read().strip()
```

### 测试令牌是否有效

```bash
# 使用获取的令牌
TOKEN=$(cat .jwt_token)

# 测试令牌状态
curl http://localhost:8203/api/token_status \
  -H "Authorization: Bearer $TOKEN"
```

## 🔍 令牌格式示例

JWT令牌通常看起来像这样：

```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJmcmVzaCI6ZmFsc2UsImlhdCI6MTY5ODc0NTM2MSwianRpIjoiYWJjZGVmMTIzNDU2Iiwibmlja25hbWUiOiJ0ZXN0QGV4YW1wbGUuY29tIiwicm9sZSI6InN0dWRlbnQiLCJ0eXBlIjoiYWNjZXNzIiwic3ViIjoidGVzdEBleGFtcGxlLmNvbSJ9.1234567890abcdefghijklmnopqrstuvwxyz
```

这是一个很长的字符串，由三部分组成（用`.`分隔）。

## ⚠️ 安全注意事项

1. **不要分享令牌**: JWT令牌相当于你的登录凭证
2. **不要提交到Git**: `.jwt_token` 已在 `.gitignore` 中
3. **令牌会过期**: 默认有效期通常是几小时
4. **过期后重新获取**: 令牌过期后需要重新登录

## 🔧 故障排查

### Q: 登录失败，提示"Invalid credentials"
**A**: 检查邮箱和密码是否正确

### Q: 连接失败
**A**: 检查Backend服务是否运行
```bash
curl http://localhost:8203/api/login
```

### Q: 令牌过期
**A**: 重新运行获取令牌脚本
```bash
python get_jwt_token.py
```

### Q: 没有注册账号
**A**: 先通过前端注册账号，或使用已有的测试账号

## 📊 令牌信息

获取令牌后，可以查看其状态：

```bash
# 使用脚本中的功能
python get_jwt_token.py

# 或使用API
curl http://localhost:8203/api/token_status \
  -H "Authorization: Bearer $(cat .jwt_token)"
```

会显示：
- 剩余有效时间（分钟）
- 剩余有效时间（秒）

## 🎓 完整使用流程

```bash
# 1. 获取JWT令牌
cd latency_tests
python get_jwt_token.py

# 2. 运行端到端测试
python test_e2e_latency.py

# 3. 当提示是否提供JWT令牌时，选择 'y'

# 4. 粘贴令牌（或按回车自动从.jwt_token读取）

# 5. 查看测试结果
ls -lt output/
```

## 📚 相关文件

- `get_jwt_token.py` - JWT令牌获取工具
- `.jwt_token` - 保存的令牌文件（自动生成）
- `.gitignore` - 已配置忽略 `.jwt_token`

## ✅ 快速检查清单

- [ ] Backend服务正在运行
- [ ] 已有注册的账号
- [ ] 知道邮箱和密码
- [ ] 网络可以访问Backend服务
- [ ] Python requests库已安装

现在你可以使用 `python get_jwt_token.py` 获取令牌了！

