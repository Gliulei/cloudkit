# -*- coding: utf-8 -*-
# owner: shenyi

import os
from typing import Any, Optional, Dict

class Config:
    """
    用于管理环境变量的配置类。
    支持从环境变量中读取值，并提供类型转换和默认值的功能。
    """

    def __init__(self, env_file: Optional[str] = '.env'):
        """
        初始化 Config 类并加载 .env 文件（如果存在）。
        
        :param env_file: 环境变量文件路径，默认为 '.env'
        """
        if env_file and os.path.exists(env_file):
            with open(env_file) as f:
                for line in f:
                    # 忽略注释和空行
                    if line.startswith('#') or not line.strip():
                        continue
                    key, value = line.strip().split('=', 1)
                    os.environ[key.lower()] = value

    def get(self, key: str, default: Any = None, cast: type = str) -> Any:
        """
        获取指定的环境变量值，并进行类型转换。
        
        :param key: 环境变量的键名
        :param default: 如果环境变量不存在时的默认值
        :param cast: 要转换的目标类型
        :return: 转换后的环境变量值或默认值
        """
        value = os.getenv(key)

        if value is None:
            return default

        try:
            if cast == bool:
                # 特殊处理布尔类型
                return value.lower() in ('true', '1', 't', 'y', 'yes')
            elif cast == list:
                # 处理列表类型
                return [item.strip() for item in value.split(',')]
            else:
                return cast(value)
        except (ValueError, TypeError):
            return default

    def all(self) -> Dict[str, str]:
        """
        返回所有环境变量的字典。
        
        :return: 包含所有环境变量的字典
        """
        return dict(os.environ)

# 使用示例
if __name__ == "__main__":
    config = Config('.env')

    debug = config.get('DEBUG', default=False, cast=bool)
    database_url = config.get('DATABASE_URL', default='sqlite:///default.db', cast=str)
    allowed_hosts = config.get('ALLOWED_HOSTS', default='', cast=list)

    print(f"Debug mode: {debug}")
    print(f"Database URL: {database_url}")
    print(f"Allowed hosts: {allowed_hosts}")
    pass