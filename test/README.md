# Test Suite Documentation# Virtual Tutor - 测试套件说明



Comprehensive test scripts for the Virtual Tutor System, covering backend services, LLM performance, RAG integration, avatar management, and more.## 概述 (Overview)



## Table of Contents本目录包含Virtual Tutor系统的三个主要测试套件：



- [Prerequisites](#prerequisites)1. **TTS 生成测试** (`test_tts_generation.py`) - 检查文本转语音服务

- [Quick Start](#quick-start)2. **视频生成测试** (`test_video_generation.py`) - 检查视频生成组件

- [Authentication & Setup Tests](#authentication--setup-tests)3. **LLM 回复测试** (`test_llm_response.py`) - 检查大语言模型集成

- [Backend Tests](#backend-tests)

- [LLM Tests](#llm-tests)这些测试是**预检查测试**，用于验证系统配置和依赖，而不是完整的功能测试。

- [RAG Integration Tests](#rag-integration-tests)

- [Avatar Management Tests](#avatar-management-tests)---

- [Multimedia Tests](#multimedia-tests)

- [Troubleshooting](#troubleshooting)## 测试文件说明 (Test Files Description)



---### 1. test_tts_generation.py



## Prerequisites**目的**: 检查 EdgeTTS 和 Tacotron 两个 TTS 模型的配置



### Required Services**测试项**:

- ✓ EdgeTTS 服务检查 - 验证 EdgeTTS 服务运行在端口 8604

Ensure these services are running before testing:- ✓ Tacotron 服务检查 - 验证 Tacotron 服务运行在端口 8604

- ✓ 配置文件检查 - 验证 config.json 和 model_info.json 存在

| Service | URL | Purpose |- ✓ 文件结构检查 - 验证TTS服务器目录存在

|---------|-----|---------|

| Backend | `http://localhost:8203` | Main API server |**预期结果**:

| LLM Service | `http://localhost:8611` | AI assistant |- 4/4 通过: 系统配置完整

| RAG Service | `http://localhost:8602` | Document retrieval |- 2-3/4 通过: 需要启动TTS服务

| Avatar Manager | `http://localhost:8607` | Avatar orchestration |- <2/4 通过: 需要安装依赖或检查配置



### Conda Environments**运行命令**:

```bash

Different tests require different environments:python test_tts_generation.py

```

- **bread**: Backend tests (Flask, SQLAlchemy, JWT)

- **rag**: RAG service tests---

- **avatar**: Avatar-related tests

### 2. test_video_generation.py

---

**目的**: 检查视频生成组件的配置和依赖

## Quick Start

**测试项**:

```bash- ✓ Avatar 可用性检查 - 验证 test_yongen 和 test_two avatar 存在

# 1. Generate test token (one-time setup, valid 5 hours)- ✓ 后端服务检查 - 验证后端API运行在端口 8203

conda activate bread- ✓ Avatar 服务检查 - 验证 avatar manager 和 app.py 存在

python test/generate_test_token.py- ✓ 数据库检查 - 验证数据库文件或存储目录存在

- ✓ 多媒体库检查 - 验证 librosa, soundfile, moviepy 等库

# 2. Run any test (works in any Python environment)

python test/test_concurrency.py quick       # Backend performance**预期结果**:

python test/test_rag_integration.py         # RAG workflow- 5/5 通过: 视频生成完全就绪

python test/test_manager.py                 # Avatar management- <3/5 通过: 需要安装或配置

python test/test_current.py                 # LLM performance

```**运行命令**:

```bash

---python test_video_generation.py

```

## Authentication & Setup Tests

---

### `generate_test_token.py` ⭐ 

### 3. test_llm_response.py

**Purpose**: Create test user and generate JWT token (one-time setup)

**目的**: 检查大语言模型的集成和配置

**Environment**: `bread` conda environment (required)

**测试项**:

**Usage**:- ✓ LLM 服务检查 - 验证 LLM 服务运行

```bash- ✓ 后端集成检查 - 验证 LLM 路由和配置存在

conda activate bread- ✓ 依赖检查 - 验证 ollama, transformers, torch, langchain 等库

python test/generate_test_token.py- ✓ 配置检查 - 验证 .env 或 config 文件存在

```- ✓ 模型检查 - 验证模型目录和文件存在

- ✓ 数据库检查 - 验证对话存储数据库

**What it does**:

- Creates test user: `test@example.com` / `password123`**预期结果**:

- Generates JWT token (valid 5 hours)- 6/6 通过: LLM 完全就绪

- Stores token in Redis for validation- 4-5/6 通过: 某些依赖缺失或模型未下载

- Saves to `.test_token` file- <4/6 通过: 需要LLM服务配置



**Output Example**:**运行命令**:

``````bash

======================================================================python test_llm_response.py

Generating Test Token```

======================================================================

ℹ️  Test user already exists: test@example.com---

✅ JWT token generated and stored in Redis

## 运行所有测试 (Run All Tests)

User ID: 13

Token (valid for 5 hours):```bash

eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...# 方式1: 运行综合测试脚本

python run_all_tests.py

✅ Token saved to: /workspace/.../test/.test_token

# 方式2: 逐个运行

Now you can run other tests in any Python environment:python test_tts_generation.py

   python test/test_rag_integration.pypython test_video_generation.py

======================================================================python test_llm_response.py

``````



**Note**: After running this once, other tests can run in any Python environment for 5 hours!---



---## 测试结果解释 (Interpreting Test Results)



### `get_jwt_token.py`### ✓ PASSED (通过)

- 绿色勾号表示该组件配置正确

**Purpose**: Retrieve JWT token for existing users- 相关服务/模块已正确安装

- 该组件已准备好使用

**Environment**: Any Python

### ✗ FAILED (失败)

**Usage**:- 红色叉号表示该组件配置不完整

```bash- 需要采取行动修复问题

# Interactive mode- 系统可能无法使用该功能

python test/get_jwt_token.py --interactive

### ⚠ WARNING (警告)

# Use default account- 黄色警告表示可选功能或配置

python test/get_jwt_token.py- 系统可能仍然工作，但功能受限

- 建议但不强制修复

# Specify custom account

python test/get_jwt_token.py user@example.com password123---

```

## 常见问题排查 (Troubleshooting)

**Features**:

- Login with existing credentials### TTS 服务失败

- Save token to `.jwt_token` file

- Display token validity information**问题**: EdgeTTS/Tacotron 服务检查失败

- Use saved token or login fresh

**解决方案**:

---```bash

# 1. 启动TTS服务

## Backend Testscd /workspace/murphy/capstone-project-25t3-9900-virtual-tutor-phase-2

python tts/tts.py

### `test_file_upload.py`

# 2. 验证服务是否运行

**Purpose**: Test file upload functionalitynetstat -tuln | grep 5033  # EdgeTTS

netstat -tuln | grep 8604  # Tacotron

**Environment**: `bread` (required - uses backend imports)```



**Usage**:### 后端服务失败

```bash

conda activate bread**问题**: 后端服务检查失败

python test/test_file_upload.py

```**解决方案**:

```bash

**What it tests**:# 1. 启动后端服务

1. Creates test user and JWT token automaticallycd /workspace/murphy/capstone-project-25t3-9900-virtual-tutor-phase-2/backend

2. Uploads test PDF documentpython main.py

3. Verifies file storage

4. Retrieves user files list# 2. 验证服务是否运行

netstat -tuln | grep 20000

**Success Indicators**:```

- ✅ Status Code: 200

- ✅ File saved to `uploads/` directory### 模块缺失

- ✅ User files retrieved successfully

**问题**: 某些Python模块未安装

---

**解决方案**:

### `test_concurrency.py` ⭐```bash

# 安装缺失的模块

**Purpose**: Test Backend concurrent performancepip install edge-tts

pip install opencv-python numpy scipy pillow

**Environment**: Any Pythonpip install librosa soundfile moviepy

pip install ollama transformers torch langchain

**Usage**:```

```bash

# Quick test (10 requests, 2 concurrency)---

python test/test_concurrency.py quick

## 测试配置文件 (Test Configuration)

# Interactive mode (choose scenario)

python test/test_concurrency.py这些测试会检查以下配置文件:

```

```

**Test Scenarios**:/workspace/murphy/capstone-project-25t3-9900-virtual-tutor-phase-2/

1. **Light**: 50 requests, 5 concurrency├── tts/

2. **Medium**: 100 requests, 10 concurrency (recommended)│   ├── config.json                 # TTS配置

3. **Heavy**: 200 requests, 20 concurrency│   ├── model_info.json            # 模型信息

4. **Extreme**: 500 requests, 50 concurrency│   └── edge/taco/sovits/          # TTS服务器目录

5. **Custom**: User-defined parameters├── lip-sync/

│   ├── data/avatars/

**Metrics Measured**:│   │   ├── test_yongen/config.json

- Success rate (%)│   │   └── test_two/config.json

- QPS (Queries Per Second)│   └── app.py                     # Avatar应用

- Response time: average, min, max, median, std dev├── backend/

- Throughput (successful requests/sec)│   ├── main.py                    # 后端主程序

│   ├── config.py/.env             # 配置文件

**Performance Ratings**:│   └── routes/llm.py              # LLM路由

- **Excellent**: QPS > 80 (high-performance configuration)└── avatar-manager/

- **Good**: QPS 30-80 (meets production requirements)    └── manager.py                 # Avatar管理器

- **Fair**: QPS 10-30 (might be using sync workers)```

- **Poor**: QPS < 10 (might be Flask dev server)

---

**Example Output**:

```## 注意事项 (Important Notes)

======================================================================

 Concurrent Test1. **端口要求**: 确保以下端口未被占用:

======================================================================   - 5033 (EdgeTTS)

Test URL: http://localhost:8203/api/health   - 8604 (Tacotron)

Total Requests: 100   - 20000 (Backend)

Concurrency: 10   - 其他LLM服务端口

...

======================================================================2. **Python 版本**: 建议使用 Python 3.8+

 Test Results

======================================================================3. **依赖安装**: 某些测试可能需要特定的系统库:

 Successful Requests: 100/100 (100.0%)   ```bash

 Failed Requests: 0   # Ubuntu/Debian

   sudo apt-get install python3-dev libsndfile1

  Response Time Statistics:   ```

   Average: 0.007s

   Min: 0.004s4. **GPU 支持**: 某些组件可能需要GPU:

   Max: 0.015s   - Tacotron: 推荐使用GPU

   Median: 0.007s   - LLM: 推荐使用GPU加速

   Std Dev: 0.002s   - 如果没有GPU，系统仍可运行但速度较慢



 Performance Metrics:---

   Total Time: 0.901s

   QPS (Queries Per Second): 1106.5## 扩展测试 (Extended Testing)

   Throughput: 1106.5 req/s

这些预检查测试之后，可以运行集成测试:

 Performance Evaluation:

   Rating:  Excellent (high-performance configuration)```python

   Suggestion: Outstanding performance!# 示例: 测试TTS生成

```import requests



---response = requests.post('http://127.0.0.1:20000/tts/response',

    data={

## LLM Tests        'tts_text': 'Hello world',

        'prompt_text': None,

### `test_current.py` ⭐        'prompt_wav': None

    })

**Purpose**: Test currently running LLM service performance

# 验证音频格式

**Environment**: Any Pythonassert response.status_code == 200

assert response.content[:4] == b'RIFF'  # WAV格式

**Usage**:```

```bash

# Default question---

python test/test_current.py

## 反馈和改进 (Feedback and Improvements)

# Custom question

python test/test_current.py "What is deep learning?"如果您发现任何问题或有改进建议:

```

1. 检查测试输出中的错误消息

**Features**:2. 查看相关服务的日志文件

- Auto-detects running LLM service (port 8610 or 8611)3. 验证配置文件内容

- Measures Time to First Token (TTFT)4. 确保所有依赖已正确安装

- Tracks streaming response

- Displays performance metrics---

- Shows response preview

**最后更新**: 2024年

**Metrics**:**版本**: 1.0

- **TTFT** (Time to First Token)
- **Total Time**
- **Response Speed** (chars/sec)
- **Chunk Count**

**Performance Evaluation**:
- **Excellent**: TTFT < 1 second
- **Good**: TTFT < 2 seconds
- **Acceptable**: TTFT < 3 seconds
- **Slow**: TTFT > 3 seconds

**Example Output**:
```
======================================================================
 LLM Service Performance Test
======================================================================

 Detecting running LLM services...
 Found running service: Optimized (8611)

======================================================================
 Testing: Optimized (8611)
======================================================================
Question: What is machine learning?

 Time to First Token (TTFT): 0.856s
   Received 20 chunks...
   Received 40 chunks...
 Completed!
   Total time: 3.245s
   Total chunks: 52
   Response length: 423 characters

======================================================================
 Performance Metrics
======================================================================
Time to First Token (TTFT): 0.856s
Total Time:                 3.245s
Response Speed:             130.4 chars/sec

 Performance Evaluation:
   Excellent! TTFT 0.86s < 1 second

 Response Preview:
----------------------------------------------------------------------
Machine learning is a subset of artificial intelligence that enables 
systems to learn and improve from experience without being explicitly 
programmed...
----------------------------------------------------------------------
```

---

### `test_llm_latency.py`

**Purpose**: Test LLM API latency and performance

**Environment**: Any Python

**Usage**:
```bash
# Default question
python test/test_llm_latency.py

# Custom question
python test/test_llm_latency.py "Explain neural networks"
```

**What it tests**:
- LLM service on port 8611
- Streaming response handling
- Time to First Token (TTFT)
- Total response time
- Response quality and preview

---

### `test_llm_response.py`

**Purpose**: Test LLM response generation

**Environment**: Any Python

**Usage**:
```bash
python test/test_llm_response.py
```

---

## RAG Integration Tests

### `test_rag_integration.py` ⭐

**Purpose**: Test complete RAG (Retrieval-Augmented Generation) workflow

**Environment**: Any Python (after token generation)

**Prerequisites**:
```bash
# First time: Generate token in bread environment
conda activate bread
python test/generate_test_token.py

# Then run test in any environment
python test/test_rag_integration.py
```

**Complete Workflow**:
1. ✅ Load saved authentication token
2. ✅ Upload machine learning tutorial document
3. ✅ Verify RAG indexing (`rag_indexed: true`)
4. ✅ Ask question about uploaded content
5. ✅ Verify LLM response uses RAG context
6. ✅ Test direct RAG retrieval API

**Test Document Content**:
- Machine Learning fundamentals
- Three types: Supervised, Unsupervised, Reinforcement Learning
- Key concepts: Training data, Features, Labels, Models

**Success Indicators**:
- File upload: HTTP 200
- RAG indexing: `rag_indexed: true`
- Chat response: Contains relevant context from document
- RAG retrieval: Returns matching documents

**Example Output**:
```
======================================================================
Testing RAG Integration with File Upload and Chat
======================================================================

[1] Loading authentication token...
✅ Token loaded from file
   User ID: 13
   Token: eyJhbGciOiJIUzI1NiIsInR5cCI6Ik...

[2] Creating test PDF content...

[3] Uploading file to backend...
Status Code: 200
Response: {
  "file_path": "uploads/13/20251123_100250_ml_tutorial.txt",
  "msg": "File uploaded successfully",
  "rag_indexed": true,
  "session_id": 104
}
✅ File uploaded successfully!
✅ Document indexed in RAG!

[4] Waiting for RAG indexing...

[5] Asking question about uploaded content...
Question: What are the three types of machine learning?
Streaming response:
----------------------------------------------------------------------
The three primary types of machine learning are:

1. **Supervised Learning**: This involves training a model using 
   labeled data...
2. **Unsupervised Learning**: Here, the model is trained using 
   unlabeled data...
3. **Reinforcement Learning**: In this type, an agent learns to make 
   decisions by interacting with an environment...
----------------------------------------------------------------------

[6] Testing direct RAG retrieval...
✅ RAG returned 3 results:

  1. Machine Learning Tutorial What is Machine Learning? ...
  2. Machine Learning Tutorial What is Machine Learning? ...
  3. Machine Learning Tutorial What is Machine Learning? ...

======================================================================
Test completed!
======================================================================

📊 Summary:
  - File upload: ✅
  - RAG indexing: ✅
  - Chat response: ✅
  - Response contains context: ✅
```

---

## Avatar Management Tests

### `test_manager.py` ⭐

**Purpose**: Test Avatar Manager functionality

**Environment**: Any Python

**Usage**:
```bash
# Basic test (auto-detects available avatars)
python test/test_manager.py

# Concurrent test (test multiple avatars)
python test/test_manager.py concurrent

# Individual operations
python test/test_manager.py health          # Health check
python test/test_manager.py list            # List running avatars
python test/test_manager.py status          # System status
python test/test_manager.py start <id>      # Start specific avatar
python test/test_manager.py stop <id>       # Stop specific avatar
```

**Key Features**:
- **Auto-discovery**: Scans `lip-sync/data/avatars/` for available avatars
- **Lifecycle testing**: Start, monitor, and stop avatars
- **GPU monitoring**: Displays GPU status and memory usage
- **Concurrent handling**: Test multiple avatars simultaneously

**What it tests**:
1. API health check
2. Avatar startup (PID, Port, GPU assignment, WebRTC URL)
3. List running avatars
4. System status (GPU memory, distribution)
5. Avatar shutdown
6. Concurrent avatar management

**Success Indicators**:
- ✅ Avatar started with valid PID and port
- ✅ GPU assigned correctly
- ✅ WebRTC URL generated
- ✅ System status shows accurate metrics

**Example Output**:
```
======================================================================
 Avatar Manager Basic Function Test
======================================================================

======================================================================
Test 1: API Health Check
======================================================================
 API healthy: avatar-manager v1.0

 Found 3 available avatar(s):
   - avatar_001
   - avatar_002
   - avatar_003

======================================================================
Test 2: Start Avatar (avatar_001)
======================================================================

Starting Avatar: avatar_001
 Started successfully:
   PID: 12345
   Port: 8701
   GPU: 0
   WebRTC: http://localhost:8701/webrtc

======================================================================
Currently Running Avatars:
======================================================================
  • avatar_001
    - Port: 8701
    - GPU: 0
    - Uptime: 5s

======================================================================
System Status:
======================================================================

Avatar Manager:
  Running: 1/10
  Available: 9
  GPU Distribution: {'0': 1, '1': 0}

GPU Status:
  GPU 0: NVIDIA GeForce RTX 3090
    Memory: 2.1GB / 24.0GB (8.8%)
    Temperature: 45°C

======================================================================
Test 3: Stop Avatar
======================================================================

Stopping Avatar: avatar_001
 Stopped successfully

======================================================================
 Basic Test Completed
======================================================================
```

---

## Multimedia Tests

### `test_tts_generation.py`

**Purpose**: Test Text-to-Speech generation

**Environment**: Depends on TTS service setup

**Usage**:
```bash
python test/test_tts_generation.py
```

**What it tests**:
- TTS service availability
- Audio generation from text
- Audio quality and format

---

### `test_video_generation.py`

**Purpose**: Test video generation with avatar

**Environment**: Depends on avatar setup

**Usage**:
```bash
python test/test_video_generation.py
```

**What it tests**:
- Video generation pipeline
- Avatar animation synchronization
- Output video quality

---

## Running Tests

### Complete Test Suite

```bash
# 1. One-time setup (generate token)
conda activate bread
python test/generate_test_token.py

# 2. Backend tests (require bread environment)
conda activate bread
python test/test_file_upload.py

# 3. Performance tests (any environment)
python test/test_concurrency.py quick
python test/test_current.py

# 4. Integration tests (any environment)
python test/test_rag_integration.py

# 5. Avatar tests (any environment)
python test/test_manager.py
```

### Quick Test Run

```bash
# Generate token once
conda activate bread
python test/generate_test_token.py

# Run multiple tests (all in standard Python)
python test/test_concurrency.py quick  &&  \
python test/test_rag_integration.py    &&  \
python test/test_manager.py            &&  \
python test/test_current.py
```

---

## Troubleshooting

### Error: "No module named 'flask'"

**Problem**: Running test that requires backend imports in wrong environment

**Solution**:
```bash
# Option 1: Use bread environment
conda activate bread
python test/generate_test_token.py

# Option 2: For API-only tests, generate token first
conda activate bread
python test/generate_test_token.py
# Now can run in any environment
python test/test_rag_integration.py
```

---

### Error: "Cannot proceed without token"

**Problem**: JWT token not generated or expired (5-hour validity)

**Solution**:
```bash
conda activate bread
python test/generate_test_token.py
```

---

### Error: "Service unavailable" / Connection Errors

**Problem**: Required service not running

**Check services**:
```bash
curl http://localhost:8203/api/health    # Backend
curl http://localhost:8611/health        # LLM
curl http://localhost:8602/health        # RAG
curl http://localhost:8607/health        # Avatar Manager
```

**Start services**:
```bash
# Start all services
./scripts/start_all.sh

# Or start individually
cd backend && python run.py
cd llm && python api_interface_optimized.py
cd rag && python app.py
cd avatar-manager && python api.py
```

---

### Error: "No available avatars found"

**Problem**: Avatar Manager test cannot find avatars

**Solution**:
```bash
# Check avatar directory
ls -la lip-sync/data/avatars/

# Ensure avatars exist with config.json files
```

---

### Error: Token Expired

**Problem**: JWT token validity expired (after 5 hours)

**Solution**:
```bash
conda activate bread
python test/generate_test_token.py
```

---

### Test Hangs or Timeout

**Problem**: Service not responding or slow

**Solutions**:
1. Check service logs for errors
2. Verify service is running on correct port
3. Increase timeout in test script if needed
4. Restart services

---

## Test Files Summary

| File | Purpose | Environment | Auth Required |
|------|---------|-------------|---------------|
| `generate_test_token.py` ⭐ | Generate JWT token | bread | No |
| `get_jwt_token.py` | Retrieve JWT token | Any | No |
| `test_file_upload.py` | File upload test | bread | Self-generates |
| `test_concurrency.py` ⭐ | Backend performance | Any | No |
| `test_current.py` ⭐ | LLM service test | Any | No |
| `test_llm_latency.py` | LLM performance | Any | No |
| `test_llm_response.py` | LLM response test | Any | No |
| `test_rag_integration.py` ⭐ | RAG workflow | Any | Yes (from file) |
| `test_manager.py` ⭐ | Avatar management | Any | No |
| `test_tts_generation.py` | TTS generation | Depends | Varies |
| `test_video_generation.py` | Video generation | Depends | Varies |

⭐ = Recommended/Frequently used

---

## Notes

### Token Management
- Test tokens are valid for **5 hours**
- Tokens stored in Redis with TTL
- Saved to `.test_token` file for reuse
- Multiple tests can share the same token

### Test User
- **Email**: `test@example.com`
- **Password**: `password123`
- **Role**: `student`
- Auto-created by token generation script

### Test Independence
Tests are designed to be independent and can run in any order. However:
- `test_rag_integration.py` requires token generation first
- Avatar tests require avatars to be present in `lip-sync/data/avatars/`
- Performance tests require services to be running

---

**Last Updated**: November 23, 2025  
**Version**: 2.0
