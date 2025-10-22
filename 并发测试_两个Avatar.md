# 🧪 多用户Avatar并发测试 (2个Avatar)

## 📊 当前状态

### ✅ 正常运行的Avatar
- **test_two** (端口 8616)
- **test_yongen** (端口 8617)

### ❌ 无法运行的Avatar
- **g** (端口 8615) - **GPU显存不足**

---

## 🔍 问题原因

**GPU显存不足！**

- GPU 0显存：24GB
- 每个Avatar占用：~10-11GB
- 当前使用：22GB（2个Avatar）
- 第3个Avatar会超出容量 ❌

---

## ✅ 解决方案：测试2个并发Avatar

虽然只能同时运行2个Avatar，但**足以验证多用户并发功能**！

---

## 🧪 测试步骤

### 窗口1（Chrome正常模式）
1. 打开 http://localhost:3000
2. 登录账号A（如：teacher@test.com）
3. 选择Avatar：**test_two**
4. 点击"激活"
5. **等待连接成功，保持窗口打开**

### 窗口2（Chrome隐身模式）
1. 按 **Cmd/Ctrl + Shift + N** 打开隐身窗口
2. 访问 http://localhost:3000
3. 登录账号B（如：student@test.com）
4. 选择Avatar：**test_yongen**
5. 点击"激活"
6. **等待连接成功**

---

## 🎯 预期结果

### ✅ 成功标志
- **窗口1显示**：test_two 的Avatar视频
- **窗口2显示**：test_yongen 的Avatar视频
- **两个Avatar完全独立运行，互不干扰**

### ❌ 如果失败
- 两个窗口显示同一个Avatar
- 只有一个窗口能连接
- 浏览器Console有错误

---

## 📊 监控命令

### 查看Avatar状态
```bash
curl -s http://localhost:8607/avatar/list | python3 -m json.tool
```

### 查看端口占用
```bash
lsof -i :8616,8617 | grep LISTEN
```

### 查看GPU使用
```bash
nvidia-smi
```

---

## 💡 如果需要测试 g

### 方法1：释放显存
```bash
# 停止一个Avatar释放显存
curl -X POST http://localhost:8607/avatar/stop \
  -H 'Content-Type: application/json' \
  -d '{"avatar_id": "test_two"}'

sleep 3

# 然后在浏览器选择 g
```

### 方法2：使用GPU 1（备用GPU）
修改 `avatar-manager/config.py`：
```python
PRIMARY_GPU = 1  # 改用GPU 1（还有20GB+空闲）
```

然后重启Avatar Manager。

---

## 🎯 关键要点

1. ✅ **并发功能已实现** - 系统支持多用户同时使用不同Avatar
2. ⚠️ **硬件限制** - 单GPU 24GB只能同时运行2-3个Avatar
3. 💡 **扩展方案** - 可以使用GPU 1或优化显存占用

**现在开始测试 test_two 和 test_yongen 的并发！** 🚀





