# Lighter 代理 API Key 授权专项

核查日期：2026 年 12 月 28 日（初核 2026-12-09，2026-12-28 复核并同步 Schnorr 弃用硬时限、Robinhood Chain ECDSA、自撤销规范、Safe ERC-1271 限制签名与主网 Integrator 绑定档位）。来源编号对应 [官方来源索引](../../references/official-sources.md)。

## 适用于本项目的结论

Lighter（zkLighter）不是 OAuth，而是采用**用户 L1 以太坊钱包单次签名注册专用 secp256k1 ECDSA API Key（`ChangeECDSAPubKey`）**的机制，并原生提供由 L1 钱包签署的 **`setApiKeyRestrictions` 协议级权限收紧接口**。[L1]、[L2]、[L3]

与 Hyperliquid 相比，Lighter 有两个极其重要的架构差异，必须前置到产品与安全设计中：

1. **未加限制的 Lighter API Key 权限大于 Hyperliquid Agent**：它默认可以发起 **Secure Withdrawals（提现回到创建该账户的原 L1 地址）**、同主钱包内部转账及创建子账户。必须结合 L1 签名的 **`POST /api/v1/setApiKeyRestrictions`**（设置市场白名单、IP 白名单与最长 180 天有效期）才能在协议层锁死提现与转账（启用市场白名单后，所有提现、转账、全市场撤单都会被协议直接拒绝，返回 `71003`）。[L1]
2. **公开免 BD 审批、支持无需 L1 签名的自撤销**：技术验证不依赖 CEX Broker 审批，且官方已正式提供 **API key self-revocation** 机制（向对应 slot 提交 `ChangeECDSAPubKey` 设 `PubKey = 0x02` + 32 零字节，并在**签名前**设置 `L2TxAttributes: {"9": 1}`、`L1Sig` 留空即可立即作废），非常适合实现可靠的平台级 kill switch；注意目前仅 `lighter-go` v1.0.17 原生 Go 客户端暴露 attribute `9`（Python `lighter-sdk` 1.3.3 与 `lighter-go` v1.0.16 WASM 尚未暴露）。[L1]、[L3]

## 用户连接与后台运行流程

```mermaid
sequenceDiagram
    participant Wallet as 用户 L1 以太坊钱包
    participant App as 我方连接服务
    participant Signer as 隔离签名服务
    participant Lighter as Lighter API / L2
    App->>Lighter: GET /api/v1/accountsByL1Address 查询主/子 account_index
    App->>Lighter: GET /api/v1/apikeys?api_key_index=255 检查空闲 slot（4-254）
    App->>Signer: 为该用户及 account_index 生成新 secp256k1 ECDSA 密钥对
    Signer-->>App: 仅返回 33 字节压缩公钥与 L2 签名载荷
    App->>Wallet: 1) 请求 personal_sign 签署 Register Lighter Account (ChangeECDSAPubKey)
    Wallet-->>App: 返回 L1Sig
    App->>Lighter: POST /api/v1/sendTx 提交 tx_type=54 并轮询 apikeys 确认生效
    App->>Wallet: 2) 请求 personal_sign 签署 Set API Key Restrictions（IP白名单/有效期/可选市场白名单）
    Wallet-->>App: 返回限制签名
    App->>Lighter: POST /api/v1/setApiKeyRestrictions 锁定权限边界
    App->>Signer: 策略触发后用托管 ECDSA 私钥签单与生成 auth token（最长 8h）
    Signer->>Lighter: 发送交易或私有 WS/REST 鉴权请求
```

**为什么必须直接采用 secp256k1 ECDSA（`key_type: 1`）**：官方文档已公布明确硬时限——**Lighter Core 与 Robinhood Chain 均已支持 ECDSA，并将于 2027 年 1 月 15 日统一弃用旧版 ECgFp5 Schnorr API Key（`key_type: 0`）**（既有 `ro:` 只读 token 不受影响）。新接入必须全面采用标准 secp256k1 ECDSA 密钥（32 字节私钥、33 字节压缩公钥、64 字节 `r||s` 签名，且兼容标准 secp256k1 KMS/HSM），并升级至 **`lighter-sdk` ≥ 1.3.3** 或 **`lighter-go` ≥ v1.0.17**（注意 `lighter-go` v1.0.17 已将 `wasm` 包替换为接口不同的 `web-wasm`）。在 Robinhood Chain 上除 `0–3` 外仍额外保留 slot `157`，且双网须区分地址派生前缀：`LIGHTER_L2_ECDSA_V1`（Core 主网 `chain_id=304`）与 `LIGHTER_RH_ECDSA_V1`（Robinhood Chain 主网 `chain_id=466324`；两网测试网均为 `300`，不可仅凭 `chain_id` 判断前缀）。[L1]、[L2]、[L3]

## 核心机制：账户模型、权限边界与限制

### 1. 账户发现与多子账户隔离

