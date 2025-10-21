# 延迟测试工具

本目录包含用于测试Virtual Tutor系统各种延迟指标的工具。

## 📁 文件结构

```
latency_tests/
├── test_e2e_latency.py      # 端到端延迟测试
├── test_service_latency.py  # 服务延迟测试
├── output/                   # 测试结果输出目录
│   ├── e2e_latency_*.json   # JSON格式结果
│   ├── e2e_latency_*.txt    # 文本格式结果
│   ├── service_latency_*.json
│   └── service_latency_*.txt
└── README.md                 # 本文件
```

## 🎯 测试工具说明

### 1. 端到端延迟测试 (`test_e2e_latency.py`)

测试从前端输入到前端收到完整响应的全流程延迟。

**测试指标：**
- **First Token延迟（TTFT）**: 从发送请求到收到第一个响应token的时间
- **总响应时间**: 从发送请求到收到完整响应的时间
- **生成速度**: 响应生成的速度（字符/秒）
- **网络延迟**: 请求发送的网络延迟
- **处理延迟**: 后端和LLM的处理时间

**使用方法：**
```bash
cd latency_tests
python test_e2e_latency.py
```

**功能：**
1. 测试LLM流式响应的First Token延迟
2. 测试Backend Chat API的完整端到端延迟（需要JWT令牌）
3. 自动保存结果到`output/`目录

### 2. 服务延迟测试 (`test_service_latency.py`)

测试系统中各个微服务的独立延迟性能。

### 3. 数字人视频响应延迟测试 (`test_avatar_video_latency.py`)

测试从发送问题到数字人语音和唇动回复的完整视频响应延迟。

**测试的服务：**
- Backend API (端口 8203)
- LLM服务 (端口 8610)
- Lip-sync服务 (端口 8615)
- TTS Edge服务 (端口 7860)
- RAG服务 (端口 8899)

**测试指标：**
- 服务健康状态
- 平均/最小/最大响应延迟
- LLM First Token延迟
- TTS处理延迟
- 完整管道延迟估算

**使用方法：**
```bash
cd latency_tests
python test_service_latency.py
```

**测试的服务：**
- Backend API
- LLM服务  
- Lip-sync服务
- TTS服务
- RAG服务

**测试指标：**
- 服务健康状态
- 平均/最小/最大响应延迟
- 完整管道延迟估算

### 3. 数字人视频响应延迟测试 (`test_avatar_video_latency.py`)

**⭐ 重点推荐** - 测试用户真实感受到的数字人视频响应延迟。

**测试指标：**
- **LLM First Token延迟**: 从问题到第一个文字响应
- **TTS处理延迟**: 文本转语音的时间
- **Lip-sync延迟**: 生成唇动视频的时间
- **WebRTC传输延迟**: 视频流传输时间
- **总用户延迟**: 从发问到看到数字人说话

**完整流程：**
```
用户发问 → LLM → TTS → Lip-sync → WebRTC → 用户看到视频
```

**使用方法：**
```bash
cd latency_tests
python test_avatar_video_latency.py
```

**功能：**
1. Echo模式测试（TTS + Lip-sync）
2. 完整管道延迟测试（包含LLM）
3. 用户实际延迟估算
4. 详细的延迟分解和优化建议

**更多信息：** 查看 [视频延迟测试说明.md](视频延迟测试说明.md)

## 📊 输出结果

所有测试结果会保存在 `output/` 目录下，包含两种格式：

### JSON格式
- 结构化数据，便于程序处理和分析
- 包含完整的测试结果和时间戳
- 文件名格式：`*_latency_YYYYMMDD_HHMMSS.json`

### TXT格式
- 易读的文本报告
- 包含格式化的测试结果和统计信息
- 文件名格式：`*_latency_YYYYMMDD_HHMMSS.txt`

### 示例输出（TXT格式）

