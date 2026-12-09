# 主流 CEX 与 DEX 授权接入调研报告

## 结论摘要

以“用户保留自己的交易所账户，我方持续提供 7×24 仓位管理，不再让用户手工复制 API Key/Secret”为目标，本次调研的 **5 家 CEX（Bybit、Binance、OKX、Bitget、Gate）与 3 家 DEX（Hyperliquid、Lighter、Aster）无法共用一套 OAuth 实现**，应按“三类机制”分别建模：

### 中心化交易所（CEX：均需商务准入，主流落地为“OAuth / 签名跳转 → 自动发放并绑定 IP 白名单的交易凭证”）

1. **Bybit（协议公开度高）**：当前官方 API Broker 指南已公开商户 `scope=openapi` OAuth：申请 client ID/secret、用户批准、兑换 token，再从 OpenAPI 资源取得用户 Key/Secret。这是首选路线；另有 `ai-account` PKCE 示例，只针对 AI 子账户，不应混用。[B7]、[B5]、[B6]
2. **Bitget（协议公开度最高）**：官方 UTA 文档已完整公开 **OAuth Broker FastAPI** 规范，非标准 RFC 6749，而是基于经纪商 2048-bit RSA 密钥对的 `SHA256withRSA` 签名跳转 + 服务端异步密文回调推送用户 `apiKey`/`passphrase`/`secret`。默认排除提现与 P2P，且后台自助更新 IP 白名单后已发 Key 自动同步；注意 RSA 公钥提交后不可自助修改，且不要混淆隔离的 Agent Hub。[BG1]、[BG2]、[BG5]
3. **OKX（双路径，完整接口须向 BD 获取）**：Fully Disclosed OAuth Broker（区域站称 **OKX Connect**）同时存在 OAuth 2.0 Bearer Token 直调（access 1h / refresh 3d，不含子账户模块）与 **Fast API**（OAuth 自动创建并绑定第三方 IP 白名单的 API Key）。7×24 后台仓位管理首选 **Fast API**，但完整 OAuth/Fast API 接口文档明确须联系 BD 获取，且须核实区域站及策略单覆盖。[O1]、[O2]、[O4]、[O5]
4. **Binance（生态准入门槛高）**：优先申请 Fast API 所在的 **OMS Toolkit** 生态及 `create:apikey` 等 OAuth 权限。公开 schema 证明可为用户创建 API Key 并以 RSA 公钥加密返回 Secret，不能因此理解为所有交易 API 都接受 OAuth Bearer token。[N1]、[N3]、[N4]、[N5]
5. **Gate（公开协议缺口最大，须先行商务确认）**：公开 API v4 文档与 Broker 页面未公布第三方商户 OAuth / Fast Connect 自动发 Key 协议；API Broker 的 `X-Gate-Channel ID` 仅做存量用户返佣归因；官方 `gate-mcp` 虽有 OAuth2 + PKCE，但明确禁止复用于其他资源且 `base` 非只读。需立即向 Gate BD 确认是否存在私有 Fast Connect 协议，获批前勿承诺一键连接上线。[G1]、[G2]、[G5]

### 去中心化交易所（DEX：均非 OAuth，公开免 BD 审批，采用“主钱包单次签名批准专用交易密钥”）

6. **Hyperliquid**：主钱包签署 `approveAgent` 批准专用 API wallet，平台托管 agent 私钥代签交易，示例无转账/提现权限；Builder fee approval 是独立授权。[H1]、[H2]、[H5]、[H6]
7. **Lighter**：主钱包 `personal_sign` 签署 `ChangeECDSAPubKey`（tx 54）注册专用 **secp256k1 ECDSA** Key（旧 Schnorr 将废弃），并强烈建议配合 L1 签名的 `POST /api/v1/setApiKeyRestrictions`（IP/有效期/市场白名单）在协议层锁死 Secure Withdrawal 与内部转账；撤销无需 L1 签名，且官方另提供只读 Token。[L1]、[L2]、[L3]、[L5]
8. **Aster**：V1 已于 2026-03-25 停止新建 Key，V3 提供公开无鉴权端点 `POST /fapi/v3/registerAndApproveAgent`，由 EVM（EIP-712 `chainId=56`）或 Solana（Ed25519 `chainId=101`）主钱包单次签名同时授予交易权、强制 `canWithdraw=false`、绑定 `ipWhitelist` 与 `expired`。须处理主钱包首次充值门槛（`-5050`）、交易 Agent 仍可触发主/子账户内部划转以及按 IP 计费限流（418 封禁）。[A1]、[A2]、[A3]、[A4]、[A5]

