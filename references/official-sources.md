# 官方资料与证据索引

核查日期：2026 年 12 月 28 日（Bybit、Binance、Hyperliquid 与安全标准技术资料初核于 2026-12-08；OKX、Bitget、Gate、Lighter、Aster 技术资料初核于 2026-12-09；五家 CEX 商务准入与 KYB 资料初核于 2026-12-10；五家 CEX 商务准入、Bitget 2026 年 12 月变更日志与三家 DEX 技术文档全量复核于 2026-12-28）。编号与各报告中的引用一一对应。每条只摘录支持结论的必要短句；未转载全文。完整来源 URL、实际获取 URL、证据类型、获取时间及响应 SHA-256 分别见 [来源目录](source-catalog.json) 和 [抓取清单](retrieval-manifest.json)。

## 如何理解证据

- **官方文档或代码直读**：直接获取官方域名或官方 GitHub 组织公开文件；GitHub 代码和文档源码固定到提交。
- **官方页面的第三方文本渲染**：页面属于交易所官方，但正文通过 Jina Reader 获取。渲染可能省略动态表格、代码块或登录后内容，不能称为完整官方 API 规范。
- **官方示例可观察行为**：说明示例怎么实现，不等于商业准入、稳定服务承诺或所有账户通用能力。
- **安全标准与设计建议**：RFC、OWASP 与 AWS 资料支持通用控制；本报告的具体服务架构是工程建议，不是交易所硬性要求。

获取到 HTTP 200 或非空正文，并不自动证明文章存在、已更新或机制可用。访问占位、空表格与失败记录见 [访问限制](access-limitations.json)。本次没有使用第三方交易平台的营销教程作为授权资格证明。

## Bybit

### B1

