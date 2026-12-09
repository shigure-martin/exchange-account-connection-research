# OKX 授权接入专项

核查日期：2026 年 12 月 9 日。来源编号对应 [官方来源索引](../../references/official-sources.md)。

## 适用于本项目的结论

OKX 在 **Fully Disclosed Broker（FD Broker，部分区域站点品牌为 OKX Connect）** 体系下公开了两类面向用户既有账户的免手工复制 Key 方案：**OAuth 2.0 Bearer Token 直调 OpenAPI** 与 **Fast API（OAuth 驱动自动创建并绑定第三方 IP 白名单的 API Key）**。[O1]、[O2]、[O3]、[O5]

面向 7×24 持续运行的仓位管理产品，**首选考察路线是申请 OAuth Broker（OKX Connect）并开通 Fast API + Third-Party App IP Whitelist**；直接用 OAuth Bearer Token 调 OpenAPI 虽然无需落地 API Key/Secret，但官方明确其 **access token 仅 1 小时、refresh token 仅 3 天**，且 `read_only`/`trade` 均不含子账户模块，后台连续运行若遇续期中断会频繁掉线。**需要注意：OKX 公开文档仅说明流程、生命周期与权限范围，完整 OAuth 接口文档须联系 BD 获取，未公开具体端点不可自行猜测。**[O1]、[O5]、[O6]

## 四种路线的区别

| 路线 | 已核实事实 | 对现有系统的影响 |
| --- | --- | --- |
| FD Broker — OAuth + Fast API | 用户在 OKX 页面完成 OAuth 授权后，由 OKX 授权经纪商自动创建具备 `read_only`/`trade` 权限且绑定经纪商 IP 白名单的 API Key | **最契合 7×24 存量仓位管理**：免用户手工复制 Key/Secret/Passphrase，且可复用成熟 V5 签名交易通道，仍须托管派生凭证 |
| FD Broker — OAuth 2.0 Bearer Token | 支持 Authorization Code 模式与 PKCE 模式，直接带 `Authorization: Bearer` 调 `api/v5` 接口；access 1 小时、refresh 3 天 | 免落盘用户 API Secret，但 3 天 refresh 窗口对长期无人值守策略较短，且需确认策略单与合约覆盖是否完整 |
| FD Broker — 普通 API Broker | 用户手工在 OKX 创建 API Key（可选择绑定第三方应用 IP 白名单）后提供给平台，下单带 `tag`（BrokerCode）归因 | 仅适合作为 Fast API 获批前的过渡或降级方案，不能实现“免手工复制”目标 |
| Non-Disclosed / DMA Broker | 经纪商通过 `POST /api/v5/broker/dma/subaccount/apikey` 管理名下 DMA 子账户及子账户 Key | 属于经纪商管理自身子账户的托管/独立体系，不等同于接入用户原有独立主账户 |

依据：[O1]、[O3]、[O4]、[O5]、[O6]。本次读取中，`https://www.okx.com/en/broker` 跳转至 `https://www.okx.com/en-us/connect/home`（OKX Connect Program），表明不同区域主体在品牌与产品范围上存在差异，商务沟通应同时说明目标站点（全球站 vs OKX US 等区域站）及“Fully Disclosed OAuth Broker / Fast API / OKX Connect”。[O2]、[O3]、[O4]

## 已核实的 OAuth 2.0 与 Fast API 机制

### 1. OAuth 2.0 两种模式与 Token 生命周期

官方 FD Broker / OKX Connect 文档公开以下核心规则：[O1]、[O3]

| 项目 | 官方公开规则 |
| --- | --- |
| 协议基础 | 基于 OAuth 2.0（RFC 6749）及 OAuth 2.1 草案部分特性，覆盖 Web 与 Mobile |
| 两种模式 | **Authorization code mode**（适用于具备服务端的平台，使用 `client_secret` 换 token）；**PKCE mode**（适用于无服务端客户端，使用 `code_verifier`） |
| 鉴权方式 | 请求头带 `Authorization: Bearer <access_token>` 调用 OpenAPI（示例为 `https://openapi.okx.com/api/v5/asset/currencies`；US 文档示例为 `https://us.okx.com/api/v5/asset/currencies`） |
| `TERMID` 请求头 | 仅在第三方客户端设备直连（如 PKCE 模式）时携带设备 ID；服务端模式（Authorization code mode）无需填写 |
| Token 有效期 | **access token 有效 1 小时**；**refresh token 有效 3 天** |
| 刷新与作废 | 使用 refresh token 获取新的一对 access/refresh token 后，**旧 access token 无论是否到期均立即失效**；撤销 token 后原 token 失效 |
| 公开 Scope | `read_only`（只读权限，不含子账户模块）；`trade`（交易权限，不含子账户模块） |
| 返佣归因 | 下单时在 `tag` 字段填入专属 BrokerCode / Connect code |

**文档门控事实**：官方明确写明 `To receive documents for OAuth, please contact your BD.`。[O1]、[O3] 因此授权页 URL、token 兑换端点、refresh/revoke 端点以及 Fast API 创建 Key 端点的精确路径、参数、Passphrase 交付格式与错误码均须在商务准入后以正式私密文档为准，本报告不臆造未公开路径。

### 2. Fast API 与第三方 IP 白名单

官方 Fast API 与 IP 白名单说明明确了以下特性：[O1]、[O5]、[O6]

