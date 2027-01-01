# 自建 VPN 开发迭代记录

本文件依据对话历史、工作日志（`.workbuddy/memory/`）与服务端配置备份真实时间戳整理，按迭代次数、版本号与发生时间顺序记录 `sine-vpn` 项目的全部变更。

版本规则：`v0.x` 为架构与稳定性建设期，`v1.0` 为三目标分流成型，`v1.1` 为交接与故障修复，`v1.2` 为仓库交付。

## iter-01 · v0.1.0 · 2026-12-14 10:37

**订阅基线配置（Geo/DNS）**
- 服务端 device.yaml 最早的 Geo/DNS 配置备份点（device.pre-geo.yaml / device.pre-dns.yaml）
- 双 VPS 统一订阅的起始形态，尚未引入稳定性改造

## iter-02 · v0.2.0 · 2026-12-14 23:35

**接管东京双 VPS 项目**
- 读取交接包并完成两台 VPS 只读核对：Evoxt 23.27.52.126 / Skyline 212.135.215.8，合计 $6.49/月
- SSH 连通两机，Skyline 通过 Evoxt direct-tcpip 跳板访问；确认 6 节点与 nftables 配额链在线
- 明确不重启/不重装/不清额度，先只读定位 Windows 侧卡顿与旧连接不迁移问题

## iter-03 · v0.2.1 · 2026-12-15 00:10

**Skyline 登录加固**
- 将本机 evoxt_jp.pub 写入 Skyline /root/.ssh/authorized_keys 并验证公钥登录
- 关闭 PasswordAuthentication，改为纯公钥认证；未重启机器、未断现有服务
- 遗留：两机共用同一把无口令密钥，列为后续隔离 TODO

## iter-04 · v0.3.0 · 2026-12-15 23:25

**稳定性改造：url-test → fallback**
- 隔离环境实测确认校园网出口至东京丢包，url-test 按小包延迟选到 AnyTLS/Skyline 导致断链
- Tokyo-Quality-Auto 由 url-test 改为 fallback，Evoxt-Hysteria2 置首位，删除 tolerance
- 备份 device.pre-stability-20261215-232527.yaml；隔离验证出口 23.27.52.126、1MB 3.84s

## iter-05 · v0.4.0 · 2026-12-15 23:59

**Skyline 部署 Hysteria2 第二稳定节点**
- Skyline 安装 sing-box 1.14.9，新建用户 skyhy，入站 0.0.0.0:24487/UDP，自签 EC P-256 证书
- nft inet skylinecap 增加 UDP 24487 双向 quota 计数；部署 systemd-run --unit=skyhy（MemoryMax=128M）
- device.yaml 新增 Skyline-Hysteria2（第 7 节点），备份 device.pre-skyhy-20261215-235955.yaml
- 遗留：临时 unit 无重启策略、重启不自恢复，恢复脚本 /root/sky-hy2-setup.sh

## iter-06 · v0.5.0 · 2026-12-16 01:02

**双活 Tokyo-Balanced + 提额 2250GB + 重启自恢复**
- 新增 load-balance 组 Tokyo-Balanced（consistent-hashing，Evoxt-Hy2 + Skyline-Hy2）
- nft 配额提额：Evoxt 250→450GB、Skyline 250→1800GB，合计 2250GB，原子切换保留 used
- 两台部署 vpn-boot-restore.service + 每分钟 vpn-quota-save + nft 模板，Skyline 冷重启验证通过
- 备份 device.pre-balanced-20261216-010228.yaml

## iter-07 · v0.5.1 · 2026-12-16 01:36

**Skyline 优先**
- 生产 Control 切至 Skyline-Hysteria2，profiles.yaml selected 同步持久化
- device.yaml 中 Control 与 Auto 均将 Skyline-Hysteria2 置首位、Evoxt-Hysteria2 次位
- 备份 device.pre-skyfirst-20261216-013737.yaml；出口 212.135.215.8 验证 3/3 探测正常

## iter-08 · v0.5.2 · 2026-12-16 05:54

**订阅配额合并为 2250GB**
- Skyline 新增 sky-quota-json；Evoxt 新增 sky-quota-pull.sh + cron 每分钟拉取合并用量
- wg-report 改为 total=450+1800=2250GB、used=双节点之和；server.py 上限 1e12→10e12
- 解决用户切 Skyline 后 Clash 仍显示 450GB 的问题

## iter-09 · v0.6.0 · 2026-12-17 08:55

