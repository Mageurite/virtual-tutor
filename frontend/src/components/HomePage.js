import React, { useState } from 'react';
import HomeSidebar from './HomeSidebar';
import HomeHeader from './HomeHeader';
import HomeChatList from './HomeChatList';
import HomeChatWindow from './HomeChatWindow';
import HomeFooter from './HomeFooter';
import chatService from '../services/chatService';

function HomePage(props) {
    const [sessions, setSessions] = useState([]);
    const [selectedChatId, setSelectedChatId] = useState(null);
    const [isDarkMode, setIsDarkMode] = useState(false);
    const [sessionMessages, setSessionMessages] = useState({});
    const [messages, setMessages] = useState([]);

    const fetchMessages = async (session_id) => {
        if (sessionMessages[session_id]) {
            setMessages(sessionMessages[session_id]);
        } else {
            setMessages([]);
        }
        const res = await chatService.getMessages(session_id);
        if (res.success && Array.isArray(res.data)) {
            const msgs = res.data.map((msg, idx) => ({
                id: idx,
                from: msg.role === 'user' ? 'user' : 'mentor',
                text: msg.content,
                image: msg.file_type && msg.file_type.startsWith('image') ? msg.file_path : undefined
            }));
            setSessionMessages(prev => ({ ...prev, [session_id]: msgs }));
            setMessages(msgs);
        }
    };

    React.useEffect(() => {
        refreshSessions();
    }, []);

    const refreshSessions = async (autoSelectId) => {
        const res = await chatService.listSessions();
        if (res.success && Array.isArray(res.data)) {
            setSessions(res.data);
            if (autoSelectId) {
                setSelectedChatId(autoSelectId);
                fetchMessages(autoSelectId);
            } else if (!selectedChatId && res.data.length > 0) {
                setSelectedChatId(res.data[0].id);
                fetchMessages(res.data[0].id);
            }
        } else {
            setSessions([]);
        }
    };

    const handleNewChat = async () => {
        const res = await chatService.createSession('New Chat');
        if (res.success && res.data && res.data.session_id) {
            await refreshSessions(res.data.session_id);
        } else {
            alert(res.message || 'Failed to create new session');
        }
    };

    const handleSelectChat = (id) => {
        setSelectedChatId(id);
        if (sessionMessages[id]) {
            setMessages(sessionMessages[id]);
        } else {
            setMessages([]);
        }
        fetchMessages(id);
    };

    // ✅ 流式发送消息
    const handleSendMessage = async (text) => {
        if (!selectedChatId || !text) return;

        // 1️⃣ 本地立即显示用户输入
        setSessionMessages(prev => {
            const prevMsgs = prev[selectedChatId] || [];
            const newMsgs = [...prevMsgs, { id: Date.now(), from: 'user', text }];
            setMessages(newMsgs);
            return { ...prev, [selectedChatId]: newMsgs };
        });

        // 2️⃣ 插入一个空的 mentor 消息（待填充流式内容）
        const mentorMsgId = Date.now() + 1;
        setSessionMessages(prev => {
            const prevMsgs = prev[selectedChatId] || [];
            const newMsgs = [...prevMsgs, { id: mentorMsgId, from: 'mentor', text: '', streaming: true }];
            setMessages(newMsgs);
            return { ...prev, [selectedChatId]: newMsgs };
        });

        // 3️⃣ 启动流式接口
        try {
            await chatService.streamChat(
                { input: text, session_id: selectedChatId, user_id: 'frontend-user' },
                (chunk) => {
                    // 🔹 每次收到新片段，更新 mentor 的 text
                    setSessionMessages(prev => {
                        const prevMsgs = prev[selectedChatId] || [];
                        const newMsgs = prevMsgs.map(m =>
                            m.id === mentorMsgId ? { ...m, text: (m.text || '') + chunk } : m
                        );
                        setMessages(newMsgs);
                        return { ...prev, [selectedChatId]: newMsgs };
                    });
                },
                async () => {
                    // ✅ 流结束：标记 mentor 消息完成
                    setSessionMessages(prev => {
                        const prevMsgs = prev[selectedChatId] || [];
                        const newMsgs = prevMsgs.map(m =>
                            m.id === mentorMsgId ? { ...m, streaming: false } : m
                        );
                        setMessages(newMsgs);
                        return { ...prev, [selectedChatId]: newMsgs };
                    });

                    // ✅ 新增：流结束后重新获取数据库中完整历史
                    await fetchMessages(selectedChatId);
                },
                (err) => {
                    console.error('Stream error:', err);
                    alert('Stream connection failed.');
                }
            );
        } catch (err) {
            console.error('StreamChat failed:', err);
        }
    };


    const handleSendFile = async (fileData) => {
        if (!selectedChatId || !fileData) return;
        const fileMessage = {
            id: Date.now(),
            from: 'user',
            file: {
                name: fileData.fileInfo.name,
                size: fileData.fileInfo.size,
                type: fileData.fileInfo.type,
                url: fileData.file?.file_path || '#'
            },
            pending: true
        };
        setSessionMessages(prev => {
            const prevMsgs = prev[selectedChatId] || [];
            const newMsgs = [...prevMsgs, fileMessage];
            setMessages(newMsgs);
            return { ...prev, [selectedChatId]: newMsgs };
        });
        setTimeout(() => {
            setSessionMessages(prev => {
                const prevMsgs = prev[selectedChatId] || [];
                const filtered = prevMsgs.filter(m => !m.pending);
                const newMsgs = [...filtered, { ...fileMessage, pending: false }];
                setMessages(newMsgs);
                return { ...prev, [selectedChatId]: newMsgs };
            });
        }, 500);
    };

    const handleThemeChange = (newMode) => {
        setIsDarkMode(newMode);
        document.body.style.background = newMode ? '#1a1a1a' : '#fff';
        document.body.style.color = newMode ? '#e5e5e5' : '#333';
    };

    const themeStyles = {
        background: isDarkMode ? '#1a1a1a' : '#fff',
        color: isDarkMode ? '#e5e5e5' : '#333',
        sidebarBackground: isDarkMode ? '#2d2d2d' : '#F0F0F0',
        sidebarHeaderBackground: isDarkMode ? '#3d3d3d' : '#fff',
        sidebarHeaderColor: isDarkMode ? '#e5e5e5' : '#E64003',
        chatListBackground: isDarkMode ? '#2a2a2a' : '#F7F9FB',
        chatItemBackground: isDarkMode ? '#3d3d3d' : '#fff',
        chatItemSelectedBackground: isDarkMode ? '#AF52DE' : '#AF52DE',
        chatItemColor: isDarkMode ? '#e5e5e5' : '#1C1C1C',
        chatItemSubtitleColor: isDarkMode ? '#b0b0b0' : '#757575',
        inputBackground: isDarkMode ? '#3d3d3d' : '#fff',
        inputBorder: isDarkMode ? '#555' : '#E2E2E2',
        inputColor: isDarkMode ? '#e5e5e5' : '#333',
        placeholderColor: isDarkMode ? '#888' : '#999',
        buttonBackground: isDarkMode ? '#3d3d3d' : '#fff',
        buttonColor: isDarkMode ? '#e5e5e5' : '#333',
        shadow: isDarkMode ? '0 2px 8px rgba(0,0,0,0.3)' : '0 2px 8px rgba(0,0,0,0.03)',
        // Additional styles
        activeBackground: isDarkMode ? '#3d3d3d' : '#fff',
        activeColor: isDarkMode ? '#AF52DE' : '#14B48D',
        inactiveColor: isDarkMode ? '#e5e5e5' : '#3B3B3B',
        activeShadow: isDarkMode ? '0 2px 8px rgba(175,82,222,0.2)' : '0 2px 8px rgba(20,180,141,0.08)',
        activeCountBackground: isDarkMode ? 'rgba(175,82,222,0.2)' : 'rgba(16,163,127,0.15)',
        inactiveCountBackground: isDarkMode ? 'rgba(138,138,138,0.2)' : 'rgba(138,138,138,0.11)',
        activeCountColor: isDarkMode ? '#AF52DE' : '#14B48D',
        inactiveCountColor: isDarkMode ? '#e5e5e5' : '#3B3B3B',
        groupTitleColor: isDarkMode ? '#b0b0b0' : '#757575',
        selectedBackground: isDarkMode ? '#AF52DE' : '#AF52DE',
        selectedColor: isDarkMode ? '#fff' : '#fff',
        selectedShadow: isDarkMode ? '0 2px 8px rgba(175,82,222,0.3)' : '0 2px 8px #AF52DE22',
        selectedSubtitleColor: isDarkMode ? '#fff' : '#fff',
        inactiveSubtitleColor: isDarkMode ? '#b0b0b0' : '#757575',
        footerBackground: isDarkMode ? '#2d2d2d' : '#F0F0F0',
        barColor: isDarkMode ? '#555' : '#eee'
    };

    return (
        <div style={{
            display: 'flex',
            height: '100vh',
            background: themeStyles.background,
            color: themeStyles.color,
            transition: 'all 0.3s ease'
        }}>
            <HomeSidebar
                sessions={sessions}
                selectedChatId={selectedChatId}
                onSelectChat={handleSelectChat}
                onRefreshSessions={refreshSessions}
                onThemeChange={handleThemeChange}
                themeStyles={themeStyles}
                onLogout={props.onLogout}
            />
            <div style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
                <HomeHeader themeStyles={themeStyles} onLogout={props.onLogout} />
                <div style={{ display: 'flex', flex: 1, minHeight: 0 }}>
                    <HomeChatList themeStyles={themeStyles} />
                    <HomeChatWindow
                        key={selectedChatId}
                        chatId={selectedChatId}
                        messages={messages}
                        themeStyles={themeStyles}
                    />
                </div>
                <HomeFooter
                    onSendMessage={handleSendMessage}
                    onSendFile={handleSendFile}
                    chatId={selectedChatId}
                    onNewChat={handleNewChat}
                    themeStyles={themeStyles}
                />
            </div>
        </div>
    );
}

export default HomePage;