技术验证可**立即启动 3 家 DEX（Hyperliquid、Lighter、Aster）测试网 PoC**；5 家 CEX 的商务准入应**同步启动**（按协议公开度与落地确定性排序：Bybit / Bitget → OKX / Binance → Gate）。**“能连接一个新账户”与“能管理用户原有仓位”是不同的验收目标。**

核查日期：Bybit/Binance/Hyperliquid 为 2026 年 12 月 8 日，OKX/Bitget/Gate/Lighter/Aster 为 2026 年 12 月 9 日；来源与访问方式见 [来源索引](../references/official-sources.md)。全过程未提交申请、未登录交易所账户、未触发钱包签名、未创建或测试任何真实交易凭证。

## 产品需求与术语边界

### 我们真正需要的能力

- 用户在交易所官方页面或钱包中确认授权，不在我方页面输入 Key/Secret/Passphrase 或主钱包私钥。
- 可读取实际被管理账户的资产、仓位、订单与成交；按用户明确授权执行下单、撤单与仓位调整。
- 无需提现、外部转账或借贷权限；用户可以随时停止自动交易并撤销授权。
- 支持多用户、多账户、主子账户区分、过期恢复、权限变更、限流隔离和审计。

### 容易混淆的概念

| 概念 | 实际含义 | 不能推导出的结论 |
| --- | --- | --- |
| OAuth Login / MCP OAuth | 允许指定应用或官方 AI 工具访问获批能力 | 能登录即能下单、普通 SaaS 可复用官方 AI 客户端 ID 或 MCP Token |
| OAuth / 签名跳转加自动发 Key（Fast API） | 授权完成后由交易所自动创建并返回受限 API 凭证 | 后续交易不再需要 API 签名，或服务端不保存 Secret/Passphrase |
| API Broker 或返佣代码（`tag` / `X-CHANNEL-API-CODE` / `X-Gate-Channel ID`） | 合作身份、商业归因与返佣统计 | 自动取得任意存量用户的免 Key 交易授权 |
| Exchange / ND / DMA Broker 子账户 | Broker 主账户创建并管理其名下托管子账户 | 可以接管用户原来的独立主账户存量仓位 |
| AI / Agentic 独立子账户（Bybit AI / Bitget Agent Hub） | 交易所为 AI 对话工具隔离出的独立子账户 | 可以直接管理用户主账户中原有仓位 |
| 钱包连接 | 获取钱包地址并请求用户签名 | 钱包已授予后台持续交易权限 |
| API wallet / Agent / Lighter API Key | 经主钱包批准的代理签名私钥 | 天然禁止全部资金划转/退回 L1 提现，或自动隔离单一子账户 |
| Builder / Integrator code | 订单费用归属与附加费率授权 | 已经取得代客交易授权 |

## 横向比较

### 一、中心化交易所（CEX）对比