**梯子规则三项优化（国内应用）**
- 规则审查并落地三项调整，优化国内应用直连与分流

## iter-10 · v0.6.1 · 2026-12-17 09:20

**自动切换评判逻辑审查**
- 确认 Tokyo-Quality-Auto 为 fallback：url=gstatic/generate_204、expected-status=204、interval=300
- 判定口径为纯存活（HTTP 204），不看延迟大小与吞吐，选用顺位第一个 alive
- 结论：顺序与实测吻合；短板为 300s 探测间隔与旧连接不迁移

## iter-11 · v0.6.2 · 2026-12-17 09:35

**各节点 OpenAI 可达性实测**
- 5 节点均可访问 OpenAI 家族；Skyline-Hysteria2 最快（chatgpt 1.8–2.7s、api 0.67–0.89s）
- Evoxt-Hysteria2 次之；Evoxt-SS-TCP 的 chatgpt.com 前端超时但 api 401 正常
- 结论：Auto→Skyline-Hysteria2 已是 OpenAI 场景最优

## iter-12 · v0.7.0 · 2026-12-19 03:04

**GitHub 访问慢修复**
- 定位根因：Skyline-Hysteria2 国际链路劣化（release 41–85KB/s），fallback 只看存活不下移
- Control 锁定 Evoxt-Hysteria2；device.yaml Auto 顺位改为 Evoxt-Hy2 优先并加 max-failed-times:2
- 备份 device.pre-ghfix-20261219-0304.yaml；修复后 release 下载 740–807KB/s

## iter-13 · v0.8.0 · 2026-12-19 04:02

**自动选点升级：连通性 → 速度**
- 用户要求吞吐低于 250KB/s 即换节点，判断覆盖 GitHub 与 ChatGPT
- Auto 由 fallback 改为 url-test：测 13MB GitHub release，speed-test-time 8s / interval 300 / tolerance 300 / max-failed-times 2
- 三处同步：服务端 device.yaml（备份 device.pre-bwspeed-20261219-0402.yaml）、本地档案、clash-verge.yaml（payload 重载）
- 验证 Evoxt-Hy2 GitHub ~800KB/s、ChatGPT ~540KB/s 达标；Skyline 两指标均 <250KB/s 被降权

## iter-14 · v0.8.1 · 2026-12-19 10:30

**测速相同时 Skyline 顺位更高**
- Auto 顺位重排，Skyline 系整体提前：Skyline-Hy2 → Evoxt-Hy2 → Skyline-SS → Skyline-WG → …
- 三处同步并验证 now=Skyline-Hysteria2、GitHub 吞吐 387KB/s 达标

## iter-15 · v0.8.2 · 2026-12-19 15:55

**加入延迟门槛 latency: 500**
- 用户要求速率均达 1MB/s 以上时检查延迟，延迟特别高不选
- Auto 组加 latency: 500（超 500ms 直接排除），顺位按当时延迟重排
- 备份 device.pre-latency-20261219-1555.yaml；三处同步验证

## iter-16 · v0.9.0 · 2026-12-22 17:00

**节点与 Gemini 连接实测**
- Evoxt-Hysteria2 为 Gemini 全家族最佳（gemini 200 / 3.2s / 267KB/s，aistudio 200）
- Skyline-Hy2 与 Skyline-SS-TCP 均可访问但后者 gemini 页面仅 36KB/s
- 确认 mihomo url-test 仅支持单一 URL，无法单组多目标测速

## iter-17 · v1.0.0 · 2026-12-22 17:29

**三目标分流：Gemini-Auto / ChatGPT-Auto**
- 新增 Gemini-Auto（gstatic gemini js 58KB）与 ChatGPT-Auto（chatgpt js 1.4MB），均 speed-test-time 5s / latency 500 / tolerance 200
- 保留 Tokyo-Quality-Auto（GitHub 13MB release）作通用兜底
- rules 新增 8 条 DOMAIN-SUFFIX 分流，/rules 验证命中（gemini.google.com、chatgpt.com）
- 备份 device.pre-multitest-20261222-1729.yaml；三处同步

## iter-18 · v1.0.1 · 2026-12-22 21:20

**三 auto 组加入 select 可选中 + 延迟检测**
- Tokyo-Quality-Control members 追加 Tokyo-Quality-Auto / Gemini-Auto / ChatGPT-Auto（运行时 all=11）
- 延迟实测：Skyline-SS-TCP ~170ms、Skyline-Hy2 ~200ms 最优；Evoxt-Hy2 350–745ms 抖动大
- 评估结论：保留测速选优而非纯延迟，latency:500 门槛已排除不可达节点