- **用户体验**：用户在平台选择“Fast Connect”→ 跳转登录 OKX → 点击 Approve 授权 → 自动创建并绑定 API Key，不再手动复制 `apiKey`、`secretKey` 和 `passphrase`。[O5]
- **自动绑定第三方 IP 白名单**：经纪商预先向 OKX 登记公网 IP（支持 IPv4 或 IPv6 的 CIDR 格式；OKX 承诺不向终端用户暴露经纪商服务器 IP，更新 IP 需通知 OKX）。通过 Fast API 生成的 Key 仅允许来自经纪商白名单服务器的请求。[O5]、[O6]
- **公开的限制线索**：OKX V5 错误码包含 `50116`（`Fast API is allowed to create only one API key`）与 `50118`（`To link the app using your API key, your broker needs to share their IP to be whitelisted`）；且帮助文章注明 `Only selected brokers support the Fast API function.`。[O5]

### 建议用户与后端流程（Fast API 首选路线）

```mermaid
sequenceDiagram
    participant User as 用户
    participant App as 我方连接服务
    participant OKX as OKX 官方 OAuth / Fast API
    participant Vault as 隔离凭证库
    User->>App: 点击连接 OKX（Fast Connect）
    App-->>User: 受控授权页跳转与一次性 state
    User->>OKX: 登录 OKX 并确认授权 read_only / trade
    OKX-->>App: 回调返回授权码 code 与 state
    App->>OKX: 服务端使用 client_id / client_secret 兑换 token
    App->>OKX: 按获批 Fast API 协议创建/取得用户 API Key
    OKX-->>App: 返回绑定第三方 IP 白名单的凭证材料
    App->>Vault: 加密存储 token 与 apiKey / secretKey / passphrase
    App->>OKX: 核对外部 UID、账户模式与真实权限
    App-->>User: 展示已连接账户与可管理仓位
```

## 凭证、权限与区域限制风险

1. **三元组凭证托管义务不变**：OKX 常规 V5 交易 API 需要 `apiKey`、`secretKey` 与 `passphrase` 三元组（OKX 服务端仅存 passphrase 加盐哈希，丢失不可找回）。采用 Fast API 后，服务端仍必须隔离加密托管全部派生凭证，且不能与 OAuth token 生命周期混为一谈。
2. **明确排除子账户模块与提现权限**：公开 OAuth scopes（`read_only`、`trade`）均明确写明 `not include sub-account modules`，且默认不包含提现权限。[O1] 若用户存量仓位位于 OKX 普通子账户中，须向 BD 书面确认子账户能否独立登录执行 OAuth/Fast API，以及主账户授权是否覆盖子账户。
3. **区域站点与策略单差异**：OKX Connect（美国站）规则文档中支持产品仅列明 Spot，且 FAQ 明确答复 `Currently, only API channel support placing multiple strategy orders, including: TP / SL order under one-way mode, TP / SL order under hedge mode, plan order, iceberg order, TWAP order, etc.`。[O4] **如果仓位管理强依赖止盈止损/计划单/合约，务必向全球站 BD 确认 OAuth Bearer 与 Fast API 两条路径分别支持哪些订单类型和衍生品！**
4. **单 Key 数量上限**：若用户已通过 Fast API 创建过 API Key，可能触发 `50116`（仅允许创建一个 Fast API Key），连接状态机须处理重连、复用与冲突提示。

## 准入步骤

1. 注册企业 OKX 账户，通过 [OKX Broker / Connect 入口](https://www.okx.com/en/broker) 申请成为 **Fully Disclosed API + OAuth Broker**，并同步申请 **Third-Party App IP Whitelist**（提供公网 IPv4/IPv6 CIDR）。[O1]、[O2]、[O5]、[O6]
2. 在 OAuth Broker 申请表中提交五项核心材料：**Third-Party Servers IP Whitelist**、**Redirect URL**、**Logo**、**Fast API permissions**、**Cross Domain Name**。[O1]、[O5]
3. 官方说明提交申请后通常约 2 个工作日进行初审；审批通过后通过邮件获得 `client_id` 与 `client_secret`，并由客户经理签署合作协议、由 BD 发放完整 OAuth / Fast API 私有技术文档。[O1]、[O4]
4. 在联调环境依次验证授权、token 刷新/撤销、Fast API 派生 Key 生命周期、禁提现负向测试、合约/策略单兼容性与白名单 IP 变更流程。

## 必须解决的上线阻断项

- 我方是否获批 **Fast API** 资格（而非仅普通 API Broker 返佣标签），并取得完整 OAuth 私有技术文档？
- Fast API 创建用户 API Key 时，`passphrase` 是由我方传入、OKX 生成返回还是采用特定格式？单用户 `50116` 限制在重绑/多策略场景下如何处理？
- 用户在 OKX 侧撤销 OAuth 授权后，通过 Fast API 生成的 API Key 是否自动吊销？是否存在服务端主动删除/撤权接口？
- OAuth Bearer Token 与 Fast API 派生 Key 在现货、永续/交割合约、Unified Account、子账户以及 TP/SL 策略单上的真实支持矩阵有何差异？
- 全球站、EEA、美国站（OKX Connect）等区域主体的域名与合规边界如何拆分？

详细商务问题见 [准入清单](../admission-and-validation.md)，生产凭证管理见 [安全方案](../security-architecture.md)。

[O1]: ../../references/official-sources.md#o1
[O2]: ../../references/official-sources.md#o2
[O3]: ../../references/official-sources.md#o3
[O4]: ../../references/official-sources.md#o4
[O5]: ../../references/official-sources.md#o5
[O6]: ../../references/official-sources.md#o6
