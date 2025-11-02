import React, { useState, useEffect, useRef } from 'react';
import adminService from '../../services/adminService';

// 使用Backend的proxy路径，而不是直接连接WebRTC端口
// 这样Backend可以根据用户动态路由到正确的Avatar实例
const getWebRTCUrl = () => {
    const hostname = window.location.hostname || 'localhost';  // 确保有默认值
    const protocol = window.location.protocol || 'http:';
    return `${protocol}//${hostname}:8203/api/webrtc`;  // 通过Backend proxy
};

const getBackendUrl = () => {
    const hostname = window.location.hostname || 'localhost';  // 确保有默认值
    const protocol = window.location.protocol || 'http:';
    return `${protocol}//${hostname}:8203`;
};

// 默认AI模型选项（作为备用）
const defaultAiModels = [
    { id: 'tutor-model-1', name: 'Tutor Model 1', description: 'Basic teaching model, suitable for beginners' },
    { id: 'tutor-model-2', name: 'Tutor Model 2', description: 'Advanced teaching model, suitable for learners with foundation' },
    { id: 'tutor-model-3', name: 'Tutor Model 3', description: 'Professional teaching model, suitable for deep learning' },
    { id: 'tutor-model-4', name: 'Tutor Model 4', description: 'Expert-level teaching model, suitable for advanced users' }
];