## iter-19 · v1.0.2 · 2026-12-24 11:00

**VPN 状态检查 → 定位本机 WLAN 上行不稳定**
- 服务端全健康：Evoxt 直连 github/google/chatgpt 200 <1s（release 21MB/s），节点延迟正常
- 4 个节点逐一切换测 GitHub 全超时，同时本机直连全超时、114 DNS 100% 丢包、网关抖动 41–129ms
- 结论：非 VPN/服务器故障，建议重连 WLAN 或换有线

## iter-20 · v1.1.0 · 2026-12-27 20:11

**交接文档盘点 + 修复两处线上故障**
- 修复 select 组 auto 项漂移：12-22 改动未同步服务端 device.yaml 被订阅覆盖，已补服务端并三处同步（备份 device.pre-selectauto-20261227-201148.yaml），确立 device.yaml 为唯一权威源
- 修复 Skyline-Hysteria2 OOM 宕机约 15h：12-27 06:34 被 OOM-killer 杀（cgroup 128MiB < 峰值 131.3M），reset-failed + sky-hy2-setup.sh 恢复，延迟 195–200ms
- 生成 handoff 三件套（README_项目交接文档.md / project_manifest.json / .env.example），自检通过

## iter-21 · v1.1.1 · 2026-12-28 16:08

**巡检：Skyline 链路劣化，自动选点收敛**
- Evoxt 侧 3 协议正常（AnyTLS 355ms / SS-TCP 350ms / Hysteria2 384ms），GitHub release 2.82MB/s
- Skyline 侧全目标超时（服务端 skyhy active、24487 监听、内存 68MB、无新 OOM），判定本机→Skyline 链路问题
- 三个 Auto 组最终收敛至 Evoxt-Hysteria2 / Evoxt-AnyTLS / Evoxt-AnyTLS；订阅证书 12-28 03:11 自动续期至 2027-01-03

## iter-22 · v1.2.0 · 2026-12-28 19:53

**建立 sine-vpn 工具仓库（脱敏交付物）**
- 确定仓库定位为自建 VPN 工具仓库，整理 README、.gitignore、.env.example、交接文档与运维脚本
- tools/pipe_get.py 与 tools/ssh_run.py 改造为全部从环境变量读取，与 .env.example 变量名一致
- 全量敏感扫描 0 命中（无密码/私钥/订阅 Token/证书），提交 dce08dd

## iter-23 · v1.2.1 · 2026-12-28 20:00

**仓库定名 sine-vpn 并首次推送 GitHub**
- 仓库名定为 sine-vpn，本地目录由 tokyo-vpn 更名，README 标题同步改为 # sine-vpn
- 推送 main 至 https://github.com/scdd4/sine-vpn（9cf6df9），远端 HEAD 与本地一致

## iter-24 · v1.2.2 · 2026-12-29 11:34

**Skyline 服务常驻化与防 OOM 加固 + 全线路核查**
- 备份 Skyline `/root/sky-hy2-setup.sh` 与 `/root/vpn-boot-restore.sh`（`.bak-20261229-123344`）
- 新建常驻 systemd unit `/etc/systemd/system/skyhy.service`（`MemoryHigh=192M / MemoryMax=256M`，`Restart=always`，`RestartSec=3s`）与 `/etc/systemd/system/skyss.service`（`MemoryHigh=128M / MemoryMax=192M`，`Restart=always`，保留 `netns skyss` 与 `LoadCredential`）
- 更新 `/root/sky-hy2-setup.sh` 与 `/root/vpn-boot-restore.sh` 改为调用常驻 unit，经 `sh -n`、`bash -n` 与 `systemd-analyze verify` 校验后平滑切换；确认 `/run/systemd/transient/sky*` 清空、端口监听正常、nft 配额计数连续无清零（69.67 GB）
- 多目标链路复核：5 个非 WG 节点全部恢复在线（`Skyline-Hysteria2` / `Skyline-Tokyo-SS-TCP` 延迟 176–302 ms，Evoxt 三协议 339–412 ms；代理实测 GitHub release 558 KB/s、Gemini/ChatGPT 200）；确认两个 WG 节点服务端监听与 nft 正常但自 12-21 起无新握手，判定为网络侧 WG UDP 受阻
- 补录实测元数据：Evoxt `sing-box` 为 `1.14.9`，本机 `verge-mihomo` 内存占用 `137.7 MB`；明确仓库保持 Public 并同步更新 README、交接文档与 `project_manifest.json`

