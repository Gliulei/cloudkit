# -*- coding: utf-8 -*-
# owner: shenyi

from core import access_key_id, access_key_secret, logger

from huaweicloudsdkcore.auth.credentials import GlobalCredentials, BaseCredentials
from huaweicloudsdkiam.v3.region.iam_region import IamRegion
from huaweicloudsdkcore.exceptions import exceptions
from huaweicloudsdkiam.v3 import *

from huaweicloudecs.v2 import *

class Iam:
    
    @staticmethod
    def get_project_id(region_id):
        """
        Docs： https://console.huaweicloud.com/apiexplorer/#/openapi/IAM/sdk?api=KeystoneListProjects
        :param region_id:
        :param endpoint:
        :return:
        """
       
        credentials = GlobalCredentials(access_key_id, access_key_secret)

        client = IamClient.new_builder() \
            .with_credentials(credentials) \
            .with_region(IamRegion.value_of(region_id)) \
            .build()

        try:
            request = KeystoneListProjectsRequest(name=region_id)
            response = client.keystone_list_projects(request)
            logger.info("projects:{}".format(response.projects))
            
            return response.projects[0].id
        except exceptions.ClientRequestException as e:
            print(e.status_code)
            print(e.request_id)
            print(e.error_code)
            print(e.error_msg)


class Client:
    @staticmethod
    def ecs_client(region_id):
        """
        AK&SK 初始化ecs client
        """
        project_id = Iam.get_project_id(region_id)
        credentials = BaseCredentials(access_key_id, access_key_secret, project_id)
        client = EcsClient.new_builder() \
            .with_credentials(credentials) \
            .with_region(region_id) \
            .build()
            
        return client
        
        