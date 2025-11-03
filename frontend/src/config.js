// API Configuration

const config = {
    // Backend服务
    BACKEND_URL: 'http://localhost:8203',
    // Lip-sync配置管理服务
    LIPSYNC_MANAGER_URL: 'http://localhost:8606',
    // Avatar Manager服务（多实例并发管理）
    AVATAR_MANAGER_URL: 'http://localhost:8607',
    // WebRTC服务（Avatar实例端口范围8615-8619）
    WEBRTC_URL: 'http://localhost:8615',
    // TTS服务
    TTS_URL: 'http://localhost:8604',
    // LLM服务
    LLM_URL: 'http://localhost:8611',
    // RAG服务
    RAG_URL: 'http://localhost:8602'
};

export default config;

