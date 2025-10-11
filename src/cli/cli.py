# -*- coding: utf-8 -*-
# owner: shenyi
# src/cli/cli.py

from src.constants import PROVIDER_CREDENTIAL_META, SUPPORTED_PROVIDERS
from src.utils.env import read_env_file, write_env_file
from src.utils.mask import mask_secret
import click
from pathlib import Path
from src.core import setup_app, ApplicationContext
import importlib.metadata
from src import __version__
import os
from src.services.instance import InstanceService
from src.models.instance import CreateInstanceRequest, DeleteInstanceRequest

@click.group()
@click.option(
    "--env-file",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=None,
    help="指定 .env 文件路径（默认自动查找）",
)
@click.help_option('-h', '--help')  # ← 显式启用 -h
@click.pass_context
def cli(ctx, env_file: Path | None):
    """CloudKit CLI 工具 —— 多云资源管理命令行"""
    # ✅ 在 CLI 启动时初始化全局应用上下文
    app_ctx = setup_app(env_path=env_file)
    
    # 将上下文存入 Click 的 ctx.obj
    ctx.ensure_object(dict)
    ctx.obj["app"] = app_ctx  # 类型安全，结构清晰



@cli.command()
@click.option("--provider", "-p", type=click.Choice(["aliyun", "aws", "tencent", "huawei", "google"]), required=True)
@click.pass_context
def list_instances(ctx: click.Context, provider: str):
    """列出指定云厂商的所有实例"""
    app: ApplicationContext = ctx.obj["app"]
    logger = app.logger

    logger.info(f"Listing instances for provider: {provider}")

    service = InstanceService(provider)
    instances = service.list_instances()

    if not instances:
        click.echo(click.style("No instances found.", fg="yellow"))
        return

    for inst in instances:
        click.echo(f"• {inst}")
        
@cli.command()
@click.option("--provider", "-p", type=click.Choice(SUPPORTED_PROVIDERS), required=True)
@click.option("--instance-type", "-t", required=True, help="实例类型，如: ecs.g6.large")
@click.option("--image-id", "-i", required=True, help="镜像ID")
@click.option("--host-name", "-n", required=True, help="主机名")
@click.option("--zone-id", "-z", help="可用区ID（可选）")
@click.option("--launch-template-id", help="启动模板ID")
@click.option("--launch-template-version", default="1", help="启动模板版本")
@click.pass_context
def create_instance(ctx: click.Context, provider: str, instance_type: str, image_id: str, 
                   host_name: str, launch_template_id: str, 
                   launch_template_version: str):
    """创建云服务器实例"""
    app: ApplicationContext = ctx.obj["app"]
    logger = app.logger

    logger.info(f"Creating instance for provider: {provider}")
    
    # 构造请求对象
    request = CreateInstanceRequest(
        host_name=host_name,
        instance_type=instance_type,
        image_id=image_id,
        launch_template_id=launch_template_id or "",
        launch_template_version=launch_template_version,
        data_disk=[]
    )
    
    # 创建服务实例
    service = InstanceService(provider)
    
    try:
        response = service.create_instance(request)
        if response.status_code == 200:
            click.echo(click.style(f"✅ 实例创建成功!", fg="green"))
            if response.instance_ids:
                click.echo(f"实例ID: {', '.join(response.instance_ids)}")
        else:
            click.echo(click.style(f"❌ 实例创建失败: {response.message}", fg="red"))
    except Exception as e:
        click.echo(click.style(f"❌ 实例创建异常: {str(e)}", fg="red"))


