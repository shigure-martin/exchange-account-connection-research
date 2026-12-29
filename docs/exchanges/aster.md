# Aster 代理钱包授权专项

核查日期：2026 年 12 月 28 日（初核 2026-12-09，2026-12-28 复核 `asterdex/api-docs` 与 `aster-skills-hub` 确认 V3 Agent 授权链路无破坏性变更）。来源编号对应 [官方来源索引](../../references/official-sources.md)。

## 适用于本项目的结论

Aster DEX 官方已于 **2026 年 3 月 25 日起停止 V1 新 API Key 创建**（并于 2026-11-02 更新日志移除 Futures V1 文档），所有新接入必须采用 **V3（API Wallet / Agent + Web3 签名）** 模型。[A1]、[A3]

**推荐路线（公开免 BD 审批、单次签名一步授权）**：用户连接主钱包（支持 EVM 与 Solana）→ 我方隔离签名器生成专用 Agent 密钥对 → 用户主钱包签署一次性授权载荷 → 后端调用公开端点 **`POST /fapi/v3/registerAndApproveAgent`** 完成 Agent 注册并显式锁定权限（`canPerpTrade=true`、`canSpotTrade` 按需、**强制 `canWithdraw=false`**、绑定我方 `ipWhitelist` 与 `expired` 到期时间）。用户全程无需访问 Aster API 管理页或手工复制密钥。[A1]、[A2]

需要特别警惕四项直接核实自 V3 文档的约束：**主钱包首次充值前置条件（`-5050`）**、**交易权 Agent 仍可发起主/子账户内部划转**、**两套不同的 EIP-712 `chainId`（授权用 `56`，交易用 `1666`）** 以及 **按 IP 而非按 Key 计算的限流封禁（HTTP 418）与地区限制**。[A2]、[A3]、[A4]、[A5]

## 用户连接与后台运行流程

```mermaid
sequenceDiagram
    participant Wallet as 用户主钱包（EVM 或 Solana）
    participant App as 我方连接服务
    participant Signer as 隔离签名服务
    participant Aster as Aster V3 API (fapi.asterdex.com)
    App->>Signer: 为该用户及环境生成新 Agent 密钥对
    Signer-->>App: 仅返回 agentAddress
    App->>Wallet: 展示主地址、权限开关（禁提现）、IP白名单与有效期，请求主钱包签名
    Note over Wallet: EVM 使用 EIP-712 (chainId=56)<br/>Solana 使用 Ed25519 (chainId=101)
    Wallet-->>App: 返回主钱包 signature（nonce 误差须 ≤10 秒）
    App->>Aster: POST /fapi/v3/registerAndApproveAgent（PUBLIC 无鉴权端点）
    Aster-->>App: {"code":200,"msg":"success"}
    App->>Signer: 使用 Agent 私钥以 EIP-712 (chainId=1666) 查询账户与仓位
    Signer->>Aster: 鉴权查询（若未充值将返回 -5050 DEPOSIT_REQUIRED）
    App-->>Wallet: 展示已连接账户、存量仓位及可管理状态
```

与 Hyperliquid、Lighter 一致，主钱包私钥永不进入我方服务器；若产品承诺 7×24 后台持续自动管理仓位，Agent 私钥必须托管在隔离签名器与加密凭证库中，不能对外宣称“平台完全不持有交易权限凭证”。

## 授权 Schema、签名域与关键边界

### 1. `POST /fapi/v3/registerAndApproveAgent` 精确参数

该接口为公开端点（`PUBLIC`，Weight 50，无需 API Key 或 HMAC 头，完全由主钱包签名鉴权），一次调用同时完成 Agent 注册与权限授予：[A2]

