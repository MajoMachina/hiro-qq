# 快速开始

## 准备环境

- Python >= 3.10
- `uv` 或 `pip`
- 手机 QQ（扫码 / 安全验证用）
- 可用的 QQ 签名服务地址和 token

## 安装

```shell
uv add hiro-qq
# 或
pip install hiro-qq
```

想直接改本仓库的话，在根目录同步全部依赖：

```shell
uv sync --all-groups --all-extras
```

## 跑一个最小示例

新建 `bot.py`：

```python
import os

from hiro import Hiro
from hiro.client.client import Client
from hiro.client.events.friend import FriendMessage
from hiro.client.events.group import GroupMessage
from hiro.client.message.elems import Text


async def handle_group_message(client: Client, event: GroupMessage) -> None:
    if event.msg.strip() == "ping":
        await client.send_grp_msg([Text("pong")], event.grp_id)


async def handle_friend_message(client: Client, event: FriendMessage) -> None:
    if event.msg.strip() == "ping":
        await client.send_friend_msg([Text("pong")], event.from_uid)


bot = Hiro(
    uin=int(os.environ["QQ_UIN"]),
    protocol="linux",
    sign_url=os.environ["QQ_SIGN_URL"],
    use_ipv6=False,
    use_optimum=True,
)

bot.subscribe(GroupMessage, handle_group_message)
bot.subscribe(FriendMessage, handle_friend_message)

if __name__ == "__main__":
    bot.launch()
```

填上 QQ 号和签名地址后运行：

```shell
QQ_UIN=123456789 \
QQ_SIGN_URL='https://YOUR_TOKEN@sign.example.com/api/sign/sec-sign' \
uv run python bot.py
```

不用 `uv` 的话直接 `python bot.py`。首次启动会打印二维码，扫完登录成功后发 `ping` 就会回 `pong`。

## 接进已有的事件循环

`Hiro.launch()` 内部直接调了 `asyncio.run()`。如果已经有自己的异步服务或任务调度，直接 `await bot.run()` 就行：

```python
import asyncio


async def main() -> None:
    await bot.run()


if __name__ == "__main__":
    asyncio.run(main())
```

## 登录文件

默认会在当前工作目录生成两个文件：

| 文件 | 内容 |
|------|------|
| `device.json` | 设备标识与 Android 设备信息 |
| `sig.bin` | 登录票据、序列号与会话状态 |

这两个文件含账号登录态，别提交到 Git，也别发给别人（`.gitignore` 已经忽略了）。不同账号记得分开路径：

```python
bot = Hiro(
    uin=123456789,
    sign_url="https://YOUR_TOKEN@sign.example.com/api/sign/sec-sign",
    device_info_path="./data/device.json",
    signinfo_path="./data/sig.bin",
)
```

后续启动会优先复用 `sig.bin` 里的会话；失效了会回到扫码或密码登录。

## 日志

默认走 Python 标准库 `logging`（默认级别 `INFO`）。装了 `loguru` 可选依赖可以换成带颜色的输出：

```shell
uv add 'hiro-qq[loguru]'
```

```python
from hiro import Hiro, install_loguru

install_loguru()
bot = Hiro(
    uin=123456789,
    sign_url="https://YOUR_TOKEN@sign.example.com/api/sign/sec-sign",
)
bot.log.set_level("DEBUG")
```

级别就是标准的 `DEBUG` / `INFO` / `WARNING` / `ERROR` / `CRITICAL`。

## 往下看

- 密码登录、Android 协议、签名和验证码：[登录与会话](login.md)
- 事件与字段：[事件](events.md)
- 图片、文件、引用与合并转发：[消息](messages.md)
- 群管理、查询与凭据接口：[接口](api.md)
