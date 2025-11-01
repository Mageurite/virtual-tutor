// API Configuration
// 端口配置从环境变量读取，如果没有则使用默认值（与 ports_config.py 保持一致）
// 开发者可以通过修改 .env 文件或环境变量来覆盖这些值

// 从环境变量读取端口配置，如果没有则使用默认值
const BACKEND_PORT = process.env.REACT_APP_BACKEND_PORT || 8203;
const LIVE_SERVER_PORT = process.env.REACT_APP_LIVE_SERVER_PORT || 8606;
const AVATAR_BASE_PORT = process.env.REACT_APP_AVATAR_BASE_PORT || 8615;
const TTS_PORT = process.env.REACT_APP_TTS_PORT || 8604;

// 简单直接的配置，在运行时获取hostname
const config = {
    get BACKEND_URL() {
        const host = (typeof window !== 'undefined' && window.location) ? window.location.hostname : 'localhost';
        return `http://${host}:${BACKEND_PORT}`;
    },
    get LIPSYNC_MANAGER_URL() {
        const host = (typeof window !== 'undefined' && window.location) ? window.location.hostname : 'localhost';
        return `http://${host}:${LIVE_SERVER_PORT}`;
    },
    get WEBRTC_URL() {
        const host = (typeof window !== 'undefined' && window.location) ? window.location.hostname : 'localhost';
        return `http://${host}:${AVATAR_BASE_PORT}`;
    },
    get TTS_URL() {
        const host = (typeof window !== 'undefined' && window.location) ? window.location.hostname : 'localhost';
        return `http://${host}:${TTS_PORT}`;
    }
};

export default config;