| 维度 | Bybit | Binance | OKX | Bitget | Gate |
| --- | --- | --- | --- | --- | --- |
| 当前可核实首选路径 | API Broker 正式 `scope=openapi` OAuth | OMS Toolkit / Fast API + OAuth `create:apikey` | FD OAuth Broker（OKX Connect）+ Fast API（另支持 Bearer 直调） | OAuth Broker FastAPI（RSA 签名跳转 + 密文回调） | 公开文档无商户 OAuth/Fast Connect；须向 BD 核实私有方案 |
| 协议公开完整度 | 高（已公开申请、授权、换 token、取 Key 主流程） | 中（已公开 Fast API 端点/schema 与 scope 名，依赖生态获批） | 中（已公开模式、TTL 与流程；完整 OAuth 端点须联系 BD） | 高（已直出完整 3 步参数、签名/加密样例与 FAQ） | 低（仅公开 API Broker 归因与不可复用的 MCP OAuth2） |
| 用户操作 | 官方页面登录批准 OpenAPI 访问 | 官方登录同意与安全校验 | 官方登录批准授权（Fast Connect） | 官方 `/en/account/oauth` 登录点击授权 | 私有方案待确认；公开路径仍为手工建 APIv4 Key |
| 派生交易凭证形态 | API Key + Secret（HMAC） | RSA 加密返回的 API Key + Secret（schema 另含非对称 `apiKeyPublicKey`） | Fast API：Key + Secret + Passphrase；Bearer 模式：1h access / 3d refresh | RSA 加密回调推送 `apiKey` + `passphrase` + `secret` | 待确认；常规为 APIv4 Key + Secret |
| IP 白名单与同步 | 提交 OpenAPI 白名单 IP | Fast API 支持可信 IP / 第三方 IP（最多 30 个），开交易须限 IP | 支持第三方应用 IP 白名单（IPv4/IPv6 CIDR） | 每回调最多 30 个 IP，支持后台 2FA 自助更新且**已发 Key 自动同步** | 常规 APIv4 支持绑定 IP；私有 Fast Connect 待确认 |
| 禁提现默认保障 | 须按获批权限核实并排除提现/划转 | Fast API 按显式交易开关创建，不含提现开关 | 公开 scope 仅 `read_only`/`trade`（不含子账户模块） | FAQ 明确排除提现与 P2P 权限 | 待确认（常规手工建 Key 需用户关闭提现） |
| 存量主账户适配 | 高（须核主/子账户与区域，巴/阿不支持） | 高（须核账户、合约/PM 与区域） | 高（须核子账户、区域站及策略单支持） | 高（须兼容 UTA 与 Classic `40084`） | 返佣支持存量用户（`X-Gate-Channel ID`），免 Key 接入待确认 |
| 主要不确定性 | 刷新/撤销端点、精细权限与区域覆盖 | 生态准入资格、RSA padding 与撤权联动 | BD 私有文档、Passphrase 交付、`50116` 单 Key 限制、撤权联动 | RSA padding 精确标准、公钥不可自助修改的轮换流程、服务端撤权接口 | 是否开放私有 Fast Connect 及准入门槛 |

依据：[B1]、[B2]、[B4]、[B7]、[N1]、[N3]、[N4]、[N5]、[O1]、[O2]、[O3]、[O4]、[O5]、[O6]、[BG1]、[BG2]、[BG3]、[BG4]、[BG5]、[G1]、[G2]、[G3]、[G4]、[G5]。

### 二、去中心化交易所（DEX）对比