// WebRTC Video Avatar Component (Square, with connection button in bottom right)
// 暂时移除initialLoading参数
const VideoAvatar = React.forwardRef(({ style, switchingAvatar /*, initialLoading */ }, ref) => {
    const videoRef = useRef(null);
    const pcRef = useRef(null);
    const [connected, setConnected] = useState(false);
    const [loading, setLoading] = useState(false);

    // 检查 WebRTC 服务是否就绪
    const checkWebRTCHealth = async () => {
        const webrtcUrl = getWebRTCUrl();
        try {
            const response = await fetch(`${webrtcUrl}/health`, {
                method: 'GET',
                timeout: 5000
            });
            return response.ok;
        } catch (error) {
            console.log('WebRTC health check failed:', error);
            return false;
        }
    };

    // 啟動 WebRTC 連接（带重试机制）
    const startConnection = async (retryCount = 0, maxRetries = 3) => {
        const retryDelay = 2000; // 重试间隔2秒
        
        setLoading(true);
        try {
            // 在尝试连接前，先检查服务是否就绪
            console.log(`尝试连接 WebRTC (尝试 ${retryCount + 1}/${maxRetries + 1})...`);
            
            // 先进行健康检查（仅在重试时）
            if (retryCount > 0) {
                console.log('正在检查 WebRTC 服务健康状态...');
                const isHealthy = await checkWebRTCHealth();
                if (!isHealthy && retryCount < maxRetries) {
                    console.log(`服务尚未就绪，${retryDelay/1000}秒后重试...`);
                    setTimeout(() => startConnection(retryCount + 1, maxRetries), retryDelay);
                    return;
                }
            }
            
            let pc;
            let stopped = false;
            const config = {
                sdpSemantics: 'unified-plan',
                iceServers: [{ urls: ['stun:stun.l.google.com:19302'] }]
            };
            pc = new window.RTCPeerConnection(config);
            pcRef.current = pc;

            pc.addTransceiver('video', { direction: 'recvonly' });
            pc.addTransceiver('audio', { direction: 'recvonly' });

            // 收集所有接收到的 stream
            const streams = new Set();
            pc.addEventListener('track', (evt) => {
                console.log(`收到 ${evt.track.kind} track`);
                
                // 将 stream 添加到集合中
                evt.streams.forEach(stream => streams.add(stream));
                
                // 当收到第一个 track 时，将 stream 设置给 video 元素
                // video 元素会自动处理其中的视频和音频
                if (videoRef.current && streams.size > 0) {
                    const stream = Array.from(streams)[0];
                    videoRef.current.srcObject = stream;
                    console.log('Stream 已设置到 video 元素，包含轨道:', 
                        stream.getTracks().map(t => t.kind).join(', '));
                }
            });

            await pc.setLocalDescription(await pc.createOffer());
            await new Promise((resolve) => {
                if (pc.iceGatheringState === 'complete') {
                    resolve();
                } else {
                    const checkState = () => {
                        if (pc.iceGatheringState === 'complete') {
                            pc.removeEventListener('icegatheringstatechange', checkState);
                            resolve();
                        }
                    };
                    pc.addEventListener('icegatheringstatechange', checkState);
                }
            });

            const offer = pc.localDescription;
            const webrtcUrl = getWebRTCUrl();
            const token = localStorage.getItem('token'); // 获取token用于用户识别
            const response = await fetch(`${webrtcUrl}/offer`, {
                body: JSON.stringify({ sdp: offer.sdp, type: offer.type }),
                headers: { 
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}` // ⭐ 携带token让Backend识别用户
                },
                method: 'POST'
            });
            
            if (!response.ok) {
                throw new Error(`Server error: ${response.status} ${response.statusText}`);
            }
            
            const answer = await response.json();
            if (answer.sessionid) {
                const token = localStorage.getItem('token'); // 取得 token
                const backendUrl = getBackendUrl();
                await fetch(`${backendUrl}/api/sessionid`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'sessionid': answer.sessionid,
                        'Authorization': `Bearer ${token}` // 加入 token
                    },
                    body: JSON.stringify({ sessionid: answer.sessionid })
                });
            }
            if (!stopped) {
                await pc.setRemoteDescription(answer);
                setConnected(true);
                console.log('WebRTC 连接成功！');
            }
        } catch (error) {
            console.error(`WebRTC connection failed (尝试 ${retryCount + 1}/${maxRetries + 1}):`, error);
            
            // 如果还有重试次数，自动重试
            if (retryCount < maxRetries) {
                console.log(`${retryDelay/1000}秒后自动重试...`);
                setTimeout(() => startConnection(retryCount + 1, maxRetries), retryDelay);
                return;
            }
            
            // 所有重试都失败后，显示错误信息
            const errorMsg = error.message.includes('Failed to fetch') 
                ? 'Unable to connect to video service.\n\nPossible causes:\n1. Avatar service is still starting up, please try again later\n2. Network connection issue\n3. If using SSH port forwarding, you may need to re-establish the connection\n\nSuggestion: Wait 10-15 seconds and click the connect button again'
                : `Video connection failed: ${error.message}\n\nPlease select an Avatar and wait for it to finish loading before attempting to connect.`;
                
            alert(errorMsg);
            if (pcRef.current) {
                pcRef.current.close();
                pcRef.current = null;
            }
        } finally {
            setLoading(false);
        }
    };

    // 關閉 WebRTC 連接
    const stopConnection = async () => {
        if (pcRef.current) {
            pcRef.current.close();
            pcRef.current = null;
        }
        if (videoRef.current) {
            videoRef.current.srcObject = null;
        }
        setConnected(false);
        
        // ⭐ 通知Backend断开连接，减少avatar的连接计数
        try {
            const token = localStorage.getItem('token');
            if (token) {
                await fetch(`${getBackendUrl()}/api/avatar/disconnect`, {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                });
                console.log('✓ Notified backend of disconnection');
            }
        } catch (error) {
            console.warn('Failed to notify backend of disconnection:', error);
            // 不影响断开连接的操作
        }
    };

    // 将stopConnection方法暴露给父组件
    React.useImperativeHandle(ref, () => ({
        stopConnection,
        startConnection,
        isConnected: () => connected
    }));

    // 卸載時自動關閉
    useEffect(() => {
        return () => {
            stopConnection();
        };
    }, []);

    return (
        <div style={{
            width: '100%',
            height: '100%',
            borderRadius: 12,
            overflow: 'hidden',
            background: '#000',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            boxShadow: '0 2px 16px #4F378A22',
            position: 'relative',
            ...style
        }}>
            <video
                ref={videoRef}
                autoPlay
                playsInline
                style={{ width: '100%', height: '100%', objectFit: 'cover', borderRadius: 0 }}
            />
            
            {/* Avatar switching/loading overlay */}
            {/* 暂时注释掉initialLoading提示 */}
            {(switchingAvatar /* || initialLoading */) && (
                <div style={{
                    position: 'absolute',
                    top: 0,
                    left: 0,
                    width: '100%',
                    height: '100%',
                    background: 'rgba(0, 0, 0, 0.7)',
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: '#fff',
                    fontSize: 16,
                    fontWeight: 500,
                    zIndex: 5
                }}>
                    <div style={{
                        width: 40,
                        height: 40,
                        border: '3px solid #ffffff33',
                        borderTop: '3px solid #fff',
                        borderRadius: '50%',
                        animation: 'spin 1s linear infinite',
                        marginBottom: 16
                    }}></div>
                    <div>Switching Avatar...</div>
                    <div style={{ fontSize: 12, color: '#ffffffaa', marginTop: 8, textAlign: 'center', lineHeight: '1.6' }}>
                        <>
                            Stopping old service and starting new service<br/>
                            This may take 5-10 seconds, please wait<br/>
                            Video will automatically reconnect when complete
                        </>
                    </div>
                </div>
            )}
            
            {/* 右下角連接/斷開按鈕 */}
            <button
                onClick={connected ? stopConnection : startConnection}
                disabled={loading || switchingAvatar}
                style={{
                    position: 'absolute',
                    right: 10,
                    bottom: 10,
                    width: 40,
                    height: 40,
                    borderRadius: '50%',
                    background: connected ? 'linear-gradient(135deg, #FF7E5F 0%, #FFB86C 100%)' : 'linear-gradient(135deg, #4ADE80 0%, #6EE7B7 100%)',
                    border: 'none',
                    cursor: (loading || switchingAvatar) ? 'not-allowed' : 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    boxShadow: '0 2px 8px #0002',
                    color: '#fff',
                    fontSize: 20,
                    fontWeight: 700,
                    transition: 'all 0.2s',
                    opacity: (loading || switchingAvatar) ? 0.6 : 1,
                    zIndex: 30
                }}
                title={connected ? 'Disconnect Video' : 'Connect Video'}
            >
                {loading ? '...' : connected ? '⏹' : '▶'}
            </button>
        </div>
    );
});

function HomeChatList({ themeStyles }) {
    const [selectedModel, setSelectedModel] = useState('');
    const [availableAvatars, setAvailableAvatars] = useState([]);
    const [loadingAvatars, setLoadingAvatars] = useState(false);
    const [switchingModel, setSwitchingModel] = useState(false);
    // const [initialLoading, setInitialLoading] = useState(true); // 初始加载状态 - 暂时注释掉
    const videoAvatarRef = useRef(null);
    const switchingCountRef = useRef(0); // 跟踪并发切换操作的数量
    const switchDebounceTimerRef = useRef(null); // 防抖定时器
    const pendingModelRef = useRef(null); // 待切换的模型ID

    // 检查 WebRTC 服务是否就绪
    const checkWebRTCHealth = async () => {
        const webrtcUrl = getWebRTCUrl();
        try {
            const response = await fetch(`${webrtcUrl}/health`, {
                method: 'GET',
                headers: {
                    'Authorization': `Bearer ${localStorage.getItem('token')}`
                }
            });
            return response.ok;
        } catch (error) {
            console.log('WebRTC health check failed:', error);
            return false;
        }
    };

    // 等待 Avatar 服务就绪（轮询检查）
    const waitForAvatarReady = async (maxWaitTime = 30000, checkInterval = 1000) => {
        const startTime = Date.now();
        console.log('Waiting for avatar service to be ready...');
        
        while (Date.now() - startTime < maxWaitTime) {
            const isReady = await checkWebRTCHealth();
            if (isReady) {
                console.log(`Avatar service is ready! (took ${Date.now() - startTime}ms)`);
                return true;
            }
            console.log(`Avatar service not ready yet, waiting ${checkInterval}ms...`);
            await new Promise(resolve => setTimeout(resolve, checkInterval));
        }
        
        console.warn(`Avatar service health check timeout after ${maxWaitTime}ms`);
        return false;
    };

    // 获取可用Avatar列表
    const fetchAvailableAvatars = async () => {
        setLoadingAvatars(true);
        try {
            const result = await adminService.getAvailableAvatars();
            if (result.success && result.data) {
                // 转换API响应格式
                let avatarList = [];
                if (typeof result.data === 'object' && !Array.isArray(result.data)) {
                    avatarList = Object.entries(result.data).map(([key, avatar]) => ({
                        id: key,
                        name: key,
                        description: avatar.description || `Avatar: ${key}`,
                        status: avatar.status || 'active'
                    }));
                } else if (Array.isArray(result.data)) {
                    avatarList = result.data.map(avatar => ({
                        id: avatar.name || avatar.id,
                        name: avatar.name || avatar.id,
                        description: avatar.description || `Avatar: ${avatar.name || avatar.id}`,
                        status: avatar.status || 'active'
                    }));
                }

                setAvailableAvatars(avatarList);

                // 设置默认选中的模型（暂时不自动启动）
                if (avatarList.length > 0 && !selectedModel) {
                    const defaultAvatarId = avatarList[0].id;
                    setSelectedModel(defaultAvatarId);
                    
                    // 暂时注释掉自动启动默认avatar的逻辑
                    // // 自动启动默认avatar，并等待其就绪
                    // (async () => {
                    //     try {
                    //         console.log(`Auto-starting default avatar: ${defaultAvatarId}`);
                    //         const result = await adminService.startAvatar(defaultAvatarId);
                    //         if (result.success) {
                    //             console.log(`Default avatar start request accepted, waiting for it to be ready...`);
                    //             // 等待服务真正就绪
                    //             const isReady = await waitForAvatarReady(30000, 1000);
                    //             if (isReady) {
                    //                 console.log(`Default avatar is fully loaded and ready!`);
                    //             } else {
                    //                 console.warn(`Default avatar did not become ready within timeout`);
                    //             }
                    //         } else {
                    //             console.warn(`Failed to auto-start avatar: ${result.message}`);
                    //         }
                    //     } catch (error) {
                    //         console.error(`Error auto-starting avatar:`, error);
                    //     } finally {
                    //         // 无论成功或失败，都结束初始加载状态
                    //         setInitialLoading(false);
                    //     }
                    // })();
                }
                // else {
                //     setInitialLoading(false);
                // }
            } else {
                console.warn('Failed to fetch available avatars:', result.message);
                // 使用默认模型
                setAvailableAvatars(defaultAiModels);
                if (!selectedModel) {
                    setSelectedModel(defaultAiModels[0].id);
                }
                // setInitialLoading(false); // 暂时注释掉
            }
        } catch (error) {
            console.error('Error fetching available avatars:', error);
            // 使用默认模型
            setAvailableAvatars(defaultAiModels);
            if (!selectedModel) {
                setSelectedModel(defaultAiModels[0].id);
            }
            // setInitialLoading(false); // 暂时注释掉
        } finally {
            setLoadingAvatars(false);
        }
    };

    // 实际执行Avatar切换的内部函数
    const executeModelSwitch = async (modelId) => {
        // 记录是否之前已连接
        const wasConnected = videoAvatarRef.current && videoAvatarRef.current.isConnected();

        // 增加切换计数
        switchingCountRef.current += 1;
        setSwitchingModel(true);
        
        try {
            // 在切换avatar前，先断开当前的WebRTC连接
            if (wasConnected) {
                console.log('Disconnecting current WebRTC connection before switching avatar...');
                await videoAvatarRef.current.stopConnection();  // 等待disconnect完成
                // 给更多时间让连接完全断开并通知Backend，避免端口冲突
                await new Promise(resolve => setTimeout(resolve, 1000));
            }

            console.log(`Starting avatar switch to: ${modelId}`);
            const result = await adminService.startAvatar(modelId);
            
            if (result.success) {
                setSelectedModel(modelId);
                console.log(`Avatar start request accepted: ${modelId}`);
                
                // 检查avatar启动响应中的状态，判断是否需要等待
                const isNewInstance = result.data?.is_new_instance === true;
                const connections = result.data?.connections || 1;
                
                if (isNewInstance) {
                    // 新启动的实例，需要等待完全ready
                    console.log(`New avatar instance starting (connections: ${connections}), waiting for it to be fully ready...`);
                    const isReady = await waitForAvatarReady(60000, 1000);
                    
                    if (isReady) {
                        console.log('Avatar is fully loaded and ready!');
                    } else {
                        console.warn('Avatar service did not become ready within timeout, but continuing...');
                        alert('Avatar is still loading. Please wait a bit longer before connecting (usually takes 40-60 seconds for first load).');
                    }
                } else {
                    // 复用现有实例，也需要短暂等待以确保服务稳定
                    console.log(`Reusing existing avatar instance (connections: ${connections}), verifying readiness...`);
                    // 复用实例也进行快速健康检查，确保服务可用
                    await new Promise(resolve => setTimeout(resolve, 500));
                    const isReady = await checkWebRTCHealth();
                    if (!isReady) {
                        console.warn('Reused avatar health check failed, waiting a bit longer...');
                        await new Promise(resolve => setTimeout(resolve, 2000));
                    }
                }
                
                // 如果之前已连接，自动重新连接
                if (wasConnected) {
                    console.log('Auto-reconnecting to avatar...');
                    // 对于新实例，给更多时间；对于复用实例，也给足够时间确保稳定
                    const reconnectDelay = isNewInstance ? 4000 : 2000;
                    console.log(`Waiting ${reconnectDelay}ms before reconnecting...`);
                    setTimeout(async () => {
                        if (videoAvatarRef.current) {
                            // 重连前再次验证服务可用性
                            const finalCheck = await checkWebRTCHealth();
                            if (finalCheck) {
                                console.log('Final health check passed, connecting now...');
                                videoAvatarRef.current.startConnection();
                            } else {
                                console.warn('Final health check failed, retrying in 2s...');
                                // 如果健康检查失败，再等2秒重试
                                setTimeout(() => {
                                    if (videoAvatarRef.current) {
                                        videoAvatarRef.current.startConnection();
                                    }
                                }, 2000);
                            }
                        }
                    }, reconnectDelay);
                }
            } else {
                console.error('Failed to switch avatar:', result.message);
                alert(`Failed to switch avatar: ${result.message}`);
            }
        } catch (error) {
            console.error('Error switching avatar:', error);
            alert(`Error switching avatar: ${error.message}`);
        } finally {
            // 减少切换计数，只有当计数归零时才隐藏加载提示
            switchingCountRef.current -= 1;
            if (switchingCountRef.current <= 0) {
                switchingCountRef.current = 0; // 确保不会变成负数
                setSwitchingModel(false);
            }
        }
    };

    // 切换Avatar模型（带防抖）
    const handleModelSwitch = (modelId) => {
        if (modelId === selectedModel) return;

        // ⚠️ 暂时注释掉初始加载相关逻辑
        // // 如果正在初始加载，取消初始加载状态（用户主动切换）
        // if (initialLoading) {
        //     setInitialLoading(false);
        // }

        // 保存待切换的模型ID
        pendingModelRef.current = modelId;

        // 立即显示加载状态
        if (!switchingModel) {
            setSwitchingModel(true);
        }

        // 清除之前的防抖定时器
        if (switchDebounceTimerRef.current) {
            clearTimeout(switchDebounceTimerRef.current);
        }

        // 设置新的防抖定时器（800ms）
        switchDebounceTimerRef.current = setTimeout(() => {
            const targetModelId = pendingModelRef.current;
            if (targetModelId && targetModelId !== selectedModel) {
                console.log(`Debounced switch to: ${targetModelId}`);
                executeModelSwitch(targetModelId);
            } else {
                // 如果最终选择的模型和当前相同，取消加载状态
                setSwitchingModel(false);
            }
            switchDebounceTimerRef.current = null;
        }, 800);
    };

    // 组件加载时获取Avatar列表
    useEffect(() => {
        fetchAvailableAvatars();
    }, []);

    // 组件卸载时清理防抖定时器
    useEffect(() => {
        return () => {
            if (switchDebounceTimerRef.current) {
                clearTimeout(switchDebounceTimerRef.current);
            }
        };
    }, []);

    return (
        <div style={{
            flex: 6,
            background: themeStyles?.chatListBackground || '#F7F9FB',
            borderRadius: 16,
            margin: 8,
            padding: 16,
            display: 'flex',
            flexDirection: 'column',
            position: 'relative',
            transition: 'all 0.3s ease'
        }}>
            {/* 左上角 AI 模型選擇 */}
            <div style={{ position: 'absolute', top: 16, left: 16, zIndex: 50 }}>
                <div style={{ position: 'relative' }}>
                    <select
                        value={selectedModel}
                        onChange={(e) => handleModelSwitch(e.target.value)}
                        disabled={loadingAvatars}
                        style={{
                            padding: '8px 12px',
                            borderRadius: 8,
                            border: `1px solid ${themeStyles?.inputBorder || '#E2E2E2'}`,
                            background: themeStyles?.inputBackground || '#fff',
                            fontSize: 14,
                            fontWeight: 500,
                            color: themeStyles?.inputColor || '#333',
                            cursor: loadingAvatars ? 'not-allowed' : 'pointer',
                            minWidth: 140,
                            boxShadow: themeStyles?.shadow || '0 2px 8px rgba(0,0,0,0.1)',
                            appearance: 'none',
                            backgroundImage: `url("data:image/svg+xml;charset=UTF-8,%3csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3e%3cpolyline points='6,9 12,15 18,9'%3e%3c/polyline%3e%3c/svg%3e")`,
                            backgroundRepeat: 'no-repeat',
                            backgroundPosition: 'right 8px center',
                            backgroundSize: '16px',
                            paddingRight: '32px',
                            transition: 'all 0.3s ease',
                            opacity: loadingAvatars ? 0.6 : 1
                        }}
                    >
                        {loadingAvatars ? (
                            <option value="">Loading avatars...</option>
                        ) : availableAvatars.length > 0 ? (
                            availableAvatars.map(model => (
                                <option key={model.id} value={model.id}>
                                    {model.name}
                                </option>
                            ))
                        ) : (
                            <option value="">No avatars available</option>
                        )}
                    </select>

                    {/* 切换状态指示器 */}
                    {switchingModel && (
                        <div style={{
                            position: 'absolute',
                            top: '50%',
                            right: '40px',
                            transform: 'translateY(-50%)',
                            width: 16,
                            height: 16,
                            border: '2px solid #e0e0e0',
                            borderTop: '2px solid #1976d2',
                            borderRadius: '50%',
                            animation: 'spin 1s linear infinite'
                        }}></div>
                    )}

                    <div style={{
                        position: 'absolute',
                        top: '100%',
                        left: 0,
                        background: themeStyles?.inputBackground || '#fff',
                        borderRadius: 8,
                        boxShadow: '0 4px 16px rgba(0,0,0,0.15)',
                        padding: '8px 0',
                        marginTop: 4,
                        minWidth: 200,
                        display: 'none'
                    }}>
                        {availableAvatars.map(model => (
                            <div key={model.id} style={{
                                padding: '8px 12px',
                                fontSize: 12,
                                color: themeStyles?.placeholderColor || '#666',
                                borderBottom: '1px solid #f0f0f0'
                            }}>
                                {model.description}
                            </div>
                        ))}
                    </div>
                </div>
            </div>



            {/* 虛擬導師大頭像（改為方形視頻流+連接按鈕） */}
            <div style={{
                flex: 1,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                minHeight: 0,
                minWidth: 0
            }}>
                {/* ⚠️ 暂时移除initialLoading prop */}
                <VideoAvatar ref={videoAvatarRef} switchingAvatar={switchingModel} /* initialLoading={initialLoading} */ />
            </div>
        </div>
    );
}

export default HomeChatList; 