## iter-25 · v1.2.3 · 2026-12-29 11:45

**本地仓库归位至独立工作区、去重整理与 `.env` 自动加载**
- 将 `sine-vpn` 仓库自 `WorkBuddy/本地工作/sine-vpn/` 迁移至独立目录 `C:/Users/11952/Desktop/SineWebSite/VPN/`
- 清理 `WorkBuddy/本地工作/` 下属于本项目的重复文件、旧版入口、旧测速快照及 45 个一次性历史诊断脚本，仅保留单份完整历史归档于 `.local/archive/`（已加入 `.gitignore`）
- 增强 `tools/ssh_run.py` 与 `tools/pipe_get.py`：支持标准库自动读取仓库根目录 `.env` 与 `~` 路径展开；更新 `.gitignore`（排除 `.local/`、`*.zip`、`*.bak*`）及交接文档本地路径引用

## iter-26 · v1.2.4 · 2026-12-30 15:59

**全节点开启 UDP 转发（服务端入站 + nft 配额 + 权威订阅三端贯通）**
- **Evoxt-SS-TCP（24483）**：备份并修改 `/etc/evoxt-ss/config.json` 移除 `"network": "tcp"` 限制，重启 `evoxt-ss-ab` 确认 TCP+UDP 双监听；新增实时 nftables UDP 24483 DNAT 与 `wgcap` 配额转发规则并同步更新 `/root/vpn-restore/{wgnat.nft,wgcap.nft.tpl}`（`nft -c -f` 通过，配额计数连续无清零）
- **Evoxt-AnyTLS（24484）**：服务端 `evoxt-alt` 已原生支持 UDP-over-TCP，无需改防火墙
- **Skyline-Tokyo-SS-TCP（24486）**：备份并修改 `/etc/sky-tunnel/ss.json` 新增 `"mode": "tcp_and_udp"`，重启 `skyss.service` 确认 TCP+UDP 双监听；新增实时 nftables UDP 24486 DNAT 并在 `skyssgate` 的 `drop` 之前插入配额转发规则，同步更新 `/root/vpn-restore/{skyssnat.nft,skylinecap.nft.tpl}`
- **订阅与客户端同步**：备份 `device.pre-alludp-20261230-155712.yaml`，将权威源 `/etc/evoxt-sub/device.yaml` 全部 7 节点统一设为 `udp: true`（订阅校验 `HTTP 200 / 232,920 B`），同步本地 Clash Verge 档案并 payload 推送运行时
- **端到端实测验证**：通过 `127.0.0.1:7900` SOCKS5 UDP ASSOCIATE 逐节点实测 5 个在线节点（`Evoxt-AnyTLS`、`Evoxt-SS-TCP`、`Evoxt-Hysteria2`、`Skyline-Tokyo-SS-TCP`、`Skyline-Hysteria2`），STUN（`stun.cloudflare.com:3478`）与 UDP DNS（`8.8.8.8:53`）全部 `OK` 并命中对应 VPS 出口 IP 与 nftables 配额规则

## iter-27 · v1.2.5 · 2026-12-30 16:07

**权威订阅补齐标准国内 DNS 与 `fake-ip-filter`（修复 WeGame SSL 7813035）**
- 定位 WeGame 更新《英雄联盟》报错 `SSL连接失败（错误码 7813035）` 根因：订阅 `device.yaml` 缺失 `dns` 段且本机未启用 DNS 覆写，导致 TUN 注入的残缺 `dns` 块将 `dlied1.qq.com` / `dldir1.qq.com` 解析为腾讯海外 IP（`43.141.131.x`）后命中 `DIRECT` 直连超时与 TLS 握手失败
- 备份 `/etc/evoxt-sub/device.pre-dnsfix-20261230-160745.yaml`，在服务端权威源 `/etc/evoxt-sub/device.yaml` 补齐顶层 `dns:` 配置：`default-nameserver` / `direct-nameserver`（`223.5.5.5`、`119.29.29.29`）、`nameserver`（国内 UDP + 阿里/腾讯 DoH）、`proxy-server-nameserver`，以及 23 条 `fake-ip-filter`（含局域网、NTP、STUN、Windows NCSI 及 `+.qq.com` / `+.wegame.com.cn` / `+.gtimg.com` / `+.gtimg.cn` / `+.myqcloud.com` / `+.qcloud.com` / `+.tencent.com`）
- 订阅下发校验 `HTTP 200 / 233,900 B` 通过；按用户要求不修改本机 Clash 配置，由客户端刷新订阅自动拉取生效

