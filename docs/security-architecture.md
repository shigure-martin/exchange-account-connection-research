# 授权凭证安全存储与管理方案

核查日期：2026 年 12 月 9 日。本文是面向仓位管理服务的设计建议，不代表交易所已经提供相应控制。机制依据见 [来源索引](../references/official-sources.md)。

## 安全目标与边界

用户不再复制 API Key 和 Secret，并不意味着服务端不再持有交易权。Bybit 的正式 OpenAPI OAuth、Binance Fast API、OKX Fast API 与 Bitget FastAPI 最终都会向平台交付用户的交易 API Key/Secret（OKX 与 Bitget 还包含 Passphrase）；Hyperliquid、Lighter、Aster 则需要平台托管可代签交易的专用代理私钥（secp256k1 / Ed25519）。[B7]、[N4]、[O1]、[O5]、[BG1]、[H6]、[L1]、[A2]

必须分开保护三类资产：

| 资产 | 示例 | 泄露后影响 |
| --- | --- | --- |
| 平台级授权凭证 | 获批的 OAuth `client_secret`（Bybit/Binance/OKX）、Binance Fast API 响应解密私钥、**Bitget FastAPI 2048-bit RSA 私钥（公钥获批后不可自助改）** | 影响多个用户或全部授权回调，可解密历史/在途用户凭证或伪造平台签名 |
| 用户级授权凭证 | access/refresh token、API Secret 与 Passphrase、DEX 代理私钥（Hyperliquid agent / Lighter ECDSA Key / Aster Agent）、Lighter 长期只读 Token | 接管对应授权范围，可能扩大为持续交易控制、触发退回 L1 提现（未受限 Lighter Key）或主/子账户内部划转（Aster） |
| 非秘密但敏感的元数据 | 交易所 UID、`openId`、钱包地址、`account_index`、仓位、API Key 标识、scope、授权审计 | 身份关联与资产隐私泄露；API Key 与只读 Token 均不等同于可公开数据 |

交易权限即使不能外部提现，仍可通过恶意交易、扩大杠杆、手续费消耗、流动性差币对和清算造成损失。禁止把“禁提现”宣传为“资金无风险”。

## 推荐架构

```mermaid
flowchart LR
    Browser[用户浏览器与钱包] --> Connect[连接服务]
    Connect --> Exchange[CEX 授权页或 DEX 协议]
    Connect --> Metadata[连接元数据库 不含明文凭证]
    Connect --> Vault[Credential Vault 密文存储]
    Vault --> KMS[KMS 或 HSM]
    Strategy[仓位管理服务] --> Policy[交易策略与权限校验]
    Policy --> Signer[隔离签名与交易网关]
    Signer --> Vault
    Signer --> Egress[固定出口 IP 池与目的域名白名单]
    Egress --> Trading[交易所交易接口]
    Connect --> Audit[脱敏审计]
    Signer --> Audit
```

连接服务负责授权、账户身份校验和凭证入库；交易服务提交结构化订单意图，不接触原始 Secret 或私钥。签名网关只接受有类型的交易动作，不暴露通用“签任意字节”接口，且在网关层强制禁止非授权资金划转与提现动作。授权与签名服务使用不同工作负载身份、网络策略和访问权限。[S2]、[S3]

### 存储选型

| 方案 | 适用条件 | 注意事项 |
| --- | --- | --- |
| 托管 Secrets Manager | 用户数量较少或中等、优先减少运维 | 评估每用户多版本、调用量、费用和吞吐；不代表支持自动轮换所有交易所凭证 |
| 数据库密文加 KMS 信封加密 | 多租户、大量用户凭证、需要检索连接元数据 | 业务端负责 AEAD、密钥版本、租户绑定、轮换、恢复与审计 |
| HSM 或隔离远程签名器 | 平台级不可轻易更换的 RSA 私钥（如 Bitget）或高价值账户 DEX 私钥 | 先验证算法、摘要、填充方案（如 Bitget RSA、Lighter 64 字节无 `v` ECDSA）与延迟兼容性 |

默认建议：**平台级高危密钥（如 Bitget FastAPI `rsaPrivateKey`、Binance 解密私钥）优先托管于 KMS/HSM 非对称密钥或受最高隔离的 Secrets Manager**；用户级凭证初期采用托管 Secrets Manager，规模与成本不合适时切换为数据库 KMS 信封加密。不要自建未经审计的“加密微服务”。

### 信封加密的具体要求