| 维度 | Hyperliquid | Lighter | Aster |
| --- | --- | --- | --- |
| 当前可核实路径 | 主钱包 `approveAgent` | 主钱包 `ChangeECDSAPubKey`（tx 54）+ `setApiKeyRestrictions` | 主钱包 `POST /fapi/v3/registerAndApproveAgent` |
| 支持的主钱包类型 | EVM 钱包 | EVM 钱包（合约钱包须走链上 `changeECDSAPubKey` 且不支持限制接口） | EVM（EIP-712 `chainId=56`）与 Solana（Ed25519 `chainId=101`） |
| 平台商务准入 | 无需 BD 审批即可技术 PoC（仍须合规/地域审查） | 无需 BD 审批即可技术 PoC（仍须合规/地域审查） | 无需 BD 审批即可技术 PoC（注意受限司法辖区拦截） |
| 密钥算法与签名 | secp256k1 agent 私钥 | **secp256k1 ECDSA**（`key_type: 1`；Lighter Core 旧 Schnorr 将废弃） | secp256k1 EIP-712（交易 `chainId=1666`）或 Solana Ed25519 |
| 权限收紧与禁提现边界 | 示例无转账/提现权限，但恶意交易风险仍在 | **无限制 Key 可发退回原 L1 的 Secure Withdrawal**；启用市场白名单（≤16 市场）+ IP 白名单（≤16 IP）+ 有效期（≤180d）可在协议层锁死提现与转账（`71003`） | 授权时显式设 `canSpotTrade`/`canPerpTrade`/`canWithdraw=false`/`ipWhitelist`/`expired`；**但交易 Agent 仍可发起主/子账户内部划转** |
| 主/子账户边界 | 单个 agent 可代表主账户及其子账户并共享 nonce | **每个子账户有独立 `account_index`，须分别注册独立 API Key** | 主/子账户通过地址与签名区分，须核实多子账户绑定与划转权限 |
| 撤权与到期 | 主钱包替换/官方页撤权；pruning 后严禁复用旧地址 | **撤销无需 L1 签名**（注册 `0x02+32*0x00` 立即报 `21108`）；到期不自动撤挂单 | 到期自动失效；用户可在官方页删除，API 撤权端点须 PoC 核实 |
| 只读模式 | 直接按主/子地址查公开 Info 接口 | 官方原生 **Read-Only Token**（5m–10y，须持久化复用，创建耗 10,000 weight） | 需 V3 签名查询私有接口（无独立免交易只读 Key 开关须核实） |
| 特殊工程坑点 | 按 signer 维护原子 nonce（最高 100 窗口）；区分 `expiresAfter` | 交易按 Key 排队受 speed bump 阻塞，**吃单与撤单须拆 Key**；首次充值才建账户 | 2026-09-01 起**未充值主钱包报 `-5050`**；**API 限流按 IP 计费（418 封禁）** |
| 返佣/归因（可选） | `approveBuilderFee`（独立主钱包签名，builder 需 ≥100 USDC） | `ApproveIntegrator`（permissionless，非零费率需 Plus/Premium + L1 签名） | Builder 授权与查询端点（受用户隐私模式部分约束） |

依据：[H1]、[H2]、[H5]、[H6]、[H7]、[L1]、[L2]、[L3]、[L4]、[L5]、[L6]、[L7]、[A1]、[A2]、[A3]、[A4]、[A5]。表中的架构和适配判断不等于交易所产品承诺。

## 各家建议

### CEX 路线要点

- **Bybit**：向 `broker_program@bybit.com` 申请 API Broker 与正式 `scope=openapi` OAuth，配置独立 `oauth-admin` 应用；不混用 `ai-agent` AI 子账户 OAuth，注意排除巴西/阿根廷等暂不支持地区。[B7]、[B5]、[B6] 详见 [Bybit 专项](exchanges/bybit.md)。
- **Bitget**：通过 `broker@bitget.com` 申请 OAuth Broker（FastAPI）+ API Broker（`X-CHANNEL-API-CODE`）；在 KMS/Vault 中生成 2048-bit RSA PKCS8 密钥对后提交公钥（获批后不可自助改），利用其默认禁提现/P2P 与 IP 白名单自动同步能力，并兼容 UTA/Classic（`40084`）。[BG1]、[BG2]、[BG4] 详见 [Bitget 专项](exchanges/bitget.md)。
- **OKX**：通过 OKX Broker / OKX Connect 申请 Fully Disclosed OAuth Broker 并同步申请 Fast API + 第三方 IP 白名单（CIDR），第一时间向 BD 索取完整 OAuth 私有技术文档；7×24 场景优先 Fast API 而非 3 天 refresh 周期的 Bearer 直调，同时核实合约与策略单覆盖。[O1]、[O4]、[O5]、[O6] 详见 [OKX 专项](exchanges/okx.md)。
- **Binance**：通过 OMS Toolkit 入口申请 Fast API 与 `create:apikey`/`user:status` 等 OAuth 权限，不要把普通 Binance Login 当作交易授权；重点书面确认 RSA 解密填充、`apiKeyPublicKey` 非对称选项与撤权联动。[N1]、[N3]、[N4]、[N5] 详见 [Binance 专项](exchanges/binance.md)。
- **Gate**：先找 Gate Broker BD 书面核实私有 Fast Connect / OAuth 发 Key 资格，同时申请 `X-Gate-Channel ID`；严禁挪用 `gate-mcp` OAuth Token 到多租户 SaaS 交易通道；若短期未获私有协议，与产品经理明确是否先上过渡期手工受限 APIv4 Key 或延后支持。[G1]、[G5] 详见 [Gate 专项](exchanges/gate.md)。

