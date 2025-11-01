# ============================================================================
# 核心服务端口
# ============================================================================

# Backend API服务
BACKEND_PORT = 8203

# Frontend React应用
FRONTEND_PORT = 3000

# ============================================================================
# AI服务端口
# ============================================================================

# LLM服务（优化版，推荐使用）
LLM_PORT = 8611
# LLM服务（原版，备用）
LLM_PORT_ORIGINAL = 8610

# RAG服务
RAG_PORT = 8602

# Milvus向量数据库（RAG使用）
MILVUS_PORT = 9090

# ============================================================================
# Avatar相关服务端口
# ============================================================================

# Avatar Manager API服务
AVATAR_MANAGER_API_PORT = 8607

# Avatar起始端口（Avatar实例会从此端口开始分配）
AVATAR_BASE_PORT = 8615

# Live Server（Avatar管理）
LIVE_SERVER_PORT = 8606

# ============================================================================
# TTS服务端口
# ============================================================================

# TTS服务（Edge TTS，默认）
TTS_PORT = 8604

# TTS服务（Tacotron TTS）
TTS_TACOTRON_PORT = 8605

# TTS服务（SoViTs TTS）
TTS_SOVITS_PORT = 8608

# TTS服务（CosyVoice TTS）
TTS_COSYVOICE_PORT = 8609

# TTS模型到端口的映射（用于按需启动）
TTS_MODEL_PORTS = {
    'edgeTTS': TTS_PORT,
    'edgetts': TTS_PORT,
    'tacotron': TTS_TACOTRON_PORT,
    'sovits': TTS_SOVITS_PORT,
    'cosyvoice': TTS_COSYVOICE_PORT,
}

def get_tts_port_for_model(model_name: str) -> int:
    """根据TTS模型名称获取对应的端口"""
    # 标准化模型名称
    model_lower = model_name.lower()
    return TTS_MODEL_PORTS.get(model_lower, TTS_PORT)

# ============================================================================
# 基础设施端口
# ============================================================================

# Redis缓存服务
REDIS_PORT = 6379

# Ollama服务
OLLAMA_PORT = 11434

# ============================================================================
# 辅助函数：生成服务URL
# ============================================================================

def get_backend_url(host='localhost'):
    """获取Backend API URL"""
    return f"http://{host}:{BACKEND_PORT}"

def get_llm_url(host='localhost', use_optimized=True):
    """获取LLM服务URL"""
    port = LLM_PORT if use_optimized else LLM_PORT_ORIGINAL
    return f"http://{host}:{port}"

def get_rag_url(host='localhost'):
    """获取RAG服务URL"""
    return f"http://{host}:{RAG_PORT}"

def get_avatar_manager_url(host='localhost'):
    """获取Avatar Manager API URL"""
    return f"http://{host}:{AVATAR_MANAGER_API_PORT}"

def get_avatar_url(host='localhost', port=None):
    """获取Avatar实例URL"""
    if port is None:
        port = AVATAR_BASE_PORT
    return f"http://{host}:{port}"

def get_tts_url(host='localhost'):
    """获取TTS服务URL"""
    return f"http://{host}:{TTS_PORT}"

def get_live_server_url(host='localhost'):
    """获取Live Server URL"""
    return f"http://{host}:{LIVE_SERVER_PORT}"

# ============================================================================
# 端口列表（用于检查端口占用）
# ============================================================================

ALL_PORTS = {
    'backend': BACKEND_PORT,
    'frontend': FRONTEND_PORT,
    'llm': LLM_PORT,
    'llm_original': LLM_PORT_ORIGINAL,
    'rag': RAG_PORT,
    'milvus': MILVUS_PORT,
    'avatar_manager': AVATAR_MANAGER_API_PORT,
    'avatar_base': AVATAR_BASE_PORT,
    'live_server': LIVE_SERVER_PORT,
    'tts': TTS_PORT,
    'tts_tacotron': TTS_TACOTRON_PORT,
    'tts_sovits': TTS_SOVITS_PORT,
    'tts_cosyvoice': TTS_COSYVOICE_PORT,
    'redis': REDIS_PORT,
    'ollama': OLLAMA_PORT,
}

