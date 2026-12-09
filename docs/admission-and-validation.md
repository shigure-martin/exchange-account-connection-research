# 交易所准入申请与验证清单

核查日期：2026 年 12 月 9 日（Bybit/Binance/Hyperliquid 2026-12-08；OKX/Bitget/Gate/Lighter/Aster 2026-12-09）。此清单用于准备申请及获批后的验证，不代表已完成申请、获得授权或完成实盘测试。

## 统一申请材料

以下是建议提前准备的材料，不应理解为所有交易所均公开要求全部项目：

- 企业主体、注册地、实际运营地、目标用户所在地、受益所有人及 KYC/KYB 材料。
- 产品网站、公司邮箱、仓位管理功能说明、现有用户与交易量区间，避免夸大预测。
- 演示视频：发起连接、官方授权页、权限说明、选账户、断开授权和风险提示。
- 账户模型：用户自己的既有主账户还是新子账户；资金是否仍由用户直接控制；是否涉及全权委托、跟单、理财或资产托管。
- 所需最小权限：产品范围、读取数据、下单、撤单、仓位调整；明确排除提现、外部转账、借贷与无关管理权限。
- 安全架构、固定出口 IP（IPv4/IPv6 及 CIDR 规划）、注册 callback、凭证加密、租户隔离、应急撤权、隐私政策和用户协议。
- 预计调用量、WebSocket 连接数、峰值订单速率、测试网与灰度上线计划。

## Bybit

### 官方入口与已公开流程

