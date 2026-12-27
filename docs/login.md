# 登录与会话

## 最简示例

```python
from hiro import Hiro

bot = Hiro(
    uin=123456789,
    protocol="linux",
    sign_url="https://YOUR_TOKEN@sign.example.com/api/sign/sec-sign",
)

bot.launch()
```

没有本地会话时，首次启动会打印二维码；扫码成功后生成 `device.json` 和 `sig.bin`，下次只要票据没失效就直接上线。

## 协议类型

`protocol` 选内置的客户端参数：

| 取值 | 说明 |
|------|------|
| `linux` | 默认，Linux QQ |
| `windows` | Windows QQ |
| `macos` | macOS QQ |
| `android_phone` | Android 手机 QQ 9.1.60 |
| `android_pad` | Android 平板 QQ 9.3.70 |
| `custom` | 从 JSON 文件读取自定义参数 |

PC 和 Android 走的封包和签名接口不一样，换协议记得同时换签名服务。Android 只支持密码登录，PC 扫码和密码都行。

## 扫码登录

不传密码时，`Client.login()` 会请求二维码并打印到终端；要存成图片就传 `qrcode_path`：

```python
await client.login()
# 或
await client.login(qrcode_path="./qrcode.png")
```

## 密码登录

`Hiro.login()` 默认调无参数的 `client.login()`（也就是扫码）。要用密码登录，继承 `Hiro` 覆盖 `login()` 就行：

```python
import os

from hiro import Hiro
from hiro.client.client import Client


class LoginHiro(Hiro):
    async def login(self, client: Client) -> bool:
        if self.im.sig_info.d2 and await client.register():
            return True

        password = os.environ.get("QQ_PASSWORD", "")
        return await client.login(
            password=password,
            qrcode_path=None if password else "./qrcode.png",
        )


bot = LoginHiro(
    uin=int(os.environ["QQ_UIN"]),
    protocol="linux",
    sign_url=os.environ["QQ_SIGN_URL"],
)
bot.launch()
```

有有效会话时先走 `register()`；没设 `QQ_PASSWORD` 就退回扫码。遇到图形验证码会交给 `captcha_resolver`，Android 遇到短信验证会在终端提示手机号、验证链接并等待输入短信码。

## 签名服务

`sign_url` 里把 token 放在 URL 的用户名位置，库会把它拆出来放到 `Authorization: Bearer <token>` 请求头里：

```text
https://YOUR_TOKEN@sign.example.com/api/sign/sec-sign
```

具体请求方式（见 `hiro/utils/sign.py`）：

- **PC 协议**：直接向 `sign_url` 发 `POST` 签名请求。
- **Android 协议**：`sign_url` 填签名服务的基础地址，库会向 `{sign_url}/sign` 发 `POST` 签名请求，并向 `{sign_url}/energy` 和 `{sign_url}/get_tlv553` 获取 TLV 544 / 553。

