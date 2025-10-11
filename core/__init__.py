# -*- coding: utf-8 -*-
# owner: shenyi

from .config import Config
from .log import Logger

config = Config(".env")
logger = Logger(name="cloud_ecs", log_file=config.get("log_path")).get_logger()
access_key_id = config.get("access_key_id")
access_key_secret = config.get("access_key_secret")