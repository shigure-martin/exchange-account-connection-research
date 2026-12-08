# Bybit Binance Hyperliquid 授权接入调研报告

## 结论摘要

以“用户保留自己的交易所账户，我方持续提供仓位管理”为目标，三家不能共用一套 OAuth 实现：

1. **Bybit**：当前官方 API Broker 指南已公开商户 `scope=openapi` OAuth：申请 client ID/secret、用户批准、兑换 token，再从 OpenAPI 资源取得用户 Key/Secret。这是首选路线；另有 `ai-account` PKCE 示例，只针对 AI 子账户，不应混用。[B7]、[B5]、[B6]
2. **Binance**：优先申请 Fast API 所在的 OMS Toolkit 生态及所需 OAuth 权限。公开 schema 证明可以为用户创建 API Key 并返回 Secret，不能因此理解为所有交易 API 都接受 OAuth Bearer token。[N1]、[N3]、[N4]
3. **Hyperliquid**：主钱包批准专用 API wallet，平台使用 agent 私钥代签交易；不需要让用户复制交易 API Key，但不能把 agent 私钥当作低风险登录 token。[H1]、[H2]、[H6]

技术验证可先从 Hyperliquid 测试网开始；Binance 和 Bybit 的商务准入应同时启动。**“能连接一个新账户”与“能管理用户原有仓位”是不同的验收目标。**

核查日期为 2026 年 12 月 8 日；来源与访问方式见 [来源索引](../references/official-sources.md)。未提交申请、未登录交易所账户、未触发钱包签名、未创建或测试任何真实交易凭证。

## 产品需求与术语边界

### 我们真正需要的能力

- 用户在交易所官方页面或钱包中确认授权，不在我方页面输入 Key/Secret。
- 可读取实际被管理账户的资产、仓位、订单与成交；按用户明确授权执行下单、撤单与仓位调整。
- 无需提现、内部划转或借贷权限；用户可以随时停止自动交易并撤销授权。
- 支持多用户、多账户、主子账户区分、过期恢复、权限变更和审计。

### 容易混淆的概念

| 概念 | 实际含义 | 不能推导出的结论 |
| --- | --- | --- |
| OAuth Login | 允许指定应用访问获批数据或能力 | 能登录即能下单，或普通应用可自行注册全部权限 |
| OAuth 加自动发 Key | 授权码或 token 驱动 API 凭证创建/取得 | 后续交易不再需要 API 签名或服务端不保存 Secret |
| API Broker 或返佣 ID | 合作身份、商业归因、配额或管理能力 | 自动取得任意存量用户的交易权限 |
| Exchange Broker 子账户 | Broker 主账户管理其子账户 | 可以无授权地访问用户原来的独立主账户 |
| 钱包连接 | 获取钱包地址并请求用户签名 | 钱包已授予后台持续交易权限 |
| API wallet 或 agent | 经主钱包批准的代理签名身份 | 具有用户主钱包全部权限，或只作用于我方数据库指定的子账户 |
| Builder code | 订单费用归属及收取 builder fee 的机制 | 已经取得代客交易授权 |

## 横向比较

| 维度 | Bybit | Binance | Hyperliquid |
| --- | --- | --- | --- |
| 当前可核实路径 | API Broker 正式 OpenAPI OAuth；另有 AI OAuth | OMS Toolkit / Fast API；合作伙伴 OAuth | `approveAgent` 和官方 SDK |
| 用户操作 | 官方页面登录批准 OpenAPI 访问 | 官方登录同意和账户安全校验，具体流程以获批配置为准 | 连接主钱包并签署 agent 授权 |
| 可观察的权限载体 | OAuth token 加 OpenAPI 资源返回的 API Key/Secret | OAuth token；Fast API 发放的 API Key/Secret | agent 私钥与主钱包授权记录 |
| 存量仓位适配 | 商户 OpenAPI 路线匹配度高，仍需确认主/子账户及产品范围 | Fast API 路线有匹配可能，须确认账户及产品覆盖 | 使用既有主/子账户地址，须验证 agent 边界 |
| 平台准入 | Broker 申请及正式快捷连接资格待确认 | 官方机构团队 onboarding 和 KYB；Login 非完全开放 | 公开技术接口；地区与经营合规仍需审查 |
| 服务端长期敏感材料 | token、Secret 或私钥，依正式模式而定 | client secret、token、派生交易凭证、响应解密私钥，依获批模式而定 | 托管模式中的 agent 私钥 |
| 禁提现是否足够 | 不足，恶意交易仍可造成亏损 | 不足，恶意交易仍可造成亏损 | agent 示例无转账/提现权限，但交易亏损风险仍在 |
| 主要不确定性 | 商户审批、权限细分、产品/地区覆盖与撤权联动 | 当前商业资格、scope、产品覆盖及撤权关联 | agent 多账户边界、到期/撤销实测与运营控制 |

依据分别为 [B1]、[B2]、[B4]、[B7]、[N1]、[N3]、[N4]、[H1]、[H2]、[H6]。表中的架构和适配判断不等于交易所产品承诺。

## 各家建议

### Bybit

商务申请首先明确：“给用户既有自有账户提供仓位管理，不需要提现或资金划转权限，希望接入 API Broker 的 `scope=openapi` OAuth。”官方要求向 `broker_program@bybit.com` 提交 UID 和 OpenAPI 白名单 IP，之后在 `https://www.bybit.com/app/user/oauth-admin` 配置应用并取得独立 client ID/secret。[B7]

