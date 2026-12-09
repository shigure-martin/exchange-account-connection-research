# Bitget 授权接入专项

核查日期：2026 年 12 月 9 日。来源编号对应 [官方来源索引](../../references/official-sources.md)。

## 适用于本项目的结论

Bitget 已在 UTA 官方文档中完整公开 **OAuth Broker FastAPI 集成规范**（`https://www.bitget.com/docs/uta/fastapi-integration-guide`），并支持经纪商在后台自助维护回调地址与 IP 白名单。这是本项目对接 Bitget 的**首选路线**。[BG1]、[BG2]、[BG3]

**关键认知纠正**：Bitget 的 FastAPI 虽然使用 `/en/account/oauth` 入口，但**协议形态不是标准 RFC 6749 的 `code -> access_token` 交换**，而是**基于经纪商 2048-bit RSA 密钥对的签名跳转 + 服务端异步 POST 密文回调推送用户 `apiKey`/`passphrase`/`secret`**。官方明确该路径创建的 API Key **排除提现与 P2P 权限**，自动绑定经纪商 IP 白名单，且更新白名单后已创建 Key 会自动同步生效。[BG1] 另有面向 AI 对话工具的 **Bitget Agent Hub**（隔离的 Agentic 子账户），不能用来替代对用户既有主账户的仓位管理。[BG5]

## 四种路线的区别

| 路线 | 已核实事实 | 对现有系统的影响 |
| --- | --- | --- |
| OAuth Broker + FastAPI | 官方直出完整协议文档：RSA 签名跳转授权页 → Bitget 服务端加密回调下发用户 `apiKey`/`passphrase`/`secret` | **本项目首选**：免用户手工复制三元组、默认禁提现/P2P、自动绑定且动态同步 IP 白名单 |
| Fully Disclosed API Broker | 通过请求头 `X-CHANNEL-API-CODE`（WS 为顶层 `apiCode`）归因返佣，支持 UTA（V3）与 Classic（V2）下单接口 | 仅解决商业归因与返佣，**不自动授予用户账户访问权**；常与 FastAPI 组合使用 |
| ND Broker（子账户体系） | 经纪商主账户创建、管理并删除名下子账户与子账户 API Key（如 `delete-sub-apikey`） | 属于经纪商托管子账户模型，不等同于接管用户既有独立主账户 |
| Agent Hub（云端 MCP） | 通过 `https://agent.bitget.com/mcp` 浏览器登录连接独立的 **Agentic account**，资金与主账户分离且每单需人工确认 | 面向个人 AI 助手的独立子账户产品，**不可直接用作多租户 SaaS 存量仓位管理底座** |

依据：[BG1]、[BG2]、[BG3]、[BG4]、[BG5]。

## 首选的 OAuth Broker FastAPI 协议

### 1. 准备与后台自助配置

成为 Bitget OAuth Broker 后，在经纪商管理后台的 **Fast API Configuration Management** 提交以下配置（首次提交须经 Bitget 人工审核，所有提交与修改均需 **2FA 验证**）：[BG1]、[BG2]

| 配置项 | 官方要求与约束 |
| --- | --- |
| `name` / `contact` | 平台名称与联系邮箱/电话；生效后不可自助修改，需联系支持 |
| `logo` | PNG 格式，严格要求 **64 × 64 像素** |
| `ip` | 访问 Bitget API 的服务器公网 IP 白名单，**每个回调地址最多绑定 30 个 IP**；生效后支持后台自助 2FA 修改 |
| `callbackUrl` | 接收 Bitget 服务端回调推送用户凭证的 URL；生效后支持后台自助 2FA 修改 |
| `rsaPublicKey` | **RSA PKCS8、2048-bit** 公钥；**官方明确首次获批后不可自助修改，务必离线妥善生成并按高敏感平台密钥管理对应私钥** |

审批通过（状态变为 `Effective`）后，系统自动生成并返回平台唯一标识 **`clientId`**。[BG1]、[BG2]

