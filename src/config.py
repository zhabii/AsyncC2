import pathlib
from dataclasses import dataclass, field

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent


@dataclass
class NetworkConfig:
    address: str = "127.0.0.1"
    port: int = 5000


@dataclass
class TLSConfig:
    directory: pathlib.Path = BASE_DIR / "crypto"

    @property
    def cert_path(self) -> pathlib.Path:
        return self.directory / "server.crt"

    @property
    def key_path(self) -> pathlib.Path:
        return self.directory / "server.key"


@dataclass
class Settings:
    net: NetworkConfig = field(default_factory=NetworkConfig)
    tls: TLSConfig = field(default_factory=TLSConfig)


settings = Settings()
