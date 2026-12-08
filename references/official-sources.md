# 官方资料与证据索引

核查日期：2026 年 12 月 8 日。编号与各报告中的引用一一对应。每条只摘录支持结论的必要短句；未转载全文。完整来源 URL、实际获取 URL、证据类型、获取时间及响应 SHA-256 分别见 [来源目录](source-catalog.json) 和 [抓取清单](retrieval-manifest.json)。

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

必要短摘录：`create:apikey — Create apiKey`，`user:status — Get user status info`。

支持：公开存在上述 scope 名称，可据此向官方申请能力。**不支持**：我方已获批准、任意 OAuth 应用默认具有这些权限，或普通 Login token 可直接执行所有交易。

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

读取方式：官方 GitBook Markdown 直读。支持：以用户地址查询挂单、成交、账户相关信息，以及 builder fee 查询。公开读取并不等同于隐私数据不可关联。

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
