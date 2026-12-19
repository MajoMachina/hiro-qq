# 接口

事件处理器第一个参数就是当前 `Client`；在处理器外面可以通过 `bot.client` 拿到它。网络接口都是异步的，记得 `await`。

## 账号属性

| 属性 | 类型 | 说明 |
|------|------|------|
| `client.uin` | `int` | 当前 QQ 号 |
| `client.uid` | `str` | 当前 UID |
| `client.app_info` | `AppInfo` | 当前协议参数 |
| `client.device_info` | `DeviceInfo` | 当前设备参数 |
| `client.online` | `asyncio.Event` | 在线状态事件 |
| `client.using_ipv6` | `bool` | 当前是否走 IPv6 |

## 账户与资料

| 方法 | 说明 |
|------|------|
| `await client.get_user_info(uid_or_uin)` | 按 UID 或 QQ 号查用户资料，也接受列表批量查 |
| `await client.get_friend_list()` | 获取好友列表 |
| `await client.friend_like(uid, count)` | 给好友点赞 |
| `await client.set_nickname(nickname)` | 修改昵称 |
| `await client.set_bio(bio)` | 修改个性签名 |
| `await client.set_avatar(image)` | 修改头像（传入二进制文件对象） |
| `await client.set_friend_request(uid, accept)` | 同意或拒绝好友申请 |

```python
user = await client.get_user_info(event.uid)
users = await client.get_user_info(["uid1", "uid2"])
await client.friend_like(event.uid, 10)
```

## 消息

| 方法 | 说明 |
|------|------|
| `await client.send_grp_msg(chain, grp_id)` | 发送群消息，返回 `(seq, rand)` |
| `await client.send_friend_msg(chain, uid)` | 发送私聊消息，返回 `(seq, rand)` |
| `await client.send_grp_forward_msg(forward, grp_id)` | 发送群合并转发，返回 `(seq, rand)` |
| `await client.send_friend_forward_msg(forward, uid)` | 发送私聊合并转发，返回 `(seq, rand)` |
| `await client.get_grp_msg(grp_id, start, end=0, filter_deleted_msg=True)` | 读取群消息 |
| `await client.get_friend_msg(uid, start, end=0)` | 读取私聊消息 |
| `await client.get_forward_msg(res_id, *, is_group=True)` | 读取合并转发内容（`is_group` 为仅关键字参数） |
| `await client.recall_grp_msg(grp_id, seq)` | 撤回群消息 |
| `await client.recall_friend_msg(uid, seq)` | 撤回私聊消息 |
| `await client.get_friend_latest_seq(uid)` | 获取私聊最新序号 |
| `await client.get_group_last_seq(grp_id)` | 获取群聊最新序号 |

消息段构造示例见 [消息](messages.md)。

## 群聊

### 群和成员

| 方法 | 说明 |
|------|------|
| `await client.get_grp_list()` | 获取群列表 |
| `await client.get_grp_members(grp_id, next_key=None)` | 分页获取群成员（`next_key` 为空即到末尾） |
| `await client.get_grp_member_info(grp_id, uid)` | 查询单个群成员 |
| `await client.invite_grp_member(grp_id, uids)` | 邀请入群，支持 `list[str]` 或 `{uid: uin}` |
| `await client.leave_grp(grp_id)` | 退群 |

```python
members = await client.get_grp_members(event.grp_id)
if members.next_key:
    next_page = await client.get_grp_members(event.grp_id, members.next_key.decode())

rsp = await client.get_grp_member_info(group_id, user_uid)
member = rsp.body[0]

await client.invite_grp_member(group_id, [user_uid])
```

### 群资料与权限

| 方法 | 说明 |
|------|------|
| `await client.rename_grp_name(grp_id, name)` | 修改群名 |
| `await client.rename_grp_member(grp_id, uid, name)` | 修改群名片 |
| `await client.set_grp_special_title(grp_id, uid, title)` | 设置专属头衔 |
| `await client.set_grp_admin(grp_id, uid, is_set)` | 设置或取消管理员 |
| `await client.set_mute_grp(grp_id, enable)` | 开关全员禁言 |
| `await client.set_mute_member(grp_id, uin, duration)` | 禁言成员（单位秒） |
| `await client.kick_grp_member(grp_id, uin, permanent=False)` | 踢出群成员 |
| `await client.set_essence(grp_id, seq, rand, is_remove=False)` | 设置或移除群精华 |

