# sine-vpn

东京双 VPS 个人自建代理订阅工具仓库。基于 Evoxt 与 Skyline 两台东京 VPS，提供 7 个客户端节点、合并配额 2250 GB 与按目标自动选点的 Clash Verge Rev / mihomo 订阅。

> **公开仓库（已脱敏）**：仅存放脱敏文档、运维工具与环境变量模板，不含真实私钥、密码、订阅 Token 或生产证书。

## 目录结构

| 路径 | 说明 |
|---|---|
| `docs/README_项目交接文档.md` | 完整中文交接文档（6 章节，v2026.12.30） |
| `docs/project_manifest.json` | 与交接文档等价的结构化清单（7 节点 / 2 服务器 / 5 代理组 / 配额 / TODO） |
| `docs/CHANGELOG_开发迭代记录.md` | 真实迭代版本记录（`v0.1.0` → `v1.2.5`） |
| `docs/交接总览_新对话接管.md` | 接管总览、SOP 与历史决策链 |
| `.env.example` | 运维环境变量模板（仅占位符与获取方式） |
| `tools/ssh_run.py` | SSH / 跳板机运维封装（paramiko，读取环境变量） |
| `tools/pipe_get.py` | Windows 命名管道访问 mihomo 外部控制 API（ctypes，读取环境变量） |

## 核心架构

- **订阅权威源**：Evoxt 服务端 `/etc/evoxt-sub/device.yaml`（本地档案改动会被 60 分钟订阅更新覆盖，必须先改服务端）。
- **自动选点**：三个 `url-test` 组按吞吐与延迟选优，均设 `latency: 500` 门槛：
  - `Tokyo-Quality-Auto`：GitHub release 测速，`speed-test-time: 8s`
  - `Gemini-Auto`：`gstatic` 资源测速，`speed-test-time: 5s`
  - `ChatGPT-Auto`：`chatgpt.com` 资源测速，`speed-test-time: 5s`
- **分流规则**：`gstatic.com / gemini.google.com / aistudio.google.com / generativelanguage.googleapis.com → Gemini-Auto`；`chatgpt.com / oaistatic.com / openai.com / chat.openai.com → ChatGPT-Auto`；其余走 `Tokyo-Quality-Auto`。
- **配额**：nftables quota 合并 2250 GB（Evoxt 450 + Skyline 1800），Skyline 用量由 Evoxt 定时 pulls 合并。

## 使用方式

1. 复制 `.env.example` 为 `.env` 并按注释填写真实值（`.env` 已被 `.gitignore` 排除）。
2. 加载环境变量后运行工具脚本：
   ```bash
   python tools/ssh_run.py "nft list quotas"
   python tools/pipe_get.py /proxies
   ```
3. 完整部署、验收、升级与回滚流程见 `docs/README_项目交接文档.md`。

## 已知事项

- 两个 WireGuard 节点客户端侧不可达（服务端监听与 nft 规则正常，自 2026-12-21 起无新握手，疑网络侧 WG UDP 受阻），当前由 `latency: 500` 自动排除。
- Skyline `skyhy.service`（Hysteria2）与 `skyss.service`（Shadowsocks）已于 2026-12-29 升级为常驻 systemd unit（`Restart=always`，`skyhy` 内存限额 `MemoryHigh=192M / MemoryMax=256M`），根治原 128 MiB OOM 无自愈风险。
- 订阅证书为 Let's Encrypt IP 短效证书（约 7 天），由 `evoxt-sub-renew.timer` 自动续期。
- 依赖 `paramiko`（`pip install paramiko`）；`pipe_get.py` 仅适用于 Windows。