## iter-28 · v1.2.6 · 2026-12-30 16:21

**自动选点降频调优（方案 A，消除 5 分钟乒乓切换）**
- 实测发现 3 个 `url-test` 组以 300s 周期并发大文件测速叠加 Skyline 链路抖动（180–1899ms/超时），导致 `ChatGPT-Auto` 与 `Tokyo-Quality-Auto` 活连接分散到 3–4 个节点、频繁跳 IP
- 备份 `/etc/evoxt-sub/device.pre-antiChurn-20261230-162146.yaml`，将三个 `url-test` 组参数调优为：错峰拉长探测周期（`Tokyo-Quality-Auto: 900s`、`Gemini-Auto: 960s`、`ChatGPT-Auto: 1020s`）、容差统一放宽至 `tolerance: 400`、`Tokyo-Quality-Auto` 顺位改由最稳的 `Evoxt-Hysteria2` 置首（与 `Gemini-Auto`/`ChatGPT-Auto` 一致）
- 订阅下发校验 `HTTP 200 / 233,793 B` 通过；不改动本机 Clash 设置，由客户端刷新订阅拉取生效

## iter-29 · v1.2.7 · 2026-12-30 16:38

**国内分流规则审计与优化（修复 `Evoxt-CN-IP` 漏斗 + 补齐遗漏国内站 + Bing 区分）**
- 备份 `/etc/evoxt-sub/device.pre-rulesopt-20261230-163827.yaml`
- 移除第 30 条 `RULE-SET,Evoxt-CN-IP,DIRECT,no-resolve` 中的 `,no-resolve`，使其在已补齐国内 DNS 的前提下对未收录的国内 IP 域名真正生效兜底
- 区分 Bing 国内外：`DOMAIN,cn.bing.com,DIRECT`（国内必应直连）与 `DOMAIN-SUFFIX,bing.com,Tokyo-Quality-Control`（`www.bing.com` 等国际版走代理，防止被国内 IP 202.89.233.101 截胡）
- 清理不必要强制中转规则 `DOMAIN,apple.cn` 与 `DOMAIN,amazon.cn`
- `Evoxt-CN-Domain` 新增 15 条遗漏域名（3,729 → 3,744）：国内 AI（`deepseek.com` / `kimi.com` / `qianwen.com` / `volcengine.com` / `minimaxi.com` / `hailuoai.com` / `stepfun.com` / `zcode.z.ai`）、游戏及 Steam 国内下载 CDN（`steamchina.com` / `eccdnx.com` / `dl.steam.clngaa.com` / `xz.pphimalayanrt.com` / `kurogames.com`）、Windows 连通性检测（`msftconnecttest.com` / `msftncsi.com`）
- 订阅下发校验 `HTTP 200 / 234,108 B` 通过；不改动本机 Clash 设置，由客户端刷新订阅拉取生效

## iter-30 · v1.2.8 · 2027-01-01 18:47

**排除东南大学（`seu.edu.cn`）相关网站，走最高优先级直连与校园网本地 DNS**
- 排查发现 `*.seu.edu.cn` 虽在 `Evoxt-CN-Domain`（`+.cn`）下，但因未进 `fake-ip-filter` 仍被分配 `198.18.x.x` fake-ip，且校内部分子域（`w.seu.edu.cn`、`newids.seu.edu.cn`、`gs.seu.edu.cn` 等）在公共 DNS 无法解析需走校园网本地 DNS
- 备份 `/etc/evoxt-sub/device.pre-seu-20270101-184700.yaml`，在服务端权威源 `/etc/evoxt-sub/device.yaml` 完成三处配置：① 规则首条（最高优先级）插入 `DOMAIN-SUFFIX,seu.edu.cn,DIRECT`（总规则 32 条）；② `dns.fake-ip-filter` 加入 `+.seu.edu.cn`；③ `dns.nameserver-policy` 加入 `+.seu.edu.cn: [system, 223.5.5.5]`（校内优先校园 DNS，校外自动回退 `223.5.5.5`）
- 订阅下发校验 `HTTP 200 / 234,227 B` 通过；顺带复核订阅 TLS 证书已自动续期至 `2027-01-07 07:13 GMT`；未改动本机 Clash 设置