1. 使用 KMS 生成或保护 DEK；使用成熟密码库的 AES-256-GCM 加密凭证载荷，每次加密使用同一 DEK 下唯一的随机 nonce。
2. 数据库只保存 ciphertext、wrapped DEK、nonce、认证标签、算法与版本。KMS KEK 不进入应用配置或数据库。
3. 将 `tenant_id + connection_id + exchange + environment + credential_kind + version` 绑定为 AAD；能使用 KMS encryption context 时同步绑定非敏感标识。AAD 或 context 本身不应包含 Secret。
4. 数据库行权限、服务授权和密码学上下文共同隔离租户；仅把凭证文件放到“用户目录”或不同 Pod 不足以代替访问控制。
5. 解密发生在签名服务的短生命周期内存中。禁用 core dump、限制调试与进程访问、避免交换分区和无控制的内存快照；托管语言不应承诺可靠的立即内存清零。
6. 备份仍只包含密文，恢复时重新验证租户绑定；恢复演练必须覆盖 KMS 不可用、密钥误禁用和凭证已被撤销的情况。[S2]、[S3]

KMS KEK 轮换、DEK 重包裹或重新加密，不等于交易所 token、API Secret、Passphrase 或 DEX 代理私钥轮换。二者须独立设计。[S2]、[S4]

## CEX OAuth 与 Fast API 生命周期

### 发起授权

- 仅允许后端配置的交易所域名和已注册 callback，精确匹配 redirect URI（特别注意 Bybit 指南存在不匹配时回退至首条 callback 的行为），不接受客户端提交的任意 token endpoint。[B7]
- 后端生成高熵一次性 `state`（Bitget 对应 `serialNo`），绑定当前登录会话、租户、交易所、环境和短有效期（如 Bitget 建议 10 分钟，并注意 Bitget `timestamp` ±5 分钟窗口）；采用支持的 PKCE S256。授权事务一次性消费。[S1]、[BG1]
- 不将 `client_secret`、RSA 签名/解密私钥、`code_verifier`、token 或回调密文放入浏览器持久存储、URL、分析 SDK、客服截图或前端错误报告。
- 严禁复用官方本地/AI 客户端身份充当自有 SaaS 商用身份：不得借用 Bybit `client_id=ai-agent`、Bitget Agent Hub 或 Gate MCP（`gate-mcp` 明确禁止复用 token 至其他资源）。[B6]、[BG5]、[G5]

### 回调与账户绑定

1. 检查登录会话、`state`/`serialNo`、PKCE、时间戳窗、错误返回和事务期限；用原子 compare-and-set 消费事务，防止重放与并发回调。
2. 适配器保留各家协议差异，不强行统一：Bybit 商户 OAuth 使用 `client_secret` 换 token 再取 Key；Binance Fast API 用 Bearer token 创建并 RSA 解密返回；OKX 区分 1h/3d Bearer 模式与 Fast API；Bitget 为异步 POST 密文回调 + 前端回跳双阶段，必须以**服务端密文回调校验成功并落库**为准，不轻信前端回跳 `state=SUCCESS`。[B7]、[N4]、[O1]、[BG1]
3. 对返回加密 API Key/Passphrase/Secret 的平台（Binance、Bitget），必须在隔离服务中按交易所书面确认的精确 RSA Padding 解密并直接入 Vault，绝不经过前端或普通日志。[N4]、[BG1]
4. 获取交易所外部账户标识（UID、`openId`、UTA vs Classic 模式如 Bitget `40084`）并核对 IP 白名单、产品权限与只读/交易状态；初次验证不下真实订单。[BG4]
5. 成功后清理 code 与临时材料；拒绝、失败或验证不匹配时不保存半成品连接。

### 刷新与撤销

- 根据真实响应的过期字段调度刷新，预留时钟偏差和抖动（特别关注 **OKX Bearer 模式仅 1h access / 3d refresh，且刷新立即作废旧 access token**，高可用刷新锁缺一不可）。[O1]
- 并非所有 CEX 快捷连接都有 `refresh_token`（如 Bitget FastAPI 与多数 Fast API 派生 Key 场景），状态机必须按凭证类型分层管理。
- 每条连接使用分布式锁和凭证版本 CAS，防止并发刷新覆盖新 refresh token；不确定刷新请求是否成功时，不盲目重放旧 refresh token。
- 用户点击断开后，先冻结连接和待执行任务，再按已确认的厂商方式撤销 token 或删除 API Key，最后清理本地密文与缓存。
- **删除 refresh token 不会自动证明派生的 API Key 已失效；撤销 OAuth 与撤销 Fast API Key 可能是两套动作。** 撤权失败进入 `revocation_pending` 并提示用户在交易所管理页撤销，不得显示“已完全撤销”。
- 解除授权不保证已有挂单取消或已有仓位平仓；在用户选择下先处理挂单，再撤权。