- **无“注册账户”接口**：用户完成首次充值后，Lighter 自动分配整数 `account_index`（未充值用户查询 `accountsByL1Address` 会返回 `21100`）。[L2]
- **主账户与子账户编号规则**：主账户从 `0` 向上递增（0–2 为系统账户）；子账户与 Public Pool 从 `2^48 - 2`（`281474976710654`）向下递减。**不可按数字相邻猜测，必须查询接口。**[L4]
- **每个子账户须单独注册 API Key**：与 Hyperliquid 单一 agent 可覆盖主账户及多子账户不同，Lighter 的每个 API Key **仅绑定单个 `account_index`**，因此多子账户场景必须逐个授权。[L1]、[L2]
- **槽位分配（4–254）**：`0–3` 保留给 Lighter 官方 Web/Mobile 客户端；`255` 为查询所有 Key 的通配符。**在同一 `api_key_index` 注册新公钥会直接覆盖旧 Key**，上线前务必先查 `GET /api/v1/apikeys?account_index=...&api_key_index=255`，避免踢掉用户绑定的其他第三方工具。[L1]、[L2]

### 2. API Key 权限与 `setApiKeyRestrictions` 协议级风控

| 维度 | 无限制 API Key | 配合 `setApiKeyRestrictions` 后 |
| --- | --- | --- |
| 交易与仓位 | 下单、改单、撤单、调杠杆与保证金、鉴权读 REST/WS | 启用市场白名单时仅限白名单市场（最多 **16 个 `market_ids` + 16 个 `series`**），其他市场报 `71002` |
| 提现与转账 | **可发起 Secure Withdrawal（回到创建该账户的原 L1 地址）与同主钱包转账**；不能跨 L1 地址转账、不能 Fast Withdrawal、不能批准收费 Integrator | **一旦启用市场白名单，协议层直接禁止所有提现、转账、全市场撤单及死人开关（报错 `71003`）** |
| IP 限制 | 无 | 最多 **16 个独立 IPv4/IPv6 地址**（不支持 CIDR），同时作用于交易、REST/WS auth token 及创建新只读 token；违规报 `71006` |
| 有效期 | 永久有效直至覆盖/撤销 | `valid_until`（Unix 秒），**最长未来 180 天**；到期后仅允许自撤销，其他签单和 auth token 均报 `71001`，**到期不会自动撤掉现有挂单** |
| 防篡改机制 | — | 每次变更必须由 **L1 主钱包 `personal_sign`**（Lighter 主网另已支持 Safe 等合约钱包通过 **ERC-1271** 签名，最大 8 KiB），要求 `timestamp` 严格递增（EOA 须在服务器时间 ±10 分钟内；主网 ERC-1271 允许提前至过去 24 小时、未来 ≤10 分钟）；仅持 API 私钥者**无法放宽限制** |
| 预配置与轮换 | — | 限制绑定于公钥而非槽位；**换 Key 后新公钥默认无限制**，但官方支持在注册前就用新公钥预调用 `setApiKeyRestrictions`，注册后即刻生效 |

依据：[L1]、[L7]。

**关键产品权衡**：若用户希望管理超过 16 个市场，或策略需要跨全市场 `cancel-all` / 死人开关，则无法用单个带市场白名单的 Key 覆盖——此时要么拆分多个 API Key（每个限定 ≤16 个市场）并将风险清晰披露，要么若不设市场白名单，就必须在安全披露中明确该 Key 具备“触发退回用户原 L1 地址的 Secure Withdrawal”权限（虽不能转往黑客地址，但可能破坏保证金导致强平！）。

### 3. 只读模式（Read-Only Token）与鉴权 Token

- **常规 Auth Token**：由 API 私钥签发，最长有效期 **8 小时**，格式 `{expiry_unix}:{account_index}:{api_key_index}:{signature}`，用于私有 REST `Authorization` 头与 WS 订阅鉴权。[L1]、[L3]
- **只读 Token（强烈推荐用于只读连接/资产看板）**：格式 `ro:{account_index}:{single|all}:{expiry_unix}:{random_hex}`，权限严格限定为 `read.*`（无法下单或提现），有效期 **5 分钟至 10 年**，`all` 可覆盖主账户及全部子账户。[L1]
- **限流坑点**：创建只读 token 的 `tokens/create` 消耗 **10,000 request weight**（占 Plus/Advanced 每分钟 24,000 限额的 ~40%；Robinhood Chain 消耗 23,000）；官方明确要求**生成一次后持久化复用，严禁每次会话重新创建**。且早期生成的 `ro:` token 不受后续 IP 白名单或原 API Key 到期影响。[L1]

### 4. Nonce、Speed Bump 队列与工作负载拆分