| 参数 | 类型 | 必填 | 官方说明与本项目要求 |
| --- | --- | --- | --- |
| `user` | STRING | 是 | 用户主钱包地址 |
| `nonce` | LONG | 是 | **微秒级**时间戳；与服务器时间差**不得超过 10 秒**，且不可复用 |
| `agentName` | STRING | 是 | Agent 展示名称（建议含平台标识与连接标识，方便用户识别与撤权） |
| `agentAddress` | STRING | 是 | 我方隔离生成的专用 Agent 钱包地址 |
| `expired` | LONG | 是 | Agent 到期时间戳（**毫秒**），到期自动失效 |
| `signatureChainId` | LONG | 是 | 签名所用链 ID：EVM 地址为 **`56`**，Solana 地址为 **`101`** |
| `canSpotTrade` | BOOLEAN | 是 | 是否允许现货交易（按用户选择开启） |
| `canPerpTrade` | BOOLEAN | 是 | 是否允许永续合约交易（按用户选择开启） |
| `canWithdraw` | BOOLEAN | 是 | 是否允许提现；**本项目强制固定为 `false`** |
| `ipWhitelist` | STRING | 否 | **空格分隔**的 IP 或 CIDR（如 `192.168.1.1 10.0.0.0/24`）；`canWithdraw=true` 时必填，**本项目即使禁提现也强烈建议强制绑定固定出口 IP** |
| `agentCode` | STRING | 否 | 可选邀请/推荐码 |
| `signature` | STRING | 是 | 主钱包签名结果（EVM 为 Hex，Solana 为 Base58） |

### 2. 极易踩坑的两套 EIP-712 签名域差异

Aster V3 在“主钱包授权 Agent”与“Agent 日常下单/查询”中使用了**不同 `domain.chainId` 与时间窗口**，必须严格隔离实现：[A2]、[A5]

| 维度 | 授权阶段（`registerAndApproveAgent`） | 日常交易与查询阶段（`/fapi/v3/*`） |
| --- | --- | --- |
| 签名者 | **用户主钱包**（前端钱包弹窗） | **Agent 私钥**（后端隔离签名器） |
| EIP-712 `domain.name` / `version` | `AsterSignTransaction` / `1` | `AsterSignTransaction` / `1` |
| EIP-712 `domain.chainId` | **`signatureChainId`（EVM 为 `56`）**，官方特别警告**不可用 `1666`** | 固定 **`1666`**（AsterDex 专用链下签名 ID，与 Harmony ONE 及链上充值链 ID 无关） |
| Solana 签名 | Ed25519（`signatureChainId=101`，Base58） | Ed25519（Base58） |
| `nonce` 时间窗 | 微秒级时间戳，与服务器误差 **≤ 10 秒** | 微秒级时间戳，常规窗口 **±60 秒**（Skills 文档提示注意校准时钟，避免混用毫秒/微秒） |

### 3. 四个必须前置处理的架构与安全陷阱

1. **主钱包充值前置门槛（`-5050`）**：自 **2026 年 9 月 1 日 00:00 UTC** 起，所有需要鉴权的 Spot V3 / Futures V3 接口（账户、下单、仓位、成交等）要求主钱包至少完成一笔充值，否则返回 `{"code":-5050,"msg":"This function can only be used after deposit"}`；`registerAndApproveAgent` 本身不受此影响。[A3] 因此“授权成功”不代表“账户已可交易”，连接校验阶段必须显式识别 `-5050` 并引导用户先完成充值。
2. **禁提现（`canWithdraw=false`）不等于禁止主/子账户内部划转**：`POST /fapi/v3/subAccountTransfer` 明确写明，持有 `canSpotTrade` 或 `canPerpTrade` 权限的 agent（`signer`）可以代替 `user` 发起 Master ↔ Sub、Sub ↔ Sub 内部划转（支持 `FUTURE_FUTURE`、`FUTURE_SPOT`、`SPOT_FUTURE`、`SPOT_SPOT`，但不支持向外部地址转账）。[A2] 因此仓位管理系统不得宣称 `canWithdraw=false` 可阻止全部账户间资金调拨，必须配合独立策略网关与审计。
3. **Nonce 窗口与防过期控制**：V3 按 **Agent 地址独立维护最近 100 个微秒级 nonce**，既防重放又支持多 Agent 并行。新增可选 `nonceWindow`（`1`–`60000` 毫秒）可在超时后由排序器直接拒绝（`-4227`），避免延迟交易在行情剧变后意外成交；同时提供 `DELETE /fapi/v3/guardedCancelOrder` 与 `Noop` 机制加速撤单防乱序。[A1]、[A2]、[A3]
4. **按 IP 计费限流与 HTTP 418 封禁风险**：官方明确 **`The limits on the API are based on the IPs, not the API keys.`**，重复触发 429 不退避会导致 **HTTP 418 自动封禁 IP（2 分钟至 3 天递增）**。[A2] 对共享固定出口 IP 的多租户 SaaS 平台而言，单个租户的轮询风暴可能拖垮同出口下所有用户——**必须采用 WebSocket User Stream 优先、出口 IP 池分片（配合 `ipWhitelist` CIDR）及租户级限流熔断**。