```
======================================================================
端到端延迟测试报告
======================================================================

测试时间: 2024-01-15T10:30:45.123456
测试消息: What is machine learning?

----------------------------------------------------------------------
LLM流式响应延迟测试
----------------------------------------------------------------------
✅ First Token延迟: 245.67 ms
✅ TTFT (Time To First Token): 243.12 ms
✅ 总响应时间: 1234.56 ms
✅ 生成时间: 989.44 ms
✅ 生成速度: 156.78 字符/秒
   总字符数: 155
   Chunk数量: 12

响应内容:
Machine learning is a subset of artificial intelligence...
```

## 🚀 快速开始

### 前置条件

确保以下服务正在运行：
- Backend服务 (http://localhost:8203)
- LLM服务 (http://localhost:8610)
- Lip-sync服务 (http://localhost:8615) [可选]
- TTS服务 (http://localhost:7860) [可选]

### 基本使用

1. **测试LLM延迟（无需认证）：**
```bash
python test_e2e_latency.py
# 选择测试问题，不提供JWT令牌
```

2. **测试完整端到端流程（需要认证）：**
```bash
python test_e2e_latency.py
# 选择测试问题，提供有效的JWT令牌
```

3. **测试所有服务：**
```bash
python test_service_latency.py
# 选择测试消息
```

4. **测试数字人视频响应（推荐）：**
```bash
python test_avatar_video_latency.py
# 测试完整的视频响应延迟
```

### 获取JWT令牌

如需测试完整的Backend API流程，需要先登录获取JWT令牌：

```bash
# 方法1: 通过前端登录后，从浏览器开发者工具获取
# 方法2: 直接调用登录API
curl -X POST http://localhost:8203/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"your-email@example.com","password":"your-password"}'
```

## 📈 性能基准

以下是典型的性能指标参考：

| 指标 | 良好 | 可接受 | 需优化 |
|------|------|--------|--------|
| First Token延迟 | < 500ms | 500-1000ms | > 1000ms |
| 总响应时间 | < 2s | 2-5s | > 5s |
| 生成速度 | > 100 字符/s | 50-100 字符/s | < 50 字符/s |
| 服务健康检查 | < 100ms | 100-300ms | > 300ms |

## 🔧 高级用法

### 自定义测试

你可以直接在Python代码中使用测试类：

```python
from test_e2e_latency import E2ELatencyTester

# 创建测试器
tester = E2ELatencyTester(
    backend_url="http://localhost:8203",
    output_dir="my_output"
)

# 运行测试
results = tester.run_comprehensive_test(
    test_message="Your custom test message",
    auth_token="your-jwt-token"
)

# 访问结果
if results['tests']['llm_streaming']['success']:
    ttft = results['tests']['llm_streaming']['first_token_latency']
    print(f"TTFT: {ttft*1000:.2f} ms")
```

### 批量测试

创建一个脚本批量运行多个测试：

```python
test_messages = [
    "Short question",
    "Medium length question about AI and ML",
    "Very long question with detailed context..."
]

for msg in test_messages:
    results = tester.run_comprehensive_test(msg)
    # 分析结果...
```

## 📝 注意事项

1. **服务依赖**: 测试前确保相关服务已启动
2. **网络环境**: 延迟测试结果受网络环境影响
3. **系统负载**: 系统负载会影响测试结果的稳定性
4. **认证令牌**: Backend API测试需要有效的JWT令牌
5. **输出目录**: 测试结果会自动保存，注意定期清理旧文件

## 🐛 故障排查

### 常见问题

**Q: 测试失败，提示"Connection refused"**
- A: 检查对应服务是否已启动，端口是否正确

**Q: First Token延迟异常高**
- A: 可能是首次请求需要加载模型，建议多次测试取平均值

**Q: Backend API测试失败**
- A: 确认JWT令牌是否有效，可以先测试登录接口

**Q: TTS测试提示需要音频文件**
- A: 完整的TTS inference测试需要提供prompt_wav文件，当前只测试健康检查

## 📚 相关文档

- [系统架构文档](../doc/Technical%20Documentation.pdf)
- [API文档](../doc/API%20Document.pdf)
- [测试报告](../doc/Testing%20Reports.pdf)

## 🤝 贡献

如有改进建议或发现问题，请提交Issue或Pull Request。