### 2. 已公开的三步授权与凭证回调流程

```mermaid
sequenceDiagram
    participant User as 用户浏览器
    participant App as 我方连接服务
    participant Bitget as Bitget OAuth & 后端
    participant Vault as 隔离凭证库
    User->>App: 点击连接 Bitget
    App->>App: 生成一次性 serialNo（绑定 clientUserId，建议 10 分钟过期）
    App->>App: 使用 rsaPrivateKey 按 SHA256withRSA 签名参数
    App-->>User: 302 跳转至 https://www.bitget.com/en/account/oauth
    User->>Bitget: 登录 Bitget 并确认授权（校验 timestamp ±5 分钟）
    Bitget->>App: 服务端 POST callbackUrl（含 RSA 加密的 sign 与 data）
    App->>Vault: 隔离解密 sign 核对 serialNo；解密 data 取得 apiKey / passphrase / secret 并加密入库
    App-->>Bitget: 返回 {"code":"00000","msg":"success","requestTime":"..."}
    Bitget-->>User: 浏览器回跳 redirectUrl（带加密的 sign 与 state=SUCCESS/FAIL）
    App->>Bitget: 用新凭证调用 UTA Get Account Info 探测 UTA/Classic 模式并校验权限
    App-->>User: 展示已连接账户与存量仓位
```

关键协议字段（全部来自 [BG1]）：

| 阶段 | 端点/方式 | 关键字段与校验规则 |
| --- | --- | --- |
| 1. 跳转授权 | `GET https://www.bitget.com/en/account/oauth` | 参数：`clientUserId`、`timestamp`（Unix 毫秒，用户点授权时须在 **±5 分钟**内）、`clientId`、`sign`（对排序拼接的 `clientId`/`clientUserId`/`timestamp` 做 **`SHA256withRSA`** 签名）、`redirectUrl`、`serialNo`（防重放随机号，须绑定 `clientUserId`）；可选带 `channelCode`/`vipCode` 辅助拉新；全参数须 URL 编码 |
| 2. 服务端回调 | `POST callbackUrl` (`application/x-www-form-urlencoded`) | 参数：`openId`（加密 Bitget UID）、`userId`（**仅白名单经纪商返回，否则为空**）、`clientUserId`、`timestamp`（差值超 **5 分钟**视为无效）、`sign`（公钥加密的 `serialNo`）、`data`（公钥加密 JSON：`{"apiKey":"bg_...","passphrase":"***","secret":"..."}`）。经纪商须返回 `{"code":"00000","msg":"success","requestTime":"..."}` |
| 3. 浏览器回跳 | `GET redirectUrl` | 参数：`clientUserId`、`sign`（公钥加密的 `serialNo`）、`state`（公钥加密的 `SUCCESS` 或 `FAIL`）。须解密核对 `serialNo` 并反查绑定的 `clientUserId` |

### 3. 权限边界与 IP 同步特性

官方 FAQ 明确回答了三个核心工程问题：[BG1]

1. **禁止提现与 P2P**：自动创建的 API Key 具有读写权限，**明确排除 Withdraw（提现）与 P2P 权限**。
2. **自动绑定 IP 白名单**：创建的 API Key 自动绑定经纪商后台配置的白名单 IP。
3. **IP 白名单变更自动同步**：在 Broker Portal 自助更新 IP 白名单后，**已创建的存量用户 API Key 会自动更新绑定 IP**，大幅降低机房/出口 IP 迁移的运维风险。

## 工程安全注意点与未决问题

