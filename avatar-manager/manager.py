"""Avatar Manager - 核心管理模块"""

import subprocess
import os
import signal
import time
import logging
from typing import Dict, Optional
from datetime import datetime
import psutil

from config import (
    MAX_AVATARS, PRIMARY_GPU, BACKUP_GPU, BASE_PORT,
    AVATAR_CONFIG, LIP_SYNC_PATH, STARTUP_TIMEOUT,
    LOG_FILE, LOG_LEVEL, CONDA_INIT, CONDA_ENV
)

# 配置日志
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('AvatarManager')


class AvatarInstance:
    """Avatar实例类"""
    
    def __init__(self, avatar_id: str, port: int, gpu_id: int, process: subprocess.Popen, real_avatar_name: str = None):
        self.avatar_id = avatar_id  # 实例ID (g_user_1)
        self.real_avatar_name = real_avatar_name or avatar_id  # 真实名称 (g)
        self.port = port
        self.gpu_id = gpu_id
        self.process = process
        self.pid = process.pid
        self.start_time = datetime.now()
        self.last_activity = datetime.now()
        self.connections = 0
    
    def is_running(self) -> bool:
        """检查进程是否运行"""
        return self.process.poll() is None
    
    def get_info(self) -> dict:
        """获取实例信息"""
        return {
            'avatar_id': self.avatar_id,
            'port': self.port,
            'gpu': self.gpu_id,
            'pid': self.pid,
            'running': self.is_running(),
            'start_time': self.start_time.isoformat(),
            'uptime_seconds': (datetime.now() - self.start_time).total_seconds(),
            'webrtc_url': f'http://localhost:{self.port}/offer',
            'connections': self.connections
        }
    
    def update_activity(self):
        """更新最后活动时间"""
        self.last_activity = datetime.now()
    
    def get_idle_seconds(self) -> float:
        """获取空闲时间（秒）"""
        return (datetime.now() - self.last_activity).total_seconds()


