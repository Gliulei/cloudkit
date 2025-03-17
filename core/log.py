# -*- coding: utf-8 -*-
# owner: shenyi

import logging
from logging.handlers import RotatingFileHandler


class Logger:
    def __init__(self, name, log_file=None, level=logging.DEBUG, max_bytes=1024 * 1024 * 1024, backup_count=3):
        """
        初始化日志类
        :param name: 日志记录器名称
        :param log_file: 日志文件路径（如果为 None，则仅输出到控制台）
        :param level: 日志级别
        :param max_bytes: 单个日志文件的最大大小（字节）
        :param backup_count: 保留的日志文件数量
        """
        self.logger = logging.getLogger(name)
        self.logger.setLevel(level)

        # 定义日志格式
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

        # 添加控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)

        # 如果指定了日志文件，添加文件处理器
        if log_file:
            file_handler = RotatingFileHandler(
                log_file,
                maxBytes=max_bytes,
                backupCount=backup_count
            )
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)

    def get_logger(self):
        """返回日志记录器"""
        return self.logger


if __name__ == "__main__":
    # 创建日志类实例
    logger = Logger(name="MyApp", log_file="app.log", max_bytes=1024).get_logger()

    # 记录日志
    logger.debug("This is a debug message")
    logger.info("This is an info message")
    logger.warning("This is a warning message")
    logger.error("This is an error message")
    logger.critical("This is a critical message")
