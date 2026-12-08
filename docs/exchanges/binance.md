# Binance 授权接入专项

核查日期：2026 年 12 月 8 日。来源编号对应 [官方来源索引](../../references/official-sources.md)。

## 适用于本项目的结论

优先申请 **OMS Toolkit 与 Fast API** 及其所需的合作伙伴 OAuth 能力。不要把接入 Binance Login 当成已经取得仓位管理权限。[N1]、[N3]、[N4]

本次公开官方入口发生以下跳转：

| 原入口 | 文本渲染返回的新入口 |
| --- | --- |
| `https://www.binance.com/en/link` | `https://www.binance.com/en/oms-toolkit` |
| `/docs/binance_link/link-and-trade/fast-api` | `/en/docs/catalog/vip-and-institutional-oms/api/rest-api/fast-api` |
| `/docs/login/introduction` | `/en/docs/products/login/introduction` |

这说明本次调研应按当前 OMS 资料核对，而不是直接沿用旧 Link 文章中的术语、费用或门槛。未推断历史合作商一定被自动迁移，也未推断所有地区使用同一计划。

## Login OAuth 与交易授权不是同一个问题

官方 Login 介绍说明：OAuth 用于授予第三方指定数据或能力，并写明目前只提供给 close ecosystem partners，需要联系商务团队。[N1]

Web integration 文档描述授权码、state、client ID、redirect URI、scope、token 兑换、refresh 及 PKCE 等客户端差异。能读到这个公开文档，不代表普通开发者可以自行获取任意交易 scope。[N2]

该文档给出的应用管理入口是 `https://developers.binance.com/en/oauth-management`，说明需要实体账户并在控制台取得自己的 client ID/client secret；是否可创建与使用相应应用，仍受上述生态合作资格限制。[N2]

本项目应分别确认：

1. 我方是否获批 OAuth 应用及对应客户端类型？
2. 获批 scopes 是否包含为用户创建或管理 Fast API Key 的能力？
3. 实际 Key 是否具备所需 Spot/Futures 等交易权限？
4. 是否允许目标地区、账户模式与既有用户使用？

最终复核得到的官方 scopes 表列出 `create:apikey`（Create apiKey）和 `user:status`（Get user status info）。它们是申请 Fast API 相关能力时可明确提出的官方 scope 名称，但能否获批及各端点的精确 scope 组合仍以我方应用配置和正式答复为准。[N5]

未经正式批准，不把普通身份信息、钱包地址或登录 token 直接传给交易 API 并承诺可下单。

## Fast API 能核实到的机制

官方 Fast API schema 的 “Create API key for User” 包含以下字段。[N4]

| 字段 | 官方说明及解读 |
| --- | --- |
| `apiName` | 用户 Key 名称 |
| `enableTrade` | 交易开关，具体现货等产品语义与权限组合需按正式文档核对 |
| `enableFutureTrade` | Futures 交易开关，不据此推断覆盖全部合约与账户模式 |
| `enableMargin` | Margin 开关，未传或用户未开通相关账户时默认 false |
| `enableEuropeanOptions` | Options 开关，未传或无对应账户时默认 false |
| `publicKey` | 用于加密返回 API Key 材料的 RSA 公钥；私钥由集成方保管 |
| `status` | 不限 IP、可信 IP 或可信第三方 IP 模式；文档明确启用交易须限制 IP |
| `ipAddress` | 可信 IP 列表，文档给出的最多数量为 30 |
| `thirdPartyName` | 须与服务端登记的第三方名称一致 |
| `apiKeyPublicKey` | 非对称 API Key 类型的公钥，文档明确提到 Ed25519 与 RSA；不是响应加密所用的 `publicKey` |

返回 schema 包含 `apiKey`、`secretKey`、交易开关、创建时间和成功标识。由此可确定：该路线能让用户免于手工复制 Key，但平台仍须保管后续交易凭证。OAuth token、返回加密私钥和交易 API Secret 是不同资产。[N4]