建议连接状态：

`pending_authorization → validating → active → refreshing / degraded → reauthorization_required → revocation_pending → revoked`

`degraded` 不允许自动降级为绕过权限的旧手工 API Key；备用凭证也必须有独立授权和审计。

## 交易权限与资金风险限制

默认策略：只读模式先上线（如 Lighter 优先使用 `ro:` 只读 Token）；用户另外授权后才开启交易。

| 控制 | 实施位置 | 是否能阻挡凭证被盗后绕开本服务 |
| --- | --- | --- |
| 禁提现、禁外部转账和无关管理 | 交易所/协议原生权限 | 有原生权限隔离时可以（注意未受限 Lighter Key 可退回原 L1、Aster 交易 Agent 可主/子划转） |
| 固定出口 IP 白名单 | 交易所/协议 + 出口网关 | 可限制外部滥用（Bitget 更新白名单自动同步；Lighter ≤16 单 IP；Aster 支持 CIDR），但不能阻止受信出口被控制 |
| 协议级市场白名单与到期 | Lighter `setApiKeyRestrictions` / Aster `expired` | 可在协议层把影响面收敛到特定市场与时限，且持有 API 私钥者无法放宽 |
| 独立子账户与有限资金 | 账户结构 | 可限制资金风险边界；主账户授权和内部调拨权限须另审 |
| 只减仓、杠杆/名义本金上限、币对白名单 | 我方交易网关 | 仅在攻击者不能绕过网关时有效，不可宣称为交易所原生限制 |
| 每租户凭证、出口 IP 分片与熔断 | 我方服务 | 限制单租户故障与跨租户 IP 限流连坐（尤其防范 Aster IP 级 418 封禁） |

不申请 Withdraw、外部转账、子账户资金调拨或借贷权限来实现普通仓位管理。

## DEX 代理密钥特殊控制（Hyperliquid / Lighter / Aster）

三家 DEX 均坚持**用户主钱包私钥与助记词永不进入我方服务器**；后台 7×24 运行所需代理私钥均由隔离签名器生成与托管，并按交易所差异实施专门控制：

### 1. Hyperliquid 特殊控制

- 用户、环境、策略或签名进程使用独立 agent；优先选择 named agent，避免覆盖用户既有 unnamed agent；界面明确告知主账户 agent 可能覆盖其子账户。[H1]、[H2]
- nonce 按 **signer 地址**维护原子分配器；共用 agent 的子账户共享 nonce 空间。[H1]
- 区分交易级 `expiresAfter` 与 agent 授权有效期；已撤销、过期或被 pruning 的 agent 地址**严禁复用**，防止 nonce 清理后的旧签名重放。[H1]、[H2]
- agent 撤销与 Builder fee approval 分开处理。[H5]

### 2. Lighter 特殊控制

- **全面使用 secp256k1 ECDSA（`key_type: 1`）**，不新建即将废弃的 ECgFp5 Schnorr Key（仅 Robinhood Chain 例外）。[L1]、[L3]
- **强制探测空闲槽位（4–254）**，绝不覆写 `0–3` 或用户其他应用的槽位；多子账户须逐个 `account_index` 独立注册。[L1]、[L2]
- **强制配合 L1 签名的 `setApiKeyRestrictions`**：在注册前预配或在注册后立即下发出口 IP 白名单（≤16 单 IP）、有效期（≤180d）及按业务评估的市场白名单（≤16 市场，启用后在协议层彻底阻断 Secure Withdrawal 与转账，返回 `71003`）。轮换公钥时旧限制不会继承，必须同步为新公钥重新配置。[L1]
- **吃单与挂单/撤单拆分不同 API Key 槽位**，避免 speed bump 队头阻塞；拒绝交易未消耗 nonce 时按 `nextNonce` 与 `GET /api/v1/tx` 对账后再重签。[L4]
- **只读 Token（`ro:`）持久化缓存并按敏感只读凭证保护**（可读取 `allowed_ips` 且不受后续 IP/原 Key 到期限制）；严禁按请求重建耗尽 10,000 weight 限额。[L1]
- **利用无 L1 签名自吊销构建强 Kill Switch**：应急或断开时，隔离签名器直接向对应 slot 提交 `0x02` + 32 零字节作废旧公钥（立即报 `21108`），再销毁本地 Vault 密文。[L3]

