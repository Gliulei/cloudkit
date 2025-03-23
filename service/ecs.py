# -*- coding: utf-8 -*-
# owner: shenyi

from dto.instance import *
from core import Logger, config
from manager.cloud_provider import build_cloud_provider
import asyncio

class Ecs:
    
    def __init__(self):
        self.logger = Logger('Ecs').get_logger()
        self.config = config
        self.provider = build_cloud_provider(config.get('cloud_provider'))
    
    async def create_instance(self, r: CreateInstanceRequest):
        
       await self.provider.create_instance(r)
        
        
        
# 使用示例
if __name__ == "__main__":
    ecs = Ecs()    
    asyncio.run(ecs.create_instance(CreateInstanceRequest(name='test', instance_type='ecs.g6.large', region='cn-beijing', zone='cn-beijing-h', image_id='centos_7_06_64_20G_alibase_20190624.vhd', password='12345678')))