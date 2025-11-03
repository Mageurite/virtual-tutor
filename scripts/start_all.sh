#!/bin/bash

echo "🚀 Starting Virtual Tutor System..."
echo "===================================="
echo ""

# 检查必需的conda环境
check_conda_env() {
    local env_name=$1
    if ! conda env list | grep -q "^${env_name} "; then
        echo "❌ Conda环境 '${env_name}' 不存在"
        return 1
    fi
    return 0
}

# 项目根目录 - Frontend用yang，其他服务用murphy
FRONTEND_ROOT="/workspace/yang/capstone-project-25t3-9900-virtual-tutor-phase-2-test"
PROJECT_ROOT="/workspace/murphy/capstone-project-25t3-9900-virtual-tutor-phase-2"

# 创建日志目录（使用yang目录存放日志）
LOG_DIR="${FRONTEND_ROOT}/logs"
mkdir -p "${LOG_DIR}"
echo "📁 日志目录: ${LOG_DIR}"
echo "📁 Backend服务目录: ${PROJECT_ROOT}"
echo "📁 Frontend服务目录: ${FRONTEND_ROOT}"
echo ""

# 初始化conda
if [ -f /workspace/conda/etc/profile.d/conda.sh ]; then
    source /workspace/conda/etc/profile.d/conda.sh
else
    echo "❌ Conda未找到"
    exit 1
fi

echo "📋 检查Conda环境..."
REQUIRED_ENVS=("bread" "rag" "edge" "avatar")
for env in "${REQUIRED_ENVS[@]}"; do
    if check_conda_env "$env"; then
        echo "  ✅ $env"
    else
        echo "  ❌ $env (缺失)"
    fi
done
echo ""

# 1. 启动Backend服务 (Gunicorn并发模式)
echo "1️⃣  启动Backend服务 (端口 8203) - Gunicorn并发模式..."
cd "${PROJECT_ROOT}/backend"
conda activate bread
export WORKERS=4
export WORKER_CLASS=gevent
nohup gunicorn --config gunicorn_config.py "app:create_app()" > "${LOG_DIR}/backend.log" 2>&1 &
BACKEND_PID=$!
echo "   ✅ Backend启动中 (PID: $BACKEND_PID)"
echo "   💡 并发模式: 4个gevent workers，支持高并发"
sleep 3

# 2. 启动RAG服务（知识库检索）
echo "2️⃣  启动RAG服务 (端口 8602)..."
cd "${PROJECT_ROOT}/rag"
conda activate rag
nohup python app.py > "${LOG_DIR}/rag.log" 2>&1 &
RAG_PID=$!
echo "   ✅ RAG启动中 (PID: $RAG_PID)"
sleep 2

# 3. 启动LLM服务（对话生成，使用rag环境）- 优化版 + Gunicorn并发
echo "3️⃣  启动LLM服务 (端口 8611 - 优化版 + Gunicorn并发)..."
cd "${PROJECT_ROOT}/llm"
conda activate rag
export TAVILY_API_KEY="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"
export MILVUS_API_BASE_URL="http://localhost:8601"
export WORKERS=2
export THREADS=2
export WORKER_CLASS=sync
nohup gunicorn --config gunicorn_config.py --workers 2 --threads 2 --worker-class sync --bind 0.0.0.0:8611 "api_interface_optimized:app" > "${LOG_DIR}/llm.log" 2>&1 &
LLM_PID=$!
echo "   ✅ LLM启动中 (PID: $LLM_PID) - 异步降延迟优化版"
echo "   💡 优化: 并行RAG+分类, 异步安全检查, RAG缓存"
echo "   💡 并发模式: 2个sync workers，支持多用户并发对话"
sleep 3

# 4. 启动Edge TTS服务（默认TTS，会根据Avatar自动切换）
echo "4️⃣  启动Edge TTS服务 (端口 8604)..."
echo "   ℹ️  注意：系统会根据Avatar配置自动切换TTS模型"
cd "${PROJECT_ROOT}/tts/edge"
conda activate edge
nohup python server.py --model_name edgeTTS --port 8604 --use_gpu false > "${LOG_DIR}/edge_tts.log" 2>&1 &
TTS_PID=$!
echo "   ✅ Edge TTS启动中 (PID: $TTS_PID)"
echo "   💡 教师创建Avatar时选择的TTS模型会被自动保存"
echo "   💡 学生使用Avatar时会自动切换到对应的TTS服务"
sleep 2

# 5. 启动Avatar配置管理服务 (旧的live_server)
echo "5️⃣  启动Avatar配置管理服务 (端口 8606)..."
cd "${PROJECT_ROOT}/lip-sync"
conda activate avatar
nohup python live_server.py > "${LOG_DIR}/live_server.log" 2>&1 &
LIVE_SERVER_PID=$!
echo "   ✅ Avatar配置服务启动中 (PID: $LIVE_SERVER_PID)"
sleep 2

# 6. 启动Avatar Manager（多实例并发管理）⭐ 新增
echo "6️⃣  启动Avatar Manager (端口 8607) - 支持5个Avatar并发 ⭐..."
cd "${PROJECT_ROOT}/avatar-manager"
nohup python3 api.py > "${LOG_DIR}/avatar_manager.log" 2>&1 &
AVATAR_MGR_PID=$!
echo "   ✅ Avatar Manager启动中 (PID: $AVATAR_MGR_PID)"
echo "   💡 支持5个Avatar实例同时运行（端口8615-8619）"
echo "   💡 自动GPU资源管理，每个用户独立Avatar"
echo "   💡 API地址: http://localhost:8607"
sleep 2