签名服务接口可以参考 [Lagrange SignApiGuide](https://github.com/LagrangeDev/SignApiGuide)，但请注意，**NTQQ PC 的签名服务与 Android 不可通用**。

## 从签名服务获取 `AppInfo`

把 `fetch_appinfo=True` 打开后，启动时会向 `{sign_url}/appinfo_v2`（Android 协议是 `{sign_url}/sign/appinfo_v2`）发 `GET` 拉一份 `AppInfo`；拉不到会自动退回内置参数，不会卡登录。

```python
bot = Hiro(
    uin=123456789,
    protocol="linux",
    sign_url="https://YOUR_TOKEN@sign.example.com/api/sign/sec-sign",
    fetch_appinfo=True,
)
```

签名服务不提供这个接口的话保持默认的 `False` 就行。

## 自定义协议

内置参数不够用时，把 `protocol` 设为 `"custom"`，用 `custom_protocol_path` 指到你的 JSON 文件：

```python
bot = Hiro(
    uin=123456789,
    protocol="custom",
    custom_protocol_path="./protocol.json",
    sign_url="https://YOUR_TOKEN@example.com/api/sign/sec-sign",
)
```

`AppInfo.load_custom()` 同时兼容 `snake_case` 和 Lagrange 常见的 `PascalCase` 字段名。一个 `snake_case` 的 Linux 示例：

```json
{
  "os": "Linux",
  "kernel": "Linux",
  "vendor_os": "linux",
  "current_version": "3.2.26-46494",
  "misc_bitmap": 32764,
  "pt_version": "2.0.0",
  "pt_os_version": 19,
  "package_name": "com.tencent.qq",
  "wtlogin_sdk": "nt.wtlogin.0.0.1",
  "app_id": 1600001615,
  "sub_app_id": 537345891,
  "app_id_qrcode": 13697054,
  "app_client_version": 46494,
  "main_sigmap": 169742560,
  "sub_sigmap": 0,
  "nt_login_type": 1,
  "qua": "V1_LNX_NQ_3.2.26_46494_GW_B"
}
```

记得让自定义参数和签名服务对应的版本一致。

## 自定义签名器

如果想在进程内自己签名，用 `custom_sign_provider` 传一个工厂函数。运行时会依次传入 `(sign_url, uin, guid, qua)`，返回值是异步签名函数：

```python
def make_sign_provider(sign_url, uin: int, guid: str, qua: str):
    async def get_sign(cmd: str, seq: int, buf: bytes) -> dict:
        if cmd not in {
            "wtlogin.trans_emp",
            "wtlogin.login",
            "MessageSvc.PbSendMsg",
        }:
            return {}

        # 计算或请求签名
        return {
            "sign": "<hex>",
            "token": "<hex>",
            "extra": "<hex>",
        }

    return get_sign
```

```python
from hiro import Hiro

bot = Hiro(
    uin=123456789,
    protocol="linux",
    custom_sign_provider=make_sign_provider,
)
```

返回空字典表示这个包不签名；`sign`、`token`、`extra` 都是十六进制字符串。

## 验证码

项目目前提供验证码服务。需要使用自己的验证码服务时，可以替换 `captcha_service`：

```python
bot = Hiro(
    uin=123456789,
    sign_url="https://YOUR_TOKEN@sign.example.com/api/sign/sec-sign",
    captcha_service="https://captcha.example.com",
)
```

也可以直接传异步解析函数（优先级高于 `captcha_service`），返回 `(ticket, rand_str)`：

```python
async def resolve_captcha(url: str) -> tuple[str, str]:
    ticket = await my_captcha_service(url)
    rand_str = ""
    return ticket, rand_str


bot = Hiro(
    uin=123456789,
    sign_url="https://YOUR_TOKEN@sign.example.com/api/sign/sec-sign",
    captcha_resolver=resolve_captcha,
)
```

传 `captcha_service=None` 且不提供 `captcha_resolver` 时，会退回到终端手动输入。

## 网络选项

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `use_ipv6` | `True` | 是否允许 IPv6 |
| `use_optimum` | `False` | 是否启用最优服务器选择 |

连不上时可以先试 `use_ipv6=False`。海外机器开 `use_optimum=True` 通常会好不少：

```python
bot = Hiro(
    uin=123456789,
    sign_url="https://YOUR_TOKEN@sign.example.com/api/sign/sec-sign",
    use_ipv6=False,
    use_optimum=True,
)
```

## 登录回调

常用服务事件：`ClientOnline`（上线）、`ClientOffline`（断线）、`ServerKick`（被踢下线）：

```python
from hiro.client.events.service import ClientOffline, ClientOnline, ServerKick


async def on_online(client, event: ClientOnline) -> None:
    print(f"已上线：{client.uin}")


async def on_offline(client, event: ClientOffline) -> None:
    if not event.recoverable:
        await client.stop()


async def on_kick(client, event: ServerKick) -> None:
    print(f"被踢下线：{event.title} {event.tips}")
    await client.stop()


bot.subscribe(ClientOnline, on_online)
bot.subscribe(ClientOffline, on_offline)
bot.subscribe(ServerKick, on_kick)
```
