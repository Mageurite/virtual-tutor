# 测试错误修复指南

## 错误原因

从错误日志可以看到两个主要问题：

### 1. LLM服务端口错误
```
ConnectionRefusedError: [Errno 111] Connection refused
URL: http://localhost:8610/chat/stream
```

**原因：** 测试脚本配置的是 `8610` 端口，但实际运行的是**优化版LLM服务**在 `8611` 端口。

### 2. Lip-sync服务未启动
```
ConnectionRefusedError: [Errno 111] Connection refused
URL: http://localhost:8615/human
```

**原因：** Lip-sync (数字人) 服务根本没有启动。

## 解决方案

### 方案1：修改测试脚本使用正确端口（推荐）

修改 `test_avatar_video_latency.py` 第24行：

```python
# 修改前：
self.llm_url = "http://localhost:8610"

# 修改后：
self.llm_url = "http://localhost:8611"  # 使用优化版LLM服务
```

### 方案2：启动所需服务

如果你想测试完整的数字人视频响应，需要启动：

**1. 启动Lip-sync服务（数字人）：**
```bash
cd lip-sync
python rtcpusher.py --avatar g  # 或者其他avatar名称
```

这会在 8615 端口启动数字人服务。

**2. 确认LLM服务运行：**
```bash
# 检查8611端口（优化版）
netstat -tuln | grep 8611

# 如果没有运行，启动：
cd llm
python ai_assistant_optimized.py
```

## 当前服务状态

运行以下命令检查：
```bash
netstat -tuln | grep -E "8610|8611|8615"
```

预期输出：
- `8611` - 优化版LLM服务 ✅ (已运行)
- `8615` - Lip-sync数字人服务 ❌ (需要启动)

## 快速修复脚本

创建修复后的测试脚本：

```bash
cd performance_comparison_tests
cp test_avatar_video_latency.py test_avatar_video_latency_fixed.py
sed -i 's/localhost:8610/localhost:8611/g' test_avatar_video_latency_fixed.py
echo "已创建修复版本: test_avatar_video_latency_fixed.py"
```

## 简化测试（仅测试LLM延迟）

如果只想测试LLM性能，使用这些脚本：

```bash
# TTS优化演示
python quick_tts_demo.py

# LLM延迟对比
python compare_latency.py

# 简单延迟测试
python test_latency_simple.py
```

这些测试**不需要**启动数字人服务！

