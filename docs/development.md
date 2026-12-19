# 开发

## 获取源码

```shell
git clone https://github.com/MajoMachina/hiro-qq.git
cd hiro-qq
uv sync --all-groups --all-extras
```

也可以用 `pip install -e '.[loguru]'`。

## 本地运行

仓库根目录的 `main.py` 可能有点杂，什么 example 和 test 都有，凑活看吧（）

里面的部分路径是按各个贡献者本机写的，跑之前记得改改：

```shell
LAGRANGE_UIN=114514 \
LAGRANGE_SIGN_URL='https://YOUR_TOKEN@sign.example.com/api/sign/sec-sign' \
uv run python main.py
```

写自己的程序直接看 [快速开始](quickstart.md)。

## 检查

CI 用 Python 3.10 跑以下三项：

```shell
uv run ruff check .
uv run ruff format --check .
uv run pyrefly check
```

自动格式化：`uv run ruff format .`。

## 构建

```shell
uv build
```

产物在 `dist/`，使用 `uv_build`，Python 包名 `hiro`，发行包名 `hiro-qq`。

## 目录结构

| 路径 | 内容 |
|------|------|
| `hiro/__init__.py` | `Hiro` 顶层入口、登录编排和事件订阅 |
| `hiro/client/client.py` | 客户端公开接口、消息发送、群聊和好友操作 |
| `hiro/client/base.py` | 登录流程、基础封包、心跳和在线状态 |
| `hiro/client/event.py` | 事件订阅与任务分发 |
| `hiro/client/events/` | 群、好友和服务事件的数据类 |
| `hiro/client/message/` | 消息段、编码器、解码器和消息类型 |
| `hiro/client/highway/` | 图片、语音、视频和文件上传下载 |
| `hiro/client/network.py` | TCP 连接、封包收发和重连 |
| `hiro/client/wtlogin/` | 二维码、密码、Android 和 TLV 登录流程 |
| `hiro/client/server_push/` | 服务器推送解析和事件路由 |
| `hiro/pb/` | QQ 协议使用的 Protobuf 与数据结构 |
| `hiro/info/` | 应用协议、设备信息和登录会话 |
| `hiro/utils/` | 日志、HTTP、二进制、加密和签名工具 |
