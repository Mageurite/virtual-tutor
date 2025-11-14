# Virtual Tutor - 测试套件说明

## 概述 (Overview)

本目录包含Virtual Tutor系统的三个主要测试套件：

1. **TTS 生成测试** (`test_tts_generation.py`) - 检查文本转语音服务
2. **视频生成测试** (`test_video_generation.py`) - 检查视频生成组件
3. **LLM 回复测试** (`test_llm_response.py`) - 检查大语言模型集成

这些测试是**预检查测试**，用于验证系统配置和依赖，而不是完整的功能测试。

---

## 测试文件说明 (Test Files Description)

### 1. test_tts_generation.py

**目的**: 检查 EdgeTTS 和 Tacotron 两个 TTS 模型的配置

**测试项**:
- ✓ EdgeTTS 服务检查 - 验证 EdgeTTS 服务运行在端口 8604
- ✓ Tacotron 服务检查 - 验证 Tacotron 服务运行在端口 8604
- ✓ 配置文件检查 - 验证 config.json 和 model_info.json 存在
- ✓ 文件结构检查 - 验证TTS服务器目录存在

**预期结果**:
- 4/4 通过: 系统配置完整
- 2-3/4 通过: 需要启动TTS服务
- <2/4 通过: 需要安装依赖或检查配置

**运行命令**:
```bash
python test_tts_generation.py
```

---

### 2. test_video_generation.py

**目的**: 检查视频生成组件的配置和依赖

**测试项**:
- ✓ Avatar 可用性检查 - 验证 test_yongen 和 test_two avatar 存在
- ✓ 后端服务检查 - 验证后端API运行在端口 8203
- ✓ Avatar 服务检查 - 验证 avatar manager 和 app.py 存在
- ✓ 数据库检查 - 验证数据库文件或存储目录存在
- ✓ 多媒体库检查 - 验证 librosa, soundfile, moviepy 等库

**预期结果**:
- 5/5 通过: 视频生成完全就绪
- <3/5 通过: 需要安装或配置

**运行命令**:
```bash
python test_video_generation.py
```

---

### 3. test_llm_response.py

**目的**: 检查大语言模型的集成和配置

**测试项**:
- ✓ LLM 服务检查 - 验证 LLM 服务运行
- ✓ 后端集成检查 - 验证 LLM 路由和配置存在
- ✓ 依赖检查 - 验证 ollama, transformers, torch, langchain 等库
- ✓ 配置检查 - 验证 .env 或 config 文件存在
- ✓ 模型检查 - 验证模型目录和文件存在
- ✓ 数据库检查 - 验证对话存储数据库

**预期结果**:
- 6/6 通过: LLM 完全就绪
- 4-5/6 通过: 某些依赖缺失或模型未下载
- <4/6 通过: 需要LLM服务配置

**运行命令**:
```bash
python test_llm_response.py
```

---

## 运行所有测试 (Run All Tests)

```bash
# 方式1: 运行综合测试脚本
python run_all_tests.py

# 方式2: 逐个运行
python test_tts_generation.py
python test_video_generation.py
python test_llm_response.py
```

---

## 测试结果解释 (Interpreting Test Results)

### ✓ PASSED (通过)
- 绿色勾号表示该组件配置正确
- 相关服务/模块已正确安装
- 该组件已准备好使用

### ✗ FAILED (失败)
- 红色叉号表示该组件配置不完整
- 需要采取行动修复问题
- 系统可能无法使用该功能

### ⚠ WARNING (警告)
- 黄色警告表示可选功能或配置
- 系统可能仍然工作，但功能受限
- 建议但不强制修复

---

## 常见问题排查 (Troubleshooting)

### TTS 服务失败

**问题**: EdgeTTS/Tacotron 服务检查失败

**解决方案**:
```bash
# 1. 启动TTS服务
cd /workspace/murphy/capstone-project-25t3-9900-virtual-tutor-phase-2
python tts/tts.py

# 2. 验证服务是否运行
netstat -tuln | grep 5033  # EdgeTTS
netstat -tuln | grep 8604  # Tacotron
```

### 后端服务失败

**问题**: 后端服务检查失败

**解决方案**:
```bash
# 1. 启动后端服务
cd /workspace/murphy/capstone-project-25t3-9900-virtual-tutor-phase-2/backend
python main.py

# 2. 验证服务是否运行
netstat -tuln | grep 20000
```

### 模块缺失

**问题**: 某些Python模块未安装

**解决方案**:
```bash
# 安装缺失的模块
pip install edge-tts
pip install opencv-python numpy scipy pillow
pip install librosa soundfile moviepy
pip install ollama transformers torch langchain
```

---

## 测试配置文件 (Test Configuration)

这些测试会检查以下配置文件:

```
/workspace/murphy/capstone-project-25t3-9900-virtual-tutor-phase-2/
├── tts/
│   ├── config.json                 # TTS配置
│   ├── model_info.json            # 模型信息
│   └── edge/taco/sovits/          # TTS服务器目录
├── lip-sync/
│   ├── data/avatars/
│   │   ├── test_yongen/config.json
│   │   └── test_two/config.json
│   └── app.py                     # Avatar应用
├── backend/
│   ├── main.py                    # 后端主程序
│   ├── config.py/.env             # 配置文件
│   └── routes/llm.py              # LLM路由
└── avatar-manager/
    └── manager.py                 # Avatar管理器
```

---

## 注意事项 (Important Notes)

1. **端口要求**: 确保以下端口未被占用:
   - 5033 (EdgeTTS)
   - 8604 (Tacotron)
   - 20000 (Backend)
   - 其他LLM服务端口

2. **Python 版本**: 建议使用 Python 3.8+

3. **依赖安装**: 某些测试可能需要特定的系统库:
   ```bash
   # Ubuntu/Debian
   sudo apt-get install python3-dev libsndfile1
   ```

4. **GPU 支持**: 某些组件可能需要GPU:
   - Tacotron: 推荐使用GPU
   - LLM: 推荐使用GPU加速
   - 如果没有GPU，系统仍可运行但速度较慢

---

## 扩展测试 (Extended Testing)

这些预检查测试之后，可以运行集成测试:

```python
# 示例: 测试TTS生成
import requests

response = requests.post('http://127.0.0.1:20000/tts/response',
    data={
        'tts_text': 'Hello world',
        'prompt_text': None,
        'prompt_wav': None
    })

# 验证音频格式
assert response.status_code == 200
assert response.content[:4] == b'RIFF'  # WAV格式
```

---

## 反馈和改进 (Feedback and Improvements)

如果您发现任何问题或有改进建议:

1. 检查测试输出中的错误消息
2. 查看相关服务的日志文件
3. 验证配置文件内容
4. 确保所有依赖已正确安装

---

**最后更新**: 2024年
**版本**: 1.0
