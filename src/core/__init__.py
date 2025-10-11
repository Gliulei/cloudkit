# -*- coding: utf-8 -*-
# owner: shenyi
# file: src/core/__init__.py
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .app import ApplicationContext
    from .config import Config
    from .credentials import CloudCredentials  # 确保路径正确
    import logging

from .app import setup_app, ApplicationContext

# 导出全局实例，方便直接使用
from .app import get_config as config, get_logger as logger, get_credentials as credentials

# 为 IDE 和类型检查器提供静态类型提示
if TYPE_CHECKING:
    config: Config
    logger: logging.Logger
    credentials: CloudCredentials


__all__ = [
    'ApplicationContext',
    'setup_app',
    'config',      # ✅ 公共配置对象
    'logger',      # ✅ 公共日志器
    'credentials', # ✅ 公共凭据管理器
]
