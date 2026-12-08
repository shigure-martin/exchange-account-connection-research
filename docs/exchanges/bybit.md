# Bybit 授权接入专项

核查日期：2026 年 12 月 8 日。来源编号对应 [官方来源索引](../../references/official-sources.md)。

## 适用于本项目的结论

Bybit 当前 API Broker 文档已公开 **商户 OpenAPI OAuth** 的申请和集成主流程，使用 `scope=openapi` 并返回用户 API Key/Secret，是本项目首选。另有 `ai-account` PKCE 示例，仅针对 AI 子账户；这两套授权不能混用。[B7]、[B5]、[B6]

## 四种路线的区别

| 路线 | 已核实事实 | 对现有系统的影响 |
| --- | --- | --- |
| API Broker | 有官方计划、申请表、专属客户经理流程和 API 能力 | 可作为商务入口，但 Broker 身份本身不授予用户账户权限 |
| 商户 OpenAPI OAuth | 当前 API Broker 指南给出了获批后独立 client ID/secret 及取得用户 API Key/Secret 的主流程 | 与用户免复制 Key 的目标直接匹配，应优先申请 |
| Exchange Broker | 官方 V5 有仅供 exchange broker 主账户查询的 account-info 接口 | 属于 Broker 管理主子账户的模式，不等同于连接用户已有独立主账户 |
| 官方 AI OAuth | 官方 `bybit-exchange/skills` 提供 PKCE 流程，并用 token 获取 AI 子账户 API 凭证 | 可以研究免复制密钥体验；scope、账户范围和 SaaS 资格需单独确认 |

依据：[B1]、[B4]、[B5]、[B6]、[B7]。官方 API Key 查询文档还区分 personal 与 third-party app Key，可验证 Key 权限与归属，但该字段本身不代表接入已经向所有开发者开放。[B2]

### 关于 Quick Connect

部分猜测的 Quick Connect 帮助文章地址返回“当前站点不支持”，没有作为证据。最终以当前官方 API Broker 下的 **OAuth Integration Guidance** 为准，它已经给出商户 `openapi` 路线。商务沟通可同时说明“希望达到 Quick Connect 式体验”，但工程接入采用正式协议，不靠营销名称推断。[B7]

不要用第三方交易工具自己的快捷连接页面证明我方已具备相同资格，也不要根据 Broker ID、返佣统计或第三方 Key 类型自行拼接 OAuth URL。

另一个已核实的官方证据是当前 Integration Guidance 对 EEA 用户的注记：EU API 仅支持 API Broker 用户的 “Connect to Third-Party Applications” 功能。这证明存在受合作身份和区域条件约束的官方第三方连接能力，但仍不足以推导全球通用的 Quick Connect 协议。[B3]

## 首选的商户 OpenAPI OAuth

### 正式申请

官方要求向 **`broker_program@bybit.com`** 提交：[B7]

1. Bybit UID：用于登录 OAuth 管理后台。
2. OpenAPI 白名单 IP：只对 OpenAPI 访问适用，官方说明 OAuth 管理后台没有同样的 IP 限制。

获准后使用对应 UID 登录 `https://www.bybit.com/app/user/oauth-admin`，设置应用名称、邮箱、Logo 及 callback，取得自己的 `client_id` 和 `client_secret`。这才是自有平台的身份，不是官方 AI 工具的 `ai-agent`。

### 已公开的协议主流程

| 步骤 | 当前官方指南 |
| --- | --- |
| 授权页 | `https://www.bybit.com/en/oauth`，携带 client ID、`response_type=code`、注册 redirect URI、`scope=openapi` 和随机 state |
| 回调 | 带 code、scope、state 等字段跳回配置的地址；code 一次性且短期有效 |
| token | `POST https://api2.bybit.com/oauth/v1/public/access_token`，表单发送 `client_id`、`client_secret`、`code` |
| token 响应 | access token、refresh token、类型和有效期字段 |
| 获取交易凭证 | `GET https://api2.bybit.com/oauth/v1/resource/restrict/openapi`，使用 Bearer access token |
| 资源响应 | `result.api_key` 与 `result.api_secret` |
| 后续交易 | 用派生凭证签署正式 V5 API 请求，不用 Bearer token 替代 V5 签名 |

以上来自 [B7]，是文档核实，不是调用测试。授权 URL 可以按正式获批配置构造，但本仓库没有发起授权或获取凭证。

### 重要限制与未决问题

- **当前不支持巴西、阿根廷国际账户的 OAuth。** 其他区域、主/子账户与产品仍须验证，不由此反推全部都支持。[B7]
- 指南允许多个 callback，且写明传入 redirect URI 未匹配时会回退到第一条。我们应在发起授权前自行精确校验注册地址，并在回调端严格校验 state/会话，不能依赖这种 fallback。[B7]
- token 响应示例为 access token 86400 秒、refresh token 2592000 秒；只按实际响应管理，不作为永久生命周期承诺。[B7]
- 商户指南没有完整给出刷新请求、撤销流程、派生 Key 的自动失效关系、精细权限选择或 PKCE 支持说明；需向官方补齐，不能直接移植 AI 客户端协议。
- `/v5/broker/whitelist/ip` 官方资料涉及分配给客户的 dedicated hostname 和白名单，须从白名单 IP 查询。不能把该接口擅自解释为任意用户 API Key 的动态 IP 配置入口。[B8]
- Broker Dedicated Connection 是低延迟专用线路，另有交易量/推荐用户与审批要求；它不是基本 OAuth 的必选步骤，不能把专线门槛当成 OAuth 商户的通用门槛。[B9]

