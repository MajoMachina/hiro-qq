# 消息

发送接口收 `list[Element]`，收到的事件通过 `msg_chain` 给同样的列表。

## 发送文本

```python
from hiro.client.message.elems import Text

await client.send_grp_msg([Text("晚上好")], group_id)
await client.send_friend_msg([Text("晚上好")], user_uid)  # 私聊传好友 UID
```

发送接口返回 `(seq, rand)`：`seq` 用于撤回等操作，`rand` 可用于设群精华等接口。

```python
import asyncio

from hiro.client.message.elems import Text

seq, rand = await client.send_grp_msg([Text("五秒后撤回")], group_id)
await asyncio.sleep(5)
await client.recall_grp_msg(group_id, seq)
```

## 组合消息段

```python
from hiro.client.client import Client
from hiro.client.events.group import GroupMessage
from hiro.client.message.elems import At, Emoji, Quote, Text


async def welcome(client: Client, event: GroupMessage) -> None:
    if event.msg.strip() != "欢迎":
        return

    chain = [
        Quote.build(event),
        At.build(event),
        Text(" 欢迎回来！"),
        Emoji(66),
    ]
    seq, rand = await client.send_grp_msg(chain, event.grp_id)
```

`At.build(event)` 自动带上发送者的 QQ 号和 UID；`Emoji` 用的是 QQ 内置表情编号。

艾特全体：

```python
from hiro.client.message.elems import AtAll

await client.send_grp_msg(
    [AtAll("@全体成员"), Text(" 我宣布个事！")],
    group_id,
)
```

## 消息段类型

| 消息段 | 构造方式 | 说明 |
|--------|----------|------|
| `Text` | `Text("内容")` | 纯文本 |
| `At` | `At("显示文本", uin, uid)` / `At.build(event)` | 艾特成员 |
| `AtAll` | `AtAll("@全体成员")` | 艾特全体 |
| `Emoji` | `Emoji(id)` | QQ 表情 |
| `Quote` | `Quote.build(event)` | 引用消息 |
| `Image` | 上传图片后获得 | 图片 |
| `Audio` | 上传语音后获得 | 语音 |
| `Video` | 上传视频后获得 | 视频 |
| `File` | 上传文件后获得 | 文件 |
| `Poke` | `Poke(id)` | 戳一戳 |
| `MarketFace` | `MarketFace(...)` | 商城表情 |
| `Json` | `Json(raw)` | JSON 卡片（`bytes`） |
| `MulitMsg` | `MulitMsg(messages=[...])` | 合并转发（注意拼写就是 `MulitMsg`） |
| `GreyTips` | `GreyTips("内容")` | 灰色提示 |
| `Markdown` | `Markdown("内容")` | Markdown |
| `Keyboard` | `Keyboard(content, bot_appid)` | 机器人按钮 |
| `Raw` | `Raw(data)` | 未解析原始段 |
| `Service` | 接收解析得到 | QQ 服务消息 |

## 图片

先上传，再把返回的 `Image` 塞进消息段列表：

```python
from hiro.client.message.elems import Text

with open("./image.png", "rb") as image:
    elem = await client.upload_grp_image(image, group_id)

await client.send_grp_msg([Text("看图："), elem], group_id)
```

私聊：

```python
with open("./image.png", "rb") as image:
    elem = await client.upload_friend_image(image, user_uid)

await client.send_friend_msg([elem], user_uid)
```

两个上传接口都支持 `is_emoji=True`（按表情图上传）和 `summary`（自定义预览文案）。

## 语音和视频

```python
# 群语音 / 私聊语音
with open("./voice.amr", "rb") as voice:
    elem = await client.upload_grp_audio(voice, group_id)
await client.send_grp_msg([elem], group_id)

with open("./voice.amr", "rb") as voice:
    elem = await client.upload_friend_audio(voice, user_uid)
await client.send_friend_msg([elem], user_uid)

# 视频（thumb 可选）
with open("./video.mp4", "rb") as video, open("./cover.jpg", "rb") as cover:
    elem = await client.upload_grp_video(video, group_id, thumb=cover)
await client.send_grp_msg([elem], group_id)
```

