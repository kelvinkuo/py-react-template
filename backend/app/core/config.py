"""
应用配置模块
从 YAML 配置文件加载配置，所有配置项必须从配置文件读取
"""

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, ValidationError, computed_field
from sqlalchemy.engine import URL

# ============================================================
# 配置模型定义（使用 Pydantic 进行类型验证）
# ============================================================


class AppConfig(BaseModel):
    """应用基础配置"""

    name: str
    debug: bool
    version: str
    description: str


class ServerConfig(BaseModel):
    """服务器配置"""

    host: str
    port: int
    reload: bool


class DatabaseConfig(BaseModel):
    """数据库配置"""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    host: str
    port: int
    user: str
    password: str
    database: str
    pool_size: int
    max_overflow: int
    echo: bool

    @computed_field
    @property
    def url(self) -> URL:
        """
        构建数据库连接 URL 对象
        使用 SQLAlchemy 的 URL 对象，自动处理特殊字符
        """
        return URL.create(
            drivername="postgresql+asyncpg",
            username=self.user,
            password=self.password,
            host=self.host,
            port=self.port,
            database=self.database,
        )


class JWTConfig(BaseModel):
    """JWT 认证配置"""

    secret_key: str
    algorithm: str
    access_token_expire_minutes: int
    refresh_token_expire_days: int


class CORSConfig(BaseModel):
    """CORS 配置"""

    allow_origins: list[str]
    allow_credentials: bool
    allow_methods: list[str]
    allow_headers: list[str]


class LoggingConfig(BaseModel):
    """日志配置"""

    level: str
    format: str
    file: str | None
    rotation: str
    retention: str

class RootConfig(BaseModel):
    """根配置模型"""

    app: AppConfig
    server: ServerConfig
    database: DatabaseConfig
    jwt: JWTConfig
    cors: CORSConfig
    logging: LoggingConfig


# ============================================================
# 配置加载器
# ============================================================
class ConfigLoader:
    """配置加载器：从 YAML 文件加载配置"""

    def __init__(self, config_file: str | None = None):
        """
        初始化配置加载器

        Args:
            config_file: YAML 配置文件路径，默认为项目根目录下的 config.yaml
        """
        if config_file is None:
            # 默认查找项目根目录下的 config.yaml
            project_root = Path(__file__).resolve().parents[2]
            config_file = project_root / "config.yaml"

        self.config_file = Path(config_file)
        self._config: RootConfig | None = None

    def load(self) -> RootConfig:
        """加载配置"""
        if self._config is not None:
            return self._config

        # 加载 YAML 配置
        yaml_config = self._load_yaml()

        # 解析为 Pydantic 模型，如果类型错误或缺失字段会抛出异常
        try:
            self._config = RootConfig(**yaml_config)
        except ValidationError as e:
            # 格式化 Pydantic 验证错误信息
            error_messages = []
            for error in e.errors():
                field_path = " -> ".join(str(loc) for loc in error["loc"])
                error_msg = error["msg"]
                error_type = error["type"]
                error_messages.append(
                    f"  {field_path}: {error_msg} (类型: {error_type})"
                )

            raise ValueError("配置文件验证失败:\n" + "\n".join(error_messages)) from e

        return self._config

    def _load_yaml(self) -> dict[str, Any]:
        """从 YAML 文件加载配置"""
        if not self.config_file.exists():
            raise FileNotFoundError(
                f"配置文件不存在: {self.config_file}\n请确保配置文件存在且路径正确"
            )

        try:
            with open(self.config_file, encoding="utf-8") as f:
                config_dict = yaml.safe_load(f)

            if config_dict is None:
                raise ValueError(f"配置文件为空: {self.config_file}")

            if not isinstance(config_dict, dict):
                raise ValueError(
                    f"配置文件格式错误: {self.config_file}\n"
                    f"期望字典类型，实际类型: {type(config_dict).__name__}"
                )

            return config_dict
        except yaml.YAMLError as e:
            raise ValueError(f"YAML 解析失败: {self.config_file}\n错误信息: {e}") from e
        except Exception as e:
            raise RuntimeError(
                f"读取配置文件失败: {self.config_file}\n错误信息: {e}"
            ) from e

    def reload(self) -> RootConfig:
        """重新加载配置"""
        self._config = None
        return self.load()


# ============================================================
# 全局配置实例
# ============================================================

# 创建配置加载器实例
_config_loader = ConfigLoader()

# 加载配置
_settings = _config_loader.load()


# ============================================================
# 全局配置导出
# ============================================================

# 直接导出配置对象
# 注意：settings.database.url 是一个计算属性，返回 SQLAlchemy URL 对象
# 会根据 host, port, user, password, database 自动构建
# SQLAlchemy URL 对象会自动处理密码中的特殊字符
settings = _settings