从 [Bybit Broker Program](https://www.bybit.com/en/broker) 的申请表进入，申请表包含 Bybit UID、Broker type、网站、联系人、邮箱、月交易量和业务说明。页面表示客户经理会在一个工作日内联系；这是页面承诺，不是审批时限或一定获批的保证。[B1]

优先选择与现有用户自有账户模型一致的 API Broker 路线；Exchange Broker 的主子账户体系不能自动替代原用户账户授权。官方 AI OAuth 需另外明确其是否允许第三方 SaaS 商用以及对应 onboarding。[B4]、[B5]、[B6]

正式 OpenAPI OAuth 的官方步骤为：向 `broker_program@bybit.com` 提交 UID 与 OpenAPI 白名单 IP；获准后在 `https://www.bybit.com/app/user/oauth-admin` 配置应用与 callback，取得自己的 client ID/secret，使用 `scope=openapi`。当前官方明确巴西和阿根廷国际账户不支持此 OAuth。[B7]

### 必须取得书面答复

1. 我方产品能否开通正式 `openapi` OAuth？API Broker 资格与 OAuth 商户开通分别需要什么审批？
2. 商户 OAuth 是否支持 PKCE、精细权限选择、回调精确匹配强化及安全校验配置？AI OAuth 如需单独采用，其资格是否另外审批？
3. 正式 OpenAPI OAuth 对既有主账户/普通子账户的范围是什么？如另用 AI 子账户，是否必须用户主动划转资产？
4. scopes、完整 token 协议、过期与刷新、撤销接口、token 与派生 API Key 的关联关系，以及用户端撤权入口。
5. UTA、现货、USDT/USDC/反向合约、期权与不同区域主体分别支持到什么范围？
6. 是否支持交易所托管的第三方 IP 列表、只读模式、禁提现/划转、RSA 型凭证，以及密钥生命周期限制？
7. 测试环境、认证测试、审核材料、商业条款、Broker 标识、返佣归因和上线 SLA。

## Binance

### 官方入口与已公开流程

[旧 Link 入口](https://www.binance.com/en/link) 本次通过文本渲染返回 OMS Toolkit 页面及新入口 `https://www.binance.com/en/oms-toolkit`。官方流程为申请、VIP and Institutional 团队 onboarding 与 KYB、API 集成、配置上线。[N3]

申请时使用“为用户既有账户提供仓位管理的 technology solution provider，申请 Fast API / OMS Toolkit 及对应 OAuth 权限”的表述。不要只申请 Binance Login：其公开介绍明确仅向 close ecosystem partners 提供，而且普通登录/身份数据权限不自动赋予下单能力。[N1]、[N4]

### 必须取得书面答复

1. 我方产品属于 OMS Toolkit、旧 Link and Trade，还是其他当前合作计划？Fast API 是否适用现有用户、现有 API Broker 或仅特定合作商？
2. OAuth app、Fast API 与 Broker/OMS 身份是否分别审批？需要哪些 KYB、地区准入、合规及业务量材料？
3. 已公开 `POST /v1/api-key/create` 与 `GET /v1/api-key/user-status`；我方需要获批哪些 scope 组合？`create:apikey`、`user:status` 的适用限制、IP 管理、权限查询及删除/撤销文档是什么？[N4]、[N5]
4. `publicKey` 返回加密使用的精确 RSA 填充、密钥编码、密钥长度和轮换方式；`apiKeyPublicKey` 的用途和支持的 API 签名算法。
5. 普通 OAuth token 是否仅用于发放/管理 Key，后续 Spot 与 Futures 是否继续使用签名 API；是否存在已批准的直接 token 交易能力？
6. 用户撤销 OAuth 后，已发放 API Key 是否同步失效？反向删除 Key 对 token 有何影响？
7. Spot、Margin、USDⓈ-M、COIN-M、Options、Portfolio Margin、子账户和地区主体的权限矩阵；账户未开通产品时如何报错。
8. Trusted Third Party IP 模式的申请和变更 SLA、最大 Key 数、Secret 轮换、存量用户与商业归因规则。

当前材料不提供固定交易量门槛、费用比例或审批时长；不以历史 Broker 文章中的门槛作为当前正式要求。

## OKX

### 官方入口与已公开流程

从 [OKX Broker / Connect 主页](https://www.okx.com/en/broker)（本次渲染跳转至 `https://www.okx.com/en-us/connect/home`）进入，申请成为 **Fully Disclosed API + OAuth Broker（或对应区域站 OKX Connect）**，并同步申请 **Third-Party App IP Whitelist**（公网 IPv4/IPv6 CIDR）。申请表须提供五项信息：Third-Party Servers IP Whitelist、Redirect URL、Logo、Fast API permissions、Cross Domain Name。[O1]、[O2]、[O5]、[O6]

官方说明约 2 个工作日完成申请表初审，获批后邮件发放 `client_id` 与 `client_secret`，并由客户经理对接签约与技术联调；完整 OAuth 端点规范文档明确须联系 BD 获取（`To receive documents for OAuth, please contact your BD.`）。不要误选 Non-Disclosed / DMA Broker 子账户路线。[O1]、[O4]

### 必须取得书面答复

1. 我方是否获批 **Fast API** 资格（而非仅普通 API Broker `tag` 返佣）？请提供完整 OAuth 2.0 与 Fast API 私有技术文档。
2. Fast API 创建 API Key 时，`passphrase` 是由我方提交、OKX 生成还是固定规则？单用户仅允许创建一个 Fast API Key（错误码 `50116`）在重连或异常中断后如何恢复？
3. OAuth Bearer Token（access 1h / refresh 3d）与 Fast API 派生 Key 分别支持哪些账户与产品（现货、永续/交割合约、Unified Account、普通子账户）？策略单（TP/SL、计划单、TWAP 等）在两条通道上是否均受支持？[O1]、[O4]
4. 用户在 OKX 侧撤销 OAuth 授权后，通过 Fast API 生成的 API Key 是否自动失效？是否存在服务端主动吊销接口？
5. Third-Party App IP Whitelist 变更需通知 OKX 处理的 SLA 是多久？变更后已创建的存量 Fast API Key 是否自动同步更新？[O6]
6. 全球站、EEA 与美国站（OKX Connect）在主体审批、域名、产品及合规上的独立要求是什么？[O3]、[O4]

## Bitget

### 官方入口与已公开流程

从 [Bitget Broker Program](https://www.bitget.com/broker) 提交申请，或直接联系 `broker@bitget.com` / `@Bitget_Broker_Ops`，申请同时开通 **OAuth Broker（Fast API）** 与 **API Broker（Channel API Code）**。[BG3]、[BG4]

获批后登录 Broker Portal 进入 **Fast API Configuration Management**，提交平台名、联系方式、服务器 IP 白名单（每回调最多 30 个 IP）、64×64 PNG Logo、回调 URL 与 **2048-bit RSA PKCS8 公钥**，经 2FA 提交与人工审核生效后取得 `clientId`。生效后回调 URL 与 IP 白名单可 2FA 自助修改且自动同步已发 Key，**但 RSA 公钥获批后不可自助修改**。[BG1]、[BG2] 不要用面向个人 AI 助手的 Agent Hub（隔离 Agentic 子账户）或 ND Broker 子账户体系替代。[BG5]

### 必须取得书面答复

1. FastAPI 回调中加密 `data` 与 `sign` 的精确 RSA Padding（如 `RSA/ECB/PKCS1Padding` 或 OAEP）与字符编码要求是什么？是否提供非 Java 测试向量？[BG1]
2. 若平台级 2048-bit `rsaPrivateKey` 需要应急轮换，联系支持更换不可自助修改的 `rsaPublicKey` 的正式流程、验证要求与 SLA 是什么？[BG2]
3. 我方能否加入 `userId` 返回白名单（而非只收到加密的 `openId`）？单用户重复走 FastAPI 授权是覆盖旧 Key 还是新建 Key？[BG1]
4. FastAPI 自动创建的 Key 能否支持只读模式（Read-Only）？在 UTA（V3）与 Classic（V2，`40084`）账户、子账户以及非加密品类（CFD/股票代币）上的默认权限边界是什么？[BG1]、[BG4]
5. 用户在 Bitget 侧删除 Fast API Key 后平台如何检测？是否存在经纪商侧主动吊销/删除用户 Fast API Key 的接口？
6. `X-CHANNEL-API-CODE` 与 FastAPI 组合使用时的返佣归因规则及受限地区清单是什么？[BG4]

## Gate

### 官方入口与已公开流程

从 [Gate Broker Program](https://www.gate.com/broker) 点击 `Apply Now` 提交 **API Broker** 申请并联系专属 BD 经理。公开页面已确认 API Broker 获批后可额外申请 `X-Gate-Channel ID` 以覆盖存量 Gate 用户返佣，但**公开 API v4 文档未发布第三方商户 OAuth / Fast Connect 自动发 Key 协议**。[G1]、[G2]

不要将官方 `gate-mcp`（`https://api.gatemcp.ai/mcp/exchange`）的 OAuth2 + PKCE 流程挪作多租户 SaaS 交易通道，官方已明确禁止跨资源复用 token 且其 `base` 并非只读。[G5]

### 必须取得书面答复

1. Gate 是否向获批 API Broker 提供私密发放的 **Fast Connect / Fast API（OAuth 自动创建并绑定 IP 白名单的 APIv4 Key）** 接入协议？若存在，准入门槛、审核周期与技术文档获取流程是什么？
2. 若存在私有 Fast Connect，是否默认关闭提现/转账、自动绑定并同步我方固定出口 IP、支持 Unified Account（现货/永续/交割/期权）以及是否豁免常规 Key 过期？
3. 私有 Fast Connect 下，用户既有主账户与普通子账户是否均可接入，撤权联动与服务端吊销接口如何定义？
4. 若我方现阶段无法获批私有 Fast Connect，Gate 是否推荐先以 `X-Gate-Channel ID` + 用户手工创建受限 IP 白名单 APIv4 Key 作为过渡方案？
5. 美国站与其他受限司法辖区的主体隔离与域名规范是什么？[G1]

## Hyperliquid

### 准入与用户授权

公开 API 和官方 SDK 给出了主钱包批准 agent 的技术流程，技术验证不依赖 CEX 风格的 client ID/KYB 发放步骤。这不等于地域或监管意义上“无准入要求”，上线前仍需确认服务条款、限制地区和本产品经营义务。[H1]、[H2]、[H6]

交易授权使用 `approveAgent`。如另行收取 builder fee，需要主钱包单独 `approveBuilderFee`；官方文档要求 builder 账户满足至少 100 USDC 的 perps account value 及标准 account abstraction 模式，不能把这个条件误当成普通 agent 接入保证金。[H5]

### 必须验证或确认

1. 主钱包与授权对象是否一致，签名域、Mainnet/Testnet、chain ID、agent 地址是否正确。
2. named/unnamed agent 配额、过期字段语法、替换与撤销结果；过期字段的时间单位须以实现与测试确认为准。
3. 同一主账户下多子账户的 agent 授权边界，不以本地数据库的子账户标记代替协议限制。
4. 代理签名不能执行资金转移/提现；哪些账户设置动作允许 agent，逐项做负向测试，不泛化为所有管理动作都可代签。[H6]
5. 用户拒签、钱包切换、agent 撤销、过期、账户清空后 pruning、旧地址不复用，以及主账户数据查询。
6. nonce 并发、重启恢复、延迟请求、SDK 签名序列化、WebSocket 重连和订单幂等。
7. 如收 builder fee，验证授权费率上限、每单实际费率、用户撤回及费用披露；商业返佣与交易授权分开验收。

## Lighter

### 准入与用户授权

公开文档、测试网（`chain_id=300`）与官方 Python/Go/WASM SDK 允许直接开展技术 PoC，无需 CEX 式 BD 审批；上线前仍须核查服务条款与地区合规。[L1]、[L2]、[L3]、[L6]

交易授权采用主钱包 `personal_sign` 签署 `ChangeECDSAPubKey`（tx 54，secp256k1 ECDSA `key_type: 1`），并配合 L1 签名的 `POST /api/v1/setApiKeyRestrictions` 锁定权限；可选的 Partner Attribution（`ApproveIntegrator`）无需审批，但收取非零费率要求用户为 Plus 或 Premium/Advanced 档位且由 L1 签名。[L1]、[L3]、[L5]

### 必须验证或确认

1. `accountsByL1Address` 正确识别存量主账户与倒序编号的子账户，优雅处理未充值账户（`21100`）与 Safe 等合约钱包（不支持 `personal_sign` 及 `setApiKeyRestrictions`）。[L1]、[L2]、[L4]
2. 自动探测空闲 `api_key_index`（4–254），绝不覆盖 `0–3` 或用户其他工具占用的槽位；确认每个子账户独立注册 Key。[L1]、[L2]
3. **关键安全验收**：在注册前预调用或注册后立即调用 `setApiKeyRestrictions`（IP 白名单 ≤16 单 IP、有效期 ≤180 天、市场白名单 ≤16 市场），负向验证未在白名单的市场报 `71002`、Secure Withdrawal / 转账 / 改配置报 `71003`、非白名单 IP 报 `71006`；同时验证换 Key 时新公钥默认无限制须重新下发限制。[L1]、[L7]
4. ECDSA 64 字节无 `v` 签名格式及 `/apikeys` 派生地址校验；区分 Lighter Core 与 Robinhood Chain（仅 Schnorr 且保留 slot `157`）。[L1]、[L3]
5. 吃单 Key 与挂单/撤单 Key 拆分防止 speed bump 队头阻塞，验证拒绝交易是否消耗 nonce 及 `nextNonce`/`GET /api/v1/tx` 安全重试。[L4]
6. 只读连接使用 `ro:` 只读 Token 且持久化复用（避免 `tokens/create` 10,000 weight 消耗）。[L1]
7. 平台主动提交 `0x02` + 32 零字节实现无 L1 签名的自吊销，验证旧 Key 立即报 `21108`，并妥善处理到期/撤权后的未成交挂单。[L3]

## Aster

### 准入与用户授权

Aster 已停止 V1 新建 API Key，V3 公开文档与 `POST /fapi/v3/registerAndApproveAgent` 允许直接开展测试网 PoC，无需 CEX 式 BD 审批；但本次访问官方 API Wallet 页面明确出现受限司法辖区拦截提示，地域合规必须前置核查。[A1]、[A2]、[A4]

### 必须验证或确认

1. EVM（EIP-712 `domain.chainId = signatureChainId = 56`）与 Solana（Ed25519 `signatureChainId = 101`）主钱包单次签名调用 `POST /fapi/v3/registerAndApproveAgent`，验证微秒级 `nonce` ≤10 秒时间窗、强制 `canWithdraw=false`、绑定 `ipWhitelist`（空格分隔 IP/CIDR）与 `expired`（毫秒）。[A2]
2. 验证未充值主钱包调用鉴权接口返回 `-5050`（`This function can only be used after deposit`）时的用户引导，以及已充值存量账户仓位可读可管。[A3]
3. 严格区分日常交易签名域（`domain.chainId = 1666`），验证微秒单调 nonce 分配器、每 Agent 100-nonce 滑动窗口、`nonceWindow` 超时拒绝（`-4227`）与 `guardedCancelOrder`。[A2]、[A3]、[A5]
4. **关键权限负向测试**：确认 `canWithdraw=false` 阻断外部提现；同时实测 `POST /fapi/v3/subAccountTransfer` 在交易权 Agent 下的主/子账户内部划转行为边界，并由我方网关额外阻断非授权划转。[A2]
5. 实测官方 API Wallet 页面删除与到期自动失效行为，向官方核实公开 `CHANGELOG` 中提及的 Agent Wallet query/update/delete 接口精确文档。[A3]、[A4]
6. 验证多租户共享固定出口 IP 下的 IP 级限流与 HTTP 418 封禁防护（WebSocket User Stream 优先 + 出口 IP 分片 + 租户熔断）。[A2]
7. 如后续评估 Builder 分成，独立验证 Builder 授权、用户隐私模式对 Builder 查询的影响及费用披露。[A2]、[A3]

## 获批后的最小验证实验

| 实验 | 通过条件 |
| --- | --- |
| 官方授权完整闭环 | 用户无需复制 Key/Secret/Passphrase，浏览器只显示官方确认页或钱包签名窗；我方未接触主钱包私钥 |
| 账户关联 | 回调/签名后查询 UID 或真实主/子钱包地址（`account_index`），与用户选择一致 |
| 现有仓位可管理性 | 识别实际授权账户中的原仓位；不能用新空子账户（如 AI/Agentic/DMA 子账户）替代“成功接管存量仓位” |
| 最小权限与资金边界 | 读仓位、查挂单可用；交易按明确授权开放；外部提现、无关转账等负向测试失败（含 Lighter `71003` 与 Aster 内部划转核验） |
| 下单及撤单 | 先测试网，再用户明确允许的小额灰度；记录幂等、nonce 连续性和对账结果 |
| 过期与刷新 | 模拟 token 过期/并发刷新（含 OKX 1h/3d 窗口）或 DEX 密钥到期，不丢失新凭证，不把刷新失败当成断网重试 |
| 撤权 | 从我方及用户在交易所/链上侧分别撤销后均停止新交易（含 Lighter `0x02+32*0x00` 自吊销），正确处理挂单与待执行任务 |
| 租户隔离与限流恢复 | 不能跨租户读取/使用凭证；旧备份与旧 agent 不恢复为有效连接；单租户高频不触发全平台 IP 封禁（Aster 418 等） |
| 区域及产品兼容 | 不支持的主体、账户模式（UTA/Classic）和产品明确拒绝，不静默退回更高权限方案 |

生产放行条件是正式准入、权限矩阵、撤权实测和风险接受同时完成；公开文档可读或 OAuth/SDK demo 能跑通不构成生产放行。

[B1]: ../references/official-sources.md#b1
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
[G5]: ../references/official-sources.md#g5
[H1]: ../references/official-sources.md#h1
[H2]: ../references/official-sources.md#h2
[H5]: ../references/official-sources.md#h5
[H6]: ../references/official-sources.md#h6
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