私聊视频用 `upload_friend_video()`，参数一致。

## 文件

群文件上传到指定目录：

```python
with open("./report.pdf", "rb") as file:
    elem = await client.upload_grp_file(
        file,
        group_id,
        target_directory="/",
        file_name="周报.pdf",
    )

print(elem.file_id, elem.file_name, elem.file_size)
```

私聊文件上传后会直接发出：

```python
with open("./report.pdf", "rb") as file:
    elem = await client.upload_friend_file(
        file,
        user_uid,
        file_name="周报.pdf",
    )

print(elem.file_uuid, elem.file_hash, elem.file_name)
```

拿下载地址：

```python
group_url = await client.fetch_grp_file_url(group_id, group_file.file_id)
friend_url = await client.fetch_friend_file_url(
    friend_file.file_uuid,
    friend_file.file_hash,
    user_uid,
)
```

## 合并转发

```python
from hiro.client.message.elems import ForwardNode, MulitMsg, Text

forward = MulitMsg(
    messages=[
        ForwardNode(
            content=[Text("第一条消息")],
            sender_uin=client.uin,
            sender_nick="机器人",
        ),
        ForwardNode(
            content=[Text("第二条消息")],
            sender_uin=event.uin,
            sender_nick=event.nickname,
        ),
    ]
)

seq, rand = await client.send_grp_forward_msg(forward, event.grp_id)
print("消息序号：", seq)
print("消息随机值：", rand)
print("资源编号：", forward.resid)
```

私聊用 `send_friend_forward_msg(forward, user_uid)`，同样返回 `(seq, rand)`。

收到合并转发时，根据 `elem.resid` 拉取内容（私聊传 `is_group=False`）：

```python
from hiro.client.message.elems import MulitMsg

for elem in event.msg_chain:
    if not isinstance(elem, MulitMsg) or not elem.resid:
        continue

    forward = await client.get_forward_msg(elem.resid, is_group=True)
    for node in forward.messages:
        text = "".join(part.display for part in node.content)
        print(node.sender_nick, node.sender_uin, text)
```

## 读取与撤回

```python
messages = await client.get_grp_msg(group_id, seq)              # 单条
messages = await client.get_grp_msg(group_id, start_seq, end_seq)  # 区间
messages = await client.get_friend_msg(user_uid, seq)

await client.recall_grp_msg(group_id, seq)
await client.recall_friend_msg(user_uid, seq)
```

`get_grp_msg` / `get_friend_msg` 返回的直接就是 `GroupMessage` / `FriendMessage` 列表。

## 表情回应和戳一戳

```python
await client.send_grp_reaction(group_id, seq, "👍")
await client.send_grp_reaction(group_id, seq, "👍", is_cancel=True)

await client.send_nudge(target_uin)                  # 戳好友
await client.send_nudge(target_uin, grp_id=group_id) # 戳群成员
```

`send_grp_reaction` 的 `content` 可以是单个 emoji 字符，也可以是 QQ 表情编号。

## 检查收到的消息段

```python
from hiro.client.message.elems import Audio, File, Image, Text, Video


async def inspect_message(client: Client, event: GroupMessage) -> None:
    for elem in event.msg_chain:
        if isinstance(elem, Text):
            print("文本：", elem.text)
        elif isinstance(elem, Image):
            print("图片：", elem.display_name, elem.width, elem.height)
        elif isinstance(elem, Audio):
            print("语音：", elem.time, "秒")
        elif isinstance(elem, Video):
            print("视频：", elem.width, elem.height, elem.time)
        elif isinstance(elem, File):
            print("文件：", elem.file_name, elem.file_size)
```

每个消息段都有 `display` 和 `raw_text` 方便打日志或转纯文本。