**RSA 安全注意事项**：文档示例提及 1024 或 2048 位及外部加密工具链接；不能据此在生产使用弱密钥，也不能向在线工具粘贴生产私钥。上线前确认服务端支持的密钥强度、格式、填充方案与轮换协议，选用经审核的密码库。

最终复核的官方文本还提供了以下接口：[N4]

| 功能 | 方法与地址 | 鉴权及格式 |
| --- | --- | --- |
| 创建用户 API Key | `POST https://api.binance.com/v1/api-key/create` | `Authorization: Bearer {access_token}`；示例使用 `application/x-www-form-urlencoded` |
| 查询用户状态 | `GET https://api.binance.com/v1/api-key/user-status` | Bearer token；响应包括 `isExistFutureAccount` |

这些是公开文档核实，不是调用成功证明。正式接入仍需补齐应用获批 scopes、完整错误处理、RSA padding、Key 生命周期与撤销接口；本仓库没有执行创建 Key 请求。

`apiKeyPublicKey` 还提供了评估平台自生成非对称交易 Key 的线索：可将交易签名私钥留在隔离签名器，仅注册公钥。但 Fast API 下非对称类型的完整创建、响应和轮换行为仍需验证，不能据 schema 就承诺完全不再出现 Secret 或无须保存私钥。

## 建议用户与后端流程

```mermaid
sequenceDiagram
    participant User as 用户
    participant App as 我方连接服务
    participant Binance as Binance 官方授权与 API
    participant Vault as 隔离凭证库
    User->>App: 点击连接 Binance
    App-->>User: 受控授权地址与一次性事务
    User->>Binance: 官方登录及批准明确权限
    Binance-->>App: callback 与授权结果
    App->>Binance: 按获批客户端协议兑换 token
    App->>Binance: 按正式 Fast API 协议取得用户 Key
    Binance-->>App: 凭证材料与权限结果
    App->>Vault: 隔离解密并加密存储
    App->>Binance: 核对账户身份与真实权限
    App-->>User: 展示已连接账户和交易能力
```

这是推荐设计；中间的 Fast API 调用权限、接口和用户安全校验必须以批准的方案为准。后续交易继续按该产品正式支持的签名方式执行，不假定全站交易接口都支持 Bearer token。

## 正式准入

官方 OMS Toolkit 页面列出：提交申请 → VIP and Institutional 团队 onboarding 与 KYB → 平台 API 连接 → 配置并上线。入口有公司名称、业务邮箱和联系信息等字段。[N3]

申请材料重点是用户自有账户、交易技术提供方、仅仓位管理、目标地区、预期调用量、安全方案和禁提现设计。不把 Exchange Broker 子账户模式、返佣归因和直接管理既有用户账户混为一谈。

本次不引用历史准入最低交易量或返佣百分比。官方当前页面没有提供可对我方普遍适用的固定审批时长或完整商业报价；应由负责团队确认。

## 风险与上线条件

- Fast API 的创建/删除 Key、权限查询和 OAuth 撤销需要联合验证；断开 OAuth 不应被直接等同于交易 Key 已失效。
- Futures、Options、Margin 与 Portfolio Margin 等分别确认，不以一个 `enableFutureTrade` 覆盖所有产品。
- Trusted Third Party IP 的后台名称和 IP 管理不能由前端任意设置；固定出口变更要有双活与撤旧计划。
- 用户现有 Key 数量、地区主体、产品未开通、安全校验失败与撤回授权都应有可理解的错误流程。
- 若我方最终仅获得 Login 数据读取资格，则不能承诺后台仓位管理，必须等待交易授权获批或调整产品范围。

更多问题见 [准入清单](../admission-and-validation.md)。

[N1]: ../../references/official-sources.md#n1
[N2]: ../../references/official-sources.md#n2
[N3]: ../../references/official-sources.md#n3
[N4]: ../../references/official-sources.md#n4
[N5]: ../../references/official-sources.md#n5
