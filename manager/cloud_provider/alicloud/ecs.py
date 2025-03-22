# -*- coding: utf-8 -*-
# owner: shenyi

from manager.cloud_provider.base_provider import BaseProvider
from dto.instance import *
from manager.cloud_provider.cloud_response import *


class Ecs(BaseProvider):
    
    async def create_instance(self, r: CreateInstanceRequest)-> CreateResponse:
        """
        Docs: https://next.api.aliyun.com/api/Ecs/2014-05-26/RunInstances
        
        :param r:
        :return:
        """
        pass