### DEX 路线要点

- **Hyperliquid**：钱包连接 → 核对主账户 → 签署 named `approveAgent` → 托管 agent 私钥代签；初版不叠加 `approveBuilderFee`。[H1]、[H2]、[H5]、[H6] 详见 [Hyperliquid 专项](exchanges/hyperliquid.md)。
- **Lighter**：钱包连接 → 查 `accountsByL1Address` 与空闲 slot（4–254）→ 隔离生成 secp256k1 ECDSA Key → 预配/下发 `setApiKeyRestrictions`（IP/有效期/按策略选配市场白名单）+ `ChangeECDSAPubKey`；吃单与撤单分槽位防 speed bump 队头阻塞；纯看盘用户优先只读 Token（持久化缓存）。[L1]–[L5] 详见 [Lighter 专项](exchanges/lighter.md)。
- **Aster**：钱包连接（支持 EVM/Solana）→ 单次主钱包签名调用 `POST /fapi/v3/registerAndApproveAgent`（强制 `canWithdraw=false` + 绑定出口 IP + 到期时间）；严格分离授权 `chainId=56` 与交易 `chainId=1666`；拦截 `-5050` 提示充值，按出口 IP 池分片防范 HTTP 418 封禁。[A1]–[A5] 详见 [Aster 专项](exchanges/aster.md)。

## 对现有系统的改造

建议将原来的 `exchange + api_key + secret` 绑定记录拆为：

| 层次 | 核心字段或职责 |
| --- | --- |
| 连接记录 | tenant、用户、交易所、环境、外部账户标识（UID / 主地址 / `account_index`）、账户模式（UTA/Classic/单双仓）、连接状态、权限摘要、连接方式 |
| 授权事务 | 一次性 `state` / `serialNo`、PKCE 关联、callback、到期时间、单次消费状态、前端回跳与服务端回调幂等协调 |
| 凭证引用 | Vault 引用、凭证类型（OAuth token / HMAC / RSA / Key+Secret+Passphrase / secp256k1 / Ed25519 / RO token）、版本、过期时间；不放明文 |
| 能力矩阵 | 实际可用产品、只读/交易、禁提现/划转边界、IP 限制、市场白名单与子账户范围 |
| 签名适配器 | 覆盖各家差异：Bybit/Binance/Gate HMAC/RSA、OKX/Bitget 三元组+Broker 头/Tag、Hyperliquid Agent、Lighter ECDSA+slot/nonce、Aster 双域 EIP-712/Ed25519 |
| 生命周期服务 | 刷新（区分有/无 refresh token）、轮换、撤销（含 Lighter 自吊销与 CEX 撤权核验）、失效检测、挂单与执行队列停止 |

不要硬编码所有连接都存在 `refresh_token`（如 Bitget FastAPI 与三家 DEX 均无 OAuth `refresh_token`），也不要假设每家交易只需要一个密钥槽位（Lighter 吃单/撤单建议双 Key）。

## 迁移与上线顺序

| 阶段 | 工作 | 完成条件 |
| --- | --- | --- |
| 1. 商务与合规并行启动 | 同时推进 5 家 CEX 的 Broker/Fast API 准入（Bybit、Bitget、OKX、Binance、Gate），并完成 3 家 DEX 地域合规评估 | CEX 取得正式审批、私有文档与测试环境；DEX 明确支持地区 |
| 2. 安全底座建设 | 统一连接状态机、KMS/Vault、隔离签名网关、平台级密钥（Bitget RSA 私钥、Binance 解密私钥等）保护、出口 IP 池与 kill switch | 租户隔离、备份恢复、IP 限流隔离与日志泄密扫描通过 |
| 3. DEX 测试网 PoC（可立即开始） | 并行验证 Hyperliquid、Lighter、Aster 测试网授权、仓位读取、下单撤单、权限负向测试与撤权 | 三家完整正负向验证通过，主钱包私钥零触碰 |
| 4. CEX 获批后 PoC | 优先对接协议清晰且获批快的 Bybit / Bitget，随后对接 OKX / Binance，视 BD 结果推进 Gate | 确认原有仓位可读可管、禁提现、UTA/Classic 兼容与撤权联动 |
| 5. 存量用户迁移 | 新连接与旧手工 Key 按外部 UID/地址对账；冻结旧执行器再切换 | 单一执行权、不重复下单；用户确认后撤销旧手工 Key |
| 6. 灰度运营 | 低资金、低杠杆、币对白名单、异常熔断、IP 限流监控与告警 | 风险接受、异常响应与用户侧/平台侧撤权均可演练操作 |