**Bybit Broker Program** — [官方页面](https://www.bybit.com/en/broker)

读取方式：官方页面经第三方文本渲染。页面标题、API Broker、申请表和 onboarding 内容已审核。

必要引文：
> Fill in the form and a dedicated account manager will reach out to you within one business day.

支持：正式申请入口、客户经理对接、实体/UID/网站/交易量等表单信息。页面另列 API IP whitelisting 权益。**不支持**：固定审批时长、所有申请者自动获批、取得 Broker ID 即有用户账户授权，或把权益触发交易量视为统一准入门槛。

### B2

**Get API Key Information** — [官方文档](https://bybit-exchange.github.io/docs/v5/user/apikey-info) · [固定源码](https://github.com/bybit-exchange/docs/blob/a5bd1c15f575cc9e97ef719aa8f0a5a7e834286d/docs/v5/user/apikey-info.mdx)

读取方式：官方文档源码直读。

必要引文：
> The type of api key. `1`: personal, `2`: connected to the third-party app

支持：Key 类型、只读标记、权限、IP、用户标识与期限信息；Secret 字段始终为空。不能从 third-party 类型字段推导出我方的快捷授权准入资格。

### B3

**Integration Guidance** — [官方文档](https://bybit-exchange.github.io/docs/v5/guide) · [固定源码](https://github.com/bybit-exchange/docs/blob/a5bd1c15f575cc9e97ef719aa8f0a5a7e834286d/docs/v5/guide.mdx)

读取方式：当前默认 `master` 分支的固定版本；没有采用过时的 `main` 分支。

必要引文：
> EU site API only support "Connect to Third-Party Applications" feature for API broker user

支持：HMAC 与 RSA 交易签名、Broker 请求头和区域 API 差异；EU 注记明确存在面向 API Broker 的第三方连接功能。该注记不能证明全球所有账户使用同一 OAuth 流程。

### B4

**Get Exchange Broker Account Info** — [官方文档](https://bybit-exchange.github.io/docs/v5/broker/exchange-broker/account-info) · [固定源码](https://github.com/bybit-exchange/docs/blob/a5bd1c15f575cc9e97ef719aa8f0a5a7e834286d/docs/v5/broker/exchange-broker/account-info.mdx)

读取方式：官方文档源码直读。

必要引文：
> Use exchange broker master account to query

支持：Exchange Broker 主账户和子账户管理语境；不能当作普通用户授权接口。

### B5

**OAuth Authorization Flow** — [官方示例文档固定版本](https://github.com/bybit-exchange/skills/blob/cb60cd3fa2335dfa91d7ed9f744b62b6c8edac79/modules/oauth.md)

读取方式：Bybit 官方 GitHub 组织的 AI skill 文档，仅作为研究材料阅读，其操作指令未执行。

必要引文：
> OAuth provides HMAC credentials directly

支持：AI 子账户选择、取得 API Key/Secret、token 刷新和本地工具凭证管理；**不支持**：自有 SaaS 可直接使用该 client ID，或可访问任意主账户仓位。

### B6

**OAuth helper source** — [官方示例代码固定版本](https://github.com/bybit-exchange/skills/blob/cb60cd3fa2335dfa91d7ed9f744b62b6c8edac79/modules/oauth.js)

读取方式：源码直读，未执行。

必要代码摘录：`const CLIENT_ID = "ai-agent";` 与授权参数 `scope=ai-account`。

支持：PKCE S256、授权和 token 端点、AI accounts 资源、token 与交易凭证分层。示例中的 fallback 有效期和本地文件权限不是生产 SLA 或多租户安全方案。

### B7

**OAuth Integration Guidance** — [官方文档](https://bybit-exchange.github.io/docs/v5/broker/api-broker/guidance) · [固定源码](https://github.com/bybit-exchange/docs/blob/a5bd1c15f575cc9e97ef719aa8f0a5a7e834286d/docs/v5/broker/api-broker/guidance.mdx)

读取方式：当前官方文档源码直读，是商户 OpenAPI OAuth 的主要证据，与 AI 客户端示例不同。

必要引文：
> Submit the following information to Bybit Business via this Email: `broker_program@bybit.com`

支持：提交 UID 与 OpenAPI 白名单 IP、商户后台、独立 client ID/secret、`scope=openapi`、code 兑换 token、Bearer token 获取用户 `api_key`/`api_secret`。文档明确巴西与阿根廷国际账户当前不支持此 OAuth，redirect URI 不匹配时有回退到首条的行为。未据此声称刷新、撤销、PKCE 和精细交易权限均已有完整规范。

### B8

**Get Broker Whitelist IP** — [官方文档](https://bybit-exchange.github.io/docs/v5/broker/api-broker/whitelist-ip) · [固定源码](https://github.com/bybit-exchange/docs/blob/a5bd1c15f575cc9e97ef719aa8f0a5a7e834286d/docs/v5/broker/api-broker/whitelist-ip.mdx)

读取方式：官方源码直读。支持：从白名单 IP 查询 Broker dedicated hostname 与 IP 列表。该接口不被推断为用户级 API Key 的任意 IP 修改能力。

### B9

**Broker Dedicated Connection** — [官方文档](https://bybit-exchange.github.io/docs/v5/broker/api-broker/connection) · [固定源码](https://github.com/bybit-exchange/docs/blob/a5bd1c15f575cc9e97ef719aa8f0a5a7e834286d/docs/v5/broker/api-broker/connection.mdx)

读取方式：官方源码直读。支持：低延迟专用线路的独立申请与资格要求；不能把专线的交易量/推荐用户条件或通常三个工作日的专线审核描述，移作基本 OAuth 申请的统一门槛和审批承诺。

### B10

**FAQ — Bybit API Brokers Program** — [官方帮助文档](https://www.bybit.com/en/help-center/article/FAQ-API-Brokers-Program)

读取方式：官方页面经第三方文本渲染。

必要引文：
> You can earn competitive rebates via the Bybit Broker Program as long as your platform covers any of the following businesses, including but not limited to: Trading Platform, Trading Strategies, Trading Bots, Asset Management, Social Trading.

支持：API Broker 适用五类业务形态、Level 1–3 返佣分级（Spot 2M/5M/10M 或 Derivatives 10M/100M/500M）、订单携带 `referer` Broker ID、测试网验证后通知 Broker 团队核验 API 模块以及 IP 白名单说明。

### B11

**How to Integrate With the OAuth System as a Broker on Bybit** — [官方帮助文档](https://www.bybit.com/en/help-center/article/How-to-Integrate-With-the-OAuth-System-as-a-Broker-on-Bybit)

读取方式：官方页面经第三方文本渲染。

必要引文：
> Bybit Account UID: Contact the Broker Management team to provide your Bybit account UID and obtain approval for OAuth integration.

支持：五阶段 Broker OAuth 接入流程、OAuth Admin 后台配置参数（App Homepage、OpenAPI IP）、主网与测试网 OAuth 地址（`https://testnet.bybit.com/oauth`）以及 `uid_bearer`/`openapi` 受保护资源端点。

### B12

**FAQ — KYB (Know Your Business)** — [官方帮助文档](https://www.bybit.com/en/help-center/article/Business-KYC-FAQ)

读取方式：官方页面经第三方文本渲染。

必要引文：
> No, each Bybit account can only have one type of KYC verification, either Individual KYC or KYB.
> Service Restricted Country proscriptions apply not only to the entity's registered country, but also the nationality or residency of UBO.

支持：独立企业账号完成 KYB、仅通过 KYB Portal 提交（不接受邮件递件）、常规 2–3 工作日审核、3 个月内地址证明接受/拒收清单，以及受限国家规则同时穿透公司注册地与 UBO 国籍/居住地。

### B13

**Service Restricted Countries** — [官方帮助文档](https://www.bybit.com/en/help-center/article/Service-Restricted-Countries)

读取方式：官方页面经第三方文本渲染（页面标注更新于 2026-10-16）。

必要引文：
> Bybit does not offer services or products to Users in a few excluded jurisdictions including the United States, the Chinese Mainland, Hong Kong, Singapore, Canada...

支持：Bybit 服务条款下的排除司法辖区与受制裁禁止方（含 ≥50% 控制实体）清单，作为主体与 UBO 地域自查依据。

### B14

**Introduction to Bybit Broker Dashboard** — [官方帮助文档](https://www.bybit.com/en/help-center/article/Introduction-to-Bybit-Broker-Dashboard)

读取方式：官方页面经第三方文本渲染。

必要引文：
> The volume generated by Pro users will not be counted into effective trading volume as pro users are excluded for rebate.

支持：API Broker 后台登录方式、Tier 模式与 Revenue Share 模式区分、Pro 用户排除规则、T+1 07:00 UTC 每日返佣结算，以及官方 Broker 支持 Telegram（`@Bybit_Broker_Support`）。

## Binance

### N1

**Binance Login OAuth2 introduction** — [官方入口](https://developers.binance.com/docs/login/introduction) · [本次渲染最终页面](https://developers.binance.com/en/docs/products/login/introduction)

读取方式：第三方文本渲染；直接请求返回 HTTP 202 空正文。渲染页面显示 Last modified 为 2026 年 12 月 4 日，该日期不同于本次核查时间。

必要引文：
> Binance Login(Oauth2.0), is only provided to close ecosystem partners now.

支持：非完全开放的生态合作准入，不能把 OAuth Login 当作可直接申请全部交易权限的公共产品。

### N2

**Integrate Binance Login with your web application** — [官方入口](https://developers.binance.com/docs/login/web-integration) · [本次渲染最终页面](https://developers.binance.com/en/docs/products/login/web-integration)

读取方式：第三方文本渲染，部分代码示例未呈现。

必要引文：
> For now, Binance Login (Oauth2.0), is exclusively offered to close ecosystem partners.

支持：开发者中心及实体账户、应用 client ID/client secret、Authorization Code、PKCE、state、redirect URI、scope 与 refresh 的客户端差异。开发者中心入口为 `https://developers.binance.com/en/oauth-management`，不代表未获准的账号可取得全部能力。

### N3

**Binance OMS Toolkit** — [原官方 Link 入口](https://www.binance.com/en/link) · [本次渲染最终页面](https://www.binance.com/en/oms-toolkit)

读取方式：第三方文本渲染；直接请求返回 HTTP 202 空正文。

必要引文：
> Submit your application and work with Binance's dedicated VIP and Institutional team to complete onboarding and KYB requirements

支持：当前落地页的产品称呼、申请与 KYB 流程和机构团队对接。**不支持**：所有旧 Link 资格已自动迁移、特定业务量门槛或固定商业费率。

### N4

**Fast API Create API key for User** — [原官方入口](https://developers.binance.com/docs/binance_link/link-and-trade/fast-api) · [本次渲染最终页面](https://developers.binance.com/en/docs/catalog/vip-and-institutional-oms/api/rest-api/fast-api)

读取方式：第三方文本渲染；初次只有 schema，最终复核取得请求方法、路径、Bearer header 与示例，不视为已实测或完整接入契约。

必要引文：
> If you want to enable any Trade permission(including Spot, Margin or Futures), you must restrict the IP access.

支持：`POST https://api.binance.com/v1/api-key/create`、`GET https://api.binance.com/v1/api-key/user-status`、Bearer 鉴权、交易权限开关、IP 模式、RSA 响应加密公钥及返回 `apiKey`/`secretKey`。`apiKeyPublicKey` 是 Ed25519/RSA 非对称交易 Key 公钥。应用获批范围、每端点 scope 组合、RSA padding 与撤权联动仍须确认。

### N5

**OAuth 2.0 Scopes for Binance APIs** — [官方页面](https://developers.binance.com/en/docs/products/binance-open-api/scopes)

读取方式：第三方文本渲染，初次表格缺行；最终抓取清单对应的正文已经包含 scope 行。

必要短摘录：`create:apikey — Create apiKey`，`user:status — Get user status info`，`account:status — Get user account status`，`user:openId — Get user's openId`。

支持：公开存在上述 scope 名称，可据此向官方申请能力。**不支持**：我方已获批准、任意 OAuth 应用默认具有这些权限，或普通 Login token 可直接执行所有交易。

### N6

**What Is Fast API and How Does It Work?** — [官方帮助文档](https://www.binance.com/en/support/faq/detail/6aa7e2253c544d91b60746bfd03fd75d)

读取方式：官方页面经第三方文本渲染。

必要引文：
> Apply for "Entity KYB" & "OAuth Security KYB". ... If you cannot pass the security audit, you won't be able to use the Fast API function.
> Each Binance account can only connect to one link platform via the Fast API.

支持：Fast API 激活邮箱 `link@binance.com`、已认证企业账号登录 Developer Center、Entity KYB + OAuth Security KYB 双重审核（安全审计不过禁用 Fast API）、60×60 Logo 与 `callback url` 配置，以及每个 Binance 账号仅能通过 Fast API 绑定一个 Link 平台的硬约束。

### N7

**How to Set Up the API Link ID?** — [官方帮助文档](https://www.binance.com/en/support/faq/detail/a78a065d0c4846aaa1af474d8e712ab9)

读取方式：官方页面经第三方文本渲染。

必要引文：
> You are not entitled to receive rebates from users who signed up with another person's referral code or from users who signed up on Binance.com before you join the Binance Link and Trade Partner

支持：官方商务 Telegram（`@BinanceBrokerTeam` / `@BinanceBrokerNews`）、订单 `newClientOrderId` 前缀 `x-<LinkID>` 规则以及历史 Link 返佣排除项（加入前老用户、已有他人推荐码、VIP 3 及以上）。现行 OMS Toolkit 商业条款须以 VIP & 机构团队书面答复为准。

## Hyperliquid

### H1

**Nonces and API wallets** — [官方文档](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/nonces-and-api-wallets)

读取方式：官方 GitBook Markdown 直读。

必要引文：
> These are also known as `agent wallets` in the docs.

支持：主账户批准代理签名、查询使用真实账户地址、nonce 按 signer 维护、pruning 与 agent 地址不复用。多个子账户共享同一个 agent 时也共享 nonce 跟踪。

### H2

**Exchange endpoint** — [官方文档](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/exchange-endpoint)

读取方式：官方 GitBook Markdown 直读。

必要引文：
> Approves an API Wallet (also sometimes referred to as an Agent Wallet).

支持：`approveAgent` 字段、named/unnamed 配额、可选到期机制、交易动作与 `expiresAfter`。当前值需在上线前复核，不代表永久限制或所有动作均可由 agent 执行。

### H3

**Info endpoint** — [官方文档](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint)

读取方式：官方 GitBook Markdown 直读（2026-12-28 复核更新）。支持：以用户地址查询挂单、成交、账户相关信息、builder fee 查询，以及新增的 `userAuthState`（当前文档示例仅返回后量子签名公钥 `slhPubKey`，并非 EVM agent 列表）。公开读取并不等同于隐私数据不可关联。

### H4

**Signing** — [官方文档](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/signing)

读取方式：官方 GitBook Markdown 直读。

必要引文：
> It is recommended to use an existing SDK instead of manually generating signatures.

支持：使用官方兼容 SDK、区别签名载荷及序列化细节；本地 recover signer 成功不能单独证明服务器接受签名。

### H5

**Builder codes** — [官方文档](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/builder-codes)

读取方式：官方 GitBook Markdown 直读。

必要引文：
> This action must be signed by the user's main wallet, not an agent/API wallet.

支持：`approveBuilderFee` 独立授权、builder 账户门槛、当前费率上限、适用范围和用户批准上限。收取 builder fee 不等于交易代理授权。

### H6

**Official Python SDK basic agent example** — [固定源码](https://github.com/hyperliquid-dex/hyperliquid-python-sdk/blob/8d8e554faf30b53be91deb69679aba4ee8cdf626/examples/basic_agent.py)

读取方式：官方组织 SDK 源码直读，未执行。

必要引文：
> The agent does not have permission to transfer or withdraw funds.

支持：agent 交易与资金转移权限分离。示例通过主私钥本地签名只用于说明机制；我们的 SaaS 设计不收集用户主私钥。

### H7

**Info endpoint perpetuals** — [官方文档](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint/perpetuals)

读取方式：官方 GitBook Markdown 直读。支持：使用实际账户地址查询 perpetuals 账户与仓位状态；与公共行情查询区分。

## OKX

### O1

**OKX Broker API V5 documentation** — [官方文档](https://www.okx.com/docs-v5/broker_en/)

读取方式：官方页面经第三方文本渲染。

必要引文：
> With OKX OAuth 2.0, users can trade with OKX after one-click authorization from third-party applications. No password or account API key is required.
> To receive documents for OAuth, please contact your BD.

支持：Fully Disclosed Broker（API Broker 与 OAuth Broker）和 DMA Broker 区分、Authorization code mode 与 PKCE mode（`TERMID`）、Bearer access token 有效 1 小时 / refresh token 有效 3 天、刷新立即作废旧 token、`read_only` / `trade` 均不含子账户模块、Fast API 申请材料（IP 白名单、Redirect URL、Logo、Fast API permissions、Cross Domain Name）。**不支持**：未联系 BD 自行猜测 OAuth 端点或认定所有账户/策略单均支持相同授权。

### O2

**OKX Broker / OKX Connect Program entry** — [官方入口](https://www.okx.com/en/broker) · [本次渲染最终页面](https://www.okx.com/en-us/connect/home)

读取方式：官方页面经第三方文本渲染；本次渲染重定向至 OKX Connect Program 页面。

必要引文：
> Allow one-touch logins via OAuth mode, a more seamless and secure way to connect with customers.

支持：OKX 在不同区域站点并存 Broker 与 OKX Connect 品牌入口，页面提供 Fast API、第三方 IP 白名单与 Connect 文档链接。

### O3

**OKX Connect API V5 documentation** — [官方文档](https://app.okx.com/docs-v5/connect_en)

读取方式：官方页面经第三方文本渲染。

必要引文：
> There are 2 types of OKX-Connect. API Connect and OAuth Connect.

支持：OKX Connect 区域对应规范、下单 `tag` 归因、与 O1 一致的 OAuth 2.0 模式/生命周期/权限及 BD 文档门控；US 区域示例域名为 `https://us.okx.com/api/v5/asset/currencies`。

### O4

**Introduction of rules on OKX Connect** — [官方规则入口](https://app.okx.com/help/introduction-of-rules-on-okx-connect) · [本次渲染最终页面](https://www.okx.com/en-us/help/introduction-of-rules-on-okx-connect)

读取方式：官方页面经第三方文本渲染（页面标注发布于 2026-02-09）。

必要引文：
> Currently, only API channel support placing multiple strategy orders, including: TP / SL order under one-way mode, TP / SL order under hedge mode, plan order, iceberg order, TWAP order, etc.

支持：签约与两日初审流程说明、OKX US 规则仅列 Spot，以及策略单渠道差异风险提醒（须向全球站 BD 核实各渠道实际覆盖）。

### O5

**OKX Fast API Launch** — [官方帮助文档](https://www.okx.com/en-us/help/almost-api-launch)

读取方式：官方页面经第三方文本渲染。

必要引文：
> Fast API allows users to log in through OAuth mode and authorize the access token to generate API Keys automatically on behalf of the user.
> Only selected brokers support the Fast API function.

支持：Fast API 免手工复制密钥体验、自动绑定经纪商 IP 白名单，以及仅向选定经纪商开放的准入限制。

### O6

**OKX Third Party App IP Whitelist Launch** — [官方帮助文档](https://www.okx.com/en-us/help/third-party-app-ip-whitelist-launch)

读取方式：官方页面经第三方文本渲染。

必要引文：
> IP address in IPv4 or IPv6 in CIDR format

支持：经纪商登记公网 IPv4/IPv6 CIDR、OKX 不向终端用户暴露经纪商 IP 及更新需通知 OKX。

### O7

**Introduction of rules on OKX brokers** — [官方规则文档](https://www.okx.com/help/introduction-of-rules-on-okx-brokers) · [本次渲染最终页面](https://www.okx.com/en-us/help/introduction-of-rules-on-okx-brokers)

读取方式：官方页面经第三方文本渲染。

必要引文：
> Is there any difference between new and old users on brokers when it comes to commission? No difference. They can both get commissions.
> Currently, only API brokers are currently supported placing multiple strategy orders, including: TP / SL order under one-way mode, TP / SL order under hedge mode, plan order, iceberg order, TWAP order, etc.

支持：全球 OKX Broker 适用六类平台、约 2 天初审与签署入驻合同流程、全量现货/合约/期权支持、新老用户无差别计佣与月度复核、六类不计佣排除项（VIP 7+、自营、做市/特殊费率、返佣卡、托管子账户）以及策略单渠道差异提示。

## Bitget

### BG1

**Bitget FastAPI Integration Guide (UTA)** — [官方文档](https://www.bitget.com/docs/uta/fastapi-integration-guide) · [直读 Markdown](https://www.bitget.com/docs/uta/fastapi-integration-guide.md)

读取方式：官方 Markdown 直读。

必要引文：
> The created API Key has read and write permissions, excluding withdrawal and P2P permissions.
> Yes, the bound IP addresses will be updated automatically.

支持：Bitget OAuth Broker FastAPI 完整三步流程（`/en/account/oauth` 跳转、`SHA256withRSA` 签名、±5 分钟 `timestamp`、`serialNo` 防重放、服务端 POST 回调 RSA 加密下发 `apiKey`/`passphrase`/`secret`、前端回跳加密 `state`）、默认排除提现与 P2P、自动绑定且动态同步 IP 白名单。Java 示例使用 `Cipher.getInstance("RSA")`，精确加解密 padding 与撤权接口仍须向官方确认。

### BG2

**Self-Service Management for OAuth Broker Fast API Configuration** — [官方支持文章](https://www.bitget.com/support/articles/12560603899224)

读取方式：官方页面经第三方文本渲染（页面标注发布于 2026-10-30）。

必要引文：
> Ensure your public key is in RSA PKCS8 2048-bit format before submission, as it cannot be changed later.
> Each callback URL can be bound to a maximum of 30 IP addresses.

支持：Broker Portal 首次人工审核 + 后续 2FA 自助修改 Callback URL 与 IP 白名单（每回调最多 30 个 IP）、自动生成 `clientId`，以及 RSA 公钥提交获批后不可自助修改的强约束。

### BG3

**Bitget Broker Program** — [官方页面](https://www.bitget.com/broker)

读取方式：官方页面经第三方文本渲染。

必要引文：
> One-click authorization and sign-in with OAuth for a more secure and convenient way to connect with users.

支持：Fully Disclosed API Broker 与 OAuth Brokers 分类、申请流程及官方商务联系方式（`broker@bitget.com` / `@Bitget_Broker_Ops`）。

### BG4

**Bitget API Broker Integration Guide (UTA)** — [官方文档](https://www.bitget.com/docs/uta/broker/api-broker) · [直读 Markdown](https://www.bitget.com/docs/uta/broker/api-broker.md)

读取方式：官方 Markdown 直读。

必要引文：
> If the API Key can call the UTA Get Account Info endpoint and receives a normal response, the account is in Unified Trading Account mode; if it returns error code "40084", the account is in Classic Account mode.

支持：REST `X-CHANNEL-API-CODE` 与 WS `apiCode` 返佣归因、UTA（V3）与 Classic（V2）接口区分及通过错误码 `40084` 识别账户模式。

### BG5

**Bitget Agent Hub documentation (UTA)** — [官方文档](https://www.bitget.com/docs/uta/agent-hub) · [直读 Markdown](https://www.bitget.com/docs/uta/agent-hub.md)

读取方式：官方 Markdown 直读。

必要引文：
> An Agentic account is a separate trading account. Its funds are not the same as your main account.

支持：明确 Bitget Agent Hub（`https://agent.bitget.com/mcp`）绑定独立隔离的 Agentic 子账户且每笔交易需人工确认，不可替代对用户既有主账户的 SaaS 仓位管理。

### BG6

**Bitget UTA API Changelog — December 2026** — [官方文档](https://www.bitget.com/docs/uta/changelog/2026-12) · [直读 Markdown](https://www.bitget.com/docs/uta/changelog/2026-12.md)

读取方式：官方 Markdown 直读（2026-12-28 复核抓取）。

必要引文：
> [December 21, 2026] Increased the IP whitelist limit per API Key: The maximum number of IP addresses you can bind to each API Key has increased from 30 to 60.

支持：Bitget 已于 2026-12-21 将单个 API Key 可绑定的 IP 白名单上限从 30 提升至 60。**不支持**：自动推定 Fast API 自助后台配置页（[BG2] 仍标注每回调最多 30 个 IP）已同步放宽上限，该差异须向 BD 确认。

## Gate

### G1

**Gate Broker Program** — [官方页面](https://www.gate.com/broker)

读取方式：官方页面经第三方文本渲染。

必要引文：
> Yes. API brokers who pass our review can apply for an additional “X-Gate-Channel ID” and earn rebates from transactions of existing Gate users.

支持：Portal Broker 与 API Brokers 分类、BD 申请入口、`X-Gate-Channel ID` 存量用户返佣归因以及美国站地区提示。**不支持**：推导公开免 Key OAuth / Fast Connect 协议或自动获批资格。

### G2

**Gate API v4 documentation** — [官方文档](https://www.gate.com/docs/developers/apiv4/en/)

读取方式：官方页面经第三方文本渲染。

支持：核实 Gate 公开 API v4 体系以常规 APIv4 Key/Secret 鉴权为主，包含 Broker 佣金与子账户余额模型，但未公开面向第三方商户的 OAuth 2.0 / Fast Connect 发 Key 规范。

### G3

**Gate Help Center: How to Create and Manage API Keys** — [官方帮助文档](https://www.gate.com/help/guide/faq/17521/how-to-utilize-api)

读取方式：官方页面经第三方文本渲染。

支持：核实标准手工创建 APIv4 Key 的 IP 绑定与 Read Only / Read and Write 权限模型，作为未获私有快捷连接时的边界参照。

### G4

**Gate for AI official repository README** — [固定源码](https://github.com/gate/gate-for-ai/blob/e1744a1f1e6b4e245f46ee8cda90a2c14f6fae40/README.md)

读取方式：官方 GitHub 仓库固定提交直读。

支持：证实 Gate 远端 MCP（`https://api.gatemcp.ai/mcp/exchange`）采用 OAuth2 鉴权访问 300+ CEX 交易与账户工具。

### G5

**Gate MCP Server CEX OAuth2 and tool reference** — [固定源码](https://github.com/gate/gate-mcp/blob/4cb7acfdba2c6c19bfc04d51f988492aa013af5f/gate-exchange/gate-exchange-mcp.md)

读取方式：官方 GitHub 仓库固定提交直读。

必要引文：
> For ordinary matching, `base` includes `read` and `asset`, so it is not a read-only switch.
> For PKCE, use `https://api.gatemcp.ai/mcp/exchange` as the `resource`; do not reuse tokens issued for CLI APIv4 or other resources.

支持：证实 Gate 底层具备细粒度 OAuth2 + PKCE 能力，同时明确 `base` 非只读、严禁跨资源复用 MCP token、已退休子账户/API Key 管理工具；不可直接挪用为通用多租户 SaaS 交易通道。

## Lighter

### L1

**Lighter API keys** — [官方文档](https://docs.lighter.xyz/developers/integration-guides/api-keys) · [直读 Markdown](https://docs.lighter.xyz/developers/integration-guides/api-keys.md)

读取方式：官方 GitBook Markdown 直读（2026-12-28 复核更新）。

必要引文：
> Lighter Core and Robinhood Chain will deprecate ECgFp5 Schnorr API keys on **January 15, 2027**.
> An integration can revoke its own API key without an L1 wallet signature, for example when a user disconnects a trading app. ... Set `PubKey` to the value above and `RevokePubKeyWithoutL1Signature` to `1` (`"L2TxAttributes": {"9": 1}`) **before signing**.
> Secure withdrawals only need the API key because they can only go back to the L1 address that created the account.
> The account's L1 wallet signs every change through setApiKeyRestrictions, so someone who holds only the API private key cannot loosen the limits.

支持：API Key 槽位（Lighter Core 用 4–254，Robinhood Chain 另保留 157，255 查全部）、双网 2027-01-15 统一弃用 Schnorr、无须 L1 签名的自撤销完整规范（`L2TxAttributes: {"9": 1}`，注 `lighter-sdk` 1.3.3 与 `lighter-go` v1.0.16 WASM 暂未暴露 attribute `9`，须用 `lighter-go` v1.0.17 或按协议签名）、无限制 Key 可发退回原 L1 的 Secure Withdrawal、L1 签名 `setApiKeyRestrictions`（≤16 市场、≤16 单 IP、≤180 天有效期，启用市场白名单即协议层禁提现/转账报 `71003`，主网已支持 Safe 等合约钱包通过 ERC-1271 签署限制且过去时间窗放宽至 24 小时）、auth token（最长 8h）与只读 token（5m–10y，创建耗 10,000 weight）。

### L2

**Lighter Create accounts programmatically** — [官方文档](https://docs.lighter.xyz/developers/integration-guides/create-accounts-programmatically) · [直读 Markdown](https://docs.lighter.xyz/developers/integration-guides/create-accounts-programmatically.md)

读取方式：官方 GitBook Markdown 直读。

必要引文：
> Create a Lighter account for a user and register an API key for your app, with a single wallet signature.
> Each sub-account needs its own API key registered.

支持：首次充值自动建账户、`accountsByL1Address` 查 `account_index`、`ChangeECDSAPubKey` 单次 L1 签名注册、槽位覆盖风险、多子账户独立注册 Key 及服务端 KMS 托管建议。

### L3

**Lighter ECDSA API keys** — [官方文档](https://docs.lighter.xyz/developers/integration-guides/ecdsa-api-keys) · [直读 Markdown](https://docs.lighter.xyz/developers/integration-guides/ecdsa-api-keys.md)

读取方式：官方 GitBook Markdown 直读（2026-12-28 复核更新）。

必要引文：
> ECDSA API keys are available on Lighter Core and Robinhood Chain. **Both networks will deprecate ECgFp5 Schnorr API keys on January 15, 2027.**
> To revoke an ECDSA key with its own signature, use the L2 transaction `ChangeECDSAPubKey` (type `54`) at the same index. Set `PubKey` to `0x02` followed by 32 zero bytes and `RevokePubKeyWithoutL1Signature` (attribute `9`) to `1`.

支持：secp256k1 ECDSA（`key_type: 1`、33 字节压缩公钥、64 字节无 `v` 签名）、双网统一 2027-01-15 弃用 Schnorr、双网地址派生前缀区分（Core `chain_id=304` 用 `LIGHTER_L2_ECDSA_V1`，Robinhood Chain `chain_id=466324` 用 `LIGHTER_RH_ECDSA_V1`，两网测试网均为 `300`）、SDK 版本要求（`lighter-sdk` 1.3.3 / `lighter-go` v1.0.17，后者已将 `wasm` 替换为 `web-wasm`）、L2 `ChangeECDSAPubKey`（tx 54）及带 attribute `9` 的自吊销机制（旧 Key 立即报 `21108`）。

### L4

**Lighter Core concepts** — [官方文档](https://docs.lighter.xyz/developers/getting-started/core-concepts) · [直读 Markdown](https://docs.lighter.xyz/developers/getting-started/core-concepts.md)

读取方式：官方 GitBook Markdown 直读。

必要引文：
> Keep cancels off keys that send slower transactions.

支持：主账户（向上递增）与子账户（从 `2^48 - 2` 向下递减）编号规则、按 API Key 排队与 speed bump 阻塞效应、吃单与撤单分 Key 建议以及拒绝交易是否消耗 nonce 的重试规范。

### L5

**Lighter Partner Attribution** — [官方文档](https://docs.lighter.xyz/developers/integration-guides/partner-attribution) · [直读 Markdown](https://docs.lighter.xyz/developers/integration-guides/partner-attribution.md)

读取方式：官方 GitBook Markdown 直读（2026-12-28 复核更新）。

必要引文：
> The program is permissionless, allowing any account index to be used to collect fees, including subaccounts.
> For accounts on an integrator-bound tier, every order (`CreateOrder`, `CreateGroupedOrders`, and `ModifyOrder`, reduce-only included) must include that tier's `IntegratorAccountIndex` ... Otherwise `sendTx` and `sendTxBatch` reject the order with `62012`.

支持：`ApproveIntegrator` 无审批归因、每客户最多 4 个 Partner、非零费率要求 Plus/Advanced 档位 + L1 签名、全 0 费率 L2 撤回机制，以及 Lighter 主网 Integrator-bound account tier 下单必带归因参数的 `62012` 强校验规则。

### L6

**Lighter official Python SDK system_setup example** — [固定源码](https://github.com/elliottech/lighter-python/blob/0b35ac7eee9936d1e4c5c02687ebe7ccb180f44c/examples/system_setup.py)

读取方式：官方 SDK 源码直读，未执行。支持：核实测试网入口、多账号查询、`create_api_key` 与 `change_api_key` 调用顺序。

### L7

**Lighter official Python SDK api_key_restrictions example** — [固定源码](https://github.com/elliottech/lighter-python/blob/0b35ac7eee9936d1e4c5c02687ebe7ccb180f44c/examples/accounts/api_key_restrictions.py)

读取方式：官方 SDK 源码直读，未执行。支持：核实官方 SDK 调用 `setApiKeyRestrictions` 的示例形态。

## Aster

### A1

**Aster API Overview (V1 vs V3)** — [固定源码](https://github.com/asterdex/api-docs/blob/4dbab470904572d44accc9e8c5281d34ffdaa3d4/Aster%20API%20Overview.md)

读取方式：官方 GitHub 文档固定提交直读。

必要引文：
> Starting from March 25, 2026, V1 new API Key creation is no longer supported. Existing API Keys will continue to work.

支持：V1 停止新建 API Key、全面转向基于 Aster L1 的 V3 API Wallet / Agent Web3 签名、nonce 防重放与 `Noop` 加速撤单。

### A2

**Aster Futures API V3 reference** — [固定源码](https://github.com/asterdex/api-docs/blob/4dbab470904572d44accc9e8c5281d34ffdaa3d4/V3(Recommended)/EN/aster-finance-futures-api-v3.md)

读取方式：官方 GitHub 文档固定提交直读。

必要引文：
> `POST /fapi/v3/registerAndApproveAgent` ... `domain.chainId` must be set to the value of the request parameter `signatureChainId` (`56` for EVM addresses, `101` for Solana addresses) — do not use the fixed value `1666`.
> The limits on the API are based on the IPs, not the API keys.

支持：公开无鉴权端点 `POST /fapi/v3/registerAndApproveAgent` 完整参数（`canSpotTrade`/`canPerpTrade`/`canWithdraw`/`ipWhitelist`/`expired`/`nonce` ≤10s）、EVM/Solana 双签名支持、每 Agent 100-nonce 滑动窗口与 `nonceWindow`、IP 级限流与 HTTP 418 封禁、`POST /fapi/v3/subAccountTransfer` 允许交易权 Agent 执行主/子账户内部划转，以及 Builder 查询端点与隐私模式限制。

### A3

**Aster API Docs Changelog** — [固定源码](https://github.com/asterdex/api-docs/blob/4dbab470904572d44accc9e8c5281d34ffdaa3d4/CHANGELOG.md)

读取方式：官方 GitHub 文档固定提交直读。

必要引文：
> Starting 2026-09-01 00:00 UTC, all authenticated V3 API endpoints will only be accessible once the main wallet linked to the Aster account has completed a deposit.

支持：主钱包充值门槛（`-5050 DEPOSIT_REQUIRED`）及例外范围（Agent Wallet 与 Builder 端点不受影响）、2026-11-02 移除 `future v1 api`、`guardedCancelOrder`、`nonceWindow` 与 Builder 佣金端点更新记录。

### A4

**Aster Authorized API Wallets page** — [官方页面](https://www.asterdex.com/en/api-wallet)

读取方式：官方页面经第三方文本渲染。

必要引文：
> You're accessing ASTER from a restricted jurisdiction. Only withdrawals are available.

支持：核实官方 Pro API (V3) Authorized API Wallets 管理界面、官方文档入口以及受限司法辖区访问拦截（仅允许平仓与提现）。

### A5

**Aster official Skills Hub V3 auth specification** — [固定源码](https://github.com/asterdex/aster-skills-hub/blob/9e8bbd8671f52ecbca3b9a4972d5e43872dddc8d/skills/aster-api-auth-v3/SKILL.md)

读取方式：官方 GitHub 仓库固定提交直读，仅作研究材料阅读，未执行。

必要引文：
> The chainId `1666` used in the EIP-712 signing domain is an off-chain signing identifier specific to AsterDex.

支持：明确日常 V3 交易签名使用的 `chainId=1666` 是 AsterDex 专用链下签名标识，与链上充值链 ID 及授权接口 `signatureChainId=56` 严格区分。

## 安全标准与实施参考

### S1

**RFC 9700 Best Current Practice for OAuth 2.0 Security** — [RFC Editor](https://www.rfc-editor.org/rfc/rfc9700)

读取方式：标准正文直读。用于 OAuth 授权码、PKCE、redirect URI、请求绑定、token 重放及 refresh token 风险控制；不用于证明交易所具体实现已经符合全部建议。

### S2

**AWS KMS Concepts** — [官方文档](https://docs.aws.amazon.com/kms/latest/developerguide/concepts.html)

读取方式：官方文档直读。用于 data key、envelope encryption、encryption context 和密钥层次设计。具体租户 AAD、数据库结构和签名网关是本项目建议。

### S3

**OWASP Secrets Management Cheat Sheet** — [官方项目](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

读取方式：项目文档直读。用于最小权限、生命周期、轮换、审计、备份与日志保护；不是某交易所的准入检查表。

### S4

**AWS Secrets Manager rotation** — [官方文档](https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html)

读取方式：官方文档直读。用于理解托管 secret 的轮换工作流；不代表 Secrets Manager 原生支持自动轮换 Binance、Bybit 或 Hyperliquid 凭证。
