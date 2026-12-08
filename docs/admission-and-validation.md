# 交易所准入申请与验证清单

核查日期：2026 年 12 月 8 日。此清单用于准备申请及获批后的验证，不代表已完成申请、获得授权或完成实盘测试。

## 统一申请材料

以下是建议提前准备的材料，不应理解为三家交易所均公开要求全部项目：

- 企业主体、注册地、实际运营地、目标用户所在地、受益所有人及 KYC/KYB 材料。
- 产品网站、公司邮箱、仓位管理功能说明、现有用户与交易量区间，避免夸大预测。
- 演示视频：发起连接、官方授权页、权限说明、选账户、断开授权和风险提示。
- 账户模型：用户自己的既有主账户还是新子账户；资金是否仍由用户直接控制；是否涉及全权委托、跟单、理财或资产托管。
- 所需最小权限：产品范围、读取数据、下单、撤单、仓位调整；明确排除提现、转账、借贷与无关管理权限。
- 安全架构、固定出口 IP、注册 callback、凭证加密、租户隔离、应急撤权、隐私政策和用户协议。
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

## 获批后的最小验证实验

| 实验 | 通过条件 |
| --- | --- |
| 官方授权完整闭环 | 用户无需复制 Key/Secret，浏览器只显示官方确认页；我方未接触主钱包私钥 |
| 账户关联 | 回调后查询 UID 或真实主/子钱包地址，与用户选择一致 |
| 现有仓位可管理性 | 识别实际授权账户中的原仓位；不能用新空子账户替代“成功接管存量仓位” |
| 最小权限 | 读仓位、查挂单可用；交易按明确授权开放；提现、划转等负向测试在安全环境失败 |
| 下单及撤单 | 先测试网，再用户明确允许的小额灰度；记录幂等和对账结果 |
| 过期与刷新 | 模拟 token 过期与并发刷新，不丢失新凭证，不把刷新失败当成断网重试 |
| 撤权 | 从我方及用户在交易所侧分别撤销后均停止新交易，正确处理挂单与待执行任务 |
| 租户隔离与恢复 | 不能跨租户读取/使用凭证；旧备份与旧 agent 不恢复为有效连接 |
| 区域及产品兼容 | 不支持的主体、账户和产品明确拒绝，不静默退回更高权限方案 |

生产放行条件是正式准入、权限矩阵、撤权实测和风险接受同时完成；公开文档可读或 OAuth demo 能跑通不构成生产放行。

[B1]: ../references/official-sources.md#b1
[B4]: ../references/official-sources.md#b4
[B5]: ../references/official-sources.md#b5
[B6]: ../references/official-sources.md#b6
[B7]: ../references/official-sources.md#b7
[N1]: ../references/official-sources.md#n1
[N3]: ../references/official-sources.md#n3
[N4]: ../references/official-sources.md#n4
[N5]: ../references/official-sources.md#n5
[H1]: ../references/official-sources.md#h1
[H2]: ../references/official-sources.md#h2
[H5]: ../references/official-sources.md#h5
[H6]: ../references/official-sources.md#h6
