from dataclasses import dataclass
from pathlib import Path

from omegaconf import OmegaConf

from app.conf.app_config import app_config

# 加载yaml文件

# 1.load yaml文件
user_config_path = Path(__file__).parents[2] / "conf" / "text_config.yaml"
user_load = OmegaConf.load(user_config_path)
print(user_load)
print(type(user_load))


# 2.结构化yaml数据
@dataclass
class UserConfig:
    name: str
    age: int
    height: float

user_struct = OmegaConf.structured(UserConfig)
print(user_struct)
print(type(user_struct))

# 3.合并并转为对象
user_config:UserConfig = OmegaConf.to_object(OmegaConf.merge(user_struct, user_load))
print(user_config)
print(type(user_config))
print(user_config.age)
print(user_config.height)
print(user_config.name)

if __name__ == '__main__':
    print(app_config.logging.file.path)