Lighter 的每个 API Key 维护独立 nonce 流，交易按 Key 排队且受账户档位 **speed bump** 影响（如 Standard 档 taker/撤单外多数操作等待 300ms，post-only 和 cancel 为 0ms；Advanced 档为 140ms）。**在同一个 API Key 上，发在慢单（如 IOC/市价单）后面的撤单会被阻塞等待慢单完成**。官方明确建议为不同工作负载（如吃单 vs 挂单/撤单）使用独立 API Key 槽位；且当某笔交易被 API 服务器或排序器在应用前拒绝（未消耗 nonce）时，同一 Key 上更高 nonce 的在途交易会连带失败，必须按 `nextNonce` 与 `GET /api/v1/tx` 状态核对后再重签（主网使用 `SkipNonce=1` 跳号撤单时亦须注意被排序器丢弃后的 nonce 缺口），避免重复下单。[L4]

### 5. 撤销、多签钱包与 Partner Attribution

- **无须 L1 签名的极速自撤销（Self-Revocation）**：向已注册 slot 提交 `ChangeECDSAPubKey`（tx 54，仅走 `sendTx`、不支持 `sendTxBatch`），设 `PubKey` 为 **`0x02` + 32 个零字节** 并在**签名前**设置 **`L2TxAttributes: {"9": 1}`**（`RevokePubKeyWithoutL1Signature=1`）、`L1Sig` 留空，用当前 API 私钥自签即可作废自身（后续签单立即报 `21108`，到期 Key 仍可自撤销，但不会自动撤掉挂单，且不能撤销其他 Key 或注册新 Key）。**SDK 选型注意**：目前仅 `lighter-go` v1.0.17 原生 Go 客户端暴露 attribute `9`，Python `lighter-sdk` 1.3.3 的 `change_api_key()` 与 `lighter-go` v1.0.16 WASM 均未暴露该属性。[L1]、[L3]
- **多签 / 智能合约钱包支持进展**：Safe 等合约钱包无法生成 EOA `personal_sign`，注册 Key 须先确认目标网络 L1 合约已暴露 `changeECDSAPubKey` 并通过链上调用传入 **65 字节非压缩公钥**；权限限制方面，**Lighter Mainnet 现已支持智能合约钱包通过 ERC-1271（`isValidSignature`，最大 8 KiB，时间戳可回溯至 24 小时前）签署 `setApiKeyRestrictions`**（Robinhood Chain 暂未支持）。[L1]、[L2]、[L3]
- **Partner Attribution（可选返佣/归因）与主网绑定档位**：`ApproveIntegrator` **无需官方审批（permissionless）**，每用户最多同时批准 4 个 Partner。**非零费率归因要求用户处于 Plus 或 Advanced 档位且由 L1 钱包签名**（零费率仅追踪则任意档位+L2 签名即可）；撤销只需发全 0 费率（仅 L2 签名）。另须注意 Lighter 主网新增的 **Integrator-bound account tiers**：处于此类档位的账户，每笔下单/批量下单/改单（含 reduce-only）必须携带对应 `IntegratorAccountIndex` 及最低费率，否则报错 `62012`。初版建议先不叠加收费归因，降低首次连接签名次数。[L5]

## 准入及验证重点

Lighter 开放公开文档、测试网（`chain_id=300`，`https://api.testnet.lighter.xyz`）及官方 Python/Go/WASM SDK，技术 PoC 无需像 CEX 那样走 Broker 审批；上线前仍须完成地域与合规审查。[L2]、[L3]、[L6]

测试网至少验证：
1. `accountsByL1Address` 识别存量主账户与子账户，正确处理未充值（`21100`）与合约钱包场景。
2. 空闲 `api_key_index` 自动探测，绝不覆盖 `0–3` 或用户其他已占用的槽位。
3. 预调用 `setApiKeyRestrictions`（固定出口 IP 白名单 + 有效期 + 市场白名单）后再注册 `ChangeECDSAPubKey`，验证跨市场/提现/转账确实返回 `71002`/`71003`，违规 IP 返回 `71006`。
4. ECDSA 64 字节无 `v` 签名格式及 `/apikeys` 返回的派生地址校验（Core 用 `LIGHTER_L2_ECDSA_V1`，Robinhood Chain 用 `LIGHTER_RH_ECDSA_V1`，公式 `keccak256(prefix || x || y)[12:]`，须使用 `lighter-sdk ≥ 1.3.3` 或 `lighter-go ≥ v1.0.17`）。[L3]
5. 吃单/撤单双 Key 并发与 nonce 故障恢复、不重复下单。
6. 平台主动提交 `0x02+32*0x00` + `L2TxAttributes: {"9": 1}` 自吊销后确认 `/apikeys` 返回撤销值且旧 Key 立即报 `21108`，以及到期后挂单行为。[L1]、[L3]

工程细节见 [安全架构](../security-architecture.md)，生产放行条件见 [准入与验证](../admission-and-validation.md)。

[L1]: ../../references/official-sources.md#l1
[L2]: ../../references/official-sources.md#l2
[L3]: ../../references/official-sources.md#l3
[L4]: ../../references/official-sources.md#l4
[L5]: ../../references/official-sources.md#l5
[L6]: ../../references/official-sources.md#l6
[L7]: ../../references/official-sources.md#l7
