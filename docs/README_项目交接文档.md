# 《项目交接文档》—— 东京双 VPS 个人代理订阅（tokyo-vpn）

> 盘点与复核：2026-12-29 11:15–11:35 CST（基线盘点 2026-12-27）。
> 核实依据：两台 VPS 实机 SSH 核查与 Skyline 常驻加固验收、本地 Clash Verge 配置与 mihomo 运行时 API 多目标实测、历史工作日志（2026-12-14 ~ 12-29）交叉比对。
> 本文档**不包含任何真实私钥、密码、订阅 Token 或生产凭据**；敏感项一律给出获取位置，模板见 `.env.example`。

---

## 1. 项目概览与主页展示信息

| 项目 | 内容 |
| --- | --- |
| 项目名称 | **东京双 VPS 个人代理订阅**（内部亦称「东京双 VPS 私人 Clash 订阅」「Evoxt 日本 VPN」） |
| 项目代号（短 ID） | **`tokyo-vpn`**（用于目录名/子路径建议与主页卡片 id） |
| 当前版本 | **v1.2.8 / v2027.01.01**（迭代版本号 `iter-30` + 复核快照日期） |
| 开发状态 | **已可用（live）** —— 2026-12-14 上线，日常使用中；2026-12-29 完成 Skyline 常驻/防 OOM 加固与全线路复核 |
| 一句话简介（≤40 字） | 东京双 VPS 自建代理：7 节点 4 协议，自动测速选路，私人订阅分发 |
| 访问性质 | **仅限本人使用（需鉴权）** —— 订阅 URL Token 视同密码；SSH 密钥登录；状态页仅 WireGuard 隧道内可达。不公开派发、不转售 |

**详细功能说明（≤120 字）**

> Evoxt 与 Skyline 两台东京 VPS 提供 WireGuard / Shadowsocks / AnyTLS / Hysteria2 共 7 个代理节点，经 HTTPS 私人订阅统一下发；客户端 Clash Verge（mihomo）按吞吐测速 + 延迟门槛自动选点，Gemini / ChatGPT / GitHub 三目标分流；nftables 配额硬断流，重启自动恢复。

**已核实要点（非推测）**

- 7 节点、5 个代理组、8 条域名分流规则均在服务端订阅源 `device.yaml` 与客户端运行时中逐一核对存在。
- 配额：本地硬上限 Evoxt 450 GB + Skyline 1800 GB = **2250 GB**（低于供应商 500/2048 GB），nftables quota 计量、超限断流、每分钟落盘持久化；2026-12-29 复核已用约 **121.34 GB**（Evoxt 51.68 + Skyline 69.66），剩余约 **2128.66 GB**。
- 两台 VPS 均**关闭自动续费**，到期日 2027-01-14（Evoxt）/ 2027-01-13（Skyline），需人工续费。
- 客户端：Windows + Clash Verge Rev **2.5.8**（mihomo 核心 **v1.19.32**，经 `/version` 实测），混合代理端口 **7900**，控制 API 走 Windows 命名管道。

**技术标签**：`WireGuard`、`Hysteria2`、`mihomo/Clash Verge`、`私人订阅`、`nftables 配额`

---

## 2. 项目形态与交付物清单

本项目属于以下类别：

- [x] **网络 / 代理服务**（主体）—— 无 GPU、无外部推理 API；纯转发代理
- [x] **CLI / 运维脚本**（辅助，仅本地）—— Python 巡检/测速/推送脚本，非对外发布产物
- [ ] 纯静态网页（无；文档上站为可选 TODO）
- [ ] 浏览器油猴脚本（无）
- [ ] Web 后端 / API 服务（无；订阅服务为极简 python3 HTTP 服务，仅 Evoxt VPS 本机 443）
- [ ] 桌面端 / 客户端安装包（无；客户端使用 Clash Verge Rev 官方发行版，不自建分发）

**本地交付物（绝对路径，2026-12-29 整理归位至独立工作区）**

