# -*- coding: utf-8 -*-
# tests/test_aliyun_ecs.py
# pytest tests/test_aliyun_ecs.py::TestAliyunEcs::test_create_instance_success -v
# windows: pytest.exe .\tests\test_aliyun_ecs.py::TestAliyunEcs::test_delete_instance_success -v

import unittest
from unittest.mock import AsyncMock, MagicMock
from src.providers.aliyun.ecs import Ecs
from src.models.instance import (
    CreateInstanceRequest,
    DeleteInstanceRequest,
    InstanceTypeRequest,
    AvailableInstanceTypeRequest,
)
from src.models.responses import (
    CreateResponse,
    DeleteResponse,
    InstanceTypeResponse,
    AvailableZonesInstanceTypeResponse,
)


class TestAliyunEcs(unittest.IsolatedAsyncioTestCase):

    def setUp(self):
        # 创建一个 mock client（模拟 alibabacloud_ecs20140526.Client 实例）
        self.mock_client = MagicMock()

        # 注入 mock client，避免调用真实 Client.ecs_client()
        self.ecs = Ecs(
            region="cn-hangzhou",
            client=self.mock_client  # ← 关键：依赖注入
        )

    async def test_create_instance_success(self):
        # Arrange
        mock_response_body = MagicMock()
        mock_response_body.instance_id_sets.instance_id_set = ["i-12345"]
        mock_response = MagicMock(body=mock_response_body)

        self.mock_client.run_instances_with_options_async = AsyncMock(return_value=mock_response)

        request = CreateInstanceRequest(
            image_id="img-abc",
            host_name="test-instance",
            instance_type="ecs.g7.large",
            region_id="cn-hangzhou",
            internet_max_bandwidth_out=10,
        )

        # Act
        result = await self.ecs.create_instance(request)

        # Assert
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.instance_ids, ["i-12345"])

    async def test_create_instance_failure(self):
        # Arrange
        self.mock_client.run_instances_with_options_async = AsyncMock(
            side_effect=Exception("Invalid image ID")
        )

        request = CreateInstanceRequest(
            image_id="img-abc",
            instance_type="ecs.g7.large",
            region_id="cn-hangzhou",
            internet_max_bandwidth_out=10,
        )

        # Act
        result = await self.ecs.create_instance(request)

        # Assert
        self.assertEqual(result.status_code, 400)
        self.assertIn("Invalid image ID", result.message)
        self.assertEqual(result.instance_ids, [])

    async def test_delete_instance_success(self):
        # Arrange
        self.mock_client.delete_instance_with_options_async = AsyncMock()

        request = DeleteInstanceRequest(
            region_id="cn-hangzhou",
            instance_id="i-12345"
        )

        # Act
        result = await self.ecs.delete_instance(request)

        # Assert
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.message, "success")

    async def test_delete_instance_failure(self):
        # Arrange
        self.mock_client.delete_instance_with_options_async = AsyncMock(
            side_effect=Exception("Instance not found")
        )

        request = DeleteInstanceRequest(instance_id="i-invalid")

        # Act
        result = await self.ecs.delete_instance(request)

        # Assert
        self.assertEqual(result.status_code, 400)
        self.assertIn("Instance not found", result.message)

    async def test_list_instance_types_success(self):
        # Arrange
        mock_it = MagicMock()
        mock_it.memory_size = 8
        mock_it.instance_type_id = "ecs.g7.large"
        mock_it.cpu_core_count = 2
        mock_it.cpu_architecture = "x86_64"

        mock_response_body = MagicMock()
        mock_response_body.instance_types.instance_type = [mock_it]
        mock_response = MagicMock(body=mock_response_body)

        self.mock_client.describe_instance_types_with_options_async = AsyncMock(return_value=mock_response)

        request = InstanceTypeRequest(
            cpu_architecture="x86_64",
            mini_cpu_core_count=2,
            mini_memory_size=4
        )

        # Act
        result = await self.ecs.list_instance_types(request)

        # Assert
        self.assertEqual(result.status_code, 200)
        self.assertEqual(len(result.instance_spec), 1)
        spec = result.instance_spec[0]
        self.assertEqual(spec.instance_type_id, "ecs.g7.large")
        self.assertEqual(spec.memory_size, 8)
        self.assertEqual(spec.cpu_core_count, 2)

    async def test_list_available_instance_types_success(self):
        # Arrange
        mock_supported = MagicMock()
        mock_supported.status = "Available"
        mock_supported.value = "ecs.g7.large"

        mock_resource = MagicMock()
        mock_resource.supported_resources.supported_resource = [mock_supported]

        mock_zone = MagicMock()
        mock_zone.zone_id = "cn-hangzhou-i"
        mock_zone.available_resources.available_resource = [mock_resource]

        mock_response_body = MagicMock()
        mock_response_body.available_zones.available_zone = [mock_zone]
        mock_response = MagicMock(body=mock_response_body)

        self.mock_client.describe_available_resource_with_options_async = AsyncMock(return_value=mock_response)

        request = AvailableInstanceTypeRequest(
            zone_id="cn-hangzhou-i",
            disk_category="cloud_essd"
        )

        # Act
        result = await self.ecs.list_available_instance_types(request)

        # Assert
        self.assertEqual(result.status_code, 200)
        self.assertEqual(len(result.available_zone), 1)
        az = result.available_zone[0]
        self.assertEqual(az.zone_id, "cn-hangzhou-i")
        self.assertEqual(az.instance_type_id, "ecs.g7.large")
        self.assertTrue(az.available)

    async def test_list_available_instance_types_empty(self):
        mock_response_body = MagicMock()
        mock_response_body.available_zones.available_zone = []
        mock_response = MagicMock(body=mock_response_body)

        self.mock_client.describe_available_resource_with_options_async = AsyncMock(return_value=mock_response)

        request = AvailableInstanceTypeRequest(zone_id="cn-hangzhou-i", disk_category="cloud_essd")
        result = await self.ecs.list_available_instance_types(request)

        self.assertEqual(len(result.available_zone), 0)

    async def test_list_available_instance_types_error(self):
        self.mock_client.describe_available_resource_with_options_async = AsyncMock(
            side_effect=Exception("API Quota exceeded")
        )

        request = AvailableInstanceTypeRequest(zone_id="cn-hangzhou-i", disk_category="cloud_essd")
        result = await self.ecs.list_available_instance_types(request)

        self.assertEqual(result.status_code, 400)
        self.assertIn("API Quota exceeded", result.message)