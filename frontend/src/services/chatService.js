import { http, errorHandler } from '../utils/request';

const API_ENDPOINTS = {
    CHAT: '/chat',
    CHAT_STREAM: '/chat/stream',
    CREATE_SESSION: '/chat/new',
    LIST_SESSIONS: '/chat/history',
    GET_MESSAGES: '/message/list',
    SET_FAVORITE: (chatId) => `/chat/${chatId}/favorite`,
    DELETE_SESSION: (chatId) => `/chat/${chatId}`,
    RECEIVE_SESSION_ID: '/sessionid'
};

class ChatService {
    /** 普通聊天（非流式） */
    async chat(formData) {
        try {
            const res = await http.post(API_ENDPOINTS.CHAT, formData, {
                headers: { 'Content-Type': 'multipart/form-data' }
            });
            return { success: true, data: res, message: 'Chat success' };
        } catch (error) {
            return {
                success: false,
                error: errorHandler.handleApiError(error),
                message: errorHandler.showError(error)
            };
        }
    }

    /**
     * 流式聊天接口
     * 使用 fetch + ReadableStream 实现逐字接收
     * @param {Object} jsonBody - 包含 input / session_id / user_id 等
     * @param {function(string)} onChunk - 每次接收到部分内容时调用
     * @param {function()} onComplete - 全部接收完毕后调用
     * @param {function(Error)} onError - 出错时调用
     */
    async streamChat(payload, onChunk, onComplete, onError) {
        try {
            const token = localStorage.getItem('token'); // 你的登录逻辑存储的 JWT
            const resp = await fetch(`${process.env.REACT_APP_API_BASE_URL || ''}/chat/stream`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                ...(token ? { 'Authorization': `Bearer ${token}` } : {}),
            },
            body: JSON.stringify(payload),
            });

            if (!resp.ok || !resp.body) throw new Error(`HTTP ${resp.status}`);

            const reader = resp.body.getReader();
            const decoder = new TextDecoder('utf-8');
            let buffer = '';

            while (true) {
            const { done, value } = await reader.read();
            if (done) break;
            buffer += decoder.decode(value, { stream: true });

            // SSE: 以 \n\n 分段，每段以 "data: " 开头
            const parts = buffer.split('\n\n');
            buffer = parts.pop() || '';
            for (const part of parts) {
                const line = part.split('\n').find(l => l.startsWith('data: '));
                if (!line) continue;
                const json = line.slice(6); // 去掉 'data: '
                try {
                const obj = JSON.parse(json);
                if (obj.token) onChunk && onChunk(obj.token);
                if (obj.done) {
                    onComplete && onComplete();
                    return;
                }
                if (obj.error) {
                    throw new Error(obj.error);
                }
                } catch (e) {
                console.warn('SSE parse error:', e);
                }
            }
            }
            onComplete && onComplete();
        } catch (err) {
            console.error('streamChat error:', err);
            onError && onError(err);
        }
    }


    /** 创建新会话 */
    async createSession(title) {
        try {
            const res = await http.post(API_ENDPOINTS.CREATE_SESSION, { title });
            return { success: true, data: res, message: 'Session created' };
        } catch (error) {
            return {
                success: false,
                error: errorHandler.handleApiError(error),
                message: errorHandler.showError(error)
            };
        }
    }

    /** 获取会话历史 */
    async listSessions() {
        try {
            const res = await http.get(API_ENDPOINTS.LIST_SESSIONS);
            return { success: true, data: res, message: 'Session list fetched' };
        } catch (error) {
            return {
                success: false,
                error: errorHandler.handleApiError(error),
                message: errorHandler.showError(error)
            };
        }
    }

    /** 获取会话消息 */
    async getMessages(session_id) {
        try {
            const res = await http.get(API_ENDPOINTS.GET_MESSAGES, { session_id });
            return { success: true, data: res, message: 'Messages fetched' };
        } catch (error) {
            return {
                success: false,
                error: errorHandler.handleApiError(error),
                message: errorHandler.showError(error)
            };
        }
    }

    /** 收藏/取消收藏 */
    async setSessionFavorite(chatId, is_favorite = true) {
        try {
            const res = await http.post(API_ENDPOINTS.SET_FAVORITE(chatId), { is_favorite });
            return { success: true, data: res, message: 'Favorite status updated' };
        } catch (error) {
            return {
                success: false,
                error: errorHandler.handleApiError(error),
                message: errorHandler.showError(error)
            };
        }
    }

    /** 删除会话 */
    async deleteSession(chatId) {
        try {
            const res = await http.delete(API_ENDPOINTS.DELETE_SESSION(chatId));
            return { success: true, data: res, message: 'Session deleted' };
        } catch (error) {
            return {
                success: false,
                error: errorHandler.handleApiError(error),
                message: errorHandler.showError(error)
            };
        }
    }

    /** 保存 sessionid */
    async receiveSessionId(sessionid) {
        try {
            const res = await http.post(API_ENDPOINTS.RECEIVE_SESSION_ID, { sessionid });
            return { success: true, data: res, message: 'Session ID received' };
        } catch (error) {
            return {
                success: false,
                error: errorHandler.handleApiError(error),
                message: errorHandler.showError(error)
            };
        }
    }
}

const chatService = new ChatService();
export default chatService;