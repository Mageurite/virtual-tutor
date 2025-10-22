# 🎯 自动清理Avatar功能 - 测试指南

## ✅ 新功能说明

### 自动清理旧Avatar实例

当用户切换Avatar时，系统会**自动停止**旧的Avatar实例，然后启动新的。

#### 工作流程
```
用户状态: Avatar A (8615端口)
          ↓
用户选择: Avatar B
          ↓
系统操作: 
  1. 检测到用户已有Avatar A运行
  2. 🛑 停止Avatar A (释放8615端口和GPU显存)
  3. 🚀 启动Avatar B (分配8616端口)
  4. ✅ 更新用户端口映射
```

---

## 🎯 优点

### 1. 避免GPU显存浪费 ✅
- 每个用户同时只运行1个Avatar
- 切换后自动释放旧Avatar的显存

### 2. 防止端口冲突 ✅
- 旧Avatar停止后端口立即释放
- 新Avatar可以顺利启动

### 3. 支持真正的并发 ✅
- 不同用户可以同时使用不同的Avatar
- 每个用户独立管理自己的Avatar实例

---

## 🧪 测试场景

### 场景1：单用户切换Avatar

**步骤**：
1. 登录用户A
2. 选择并激活 **test_two**
3. 返回Avatar列表
4. 选择并激活 **test_yongen**

**预期结果**：
- ✅ test_two 自动停止（GPU显存释放）
- ✅ test_yongen 成功启动
- ✅ 只有1个Avatar在运行

**验证命令**：
```bash
# 查看运行的Avatar数量
curl -s http://localhost:8607/avatar/list | python3 -m json.tool

# 查看GPU显存（应该只有1个Avatar的显存占用）
nvidia-smi
```

---

### 场景2：多用户并发使用不同Avatar

**步骤**：

#### 窗口1（用户A）
1. Chrome正常模式
2. 登录 teacher@test.com
3. 选择并激活 **test_two**
4. **保持连接，不关闭**

#### 窗口2（用户B）
1. Chrome隐身模式 (Cmd+Shift+N)
2. 登录 student@test.com
3. 选择并激活 **test_yongen**

**预期结果**：
- ✅ 窗口1显示 test_two 的视频
- ✅ 窗口2显示 test_yongen 的视频
- ✅ 两个Avatar完全独立运行
- ✅ 共有2个Avatar实例在运行

**验证命令**：
```bash
# 应该看到2个running: true的Avatar
curl -s http://localhost:8607/avatar/list | python3 -m json.tool
```

---

### 场景3：多用户选择同一Avatar（共享实例）

**步骤**：

#### 窗口1（用户A）
1. 登录并选择 **test_two**

#### 窗口2（用户B）
1. 登录并选择 **test_two**（相同Avatar）

**预期结果**：
- ✅ 两个用户共享同一个test_two实例
- ✅ 只启动1个Avatar进程（节省资源）
- ✅ 两个窗口都显示test_two的视频

**说明**：
- Avatar Manager不会为相同的Avatar启动多个实例
- 多个用户可以共享同一个Avatar实例
- 但**不同Avatar会是独立的实例**

---

### 场景4：用户切换Avatar（自动清理）

**步骤**：
1. 用户A选择 **test_two** 并激活
2. 查看Avatar列表，应该有test_two运行
3. 用户A选择 **test_yongen** 并激活
4. 再次查看Avatar列表

**预期结果**：
- ✅ 第3步时：test_two被自动停止
- ✅ test_yongen成功启动
- ✅ 最终只有test_yongen在运行

**验证命令**：
```bash
# 步骤2后
curl -s http://localhost:8607/avatar/list | python3 -m json.tool
# 应该看到: test_two running: true

# 步骤4后
curl -s http://localhost:8607/avatar/list | python3 -m json.tool
# 应该看到: test_yongen running: true, test_two不存在或stopped
```

---

## 📊 监控命令

### 实时查看Avatar状态
```bash
watch -n 2 'curl -s http://localhost:8607/avatar/list | python3 -m json.tool'
```

### 查看GPU使用情况
```bash
watch -n 2 nvidia-smi
```

### 查看端口占用
```bash
lsof -i :8615,8616,8617 | grep LISTEN
```

### 查看Avatar Manager日志
```bash
tail -f logs/avatar_manager.log | grep -E "停止|启动|User"
```

---

## 🔍 调试信息

Backend日志现在会显示详细的切换信息：

```bash
tail -f logs/backend.log
```

应该看到类似：
```
🔄 User 1 switching from test_two to test_yongen, stopping old avatar...
✅ Stopped old avatar test_two for user 1
✅ User 1 → Avatar test_yongen on port 8617
```

---

## 🎯 关键要点

### 用户级别的隔离
- ✅ 每个用户独立管理自己的Avatar
- ✅ 用户A切换Avatar不影响用户B
- ✅ 多用户真正并发

### 资源自动管理
- ✅ 切换Avatar时自动清理
- ✅ GPU显存自动释放
- ✅ 端口自动回收

### 智能共享
- ✅ 相同Avatar多用户共享（节省资源）
- ✅ 不同Avatar独立实例（保证并发）

---

## 🚀 开始测试

**推荐测试顺序**：
1. **场景4** - 测试自动清理功能
2. **场景2** - 测试多用户并发
3. **场景3** - 测试Avatar共享

每个场景测试完后，可以执行：
```bash
# 清理所有Avatar重新开始
curl -X POST http://localhost:8607/avatar/stop-all
```

**Good Luck!** 🎉





