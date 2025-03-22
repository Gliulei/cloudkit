# -*- coding: utf-8 -*-
# owner: shenyi

from dto.instance import *
from core import Logger, config
from manager.cloud_provider import build_cloud_provider

class Ecs:
    
    def __init__(self):
        self.logger = Logger('Ecs').get_logger()
        self.config = config.Config()
        self.provider = build_cloud_provider(config.get('cloud_provider'))
    
    async def create_instance(self, r: CreateInstanceRequest):
        
        self.provider.create_instancery(r)