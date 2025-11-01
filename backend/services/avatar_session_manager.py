"""Avatar Session Manager - 管理用户Avatar会话和端口映射（支持Redis持久化）"""

from threading import Lock
import time
import httpx
import logging
import json
import os
import sys

# 导入统一端口配置
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from ports_config import get_avatar_manager_url

logger = logging.getLogger(__name__)

class AvatarSessionManager:
    """管理用户和Avatar端口的映射关系（支持Redis持久化）"""
    
    REDIS_KEY = "avatar:user_mappings"  # Redis中存储映射表的key
    
    def __init__(self):
        self.user_avatar_map = {}  # {user_id: {"avatar_id": str, "port": int, "instance_id": str, "timestamp": float}}
        self.port_user_map = {}    # {port: user_id} 反向映射
        self._lock = Lock()
        self._redis = None
        self._load_from_redis()  # 初始化时从Redis恢复映射
    
    def _get_redis(self):
        """懒加载Redis客户端"""
        if self._redis is None:
            try:
                from services.redis_client import redis_client
                self._redis = redis_client
            except Exception as e:
                logger.warning(f" Redis not available: {e}")
        return self._redis
    
    def _save_to_redis(self):
        """保存映射表到Redis"""
        redis = self._get_redis()
        if redis:
            try:
                # 将映射表序列化为JSON并保存到Redis
                data = json.dumps(self.user_avatar_map)
                redis.set(self.REDIS_KEY, data)
                logger.debug(f" Saved avatar mappings to Redis")
            except Exception as e:
                logger.warning(f" Failed to save to Redis: {e}")
    
    def _load_from_redis(self):
        """从Redis恢复映射表"""
        redis = self._get_redis()
        if redis:
            try:
                data = redis.get(self.REDIS_KEY)
                if data:
                    self.user_avatar_map = json.loads(data)
                    # 重建port_user_map
                    self.port_user_map = {}
                    for user_id, info in self.user_avatar_map.items():
                        user_id_int = int(user_id)  # JSON key是字符串，需要转换
                        self.port_user_map[info['port']] = user_id_int
                    logger.info(f" Restored {len(self.user_avatar_map)} avatar mappings from Redis")
                    return True
            except Exception as e:
                logger.warning(f" Failed to load from Redis: {e}")
        return False
    
    def set_user_avatar(self, user_id: int, avatar_id: str, port: int, instance_id: str = None):
        """设置用户的Avatar端口（支持实例ID）"""
        with self._lock:
            user_id_str = str(user_id)
            
            # 清理旧的端口映射
            if user_id_str in self.user_avatar_map:
                old_port = self.user_avatar_map[user_id_str].get('port')
                if old_port and old_port in self.port_user_map:
                    del self.port_user_map[old_port]
            
            # 设置新映射
            self.user_avatar_map[user_id_str] = {
                "avatar_id": avatar_id,
                "port": port,
                "instance_id": instance_id or avatar_id,
                "timestamp": time.time()
            }
            self.port_user_map[port] = user_id
            print(f" User {user_id} → Avatar {avatar_id} (instance: {instance_id}) on port {port}")
            
            # 保存到Redis
            self._save_to_redis()
    
    def get_user_port(self, user_id: int) -> int:
        """获取用户的Avatar端口"""
        with self._lock:
            session = self.user_avatar_map.get(str(user_id))
            if session:
                return session["port"]
            return None  # 返回None而不是默认端口，让调用者决定
    
    def get_user_avatar(self, user_id: int) -> dict:
        """获取用户的Avatar信息"""
        with self._lock:
            return self.user_avatar_map.get(str(user_id))
    
    def get_user_by_port(self, port: int) -> int:
        """根据端口获取用户ID"""
        with self._lock:
            return self.port_user_map.get(port)
    
    def remove_user(self, user_id: int):
        """移除用户会话"""
        with self._lock:
            user_id_str = str(user_id)
            if user_id_str in self.user_avatar_map:
                port = self.user_avatar_map[user_id_str].get('port')
                if port and port in self.port_user_map:
                    del self.port_user_map[port]
                del self.user_avatar_map[user_id_str]
                print(f"  Removed session for user {user_id}")
                
                # 保存到Redis
                self._save_to_redis()
    
    def clear_all(self):
        """清除所有会话"""
        with self._lock:
            self.user_avatar_map.clear()
            self.port_user_map.clear()
            print("  Cleared all avatar sessions")
            
            # 清除Redis中的数据
            redis = self._get_redis()
            if redis:
                try:
                    redis.delete(self.REDIS_KEY)
                    logger.debug("  Cleared avatar mappings from Redis")
                except Exception as e:
                    logger.warning(f" Failed to clear Redis: {e}")
    
    def get_all_mappings(self):
        """获取所有用户-Avatar映射"""
        with self._lock:
            return self.user_avatar_map.copy()
    
    def sync_from_avatar_manager(self, avatar_manager_url=None):
        """从Avatar Manager同步现有的实例映射（用于Backend重启后恢复映射）"""
        if avatar_manager_url is None:
            avatar_manager_url = get_avatar_manager_url()
        try:
            with httpx.Client(timeout=10.0) as client:
                response = client.get(f"{avatar_manager_url}/avatar/list")
                data = response.json()
                
                if data.get("status") == "success":
                    avatars = data.get("data", [])
                    synced_count = 0
                    
                    for avatar in avatars:
                        avatar_id = avatar.get("avatar_id", "")
                        port = avatar.get("port")
                        
                        # 解析instance_id格式：{avatar_name}_user_{user_id}
                        if "_user_" in avatar_id:
                            parts = avatar_id.split("_user_")
                            if len(parts) == 2:
                                avatar_name = parts[0]
                                try:
                                    user_id = int(parts[1])
                                    self.set_user_avatar(user_id, avatar_name, port, avatar_id)
                                    synced_count += 1
                                    logger.info(f" Synced: User {user_id} → {avatar_name} (port {port})")
                                except ValueError:
                                    logger.warning(f" Invalid user_id in avatar_id: {avatar_id}")
                    
                    if synced_count > 0:
                        logger.info(f" Synced {synced_count} avatar mappings from Avatar Manager")
                    else:
                        logger.info(" No avatar instances to sync from Avatar Manager")
                    return synced_count
                else:
                    logger.warning(f" Failed to sync: {data.get('message', 'Unknown error')}")
                    return 0
                    
        except Exception as e:
            logger.error(f" Error syncing from Avatar Manager: {e}")
            return 0


# 全局实例
_manager = AvatarSessionManager()

def get_avatar_session_manager() -> AvatarSessionManager:
    """获取全局Avatar会话管理器"""
    return _manager