时间安排以交易所准入与验证结果为门槛，不估算未经确认的审批天数。保留旧 Key 的过渡期必须有用户同意和独立访问控制，不允许静默回退旧凭证继续交易。

## 最终决策建议

- **立即推进技术 PoC**：Hyperliquid、Lighter、Aster 三家 DEX 均已公开免审批的钱包签名授权协议，可直接落地测试网验证与统一隔离签名底座。
- **立即启动商务准入（分梯队）**：第一梯队推进协议完整公开且匹配度高的 **Bybit**、**Bitget** 与成熟 Fast API 生态的 **OKX**、**Binance**；同步找 **Gate** BD 确认是否存在私有 Fast Connect，避免产品承诺落空。
- **架构统一原则**：统一连接状态机、能力矩阵与凭证生命周期，不强行统一 OAuth 协议形态与交易签名算法。
- **生产阻断项**：不能确认存量账户覆盖、禁提现/内部划转边界、撤权结果或平台/用户密钥隔离时，不上线自动交易。
- **不选择的捷径**：抓取用户密码/验证码、模拟登录提取 Cookie、浏览器插件代生成密钥、挪用官方 AI/MCP 客户端身份（Bybit `ai-agent` / Bitget Agent Hub / Gate MCP）充当多租户云端通道，或让用户提交主钱包私钥。

后续执行材料见 [准入与验证清单](admission-and-validation.md) 和 [安全架构](security-architecture.md)。

[B1]: ../references/official-sources.md#b1
[B2]: ../references/official-sources.md#b2
[B4]: ../references/official-sources.md#b4
[B5]: ../references/official-sources.md#b5
[B6]: ../references/official-sources.md#b6
[B7]: ../references/official-sources.md#b7
[N1]: ../references/official-sources.md#n1
[N3]: ../references/official-sources.md#n3
[N4]: ../references/official-sources.md#n4
[N5]: ../references/official-sources.md#n5
[O1]: ../references/official-sources.md#o1
[O2]: ../references/official-sources.md#o2
[O3]: ../references/official-sources.md#o3
[O4]: ../references/official-sources.md#o4
[O5]: ../references/official-sources.md#o5
[O6]: ../references/official-sources.md#o6
[BG1]: ../references/official-sources.md#bg1
[BG2]: ../references/official-sources.md#bg2
[BG3]: ../references/official-sources.md#bg3
[BG4]: ../references/official-sources.md#bg4
[BG5]: ../references/official-sources.md#bg5
[G1]: ../references/official-sources.md#g1
[G2]: ../references/official-sources.md#g2
[G3]: ../references/official-sources.md#g3
[G4]: ../references/official-sources.md#g4
[G5]: ../references/official-sources.md#g5
[H1]: ../references/official-sources.md#h1
[H2]: ../references/official-sources.md#h2
[H5]: ../references/official-sources.md#h5
[H6]: ../references/official-sources.md#h6
[H7]: ../references/official-sources.md#h7
[L1]: ../references/official-sources.md#l1
[L2]: ../references/official-sources.md#l2
[L3]: ../references/official-sources.md#l3
[L4]: ../references/official-sources.md#l4
[L5]: ../references/official-sources.md#l5
[L6]: ../references/official-sources.md#l6
[L7]: ../references/official-sources.md#l7
[A1]: ../references/official-sources.md#a1
[A2]: ../references/official-sources.md#a2
[A3]: ../references/official-sources.md#a3
[A4]: ../references/official-sources.md#a4
[A5]: ../references/official-sources.md#a5
