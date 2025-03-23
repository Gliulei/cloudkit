# -*- coding: utf-8 -*-
# owner: shenyi

from manager.cloud_provider.base_provider import BaseProvider
from dto.instance import *
from manager.cloud_provider.cloud_response import *


class Ecs(BaseProvider):
    
    @staticmethod
    async def create_instance(r: CreateInstanceRequest)-> CreateResponse:
        """
        Docs: https://next.api.aliyun.com/api/Ecs/2014-05-26/RunInstances
        
        :param r:
        :return:
        """
        print("aaaaaaaaaaaaaaa")
        pass