class AvatarManager:
    """Avatar管理器"""
    
    def __init__(self, max_instances: int = MAX_AVATARS, primary_gpu: int = PRIMARY_GPU):
        self.max_instances = max_instances
        self.primary_gpu = primary_gpu
        self.backup_gpu = BACKUP_GPU
        self.instances: Dict[str, AvatarInstance] = {}
        self.base_port = BASE_PORT
        
        logger.info(f"Avatar Manager 初始化")
        logger.info(f"  最大实例数: {self.max_instances}")
        logger.info(f"  主GPU: {self.primary_gpu}")
        logger.info(f"  起始端口: {self.base_port}")
    
    def _allocate_port(self) -> int:
        """分配端口"""
        used_ports = {inst.port for inst in self.instances.values()}
        for i in range(self.max_instances):
            port = self.base_port + i
            if port not in used_ports:
                return port
        raise Exception("无可用端口")
    
    def _build_command(self, avatar_id: str, port: int, real_avatar_name: str = None) -> str:
        """构建启动命令（使用conda环境）
        
        Args:
            avatar_id: 实例ID（如 g_user_1）
            port: 端口号
            real_avatar_name: 真实Avatar名称（如 g），如果为None则使用avatar_id
        """
        # 使用真实Avatar名称，而不是实例ID
        actual_avatar_name = real_avatar_name if real_avatar_name else avatar_id
        
        # 构建Python命令参数
        python_args = [
            'app.py',
            '--transport', AVATAR_CONFIG['transport'],
            '--model', AVATAR_CONFIG['model'],
            '--avatar_id', actual_avatar_name,  # 使用真实Avatar名称
            '--max_session', str(AVATAR_CONFIG['max_session']),
            '--listenport', str(port),
            '--tts', AVATAR_CONFIG['tts'],
            '--TTS_SERVER', AVATAR_CONFIG['tts_server']
        ]
        
        # 构建完整的bash命令，激活conda环境后执行
        cmd = f"source {CONDA_INIT} && conda activate {CONDA_ENV} && python {' '.join(python_args)}"
        return cmd
    
    def start(self, avatar_id: str, force_gpu: Optional[int] = None, real_avatar_name: str = None) -> dict:
        """启动Avatar实例
        
        Args:
            avatar_id: 实例ID（如 g_user_1）
            force_gpu: 强制使用的GPU
            real_avatar_name: 真实Avatar名称（如 g）
        """
        logger.info(f"请求启动Avatar: {avatar_id} (真实名称: {real_avatar_name or avatar_id})")
        
        # 检查是否已存在
        if avatar_id in self.instances:
            logger.info(f"Avatar {avatar_id} 已在运行")
            return self.get_info(avatar_id)
        
        # 检查数量限制
        if len(self.instances) >= self.max_instances:
            raise Exception(f"已达到最大限制: {self.max_instances}个Avatar")
        
        # 分配资源
        port = self._allocate_port()
        gpu_id = force_gpu if force_gpu is not None else self.primary_gpu
        
        # 构建启动命令（传递真实Avatar名称）
        cmd = self._build_command(avatar_id, port, real_avatar_name)
        
        # 设置环境变量
        env = os.environ.copy()
        env['CUDA_VISIBLE_DEVICES'] = str(gpu_id)
        
        logger.info(f"启动Avatar {avatar_id}")
        logger.info(f"  端口: {port}")
        logger.info(f"  GPU: {gpu_id}")
        logger.info(f"  Conda环境: {CONDA_ENV}")
        logger.debug(f"  命令: {cmd}")
        
        # 创建Avatar专属日志文件（使用绝对路径，因为进程在lip-sync目录运行）
        log_dir = os.path.abspath(os.path.dirname(LOG_FILE))
        log_file_path = os.path.join(log_dir, f'avatar_{avatar_id}_{port}.log')
        
        # 在命令中添加输出重定向（使用绝对路径）
        cmd_with_redirect = f"{cmd} >> {log_file_path} 2>&1"
        
        try:
            # 启动进程（使用bash执行conda命令），输出重定向到日志文件
            process = subprocess.Popen(
                cmd_with_redirect,
                cwd=LIP_SYNC_PATH,
                env=env,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                shell=True,
                executable='/bin/bash'
            )
            
            # 等待一小段时间确认启动
            time.sleep(2)
            
            if process.poll() is not None:
                # 进程已退出，启动失败
                # 读取日志文件的最后几行
                try:
                    with open(log_file_path, 'r') as f:
                        lines = f.readlines()
                        error_msg = ''.join(lines[-10:])  # 最后10行
                except:
                    error_msg = "无法读取日志"
                raise Exception(f"Avatar启动失败，查看日志: {log_file_path}\n{error_msg[:500]}")
            
            # 创建实例对象（保存真实Avatar名称）
            instance = AvatarInstance(avatar_id, port, gpu_id, process, real_avatar_name)
            self.instances[avatar_id] = instance
            
            logger.info(f" Avatar {avatar_id} 启动成功 (PID: {process.pid})")
            
            return instance.get_info()
            
        except Exception as e:
            logger.error(f" 启动Avatar {avatar_id} 失败: {e}")
            raise
    
    def stop(self, avatar_id: str, force: bool = True):
        """停止Avatar实例并立即释放GPU显存（默认强制关闭）"""
        logger.info(f"请求停止Avatar: {avatar_id} (force={force})")
        
        if avatar_id not in self.instances:
            raise Exception(f"Avatar {avatar_id} 不存在")
        
        instance = self.instances[avatar_id]
        port = instance.port  # 保存端口号用于删除log文件
        
        try:
            # 强制终止整个进程树（包括所有子进程）
            logger.info(f" 强制终止Avatar {avatar_id} (PID: {instance.pid}) 及其子进程")
            try:
                parent = psutil.Process(instance.pid)
                children = parent.children(recursive=True)
                
                # 先杀所有子进程
                for child in children:
                    try:
                        logger.info(f"   杀死子进程 PID: {child.pid}")
                        os.kill(child.pid, signal.SIGKILL)
                    except:
                        pass
                
                # 再杀父进程
                os.kill(instance.pid, signal.SIGKILL)
            except:
                # 如果psutil失败，直接用系统命令
                import subprocess
                subprocess.run(['pkill', '-9', '-f', f'app.py.*{port}'], check=False)
            
            # 等待GPU显存完全释放
            logger.info(f" 等待3秒让GPU显存完全释放...")
            time.sleep(3)
            
            # 清理log文件
            log_dir = os.path.abspath(os.path.dirname(LOG_FILE))
            log_file_path = os.path.join(log_dir, f'avatar_{avatar_id}_{port}.log')
            if os.path.exists(log_file_path):
                try:
                    os.remove(log_file_path)
                    logger.info(f" 已删除log文件: {log_file_path}")
                except Exception as log_err:
                    logger.warning(f" 删除log文件失败: {log_err}")
            else:
                logger.info(f" log文件不存在，无需删除: {log_file_path}")
            
            # 从列表中移除
            del self.instances[avatar_id]
            logger.info(f" Avatar {avatar_id} 已停止，GPU显存已释放")
            
        except ProcessLookupError:
            # 进程已不存在
            #  暂时注释掉自动删除log（用于调试）
            # log_dir = os.path.abspath(os.path.dirname(LOG_FILE))
            # log_file_path = os.path.join(log_dir, f'avatar_{avatar_id}_{port}.log')
            # if os.path.exists(log_file_path):
            #     try:
            #         os.remove(log_file_path)
            #         logger.info(f" 已删除log文件: {log_file_path}")
            #     except:
            #         pass
            
            del self.instances[avatar_id]
            logger.info(f"Avatar {avatar_id} 进程已不存在")
        except Exception as e:
            logger.error(f" 停止Avatar {avatar_id} 失败: {e}")
            raise
    
    def stop_all(self):
        """停止所有Avatar"""
        logger.info("停止所有Avatar实例")
        avatar_ids = list(self.instances.keys())
        for avatar_id in avatar_ids:
            try:
                self.stop(avatar_id)
            except Exception as e:
                logger.error(f"停止 {avatar_id} 失败: {e}")
    
    def restart(self, avatar_id: str) -> dict:
        """重启Avatar"""
        logger.info(f"重启Avatar: {avatar_id}")
        
        if avatar_id not in self.instances:
            raise Exception(f"Avatar {avatar_id} 不存在")
        
        # 保存GPU配置和真实Avatar名称
        gpu_id = self.instances[avatar_id].gpu_id
        real_avatar_name = self.instances[avatar_id].real_avatar_name
        logger.info(f"  保留真实Avatar名称: {real_avatar_name}")
        
        # 停止
        self.stop(avatar_id)
        
        # 启动（使用真实Avatar名称）
        return self.start(avatar_id, force_gpu=gpu_id, real_avatar_name=real_avatar_name)
    
    def get_info(self, avatar_id: str) -> Optional[dict]:
        """获取Avatar信息"""
        if avatar_id not in self.instances:
            return None
        return self.instances[avatar_id].get_info()
    
    def list_all(self) -> list:
        """列出所有Avatar"""
        return [inst.get_info() for inst in self.instances.values()]
    
    def get_status(self) -> dict:
        """获取系统状态"""
        running_count = len(self.instances)
        available = self.max_instances - running_count
        
        # GPU使用情况
        gpu_usage = {}
        for inst in self.instances.values():
            gpu_id = inst.gpu_id
            gpu_usage[gpu_id] = gpu_usage.get(gpu_id, 0) + 1
        
        return {
            'running': running_count,
            'max': self.max_instances,
            'available': available,
            'utilization': f"{running_count}/{self.max_instances}",
            'gpu_distribution': gpu_usage,
            'avatars': self.list_all()
        }
    
    def health_check(self):
        """健康检查"""
        logger.info("执行健康检查")
        
        for avatar_id, instance in list(self.instances.items()):
            if not instance.is_running():
                logger.warning(f" Avatar {avatar_id} 进程异常退出，尝试重启")
                try:
                    self.restart(avatar_id)
                except Exception as e:
                    logger.error(f"重启 {avatar_id} 失败: {e}")
    
    def cleanup_idle(self, idle_timeout: int):
        """清理空闲实例"""
        if idle_timeout <= 0:
            return
        
        logger.info(f"检查空闲实例 (超时: {idle_timeout}秒)")
        
        for avatar_id, instance in list(self.instances.items()):
            idle_seconds = instance.get_idle_seconds()
            if idle_seconds > idle_timeout:
                logger.info(f"清理空闲Avatar {avatar_id} (空闲: {idle_seconds:.0f}秒)")
                try:
                    self.stop(avatar_id)
                except Exception as e:
                    logger.error(f"清理 {avatar_id} 失败: {e}")


# 全局管理器实例
_manager = None

def get_manager() -> AvatarManager:
    """获取全局管理器实例"""
    global _manager
    if _manager is None:
        _manager = AvatarManager()
    return _manager