## 已公开的官方 AI OAuth 流程

以下字段来自固定提交的官方示例源码，仅用于理解机制，不代表我方已获该 client ID 的商用使用许可。[B5]、[B6]

| 项目 | 示例中的值或行为 |
| --- | --- |
| 客户端 | `client_id=ai-agent` |
| 授权页 | `https://www.bybit.com/oauth` |
| 授权模式 | `response_type=code`、PKCE S256、state |
| scope | `ai-account` |
| token | `https://api2.bybit.com/oauth/v1/public/access_token` |
| refresh | `https://api2.bybit.com/oauth/v1/public/refresh_token` |
| 受保护资源 | `https://api2.bybit.com/oauth/v1/resource/restrict/ai_accounts` |
| 最终交易凭证 | 所选 AI 子账户的 `api_key` 和 `api_secret` |

示例兑换 token 使用 `client_id`、`code`、`code_verifier`，不是套用通用模板自动加入全部 OAuth 参数。源码说明该客户端不使用 client secret，而通过 PKCE 校验。对自有 SaaS 应取得独立的正式协议与注册信息，不能直接照搬官方本地工具的 callback 或客户端类型。

顺序是：生成 PKCE 与 state → 用户在 Bybit 登录确认 → 处理 code → 兑换 token → 列出 AI 子账户 → 用户选择已有 AI 子账户或确认创建 → 取得子账户 HMAC 凭证 → 用正式交易 API 操作该子账户。

官方示例显示可选择/创建 AI 子账户；文档的创建选项以少于 5 个 AI 子账户为条件。这是示例可观察行为，不应在未确认时写入我方商业套餐或承诺所有主体都支持相同配额。[B5]

## 凭证与权限含义

OAuth token 用于 OAuth 资源访问；HMAC Key/Secret 用于后续 Open API 交易。两类凭证均需安全保存，不应把 token 过期和交易 Key 失效当成同一件事。[B5]、[B6]

V5 `/v5/user/query-api` 可查询 `readOnly`、`permissions`、绑定 IP、Key 类型、外部用户标识及期限相关信息；官方接口说明 Secret 始终为空，因此不能用它重新读取丢失的 Secret。[B2]

普通仓位管理应只开必要交易能力，排除 Wallet 中 Withdraw 与资金划转类能力。具体 UTA、合约及现货权限字段以当前官方文档和目标账户实测为准。不要只看“连接成功”而跳过权限检查。

Bybit 交易 API 支持系统生成的 HMAC Key，以及自生成 RSA Key 对的签名模式；**这不意味着 AI OAuth 路径默认也会发放 RSA 凭证**。官方 AI OAuth 文档明确其直接提供 HMAC 凭证。[B3]、[B5]

官方 AI helper 将凭证以受限文件权限写入本地目录；这是单用户工具的实现线索，不是生产多租户 SaaS 的 Vault 设计。不能直接把所有用户凭证放在共享的 `~/.bybit` 目录。

## 准入步骤

1. 通过 [Broker Program](https://www.bybit.com/en/broker) 申请，准备实体、UID、网站、联系人、交易量与业务说明；按 OAuth 指南给商务邮箱发送 UID 和 OpenAPI 白名单 IP。[B1]、[B7]
2. 明确产品不是提现或资金归集服务，而是用户自有账户的只读/交易仓位管理。
3. 开通自己的 OAuth 管理后台和应用，使用正式 `openapi` scope，书面确认权限细分、品牌展示、用户安全校验和支持地区。[B7]
4. 优先验证现有主账户/普通子账户覆盖；若另行考虑 AI OAuth，则将 AI 子账户与潜在资产迁移作为不同产品方案。
5. 获批后完成 token、派生 Key、IP 白名单、权限校验、到期恢复和撤权测试，再灰度放量。

申请页“一个工作日联系”不能解释为一个工作日审批；页面营销标题也不是准入或部署 SLA。页面 API limit boost 的交易量文案是权益说明，不应解释为统一准入门槛。[B1]

## 必须解决的上线阻断项

- 我方是否能拥有独立授权应用，而非借用 `ai-agent`？
- 用户原有仓位是否属于实际授权账户？
- 交易 Key 与 token 的存续、撤销和权限缩减是否联动？
- 不同 Bybit 区域主体、UTA 与产品是否支持相同授权？
- 撤销后是否还有挂单、待执行任务或其他有效旧 Key？

详细商务问题见 [准入清单](../admission-and-validation.md)，生产凭证管理见 [安全方案](../security-architecture.md)。

[B1]: ../../references/official-sources.md#b1
[B2]: ../../references/official-sources.md#b2
[B3]: ../../references/official-sources.md#b3
[B4]: ../../references/official-sources.md#b4
[B5]: ../../references/official-sources.md#b5
[B6]: ../../references/official-sources.md#b6
[B7]: ../../references/official-sources.md#b7
[B8]: ../../references/official-sources.md#b8
[B9]: ../../references/official-sources.md#b9
