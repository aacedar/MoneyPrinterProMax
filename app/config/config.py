import os
import shutil
import socket

import toml
import yaml
from loguru import logger

root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
config_yaml_file = f"{root_dir}/config.yaml"


def load_config():

    if os.path.isdir(config_yaml_file):
        shutil.rmtree(config_yaml_file)

    try:
        # 优先加载 YAML；若不存在则 fallback 到 TOML；两者都不存在则从 example 复制
        if os.path.isfile(config_yaml_file):
            logger.info(f"load config from yaml: {config_yaml_file}")
            with open(config_yaml_file, "r", encoding="utf-8") as fp:
                return yaml.safe_load(fp) or {}
    except Exception as e:
        logger.warning(f"load config failed: {str(e)}, try to load as utf-8-sig")
        ValueError(f"load config failed: {str(e)}")


def save_config():
    """
    优先写入 YAML；若 YAML 文件不存在，保持对 TOML 的写回（向后兼容）。
    """
    _cfg["app"] = app
    _cfg["azure"] = azure
    _cfg["siliconflow"] = siliconflow
    _cfg["ui"] = ui

    if os.path.isfile(config_yaml_file):
        with open(config_yaml_file, "w", encoding="utf-8") as f:
            yaml.safe_dump(_cfg, f, allow_unicode=True, sort_keys=False)
        return

    with open(config_file, "w", encoding="utf-8") as f:
        f.write(toml.dumps(_cfg))


_cfg = load_config()
app = _cfg.get("app", {})
whisper = _cfg.get("whisper", {})
proxy = _cfg.get("proxy", {})
azure = _cfg.get("azure", {})
siliconflow = _cfg.get("siliconflow", {})
ui = _cfg.get(
    "ui",
    {
        "hide_log": False,
    },
)

hostname = socket.gethostname()

log_level = _cfg.get("log_level", "DEBUG")
listen_host = _cfg.get("listen_host", "0.0.0.0")
listen_port = _cfg.get("listen_port", 8080)
project_name = _cfg.get("project_name", "MoneyPrinterProMax")
project_description = _cfg.get(
    "project_description",
    "<a href='https://github.com/harry0703/MoneyPrinterProMax'>https://github.com/harry0703/MoneyPrinterProMax</a>",
)
project_version = _cfg.get("project_version", "1.2.6")
reload_debug = False

imagemagick_path = app.get("imagemagick_path", "")
if imagemagick_path and os.path.isfile(imagemagick_path):
    os.environ["IMAGEMAGICK_BINARY"] = imagemagick_path

ffmpeg_path = app.get("ffmpeg_path", "")
if ffmpeg_path and os.path.isfile(ffmpeg_path):
    os.environ["IMAGEIO_FFMPEG_EXE"] = ffmpeg_path

logger.info(f"{project_name} v{project_version}")
