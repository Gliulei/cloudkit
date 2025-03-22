# -*- coding: utf-8 -*-
# owner: shenyi

from .config import Config
from .log import Logger

config = Config(".env")
logger = Logger(name="cloud_ecs", log_file=config.get("log_path")).get_logger()