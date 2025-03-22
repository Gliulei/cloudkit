# -*- coding: utf-8 -*-
# owner: shenyi

from manager.cloud_provider import alicloud
from manager.cloud_provider import tencentcloud
from manager.cloud_provider import huaweicloud
from manager.cloud_provider import awscloud

def build_cloud_provider(name):
    
    if name == "alicloud":
        return alicloud.Ecs
    elif name == "tencentcloud":
        return tencentcloud.Cvm
    elif name == "huaweicloud":
        return huaweicloud.Ecs
    elif name == "awscloud":
        return awscloud.Ec2
    else:
        raise ValueError("Invalid cloud provider name")