#!/bin/bash
# 一键验证系统优化状态

echo "======================================================================"
echo "🔍 系统优化状态验证"
echo "======================================================================"
echo ""

# 颜色定义
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查函数
check_pass() {
    echo -e "${GREEN}✅ $1${NC}"
}

check_fail() {
    echo -e "${RED}❌ $1${NC}"
}

check_warn() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

# 1. 检查Backend进程
echo "1️⃣  检查Backend服务"
echo "----------------------------------------------------------------------"

GUNICORN_MASTER=$(ps aux | grep gunicorn | grep master | grep -v grep | wc -l)
GUNICORN_WORKERS=$(ps aux | grep gunicorn | grep worker | grep -v grep | wc -l)

if [ "$GUNICORN_MASTER" -eq 1 ]; then
    check_pass "Gunicorn master进程运行中"
else
    check_fail "Gunicorn master进程未运行"
fi

if [ "$GUNICORN_WORKERS" -ge 4 ]; then
    check_pass "Gunicorn有 $GUNICORN_WORKERS 个worker进程"
else
    check_warn "Gunicorn只有 $GUNICORN_WORKERS 个worker（建议4个）"
fi

# 检查Backend健康
BACKEND_HEALTH=$(curl -s http://localhost:8203/api/health 2>/dev/null | grep -o "healthy")
if [ "$BACKEND_HEALTH" = "healthy" ]; then
    check_pass "Backend健康检查通过 (8203端口)"
else
    check_fail "Backend健康检查失败"
fi

echo ""

# 2. 检查LLM服务
echo "2️⃣  检查LLM服务"
echo "----------------------------------------------------------------------"

# 检查8611端口（优化版）
LLM_OPTIMIZED=$(curl -s http://localhost:8611/health 2>/dev/null | grep -o "optimized")
if [ "$LLM_OPTIMIZED" = "optimized" ]; then
    check_pass "LLM优化版运行中 (8611端口)"
else
    check_fail "LLM优化版未运行 (8611端口)"
fi

# 检查8610端口（原版）
LLM_ORIGINAL=$(curl -s http://localhost:8610/health 2>/dev/null)
if [ -z "$LLM_ORIGINAL" ]; then
    check_pass "原版LLM未运行 (8610端口) - 正确！"
else
    check_warn "原版LLM仍在运行 (8610端口) - 建议关闭"
fi

echo ""

# 3. 检查Backend配置
echo "3️⃣  检查Backend配置"
echo "----------------------------------------------------------------------"

# 检查chat.py中的LLM调用
CHAT_LLM_PORT=$(grep -n "localhost:861" backend/routes/chat.py | grep -o "861[0-9]" | sort -u)
if [ "$CHAT_LLM_PORT" = "8611" ]; then
    check_pass "Backend调用LLM优化版 (8611)"
elif echo "$CHAT_LLM_PORT" | grep -q "8610"; then
    check_fail "Backend仍在调用原版LLM (8610)"
else
    check_warn "无法确定LLM调用端口"
fi

# 检查health.py中的LLM检查
HEALTH_LLM_PORT=$(grep -n "localhost:861" backend/routes/health.py | grep -o "861[0-9]")
if [ "$HEALTH_LLM_PORT" = "8611" ]; then
    check_pass "健康检查使用LLM优化版 (8611)"
else
    check_warn "健康检查配置可能需要更新"
fi

echo ""

# 4. 检查详细健康状态
echo "4️⃣  检查系统健康状态"
echo "----------------------------------------------------------------------"

HEALTH_JSON=$(curl -s http://localhost:8203/api/health/detailed 2>/dev/null)

# 解析JSON（简单方式）
DB_STATUS=$(echo "$HEALTH_JSON" | grep -o '"database": "[^"]*"' | cut -d'"' -f4)
REDIS_STATUS=$(echo "$HEALTH_JSON" | grep -o '"redis": "[^"]*"' | cut -d'"' -f4)
LLM_STATUS=$(echo "$HEALTH_JSON" | grep -o '"llm": "[^"]*"' | cut -d'"' -f4)

if [ "$DB_STATUS" = "healthy" ]; then
    check_pass "数据库: healthy"
else
    check_fail "数据库: $DB_STATUS"
fi

if [ "$REDIS_STATUS" = "healthy" ]; then
    check_pass "Redis: healthy"
else
    check_fail "Redis: $REDIS_STATUS"
fi

if [ "$LLM_STATUS" = "healthy" ]; then
    check_pass "LLM服务: healthy"
else
    check_fail "LLM服务: $LLM_STATUS"
fi

echo ""

# 5. 快速性能测试
echo "5️⃣  快速性能测试"
echo "----------------------------------------------------------------------"

echo "执行10个并发请求测试..."
START_TIME=$(date +%s.%N)

for i in {1..10}; do
    curl -s http://localhost:8203/api/health > /dev/null &
done
wait

END_TIME=$(date +%s.%N)
DURATION=$(echo "$END_TIME - $START_TIME" | bc)
QPS=$(echo "scale=1; 10 / $DURATION" | bc)

echo "总耗时: ${DURATION}秒"
echo "QPS: $QPS"

# 判断性能
if (( $(echo "$QPS > 500" | bc -l) )); then
    check_pass "性能测试: QPS $QPS (优秀)"
elif (( $(echo "$QPS > 200" | bc -l) )); then
    check_pass "性能测试: QPS $QPS (良好)"
elif (( $(echo "$QPS > 50" | bc -l) )); then
    check_warn "性能测试: QPS $QPS (一般)"
else
    check_fail "性能测试: QPS $QPS (较差)"
fi

echo ""

# 总结
echo "======================================================================"
echo "📊 验证总结"
echo "======================================================================"
echo ""

TOTAL_CHECKS=10
PASSED_CHECKS=0

[ "$GUNICORN_MASTER" -eq 1 ] && ((PASSED_CHECKS++))
[ "$GUNICORN_WORKERS" -ge 4 ] && ((PASSED_CHECKS++))
[ "$BACKEND_HEALTH" = "healthy" ] && ((PASSED_CHECKS++))
[ "$LLM_OPTIMIZED" = "optimized" ] && ((PASSED_CHECKS++))
[ -z "$LLM_ORIGINAL" ] && ((PASSED_CHECKS++))
[ "$CHAT_LLM_PORT" = "8611" ] && ((PASSED_CHECKS++))
[ "$DB_STATUS" = "healthy" ] && ((PASSED_CHECKS++))
[ "$REDIS_STATUS" = "healthy" ] && ((PASSED_CHECKS++))
[ "$LLM_STATUS" = "healthy" ] && ((PASSED_CHECKS++))
(( $(echo "$QPS > 200" | bc -l) )) && ((PASSED_CHECKS++))

echo "通过检查: $PASSED_CHECKS / $TOTAL_CHECKS"
echo ""

if [ "$PASSED_CHECKS" -ge 9 ]; then
    echo -e "${GREEN}🎉 系统优化状态: 优秀${NC}"
    echo "所有优化都在正常运行！"
elif [ "$PASSED_CHECKS" -ge 7 ]; then
    echo -e "${YELLOW}✅ 系统优化状态: 良好${NC}"
    echo "大部分优化正在运行，但有些小问题需要注意"
else
    echo -e "${RED}⚠️  系统优化状态: 需要检查${NC}"
    echo "部分优化可能未生效，请检查上面的失败项"
fi

echo ""
echo "详细状态报告: 系统优化状态总结.md"
echo ""





