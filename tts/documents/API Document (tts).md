# TTS服务系统 - 后端API文档

## 概述

TTS（Text-to-Speech）系统的后端接口，包括模型管理、服务启动、音频生成等功能，供调用方使用。

---

## 1. 启动TTS模型服务

### 1.1 启动服务
- **接口**: `POST /tts/start`
- **描述**: 启动指定TTS模型服务。若已有服务运行，将自动关闭旧服务后再启动新服务。
- **请求类型**: `application/x-www-form-urlencoded`
- **请求参数**:
  ```text
  model_name: 模型名称（必须）
  port: 启动端口号（可选，默认5033）
  use_gpu: 是否启用GPU（可选，默认true）
  ```
- **响应**:
  ```json
  {
    "status": "success",
    "message": "TTS server 'edgeTTS' started successfully.",
    "port": 5033,
    "model_name": "edgeTTS",
    "use_gpu": true,
    "timbre": "en-US-GuyNeural"
  }
  ```
- **状态码**:
  - `200`: 启动成功
  - `400`: 参数错误 / 模型不存在 / 端口占用
  - `500`: 启动失败 / 配置加载失败

---

## 2. 生成语音响应

### 2.1 请求语音生成
- **接口**: `POST /tts/response`
- **描述**: 使用运行中的TTS服务，将输入文本生成音频（WAV格式）。
- **请求类型**: `multipart/form-data`
- **请求参数**:
  ```
  tts_text: 要转换为语音的文本（必须）
  prompt_text: 提示文本（可选，根据模型使用）
  prompt_wav: 提示音频文件（可选）
  ```
- **响应**:
  - 返回类型: `audio/wav` 音频数据流
- **状态码**:
  - `200`: 成功返回音频
  - `400`: 参数缺失或错误
  - `500`: 服务内部错误
  - `503`: 当前没有TTS服务在运行

---

## 3. 查询TTS模型列表

### 3.1 获取全部可用模型
- **接口**: `GET /tts/models`
- **描述**: 获取系统中可用的TTS模型列表及其元信息。
- **响应**:
  ```json
  {
    "edgeTTS": {
      "full_name": "Edge TTS 模型",
      "status": "active",
      "env_path": "/path/to/env",
      "server_path": "/path/to/server.py",
      "license": "MIT",
      "timbres": ["en-US-GuyNeural", "en-US-JennyNeural"],
      "cur_timbre": "en-US-GuyNeural"
    }
  }
  ```
- **状态码**:
  - `200`: 成功
  - `500`: 模型信息读取失败

---

## 4. 选择模型音色（Timbre）

### 4.1 设置或查询模型的当前音色
- **接口**: `POST /tts/choose_timbre`
- **描述**: 设定指定模型的当前音色，或获取其支持的音色列表。
- **请求类型**: `application/x-www-form-urlencoded`
- **请求参数**:
  
  ```
  model_name: 模型名称（必须）
  timbre: 音色（可选，不提供则使用默认第一个）
  ```
- **响应**:
  ```json
  {
    "model_name": "edgeTTS",
    "timbres": ["en-US-GuyNeural", "en-US-JennyNeural"],
    "cur_timbre": "en-US-GuyNeural"
  }
  ```
- **状态码**:
  - `200`: 成功
  - `400`: 模型或音色不存在
  - `500`: 模型信息读取失败

---

## 5. 错误响应格式

```json
{
  "detail": "错误描述"
}
```

### 常见错误码说明：
- `400`: 请求参数错误
- `404`: 模型/音色不存在
- `500`: 内部服务器错误
- `503`: 无TTS服务运行