@cli.command()
@click.option("--provider", "-p", type=click.Choice(SUPPORTED_PROVIDERS), required=True)
@click.option("--instance-id", "-i", required=True, help="实例ID")
@click.option("--zone-id", "-z", help="可用区ID（可选）")
@click.confirmation_option(prompt='确定要删除该实例吗?')
@click.pass_context
def delete_instance(ctx: click.Context, provider: str, instance_id: str, zone_id: str):
    """删除云服务器实例"""
    app: ApplicationContext = ctx.obj["app"]
    logger = app.logger

    logger.info(f"Deleting instance {instance_id} for provider: {provider}")

    
    # 构造请求对象
    request = DeleteInstanceRequest(
        instance_id=instance_id,
        zone_id=zone_id
    )
    
    # 创建服务实例
    service = InstanceService(provider)
    
    try:
        response = service.delete_instance(request)
        if response.status_code == 200:
            click.echo(click.style(f"✅ 实例删除成功!", fg="green"))
        elif response.status_code == 404:
            click.echo(click.style(f"❌ 实例未找到: {response.message}", fg="yellow"))
        else:
            click.echo(click.style(f"❌ 实例删除失败: {response.message}", fg="red"))
    except Exception as e:
        click.echo(click.style(f"❌ 实例删除异常: {str(e)}", fg="red"))
        
@cli.command(name="config")
@click.option("--list", "list_config", is_flag=True, help="列出当前已配置的云服务提供商")
@click.pass_context
def configure(ctx: click.Context, list_config: bool):
    """交互式配置云厂商凭据，或使用 --list 查看当前配置。"""
    app: ApplicationContext = ctx.obj["app"]
    config = app.config
    if list_config:
        click.echo("已配置的云服务提供商：")
        any_configured = False
        for provider in SUPPORTED_PROVIDERS:
            meta = PROVIDER_CREDENTIAL_META[provider]
            key = meta.get("key") or meta.get("credentials_file")
            value = config.get(key)
            if value:
                any_configured = True
                masked = mask_secret(value, meta["mask_len"])
                click.echo(f"  ✅ {provider:<10} ({meta['display_name']}: {masked})")
            else:
                click.echo(f"  ❌ {provider:<10} (未设置 {meta['display_name']})")

        if not any_configured:
            click.echo("  无任何云厂商凭据配置。")
            click.echo("\n运行 'cloudkit config' 开始配置。")

        click.echo(f"\n配置文件路径: {config.env_path}")
        return

    # ========== 交互式配置 ==========
    click.echo("CloudKit 配置向导")
    click.echo("=================")

    provider = click.prompt(
        "请选择云服务提供商",
        type=click.Choice(SUPPORTED_PROVIDERS),
        show_choices=True,
    )

    new_vars = {}
    meta = PROVIDER_CREDENTIAL_META[provider]

    if provider == "google":
        cred_file = click.prompt("Google 应用凭据 JSON 文件路径")
        cred_file = os.path.abspath(os.path.expanduser(cred_file))
        if not os.path.isfile(cred_file):
            click.echo(click.style("⚠️  警告：文件不存在", fg="yellow"))
        new_vars[meta["credentials_file"]] = cred_file
        new_vars[meta["project_id"]] = click.prompt("Project ID")
    else:
        new_vars[meta["key"]] = click.prompt(meta["display_name"])
        new_vars[meta["secret"]] = click.prompt("Secret", hide_input=True)
        if "region" in meta:
            default_region = {
                "aliyun": "cn-hangzhou",
                "aws": "us-east-1",
                "tencent": "ap-guangzhou",
            }.get(provider, "")
            new_vars[meta["region"]] = click.prompt("Region", default=default_region)
        if "project_id" in meta:
            new_vars[meta["project_id"]] = click.prompt("Project ID")

    # 读取并合并现有配置
    existing = read_env_file(config.env_path)
    existing.update(new_vars)

    # 写入
    write_env_file(config.env_path, existing)

    click.echo(click.style(f"\n✅ 凭据已保存到 {config.env_path}", fg="green"))
        

@cli.command()
def version():
    """显示 CloudKit CLI 的版本信息"""
    try:
        # 尝试从安装的包中获取版本（适用于 pip install 后）
        pkg_version = importlib.metadata.version("cloudkit")
    except importlib.metadata.PackageNotFoundError:
        # 未安装时回退到源码中的 __version__
        pkg_version = __version__

    click.echo(f"CloudKit CLI version: {pkg_version}")

if __name__ == "__main__":
    cli()