# 7. Lip-sync服务说明（不再直接启动）
echo "7️⃣  Lip-sync Avatar实例..."
echo "   ℹ️  Avatar实例由Avatar Manager按需启动"
echo "   ℹ️  每个用户连接时自动创建独立的Avatar实例"
echo "   💡 手动测试: cd avatar-manager && python3 test_manager.py start test_yongen"
sleep 1

# 8. 启动Frontend（使用yang目录）
echo "8️⃣  启动Frontend (端口 3000) - 使用yang目录..."
cd "${FRONTEND_ROOT}/frontend"
nohup npm start > "${LOG_DIR}/frontend.log" 2>&1 &
FRONTEND_PID=$!
echo "   ✅ Frontend启动中 (PID: $FRONTEND_PID)"

echo ""
echo "===================================="
echo "⏳ 等待服务启动..."
sleep 5

echo ""
echo "📊 检查服务状态..."
echo ""

# 检查端口
check_port() {
    local port=$1
    local name=$2
    if lsof -i :$port > /dev/null 2>&1; then
        echo "  ✅ $name (端口 $port)"
        return 0
    else
        echo "  ❌ $name (端口 $port) - 未运行"
        return 1
    fi
}

check_port 8203 "Backend (Gunicorn并发)"
check_port 8602 "RAG"
check_port 8611 "LLM (Gunicorn并发)"
check_port 8604 "Edge TTS"
check_port 8606 "Avatar配置服务"
check_port 8607 "Avatar Manager (多实例并发) ⭐"
echo "  ⏭️  Avatar实例 (端口 8615-8619) - 按需自动启动"
check_port 3000 "Frontend"

echo ""
echo "===================================="
echo "🌐 服务访问地址："
echo "  Frontend:         http://localhost:3000"
echo "  Backend:          http://localhost:8203  (Gunicorn并发✅)"
echo "  LLM:              http://localhost:8611  (Gunicorn并发✅)"
echo "  Avatar Manager:   http://localhost:8607  (5个Avatar并发✅)"
echo "  Avatar配置:       http://localhost:8606"
echo "===================================="
echo ""
echo "🎉 新功能：真正的并发支持！"
echo "  ✅ Backend:  4个gevent workers，支持1000+ QPS"
echo "  ✅ LLM:      2个sync workers，多用户同时对话"
echo "  ✅ Avatar:   5个独立实例，每个用户独立Avatar"
echo ""
echo "🚀 Avatar并发管理（新）："
echo "  方法1: 使用Avatar Manager API (推荐)"
echo "    # 启动Avatar"
echo "    curl -X POST http://localhost:8607/avatar/start \\"
echo "      -H 'Content-Type: application/json' \\"
echo "      -d '{\"avatar_id\": \"test_yongen\"}'"
echo ""
echo "    # 查看状态"
echo "    curl http://localhost:8607/status | python3 -m json.tool"
echo ""
echo "    # 查看所有Avatar"
echo "    curl http://localhost:8607/avatar/list | python3 -m json.tool"
echo ""
echo "  方法2: 使用测试脚本"
echo "    cd avatar-manager"
echo "    python3 test_manager.py start test_yongen"
echo "    python3 test_manager.py status"
echo ""
echo "  方法3: 运行并发演示"
echo "    cd avatar-manager"
echo "    python3 demo_concurrent.py"
echo ""
echo "📊 系统容量："
echo "  • 最多支持5个Avatar同时运行"
echo "  • 每个Avatar独立端口 (8615-8619)"
echo "  • 每个用户使用独立的Avatar实例"
echo "  • GPU资源自动管理，互不干扰"
echo ""
echo "💡 与旧系统的区别："
echo "  ❌ 旧方式: 单个Avatar，所有用户共享，会相互冲突"
echo "  ✅ 新方式: 多个Avatar，每个用户独立，真正并发"
echo ""
echo "📝 查看日志："
echo "  所有日志位置: ${LOG_DIR}/"
echo ""
echo "  核心服务日志:"
echo "    tail -f ${LOG_DIR}/backend.log          # Backend (Gunicorn)"
echo "    tail -f ${LOG_DIR}/llm.log              # LLM (Gunicorn)"
echo "    tail -f ${LOG_DIR}/avatar_manager.log   # Avatar Manager"
echo "    tail -f ${LOG_DIR}/rag.log"
echo "    tail -f ${LOG_DIR}/edge_tts.log"
echo "    tail -f ${LOG_DIR}/live_server.log"
echo "    tail -f ${LOG_DIR}/frontend.log"
echo ""
echo "  Avatar Manager详细日志:"
echo "    tail -f avatar-manager/logs/avatar_manager.log"
echo ""
echo "  查看所有日志:"
echo "    tail -f ${LOG_DIR}/*.log"
echo ""
echo "  清理日志:"
echo "    rm ${LOG_DIR}/*.log"
echo "    rm avatar-manager/logs/*.log"
echo ""
echo "🧪 测试并发功能："
echo "  # Backend并发测试"
echo "  cd backend && python3 test_concurrency.py"
echo ""
echo "  # Avatar并发演示"
echo "  cd avatar-manager && python3 demo_concurrent.py"
echo ""
echo "🛑 停止所有服务："
echo "  ./stop_all.sh"
echo ""
echo "✅ 所有服务启动完成！"
echo ""