| 角色 | 本地绝对路径 | 说明 |
| --- | --- | --- |
| 项目 Git 仓库根目录 | `C:\Users\11952\Desktop\SineWebSite\VPN\` | 公开脱敏仓库（`scdd4/sine-vpn`），含 `README.md`、`docs/`、`tools/`、`.env.example` |
| 本项目交接文档 | `C:\Users\11952\Desktop\SineWebSite\VPN\docs\README_项目交接文档.md` | 本文档 |
| 结构化清单 | `C:\Users\11952\Desktop\SineWebSite\VPN\docs\project_manifest.json` | 主页/自动化读取 |
| 环境变量模板 | `C:\Users\11952\Desktop\SineWebSite\VPN\.env.example` | 运维变量模板，无真实值；本机真实值放 `.env`（gitignored） |
| 运维脚本 | `C:\Users\11952\Desktop\SineWebSite\VPN\tools\ssh_run.py`、`pipe_get.py` | 自动读取 `.env` 的 SSH（含跳板）与 mihomo 命名管道封装 |
| 本地历史归档包 | `C:\Users\11952\Desktop\SineWebSite\VPN\.local\archive\sine-vpn_交接总包_非脱敏_2026-12-29.zip` | 单份完整历史快照（含初始 12-14 交接、vpn-test 测速记录等，gitignored，**禁外发/入库**） |
| ECS/Caddy 背景文档 | `C:\Users\11952\WorkBuddy\本地工作\服务器与域名配置文档\` | 跨项目共享基础设施文档（**含真实凭证，勿随本包外发**） |

> 归档说明：`handoff/` 下原有 llm-export（油猴脚本）交接文档，已移至 `handoff\archive-llm-export-20261227\`，未被覆盖。

**服务器端配置产物（无本地构建产物，配置即源码）**

| 服务器 | 路径 | 说明 |
| --- | --- | --- |
| Evoxt | `/etc/evoxt-sub/device.yaml` | **订阅源（唯一权威配置）**，改后须验证下发 |
| Evoxt | `/usr/local/lib/evoxt-sub/server.py` | 订阅服务（python3，用户 evoxtsub，systemd 加固） |
| Evoxt | `/etc/evoxt-sub/{token.sha256, tls-chain.pem, tls-key.pem, owner-url}` | Token 哈希、LE IP 短效证书、完整订阅 URL（600，视同密码） |
| Evoxt | `/etc/evoxt-ss/config.json`、`/etc/evoxt-alt/server.json` | sing-box：SS-TCP / AnyTLS / Hysteria2 节点配置 |
| Evoxt | `/root/vpn-boot-restore.sh`、`/root/vpn-restore/`、`/var/lib/vpn-quota/` | 开机恢复 + 配额模板 + 用量持久化 |
| Evoxt | `/usr/local/sbin/{wg-report, sky-quota-pull.sh, sky-quota-json}`、`/etc/cron.d/{vpn-quota-save, sky-quota-pull}` | 状态页生成、Skyline 配额拉取、每分钟用量落盘 |
| Skyline | `/etc/sky-hy2/{server.json, cert.pem, key.pem}`、`/etc/systemd/system/{skyhy,skyss}.service`、`/root/sky-hy2-setup.sh` | Hysteria2 / Shadowsocks 常驻 systemd unit（`Restart=always`，`skyhy` `MemoryMax=256M`）与幂等恢复脚本 |
| Skyline | `/run/credentials/skyss.service/ss.json` | Shadowsocks 节点配置（netns skyss 内） |
| Skyline | `/root/vpn-boot-restore.sh`、`/root/vpn-restore/*.nft[.tpl]` | 开机恢复（netns→skytun→nft→skyss/skyhy） |

---

## 3. 架构、端口与子路径适配（重点）

### 3.1 架构总览

```
                        ┌─ 订阅分发 ─ https://23.27.52.126/s/<TOKEN>  (Evoxt 443, LE IP 短效证书)
                        │            └─ python3 server.py：Token sha256 比对 → 下发 device.yaml
                        │               + Subscription-Userinfo 头（upload/download/total/expire）
Clash Verge Rev 2.5.8 ──┼─ 节点 ×7 ─┬─ Evoxt 23.27.52.126 (Debian 13, 1C/512M)
(mihomo v1.19.32,       │           │    ├─ Evoxt-Tokyo-HTTPS  WireGuard   UDP 51820  (wg0)
 混合端口 7900,          │           │    ├─ Evoxt-SS-TCP       SS-2022     TCP 24483  (netns evoxtss)
 管道 API)               │           │    ├─ Evoxt-AnyTLS       AnyTLS      TCP 24484  (netns evoxtss)
                        │           │    └─ Evoxt-Hysteria2    Hysteria2   UDP 24485  (netns evoxtss)
                        │           └─ Skyline 212.135.215.8 (Debian 13, 1C/1G)
                        │                ├─ Skyline-Tokyo-WG     WireGuard UDP 51921  (skytun)
                        │                ├─ Skyline-Tokyo-SS-TCP SS         TCP 24486  (netns skyss)
                        │                └─ Skyline-Hysteria2    Hysteria2  UDP 24487  (skyhy, sing-box)
                        │
                        └─ 状态页 ─ http://10.77.0.1:8080/  (仅 WG 隧道内可达, wg-web.service)
```

**节点清单（2026-12-29 11:34 多目标实测延迟，经 mihomo）**

| 节点 | 协议 / 端口 | 实测延迟（多目标） | 状态 |
| --- | --- | --- | --- |
| Skyline-Hysteria2 | Hysteria2 / UDP 24487（UDP ✅） | 182–211 ms | ✅（常驻 `skyhy.service`，256M 上限，STUN/DNS 实测通过） |
| Skyline-Tokyo-SS-TCP | SS chacha20-ietf-poly1305 / TCP+UDP 24486（UDP ✅） | 173–302 ms | ✅（常驻 `skyss.service`，12-30 开启 UDP 并实测通过） |
| Evoxt-Hysteria2 | Hysteria2 / UDP 24485（UDP ✅） | 350–360 ms | ✅（STUN/DNS/QUIC 实测通过） |
| Evoxt-AnyTLS | AnyTLS / TCP 24484（UoT UDP ✅） | 339–348 ms | ✅（12-30 开启 UDP-over-TCP 并实测通过） |
| Evoxt-SS-TCP | SS-2022 / TCP+UDP 24483（UDP ✅） | 339–412 ms | ✅（12-30 开启 UDP 并实测通过） |
| Skyline-Tokyo-WG | WireGuard / UDP 51921 | 超时 | ⚠️ 服务端监听与 nft 正常，自 12-21 无新握手（疑网络侧 WG UDP 受阻） |
| Evoxt-Tokyo-HTTPS | WireGuard / UDP 51820 | 超时 | ⚠️ 同上（节点名为历史遗留，实为 WG） |

**代理组（服务端 device.yaml 与客户端运行时一致，已核实）**

| 组 | 类型 | 选点逻辑 |
| --- | --- | --- |
| `Tokyo-Quality-Control` | select | 手动总控，**11 个成员**（7 节点 + Tokyo-Balanced + 3 个 auto 组）；当前指向 `Tokyo-Quality-Auto` |
| `Tokyo-Quality-Auto` | url-test | 测速目标 GitHub release 资产（~13 MB），`speed-test-time: 8s`、`interval: 900`、`tolerance: 400`、`latency: 500`、`max-failed-times: 2`（`Evoxt-Hysteria2` 置首） |
| `Gemini-Auto` | url-test | 测速目标 gstatic gemini js；`speed-test-time: 5s`、`interval: 960`、`tolerance: 400`、`latency: 500` |
| `ChatGPT-Auto` | url-test | 测速目标 chatgpt.com js（~1.4 MB）；`speed-test-time: 5s`、`interval: 1020`、`tolerance: 400`、`latency: 500` |
| `Tokyo-Balanced` | load-balance | consistent-hashing，Evoxt-Hysteria2 + Skyline-Hysteria2 双活 |

**分流规则**：`gemini.google.com / aistudio.google.com / generativelanguage.googleapis.com / gstatic.com → Gemini-Auto`；`chatgpt.com / oaistatic.com / openai.com / chat.openai.com → ChatGPT-Auto`；其余走 MetaCubeX 国内规则（国内直连）+ `MATCH → Tokyo-Quality-Control`。规则命中已于 2026-12-22 经 `/rules` hitCount 验证。

### 3.2 子路径适配（ECS / 个人网站集成）

- **VPN 本体无 Web 前端，不需要在阿里云 ECS 上挂载任何子路径，也不占用 ECS 任何端口。** ECS 已占用端口 `80 / 443 / 2019 / 3478 / 8080 / 49160-49259` 与本项目零冲突。
- 订阅服务（443）与状态页（8080，仅 WG 内网）都运行在 **Evoxt VPS 本机**，与 ECS 无关；**无需在阿里云安全组放行任何新端口**。
- **可选集成（TODO，未实现）**：若要把本交接文档/项目卡片放上个人站点 `sine.yn.cn`，建议：
  - 子路径 `/vpn-docs/`，Caddy `handle_path /vpn-docs/*` 静态服务（复用现有 443 与 `/opt/openremote` 目录体系，模式同现有 `/userscript/*` 路由）；
  - 纯静态 Markdown/HTML，无 JS 框架、无 WebAssembly、无 eval、无第三方资源 → **无需特殊 CSP**；
  - 主页卡片 `homepage_actions` 中「查看交接文档」在部署前不可用（见 manifest 标注）。
- 前端兼容性核查：**不适用**（无前端构建产物、无路由、无 API 请求、无 WebSocket）。

---

## 4. 运行环境与资源评估

### 4.1 运行时与依赖（均已实机核实）

| 组件 | 位置 | 版本 / 说明 |
| --- | --- | --- |
| Debian 13 | 两台 VPS | 系统底座 |
| WireGuard（内核 + wg-quick） | Evoxt `wg0`、Skyline `skytun` | 内核内置；Skyline 接口由 boot-restore 拉起 |
| sing-box | Evoxt `/usr/local/bin/evoxt-sing-box`、Skyline `/usr/local/bin/sky-sing-box` | 两台均实测为 **1.14.9**（Go 1.26.11 linux/amd64） |
| shadowsocks | Skyline `/usr/sbin/ss-server`（Debian 包） | skyss netns 内运行 |
| python3 订阅服务 | Evoxt `/usr/local/lib/evoxt-sub/server.py` | 标准库 http.server，无第三方依赖 |
| certbot（LE IP 证书） | Evoxt `/opt/evoxt-certbot/` | 短效 IP 证书（SAN `IP:23.27.52.126`，~7 天），`evoxt-sub-renew.timer` 每日 00:00/12:00 续期 + deploy-hook |
| nftables | 两台 | 配额/计量/NAT 规则（Evoxt `inet wgcap`；Skyline `inet skylinecap/skylinenat/skyssnat`） |
| 客户端 | Windows | Clash Verge Rev 2.5.8 + mihomo v1.19.32 |

- **CentOS 7 兼容性**：VPN 服务运行在 Debian 13 VPS 上，**与 ECS 的 CentOS 7 无关**；若按 TODO 把文档放上 ECS，仅静态文件（Caddy 已在运行），天然兼容。无需 Docker / 静态编译二进制。
- **无 GPU、无外部推理 API、无数据库。**

### 4.2 资源占用（实测）

| 对象 | 规格 | 实测占用 |
| --- | --- | --- |
| Evoxt VPS | 1 vCPU / 512 MB（`free` 总 464 MB）/ 4.9 GB 盘 | 内存 used 162 MB；磁盘 1.9 G/4.9 G（40%）；load 0.00 |
| Skyline VPS | 1 vCPU / 1 GB / 8 GB 盘 | 内存 used 313 MB / available 615 MB；load 0.00；`skyhy` 常驻上限 256M（MemoryHigh 192M） |
| 客户端 mihomo | Windows 常驻 | 实测 `verge-mihomo` **137.7 MB**、`clash-verge` 83.3 MB、`clash-verge-service` 11.1 MB |
| ECS 新增 | — | **0**（不新增常驻服务） |

- **2C2G + 3 Mbps 的 ECS 完全够用**：本项目不占用 ECS 计算/带宽。
- 带宽瓶颈在「家宽 ↔ 东京」国际段（历史实测：Evoxt 方向 ICMP ~373 ms/33% 丢包，Skyline 方向 ~178 ms/0% 丢包），与服务器无关；Hysteria2（QUIC）对丢包不敏感，为当前主力协议。
- 月流量：供应商配额 500 + 2048 GB；本地硬上限 450 + 1800 GB；当前周期已用 ~105 GB（2026-12-27 快照）。

---

## 5. 构建、部署与运行指南

### 5.1 构建

**无构建步骤。** 项目为「配置即源码」：服务端 `device.yaml`（订阅源）+ sing-box JSON + nft 模板。本地仓库无编译产物。

### 5.2 变更发布流程（标准，已多次验证）

1. **备份**（Evoxt）：`cp -a /etc/evoxt-sub/device.yaml /etc/evoxt-sub/device.pre-<标签>-$(date +%Y%m%d-%H%M%S).yaml`
2. **修改** `device.yaml`（proxies / proxy-groups / rules）。
3. **校验 YAML**：`python3 -c "import yaml; yaml.safe_load(open('/etc/evoxt-sub/device.yaml'))"`
4. **验证下发**（在 Evoxt 上执行，Token 不回显）：`curl -s -o /tmp/c.yaml -w '%{http_code} %{size_download}\n' "$(cat /etc/evoxt-sub/owner-url)"` → 期望 `200`，正文含全部节点；验毕删除 `/tmp/c.yaml`。
5. **客户端生效**：Verge 每 60 分钟自动更新订阅；需立即生效时走本地推送（见 5.4）。
6. **回滚**：恢复对应 `device.pre-*.yaml` 备份 → 重复 3–4 步。

> ⚠️ **铁律（2026-12-27 教训）**：服务端 `device.yaml` 是唯一权威源。客户端本地档案（`profiles\Rdh6oTTEFrAE.yaml`）每 60 分钟被订阅覆盖，**只在本地改、不同步服务端 = 改动必然丢失**。任何组/规则/节点变更必须先落服务端。

### 5.3 环境变量模板

见 `handoff/.env.example`（占位符 + 获取方式说明）。要点：

- `SUB_OWNER_URL`：完整订阅 URL（含 Token），**只存在于** Evoxt `/etc/evoxt-sub/owner-url`（600 root）与本地 Verge `profiles.yaml`；视同密码，禁止回显/入日志/入库。
- `VPS_SSH_KEY_PATH`：默认 `~/.ssh/evoxt_jp`（两台共用、无口令；获取方式见 `.env.example` 注释）。
- `MIHOMO_PIPE` / `MIHOMO_API_SECRET`：本地 mihomo 命名管道名与 secret，从 Verge 的 `singleton-instance.json` / `verge.yaml` 读取，不写入本文档。

### 5.4 客户端即时生效（本地推送）

```
PUT  /configs?force=true   （命名管道，Bearer secret）
body: {"payload": "<完整 clash-verge.yaml 文本>"}
```

本地档案链：订阅 `profiles\Rdh6oTTEFrAE.yaml` → merge（`myBqiJI0YVry.yaml`）→ `clash-verge.yaml` → payload 推送运行时。推送后以 `GET /proxies` 验证组成员。

### 5.5 服务管理（服务器侧）

| 操作 | 命令 |
| --- | --- |
| Evoxt 服务状态 | `systemctl is-active evoxt-sub evoxt-ss-ab evoxt-alt-ab wg-web` |
| Evoxt 节点重启 | `systemctl restart evoxt-ss-ab evoxt-alt-ab`（sing-box 单元） |
| Skyline 服务状态 | `systemctl is-active skyss skyhy`（均已升级为常驻 unit，带 `Restart=always`） |
| Skyline Hy2 恢复（幂等） | `sh /root/sky-hy2-setup.sh` 或 `systemctl restart skyhy.service` |
| 配额查看 | Evoxt：`nft list quota inet wgcap month`；Skyline：`nft list quota inet skylinecap budget`；合并视图：状态页 `http://10.77.0.1:8080/`（需 WG 内） |
| 开机恢复 | 两台均有 `vpn-boot-restore.service`（enabled）+ `/etc/cron.d/vpn-quota-save`（每分钟落盘用量）；2026-12-16 双机冷重启验证通过 |
| Skyline 登录 | 经 Evoxt 跳板（`ssh_run.py` 已封装 direct-tcpip）；公钥登录，密码登录已禁用 |

### 5.6 数据持久化与备份

| 路径 | 内容 | 备份建议 |
| --- | --- | --- |
| `/etc/evoxt-sub/`（Evoxt） | 订阅源、token.sha256、证书、owner-url、全部历史备份 | 整机备份必含；**按凭据文件对待** |
| `/var/lib/vpn-quota/`（两台） | 配额已用量（每分钟刷新） | 随 boot-restore 使用；异常断电最多丢 60 s 用量 |
| `/root/vpn-restore/`（两台） | nft 规则模板（含 `__USED__` 占位） | 必含 |
| `/etc/sky-hy2/`、`/root/sky-hy2-setup.sh`（Skyline） | Hy2 配置 + 证书 + 恢复脚本 | 必含 |
| `/run/wgstatus/`（Evoxt） | 状态页（开机生成，非持久） | 无需备份 |

恢复顺序（冷启动）：boot-restore 自动完成 netns → WG 接口 → nft（带已用量）→ 启动常驻 `skyss.service` / `skyhy.service`（运行时均由 systemd `Restart=always` 自愈）。

---

## 6. 鉴权、安全与运维验收

### 6.1 鉴权机制

| 层 | 机制 | 说明 |
| --- | --- | --- |
| 订阅分发 | URL 路径 Token（sha256 比对） | Token 视同密码；仅 HTTPS 下发；**丢失 = 换 Token + 重发订阅** |
| 节点 | 各协议自身凭据（含在订阅内） | WG 公钥对、SS/AnyTLS/Hy2 密码均在 device.yaml（备份即凭据） |
| 服务器 SSH | 公钥（`evoxt_jp`，两台共用、无口令） | Skyline 已禁密码登录；**单点风险见 TODO-4** |
| 状态页 | 网络位置鉴权 | 仅 `10.77.0.1:8080`（WG 隧道内），公网不可达 |
| 个人站点集成 | 无内置鉴权 | 文档若上站为纯公开静态文本（无敏感信息，本文档已脱敏）；如需加保护可用 Caddy `basic_auth`（TODO） |

### 6.2 健康检查与上线验收（2026-12-27 21:15 实测通过）

```bash
# ① 服务器侧（Evoxt）
systemctl is-active evoxt-sub evoxt-ss-ab evoxt-alt-ab wg-web   # 全部 active
nft list quota inet wgcap month                                  # used < 450GB
curl -s -o /dev/null -w '%{http_code}\n' "$(cat /etc/evoxt-sub/owner-url)"   # 200

# ② 服务器侧（Skyline，经跳板）
systemctl is-active skyss                                        # active
systemctl is-active skyhy                                        # active（本次盘点已恢复）
ss -lnup | grep 24487                                            # 有监听
nft list quota inet skylinecap budget                            # used < 1800GB

# ③ 客户端出口（本机）
curl -s -o /dev/null -w '%{http_code}\n' -x http://127.0.0.1:7900 https://www.gstatic.com/generate_204   # 204
curl -s -x http://127.0.0.1:7900 https://api.ipify.org           # 23.27.52.126 或 212.135.215.8

# ④ 运行时（命名管道，脚本 .workbuddy/pipe_get.py）
GET /version        → mihomo v1.19.32
GET /proxies        → Tokyo-Quality-Control 成员 11 项、各组 now 非空
```

冒烟测试：浏览器经代理打开 `chatgpt.com` / `gemini.google.com` / `github.com`，确认分流组命中且页面可用（2026-12-23 已验证 openreview.net 200、TTFB 0.8–1.1 s）。

### 6.3 升级与回滚

- **订阅配置变更**：按 5.2 流程；回滚 = 恢复 `device.pre-*.yaml` 备份（同目录留有 12 份历史备份，最新 `device.pre-selectauto-20261227-*.yaml`）。
- **节点进程故障**：Skyline Hy2 → `sky-hy2-setup.sh`（幂等）；Evoxt → `systemctl restart evoxt-ss-ab evoxt-alt-ab`。
- **整机故障**：冷重启即触发 boot-restore（2026-12-16 双机验证）；配额已用量自动恢复。
- **客户端配置异常**：Verge 内「重新应用订阅」即可（服务端为权威源）；本地 merge/script 档案保留在 `profiles\` 目录。

### 6.4 已知限制、TODO 与踩坑提醒

**已修复与已完成加固（2026-12-27 ~ 12-29）**

1. ✅ **select 组 auto 项漂移（12-27）**：补齐服务端 `device.yaml` 并三处同步（11 成员验证通过）。
2. ✅ **Skyline `skyhy` / `skyss` 常驻化与防 OOM 加固（12-29）**：迁移为 `/etc/systemd/system/{skyhy,skyss}.service`，`skyhy` 内存限额由 `128 MiB` 提至 `MemoryHigh=192M / MemoryMax=256M`（`skyss` `128M / 192M`），均启用 `Restart=always`（`RestartSec=3s`）；`vpn-boot-restore.sh` 与 `sky-hy2-setup.sh` 同步更新并备份。
3. ✅ **订阅证书续期复核（12-29）**：LE IP 证书已于 12-28 自动续期至 **`2027-01-03 19:11 GMT`**。
4. ✅ **元数据补录（12-29）**：确认 Evoxt `sing-box` 版本 `1.14.9`、本机 `verge-mihomo` 内存 `137.7 MB`。

**TODO（按优先级）**

1. **续费日历（P0）**：两台自动续费均关闭，到期 **2027-01-13**（Skyline）/ **2027-01-14**（Evoxt），配额同时重置；需人工处理，建议设提醒。
2. **两个 WireGuard 节点客户端不可达（P1）**（Evoxt-Tokyo-HTTPS、Skyline-Tokyo-WG 均超时；服务端监听与 nft 正常，两机最后握手均停留在 2026-12-21，高度指向网络侧 WG UDP 受阻）：当前被 `latency: 500` 自动排除，实际可用 5 节点。
3. **SSH 密钥单点（P1）**：`evoxt_jp` 无口令、两台共用，一把失守两台同失；建议 Skyline 单独签发带口令密钥。
4. **订阅证书周期复核（P2）**：LE IP 短效证书（~7 天，当前至 2027-01-03），巡检时常规复核 `openssl x509 -in /etc/evoxt-sub/tls-chain.pem -noout -dates`。
5. **文档上站（P3，可选）**：`/vpn-docs/` 静态路由 + 主页卡片（manifest `homepage_actions` 已预留）。
6. **服务端配置模板化入库（P3）**：将脱敏后的 `device.yaml` / systemd / nft 模板纳入 `sine-vpn` 仓库。

**踩坑提醒（历史教训）**

- mihomo `url-test` **只支持单一测速 URL**（`urls` 列表会被静默忽略）→ 多目标只能拆组 + DOMAIN 分流（现方案）。
- 手动切换节点**不迁移既有连接**（旧连接继续走旧节点）；客户端 `auto_close_connection` 已开启缓解。
- 测速资源要够大：gstatic 204（0 B）与 58 KB js 噪声大，GitHub 13 MB / ChatGPT 1.4 MB 才稳定——这是 Auto 组改用 release 资产测速的原因。
- 配额调整必须**原子切换并保留 used 值**；不要为恢复而清零配额。
- 订阅 URL / Token 禁止回显、截图、入日志；服务器侧验证用 `"$(cat /etc/evoxt-sub/owner-url)"` 内联方式。
- 排查本机网络问题时先分清「服务器侧 / 国际段 / 本机 WLAN」三层（2026-12-24 曾误判：实为本机 WLAN 上行不稳定，非 VPN 故障）。
- Windows 工具链：`curl.exe` 中文输出需 GBK 解码；Git Bash 调 Windows 路径需 `MSYS_NO_PATHCONV=1`。

---

## 附录 A：相关文档索引

| 文档 | 路径 | 用途 |
| --- | --- | --- |
| 初始接管手册 | `东京双VPS交接_2026-12-14\00-先读-项目交接.md` | 架构/账期/运维限制原始快照 |
| 测速对比报告 | `.workbuddy\vpn-test\测试报告_2026-12-15.md` | 6 节点隔离实测与调优依据 |
| ECS/Caddy 文档 | `服务器与域名配置文档\README_服务器与域名配置操作文档.md` | 个人站点基础设施（含敏感凭证，勿外发） |
| 运维时间线 | `.workbuddy\memory\2026-12-14.md` ~ `2026-12-27.md` | 全部变更的逐日记录 |

## 附录 B：变更时间线（摘要）

| 日期 | 事件 |
| --- | --- |
| 2026-12-14 | 双 VPS 上线，统一私人订阅（6 节点）；Skyline 禁密码登录 |
| 2026-12-15 | 隔离测速对比 → Evoxt-Hysteria2 最优；手选节点 + `store-selected` 持久化 |
| 2026-12-16 | 新增 Skyline-Hysteria2（7 节点）；Tokyo-Balanced 双活组；配额提额 450+1800=2250 GB；**开机自动恢复落地并双机冷重启验证**；sysctl 调优（rmem/wmem 16 MB、BBR）；订阅配额改双节点合并显示 |
| 2026-12-19 | GitHub 慢修复：Auto 组测速目标改为 GitHub release 资产（吞吐选优）+ `latency: 500` 延迟门槛 |
| 2026-12-22 | 三目标分流：新增 Gemini-Auto / ChatGPT-Auto 组 + 8 条 DOMAIN-SUFFIX 规则；select 组纳入 auto 项 |
| 2026-12-24 | 「连接不畅」定位为本机 WLAN 上行不稳定（非 VPN 故障） |
| 2026-12-27 | 盘点与修复：修复 select 组漂移（服务端同步）+ 恢复 OOM 宕机的 Skyline-Hysteria2；生成交接文档 |
| 2026-12-28 | 巡检与建仓：确认自动选点收敛至 Evoxt；建立公开脱敏仓库 `scdd4/sine-vpn` |
| 2026-12-29 | 常驻化加固与仓库迁移：Skyline `skyhy`/`skyss` 升级常驻 unit；仓库迁移至 `Desktop/SineWebSite/VPN` 并去重 |
| 2026-12-30 | 全节点 UDP + 订阅 DNS + 选点降频 + 分流优化：全节点开启 UDP 转发、补齐国内 DNS 与 `fake-ip-filter`、三 `url-test` 组按方案 A 错峰降频、移除 `Evoxt-CN-IP` 的 `no-resolve` 并补齐 15 条国内域名与 Bing 区分 |
| 2027-01-01 | **排除东南大学站点**：`rules` 首条置顶 `DOMAIN-SUFFIX,seu.edu.cn,DIRECT`，`fake-ip-filter` 与 `nameserver-policy` 纳入 `+.seu.edu.cn`（优先校园网 `system` DNS，避免 fake-ip 与校内子域解析失败）；复核订阅证书已自动续期至 `2027-01-07` |

## 附录 C：本次盘点操作记录（2026-12-27，均有备份可回滚）

1. 服务端 `device.yaml` select 组追加 `Gemini-Auto / ChatGPT-Auto`（备份 `device.pre-selectauto-20261227-*.yaml`），订阅下发验证 200 / 232,923 B / 11 成员。
2. 本地档案 `Rdh6oTTEFrAE.yaml` + `clash-verge.yaml` 同步追加，payload 推送运行时（204），`GET /proxies` 验证 11 成员。
3. Skyline `systemctl reset-failed skyhy` + `sh /root/sky-hy2-setup.sh` → skyhy active、UDP 24487 监听、节点延迟 195–200 ms。
4. 旧 handoff（llm-export）归档至 `handoff\archive-llm-export-20261227\`。