```python
await client.rename_grp_member(event.grp_id, event.uid, "新名片")
await client.set_grp_admin(event.grp_id, event.uid, is_set=True)
await client.set_mute_member(event.grp_id, event.uin, 10 * 60)
await client.set_essence(event.grp_id, event.seq, event.rand)
```

### 群申请

| 方法 | 说明 |
|------|------|
| `await client.fetch_grp_request(count=20)` | 拉取群申请列表 |
| `await client.set_grp_request(grp_id, grp_req_seq, ev_type, action, reason="")` | 处理群申请（`1` 同意 / `2` 拒绝 / `3` 忽略） |

### 群互动

| 方法 | 说明 |
|------|------|
| `await client.send_grp_reaction(grp_id, seq, content, is_cancel=False)` | 添加或取消表情回应 |
| `await client.send_nudge(uin, grp_id=0)` | 戳一戳（`grp_id=0` 戳好友） |
| `await client.set_grp_bot_hd(grp_id, bot_id, data_1="", data_2="")` | 设置群机器人快捷入口 |
| `await client.set_c2c_bot_hd(bot_id, data_1="", data_2="")` | 设置私聊机器人快捷入口 |

## 媒体

### 上传

| 方法 | 说明 |
|------|------|
| `await client.upload_grp_image(image, grp_id, is_emoji=False, summary=None)` | 上传群图片 |
| `await client.upload_friend_image(image, uid, is_emoji=False, summary=None)` | 上传私聊图片 |
| `await client.upload_grp_audio(voice, grp_id)` | 上传群语音 |
| `await client.upload_friend_audio(voice, uid)` | 上传私聊语音 |
| `await client.upload_grp_video(file, grp_id, thumb=None)` | 上传群视频 |
| `await client.upload_friend_video(file, uid, thumb=None)` | 上传私聊视频 |
| `await client.upload_grp_file(file, grp_id, target_directory="/", file_name=None)` | 上传群文件 |
| `await client.upload_friend_file(file, uid, file_name=None)` | 上传并发送私聊文件 |

上传接口均接收二进制文件对象（如 `open(path, "rb")`）。

### 链接与下载

| 方法 | 说明 |
|------|------|
| `await client.fetch_grp_file_url(grp_id, file_id)` | 群文件下载地址 |
| `await client.fetch_friend_file_url(file_uuid, file_hash, uid)` | 私聊文件下载地址 |
| `await client.fetch_audio_url(file_key, gid=0, uid="")` | 语音下载地址 |
| `await client.fetch_video_url(node, gid=0, uid="")` | 视频下载地址 |
| `await client.fetch_image_url(bus_type, node, gid=0, uid="")` | 图片下载地址（`10` 私聊 / `20` 群聊） |
| `await client.down_grp_audio(audio, grp_id)` | 下载群语音到 `BytesIO` |
| `await client.down_friend_audio(audio)` | 下载私聊语音到 `BytesIO` |

## 凭据

| 方法 | 说明 |
|------|------|
| `await client.get_cookies(domains)` | 获取指定域名的 pskey |
| `await client.get_skey()` | 获取 skey |
| `await client.get_csrf_token()` | 获取 CSRF Token |
| `await client.get_rkey()` | 返回 `(私聊 rkey, 群聊 rkey)` |
| `await client.get_marketface_key(face_id, face_md5)` | 获取商城表情资源 key |

```python
private_rkey, group_rkey = await client.get_rkey()
cookies = await client.get_cookies(["qzone.qq.com"])
```

## 底层请求

还没封装成高层方法的服务可以直接发原始包：

| 方法 | 说明 |
|------|------|
| `await client.send_uni_packet(cmd, buf, send_only=False, timeout=10, msg_type=None)` | 发送 SSO 包 |
| `await client.send_oidb_svc(cmd, sub_cmd, buf, reserved=0)` | 发送 OIDB 请求 |

## 停止客户端

```python
await client.stop()
```

关闭连接并取消客户端任务。