### 4. 撤权机制与 Builder 体系

- **撤权方式须在 PoC 实测补齐**：本次固定版本的 `aster-finance-futures-api-v3.md` 给出了 `POST /fapi/v3/registerAndApproveAgent`，但未在同一主文档中列出专门的 `revokeAgent` / `deleteAgent` REST 规范；不过官方 `CHANGELOG.md`（2026-08-31 条目）明确提及存在 Agent Wallet 的 create/query/update/delete 端点，官方 [API Wallet 管理页](https://www.asterdex.com/en/api-wallet) 也提供用户侧管理与删除入口。[A2]、[A3]、[A4] 断开连接设计应先冻结我方执行器与处理挂单，再引导用户在官方页删除或调用经测试网验证的删除接口，并核实旧 Agent 签单立即失败。
- **Builder 授权与隐私模式**：V3 提供完整的 Builder 查询端点（如 `GET /fapi/v3/builder/approvedUserList`、`userAccounts`、`userBalances`、`userPositionRisk`、`userTrades`、`userCommissions`），并在策略单等接口支持 `builder` 与 `feeRate` 参数。[A2]、[A3] 注意用户若开启隐私模式，部分 Builder 账户/仓位查询会被拒绝（`User privacy mode is enabled, this operation is not allowed.`），但佣金明细不受影响。[A2]、[A3] 初版建议先不叠加 Builder 收费，待仓位管理闭环稳定后再独立评估。

## 准入及验证重点

Aster V3 开放公开 GitHub 文档、测试网文档与无审批的 Agent 授权接口，可立即启动测试网 PoC；但**地域合规必须提前核查**——本次通过文本渲染访问 `https://www.asterdex.com/en/api-wallet` 时，页面明确显示 **`You're accessing ASTER from a restricted jurisdiction. Only withdrawals are available.`**。[A4]

测试网至少验证：
1. EVM（`chainId=56`）与 Solana（`chainId=101`）主钱包单次签名调用 `POST /fapi/v3/registerAndApproveAgent`，确认仅开交易权限且 `canWithdraw=false`、绑定 `ipWhitelist` 与 `expired`。
2. 验证未充值账户返回 `-5050` 的优雅提示流程，以及已充值存量账户仓位读取。
3. 负向测试：验证该 Agent 无法发起外部提现（`WITHDRAW`），并实测 `subAccountTransfer` 与 `asset/wallet/transfer` 的实际行为边界。
4. 验证日常交易签名（`chainId=1666`）、微秒单调 nonce 分配器、100-nonce 滑动窗口、`nonceWindow` 超时拒绝（`-4227`）与 `guardedCancelOrder`。
5. 验证官方网页删除 API Wallet 与到期后撤权立即生效、不自动撤销已有挂单的处理流程，以及多租户 IP 限流隔离。

工程细节见 [安全架构](../security-architecture.md)，生产放行条件见 [准入与验证](../admission-and-validation.md)。

[A1]: ../../references/official-sources.md#a1
[A2]: ../../references/official-sources.md#a2
[A3]: ../../references/official-sources.md#a3
[A4]: ../../references/official-sources.md#a4
[A5]: ../../references/official-sources.md#a5
