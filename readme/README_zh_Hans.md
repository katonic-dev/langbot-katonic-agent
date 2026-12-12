# Katonic Agent（LangBot 插件）

> 本文为机器翻译草稿，发布前需由中文母语者审校。

把在 [Katonic](https://www.katonic.ai) 上构建的智能体接入 Slack、Telegram、Discord、LINE、飞书、钉钉、企业微信、微信等 [LangBot](https://github.com/langbot-app/LangBot) 支持的聊天应用。

LangBot 负责聊天渠道；Katonic 负责智能体：模型、工具、知识库和安全护栏都运行在你自己的 Katonic 平台上。本插件是两者之间的桥梁。

## 功能

- 在 LangBot 的 Agent 或 Chat 中新增 **Katonic** 运行器。
- 把每条聊天消息发送给指定的 Katonic 智能体，并把回答发回聊天。
- 每个会话保持一个 Katonic 对话，智能体能记住之前的消息。
- 当 Katonic 拒绝调用时（密钥错误、智能体不存在、无权限、预算用尽），向用户明确说明原因。

## 准备

| 需要 | 获取位置 |
|---|---|
| LangBot 4.12.2 或更高版本 | LangBot 安装文档 |
| 一个已发布的 Katonic 智能体 | Katonic Studio |
| 该智能体的 ID | Katonic Studio 中的智能体页面 |
| 具有 **Chat** 权限的 Katonic API 密钥 | Katonic Developer Hub |
| LangBot 到 Katonic 的网络连接 | LangBot 需能通过 HTTPS 访问 Katonic 地址 |

## 配置

1. 在 LangBot 的"扩展"中安装 **Katonic Agent**。
2. 新建类型为 **Agent**（或 **Chat**）的处理器，运行器选择 **Katonic**。
3. 填写 Katonic 地址、API 密钥和智能体 ID 并保存。
4. 把处理器绑定到机器人，或先在处理器的调试面板中测试。

## 目前的限制

- 仅支持文本，图片、语音和文件不会传给 Katonic。
- 不支持流式输出，回答在智能体完成后一次返回。
- 所有聊天用户都以 API 密钥所有者的身份访问 Katonic。
- LangBot 不支持 Microsoft Teams，本插件也不支持。
