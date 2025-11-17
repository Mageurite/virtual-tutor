# 测试输出目录

此目录用于存储延迟测试的结果输出。

## 文件类型

### 端到端测试结果
- `e2e_latency_*.json` - JSON格式的端到端测试结果
- `e2e_latency_*.txt` - 文本格式的端到端测试结果

### 服务延迟测试结果
- `service_latency_*.json` - JSON格式的服务延迟测试结果
- `service_latency_*.txt` - 文本格式的服务延迟测试结果

### 快速测试结果
- `quick_test_*.json` - 快速测试结果

### 批量测试结果
- `batch_test_*.json` - 批量测试结果
- `batch_test_*.txt` - 批量测试文本报告

## 示例文件

- `example_e2e_latency.txt` - 端到端测试输出示例
- `example_service_latency.txt` - 服务延迟测试输出示例

## 文件命名规则

所有文件使用时间戳命名：`{type}_{YYYYMMDD_HHMMSS}.{ext}`

例如：
- `e2e_latency_20241021_103045.json`
- `service_latency_20241021_103522.txt`

## 注意事项

1. 此目录下的测试结果文件（除示例文件外）会被 `.gitignore` 忽略
2. 建议定期清理旧的测试结果文件
3. 重要的测试结果应及时备份到其他位置

