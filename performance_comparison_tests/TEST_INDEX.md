# Test Index - Quick Reference

## Quick Start

### 最快速的演示
```bash
python quick_tts_demo.py
```
**说明：** TTS优化效果演示，展示延迟降低95%的效果

### 完整性能对比
```bash
python compare_latency.py
```
**说明：** LLM服务完整对比测试

## Test Categories

### 1. TTS Tests (文本转语音测试)

| 文件 | 说明 | 优化点 |
|------|------|--------|
| `quick_tts_demo.py` | TTS异步优化演示 | 异步流式处理，首字节延迟↓95% |

### 2. LLM Tests (大语言模型测试)

| 文件 | 说明 | 优化点 |
|------|------|--------|
| `compare_latency.py` | LLM延迟完整对比 | 异步处理、数据库连接池 |
| `test_latency_optimization.py` | LLM优化测试脚本 | 性能差异分析 |
| `quick_test.py` | LLM快速测试 | 基础功能验证 |

### 3. Concurrency Tests (并发测试)

| 文件 | 说明 | 测试场景 |
|------|------|----------|
| `test_concurrent_chat.py` | 聊天并发测试 | 多用户同时聊天 |
| `test_real_user_concurrency.py` | 真实用户并发 | 模拟真实用户行为 |
| `backend_test_concurrency.py` | 后端并发测试 | 后端服务压力测试 |
| `avatar_demo_concurrent.py` | Avatar并发演示 | 多Avatar实例管理 |

### 4. E2E Latency Tests (端到端延迟测试)

| 文件 | 说明 | 测量内容 |
|------|------|----------|
| `test_e2e_latency.py` | 端到端延迟 | 完整链路延迟 |
| `test_service_latency.py` | 服务延迟 | 各服务组件延迟 |
| `test_avatar_video_latency.py` | Avatar视频延迟 | 视频生成时间 |
| `test_real_video_latency.py` | 真实视频延迟 | 用户感知延迟 |
| `test_latency_simple.py` | 简单延迟测试 | 基础延迟测量 |

### 5. Batch & Automation (批量和自动化)

| 文件 | 说明 | 用途 |
|------|------|------|
| `batch_test.py` | 批量测试脚本 | 自动化测试执行 |
| `run_quick_test.py` | 快速测试运行器 | 健康检查 |

### 6. Utilities (工具)

| 文件 | 说明 | 功能 |
|------|------|------|
| `get_jwt_token.py` | JWT令牌工具 | 获取测试用token |

## Performance Improvements Summary

### TTS Optimization
- **技术:** 异步流式处理
- **效果:** 首字节延迟降低 95.8%
- **实现:** `lip-sync/ttsreal.py` EdgeTTS类

### LLM Optimization
- **技术:** 异步处理、连接池、缓存
- **效果:** 响应时间降低 40-60%
- **实现:** `llm/ai_assistant_optimized.py`

### Concurrency Support
- **技术:** Avatar Manager端口管理
- **效果:** 支持多用户并发使用
- **实现:** `avatar-manager/manager.py`

## Test Results

测试结果存储在 `output/` 目录下。

## Notes

- 所有测试默认使用优化版本
- 原始版本已保留用于对比
- 测试安全，不会破坏系统

