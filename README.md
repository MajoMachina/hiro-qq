# Hiro QQ

NTQQ PC 和 Android 协议实现，源自 [lagrange-python](https://github.com/Lagrange/lagrange-python)

---


> [!CAUTION]
> 使用该项目意味着对协议库的直接操作，为了保证您的项目的长期发展，建议您使用 OneBot / Milky 的协议的实现端对接

## 安装

需要 Python >= 3.10 和可用的 QQ 签名服务。

```shell
uv add hiro-qq
```

或者 `pip install hiro-qq`。

## 快速开始

```python
import os

from hiro import Hiro
from hiro.client.client import Client
from hiro.client.events.group import GroupMessage
from hiro.client.message.elems import Text


async def handle_group_message(client: Client, event: GroupMessage) -> None:
    if event.msg.strip() == "ping":
        await client.send_grp_msg([Text("pong")], event.grp_id)


bot = Hiro(
    uin=int(os.environ["QQ_UIN"]),
    protocol="linux",
    sign_url=os.environ["QQ_SIGN_URL"],
    use_ipv6=False,
    use_optimum=True,
)

bot.subscribe(GroupMessage, handle_group_message)

if __name__ == "__main__":
    bot.launch()
```

存成 `bot.py` 跑起来：

```shell
QQ_UIN=1145141919810 \
QQ_SIGN_URL='https://YOUR_TOKEN@sign.example.com/api/sign/sec-sign' \
uv run python bot.py
```

第一次启动会打印二维码，手机 QQ 扫一下就行；登录成功后会生成 `device.json` 和 `sig.bin`，下次直接复用。

## 文档

- [快速开始](docs/quickstart.md)：安装、跑通第一个 bot、登录文件与日志
- [登录与会话](docs/login.md)：扫码、密码登录、协议选择、签名与验证码
- [事件](docs/events.md)：消息、群聊、好友与服务事件
- [消息](docs/messages.md)：消息段、媒体、文件、引用与合并转发
- [接口](docs/api.md)：账号、消息、群管理、媒体与凭据接口
- [开发](docs/development.md)：环境、检查、构建与目录结构