### 3. Aster 特殊控制

- **强制 `canWithdraw=false` 且绑定固定出口 `ipWhitelist`（CIDR）与 `expired`**；即使禁提现，交易网关仍须显式禁止未经用户确认的 `subAccountTransfer` 内部划转。[A2]
- **硬隔离两套 EIP-712 签名域**：前端主钱包授权强制使用 `domain.chainId = signatureChainId`（EVM `56` / Solana Ed25519 `101`，nonce 窗口 ≤10 秒）；后端隔离签名器交易强制使用 `domain.chainId = 1666`。[A2]、[A5]
- **微秒单调 Nonce 与超时保护**：按 Agent 地址维护单调递增微秒 nonce（保留 100-nonce 滑动窗口），关键下单启用 `nonceWindow`（1–60000ms）防陈旧单成交，撤单按需评估 `guardedCancelOrder`。[A2]、[A3]
- **多租户出口 IP 分片防 HTTP 418 封禁**：因 Aster API 限流按 IP 计费，必须按出口 IP 池分片分配租户（对应不同 CIDR 白名单）、优先使用 WebSocket User Stream，并在网关层实现 429 自动退避与单租户熔断。[A2]

## 运维、审计与事件响应

审计仅记录：连接标识、授权操作者、exchange UID/`account_index` 的受控标识、权限变化、凭证版本、KMS 操作、签名动作类型、订单 ID、撤权结果和时间。不要记录完整钱包签名载荷中的敏感业务信息，更不要记录 token、Secret、Passphrase、私钥、code、`code_verifier`、`serialNo` 或只读 Token。

对日志、APM、异常追踪、消息队列和数据库慢查询统一脱敏。凭证不得进入 CI 输出、镜像层、shell 历史、聊天机器人或公开 issue。生产调试需要按租户、限时、双人批准和审计。[S3]

凭证疑似泄露时按顺序执行：

1. 全局或单连接 kill switch 停止策略、签名与队列消费。
2. 立即执行平台侧可执行撤权（如 Lighter 提交 `0x02+32*0x00` 自吊销、CEX 调用获批撤权接口或冻结出口），并第一时间通知用户在交易所安全入口撤销 API Key/Agent，必要时联系交易所 BD。
3. 对账挂单、成交和资金变化；按用户预先选择处理挂单与仓位，不擅自平仓。
4. 区分轮换平台 `client_secret`、平台 RSA 解密/签名私钥（注意 Bitget 公钥变更需走支持工单）、用户 token、用户 API Key/Passphrase、DEX 代理私钥与 KMS 密钥。
5. 通知受影响用户，保留脱敏取证材料，修复后要求重新授权。

生产验收至少覆盖：跨租户解密失败、callback/`serialNo` 重放、`state` 不匹配、refresh 并发、权限缩减、上游撤权、Lighter 限制负向测试与自吊销、Aster 内部划转与 418 熔断、Hyperliquid agent pruning、重启后 nonce 连续性、日志泄密扫描与备份恢复。

[B6]: ../references/official-sources.md#b6
[B7]: ../references/official-sources.md#b7
[N4]: ../references/official-sources.md#n4
[O1]: ../references/official-sources.md#o1
[O5]: ../references/official-sources.md#o5
[BG1]: ../references/official-sources.md#bg1
[BG4]: ../references/official-sources.md#bg4
[BG5]: ../references/official-sources.md#bg5
[G5]: ../references/official-sources.md#g5
[H1]: ../references/official-sources.md#h1
[H2]: ../references/official-sources.md#h2
[H5]: ../references/official-sources.md#h5
[H6]: ../references/official-sources.md#h6
[L1]: ../references/official-sources.md#l1
[L2]: ../references/official-sources.md#l2
[L3]: ../references/official-sources.md#l3
[L4]: ../references/official-sources.md#l4
[A2]: ../references/official-sources.md#a2
[A3]: ../references/official-sources.md#a3
[A5]: ../references/official-sources.md#a5
[S1]: ../references/official-sources.md#s1
[S2]: ../references/official-sources.md#s2
[S3]: ../references/official-sources.md#s3
[S4]: ../references/official-sources.md#s4