- **RSA 加解密填充细节须书面确认**：官方 Java 工具类示例中使用 `Signature.getInstance("SHA256withRSA")`（已从早期 `MD5withRSA` 升级），但加解密使用 `Cipher.getInstance("RSA")` 而未显式声明填充方案（Java 默认 `RSA/ECB/PKCS1Padding`）。非 Java 后端（Go/Python/Node.js）对接前，必须向 Bitget 技术确认精确的填充模式、编码格式，并避免把生产私钥放进在线工具或普通业务进程。[BG1]
- **RSA 公钥不可自助轮换的风险**：由于 `rsaPublicKey` 获批后不能通过自助后台修改，平台级 `rsaPrivateKey` 的泄露或丢失将导致全局回调失效或历史密文风险。必须在 KMS/HSM 或最高等级 Vault 中隔离保护，并在上线前向 Bitget 书面确认紧急更换公钥的工单流程与 SLA。[BG1]、[BG2]
- **UTA vs Classic 账户模式识别**：Bitget 正主推 **Unified Trading Account（UTA，V3 接口）**，Classic 账户（V2 接口）处于维护模式。官方 API Broker 文档提供了标准识别方式：用用户 API Key 调用 UTA `Get Account Info`，正常返回即 UTA 模式，若返回错误码 **`40084`** 则为 Classic 账户模式。订单路由与仓位读取适配器必须兼容两种模式，并在下单时附带 `X-CHANNEL-API-CODE`（REST）或 `apiCode`（WS）。[BG4]
- **重复绑定与撤权语义未在 FastAPI 文档写明**：FastAPI 指南未公开“服务端主动撤销/删除用户 Fast API Key”的接口（注意不要把 ND Broker 的 `delete-sub-apikey` 误用于 OAuth 普通用户），也未写明单用户重复授权是覆盖旧 Key 还是新建 Key、以及 `userId` 白名单申请条件。
- **注意区分回调成功与前端回跳**：必须以第 2 步服务端回调验证 `serialNo` + 成功入 Vault 为准，不能只看第 3 步浏览器 URL 中的 `state=SUCCESS` 就认为绑定完成；两步可能存在时序竞态，需要幂等事务状态机协调。

## 准入步骤

1. 注册企业 Bitget 账户，通过 [Bitget Broker Program](https://www.bitget.com/broker) 提交申请，或直接联系官方商务 `broker@bitget.com` / `@Bitget_Broker_Ops`。[BG3]
2. 申请同时开通 **OAuth Broker（Fast API）** 与 **API Broker（Channel API Code）**，确认 `userId` 返回白名单资格（便于跨连接精确对账外部账户 UID）。[BG1]、[BG4]
3. 在隔离安全环境中生成 2048-bit RSA PKCS8 密钥对，将私钥直接托管于 KMS/Vault，仅导出公钥提交至 Broker Portal 的 **Fast API Configuration Management**（连同 64×64 PNG Logo、回调地址与出口 IP 白名单，最多 30 个 IP/回调）。[BG1]、[BG2]
4. 审核生效取得 `clientId` 后，联调 3 步授权、RSA 解密校验、UTA/Classic（`40084`）账户识别、禁提现/划转负向测试以及用户端撤权验证。

## 必须解决的上线阻断项

- Bitget FastAPI 回调中 `data` 与 `sign` 加密使用的精确 RSA Padding 模式是什么（PKCS#1 v1.5 还是 OAEP）？私钥紧急轮换流程是什么？
- 自动生成的 Fast API Key 是否同时具备 UTA 与 Classic 的合约/现货权限，还是随用户当前账户类型决定？能否选择只读模式（仅读不交易）？
- 用户在 Bitget 安全设置中删除该 API Key 后，平台如何感知失效？是否存在经纪商侧主动吊销或通知回调？
- 平台能否进入 `userId` 返回白名单（而非只拿到加密的 `openId`），以及主账户与子账户在 FastAPI 下的支持范围？
- 区域限制主体及股票代币化/CFD 等非加密品类权限是否默认排除？

详细商务问题见 [准入清单](../admission-and-validation.md)，生产凭证管理见 [安全方案](../security-architecture.md)。

[BG1]: ../../references/official-sources.md#bg1
[BG2]: ../../references/official-sources.md#bg2
[BG3]: ../../references/official-sources.md#bg3
[BG4]: ../../references/official-sources.md#bg4
[BG5]: ../../references/official-sources.md#bg5