正式商户路线为官方授权页 → 授权码 → access token → `/oauth/v1/resource/restrict/openapi` → API Key/Secret。后续仓位管理继续使用正式 V5 签名接口，不让用户操作密钥。官方注明巴西和阿根廷国际账户当前不支持该 OAuth；其他地区与产品仍需逐项核对。[B7]

另一套 `ai-agent / ai-account` PKCE OAuth 通过 `ai_accounts` 取得 AI 子账户交易凭证，仅作为单独的账户产品候选，不能用来替代对既有账户的正式 OpenAPI 授权。[B5]、[B6]

详见 [Bybit 专项](exchanges/bybit.md)。

### Binance

旧 Link 页面在本次读取中转向 OMS Toolkit，旧 Fast API 文档也转入 `vip-and-institutional-oms` 目录。因此商务沟通同时使用“原 Link and Trade / 当前 OMS Toolkit / Fast API”等名称，避免只按旧计划名称和旧门槛申请。[N3]、[N4]

Fast API schema 包含交易开关、可信 IP、第三方名称、响应加密公钥及返回的 `apiKey`/`secretKey`。对我们而言这是最接近“用户授权一次、平台取得后续交易凭证”的公开技术证据。是否批准、支持哪些账户与产品，以及撤销 token 是否同时删除交易 Key，需取得书面确认。[N4]

普通 Binance Login 有关闭生态伙伴准入说明；不能把普通登录与交易权限合并成一句“接 OAuth 即可”。[N1]

详见 [Binance 专项](exchanges/binance.md)。

### Hyperliquid

采用“连接钱包 → 核对主账户 → 签署 named agent 授权 → 读取实际账户状态 → 按批准策略代签”的流程。主钱包私钥不交给平台，平台也不要求用户去 API 页面手工生成和复制 agent 私钥。[H1]、[H2]、[H6]

后台持续运行需要隔离托管 agent 私钥；纯端侧签名则依赖用户设备在线，不能承诺浏览器关闭后继续运行。两者应作为不同产品模式，而非假设钱包连接自然解决后台签名问题。

Builder fee 是额外商业选择，不是 agent 授权的替代。初版建议不叠加 builder fee，先验证仓位管理、撤权和最小风险闭环。[H5]

详见 [Hyperliquid 专项](exchanges/hyperliquid.md)。

## 对现有系统的改造

建议将原来的 `exchange + api_key + secret` 绑定记录拆为：

| 层次 | 核心字段或职责 |
| --- | --- |
| 连接记录 | tenant、用户、交易所、环境、外部账户标识、连接状态、权限摘要、连接方式 |
| 授权事务 | state、PKCE 关联、callback、到期时间、单次消费状态 |
| 凭证引用 | Vault 引用、凭证类型、版本、过期时间；不放明文 |
| 能力矩阵 | 实际可用产品、只读/交易、提现/转账禁用、IP 限制与账户模式 |
| 签名适配器 | Bybit HMAC/RSA、Binance 签名 API、Hyperliquid agent 等正式支持的组合 |
| 生命周期服务 | refresh、轮换、撤销、失效检测、挂单与执行队列停止 |

不要硬编码所有连接都存在 `refresh_token`，也不要让交易服务直接读取通用 Secret。凭证轮换要与策略任务、WebSocket、订单幂等和连接状态一起更新。

## 迁移与上线顺序

| 阶段 | 工作 | 完成条件 |
| --- | --- | --- |
| 商务及账户确认 | 同时联系 Bybit 与 Binance；明确目标地区、现有账户、产品与权限 | 正式回复及已批准权限，而非仅表单提交 |
| 安全底座 | 连接状态机、Vault、隔离签名、最小权限、审计和 kill switch | 租户隔离、备份恢复与泄密检查通过 |
| Hyperliquid PoC | 测试网 agent 批准、交易、nonce、拒签、撤权 | 完整正负向验证，不保存主钱包私钥 |
| CEX PoC | 获批后分别对接授权和交易凭证取得 | 确认原有仓位可读可管、权限和撤权正确 |
| 用户迁移 | 新连接与旧连接按外部账户对账；冻结旧执行器再切换 | 单一执行权，不重复下单；用户确认后撤销旧 Key |
| 灰度运营 | 低资金、低杠杆、币对白名单、监控与告警 | 风险接受、异常响应和用户撤权均可操作 |

时间安排应以交易所准入与验证结果为门槛，不估算未经确认的审批天数。保留旧 Key 的过渡期必须有用户同意和独立访问控制，不允许静默回退旧凭证继续交易。

## 最终决策建议

- **立即推进**：Hyperliquid 的技术 PoC，以及 Bybit/Binance 的商务资格与账户范围确认。
- **架构统一**：统一连接、权限和凭证生命周期，不强行统一 OAuth 协议和交易签名。
- **生产阻断项**：不能确认存量账户适配、禁提现/转账边界、撤权结果或凭证隔离时，不上线自动交易。
- **不选择的捷径**：抓取用户密码/验证码、模拟登录提取 Cookie、浏览器插件代生成密钥、第三方不明“通用 OAuth”或让用户提交主钱包私钥。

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
[H1]: ../references/official-sources.md#h1
[H2]: ../references/official-sources.md#h2
[H5]: ../references/official-sources.md#h5
[H6]: ../references/official-sources.md#h6
