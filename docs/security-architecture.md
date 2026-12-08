# 授权凭证安全存储与管理方案

核查日期：2026 年 12 月 8 日。本文是面向仓位管理服务的设计建议，不代表交易所已经提供相应控制。机制依据见 [来源索引](../references/official-sources.md)。

## 安全目标与边界

用户不再复制 API Key 和 Secret，并不意味着服务端不再持有交易权。Bybit 的正式 OpenAPI OAuth 返回用户 API Key/Secret，AI OAuth 也会取得子账户 HMAC 凭证；Binance Fast API 返回 API Key 和 Secret；Hyperliquid 需要保管可代签交易的 agent 私钥。[B7]、[B5]、[B6]、[N4]、[H6]

必须分开保护三类资产：

| 资产 | 示例 | 泄露后影响 |
| --- | --- | --- |
| 平台级授权凭证 | 经批准发放的 OAuth client secret、Fast API 响应解密私钥 | 影响多个用户或授权流程，具体取决于应用权限 |
| 用户级授权凭证 | access token、refresh token、API Secret、agent 私钥 | 接管对应授权范围，可能扩大为持续交易控制 |
| 非秘密但敏感的元数据 | 交易所 UID、钱包地址、仓位、API Key 标识、scope、授权审计 | 身份关联与资产隐私泄露；API Key 不等同于可公开数据 |

交易权限即使不能提现，仍可通过恶意交易、扩大杠杆、手续费消耗、流动性差币对和清算造成损失。禁止把“禁提现”宣传为“资金无风险”。

## 推荐架构

```mermaid
flowchart LR
    Browser[用户浏览器与钱包] --> Connect[连接服务]
    Connect --> Exchange[交易所授权页或 Hyperliquid]
    Connect --> Metadata[连接元数据库 不含明文凭证]
    Connect --> Vault[Credential Vault 密文存储]
    Vault --> KMS[KMS 或 HSM]
    Strategy[仓位管理服务] --> Policy[交易策略与权限校验]
    Policy --> Signer[隔离签名与交易网关]
    Signer --> Vault
    Signer --> Egress[固定出口 IP 与目的域名白名单]
    Egress --> Trading[交易所交易接口]
    Connect --> Audit[脱敏审计]
    Signer --> Audit
```

连接服务负责授权、账户身份校验和凭证入库；交易服务提交结构化订单意图，不接触原始 Secret。签名网关只接受有类型的交易动作，不暴露通用“签任意字节”接口。授权与签名服务使用不同工作负载身份、网络策略和访问权限。[S2]、[S3]

### 存储选型

| 方案 | 适用条件 | 注意事项 |
| --- | --- | --- |
| 托管 Secrets Manager | 用户数量较少或中等、优先减少运维 | 评估每用户多版本、调用量、费用和吞吐；不代表支持自动轮换所有交易所凭证 |
| 数据库密文加 KMS 信封加密 | 多租户、大量用户凭证、需要检索连接元数据 | 业务端负责 AEAD、密钥版本、租户绑定、轮换、恢复与审计 |
| HSM 或隔离远程签名器 | 高价值账户、需要私钥不导出与严格签名策略 | 先验证算法、摘要、签名编码、延迟和 SDK 兼容性；不是所有 KMS 都支持所需 secp256k1 或 RSA 细节 |

默认建议：先采用托管 Secrets Manager；规模与成本不合适时采用数据库信封加密。不要自建未经审计的“加密微服务”。

### 信封加密的具体要求

1. 使用 KMS 生成或保护 DEK；使用成熟密码库的 AES-256-GCM 加密凭证载荷，每次加密使用同一 DEK 下唯一的随机 nonce。
2. 数据库只保存 ciphertext、wrapped DEK、nonce、认证标签、算法与版本。KMS KEK 不进入应用配置或数据库。
3. 将 `tenant_id + connection_id + exchange + environment + credential_kind + version` 绑定为 AAD；能使用 KMS encryption context 时同步绑定非敏感标识。AAD 或 context 本身不应包含 Secret。
4. 数据库行权限、服务授权和密码学上下文共同隔离租户；仅把凭证文件放到“用户目录”或不同 Pod 不足以代替访问控制。
5. 解密发生在签名服务的短生命周期内存中。禁用 core dump、限制调试与进程访问、避免交换分区和无控制的内存快照；托管语言不应承诺可靠的立即内存清零。
6. 备份仍只包含密文，恢复时重新验证租户绑定；恢复演练必须覆盖 KMS 不可用、密钥误禁用和凭证已被撤销的情况。[S2]、[S3]

KMS KEK 轮换、DEK 重包裹或重新加密，不等于交易所 token、API Secret 或 agent 私钥轮换。二者须独立设计。[S2]、[S4]

## OAuth 与快捷连接生命周期

### 发起授权

- 仅允许后端配置的交易所域名和已注册 callback，精确匹配 redirect URI，不接受客户端提交的任意 token endpoint。
- 后端生成高熵一次性 `state`，绑定当前登录会话、租户、交易所、环境和短有效期；采用支持的 PKCE S256。授权事务一次性消费。[S1]
- 不将 client secret、code verifier、token 放入浏览器持久存储、URL、分析 SDK、客服截图或前端错误报告。浏览器只拿授权 URL 和事务标识。
- 原生应用、SPA、机密 Web 客户端并非同一种客户端；以各交易所批准的客户端类型为准。不得直接复用 Bybit 官方 AI 工具的 `client_id=ai-agent` 作为自有 SaaS 的获批身份。

### 回调与账户绑定

1. 检查登录会话、state、PKCE、错误返回和事务期限；用原子 compare-and-set 消费事务，防止重放与并发回调。
2. 后端兑换 token；OAuth 适配器保留交易所差异，不能强制所有厂商使用相同参数。Bybit 商户 OpenAPI OAuth 使用 client secret，AI 客户端使用 PKCE，两者均不能与 Binance Web 文档机械互换。[B7]、[B6]、[N2]
3. 获取交易所账户标识与授权范围，检查“当前产品用户”绑定的 UID 或钱包地址；重复绑定、主子账户切换、账户替换须显式确认。
4. 如返回加密 API Key，先在隔离服务按正式协议解密并直接入 Vault；绝不经过前端。RSA 加密方案、填充模式和密钥格式必须向 Binance 确认，不用文档示例推导生产参数。[N4]
5. 查询实际权限并核对 IP 白名单、产品账户类型、测试网或主网；只读连接与交易连接分开建模。初次验证不下真实订单。
6. 成功后清理 code 与临时材料；拒绝、失败或验证不匹配时不保存半成品连接。

### 刷新与撤销

- 根据真实响应的过期字段调度刷新，预留小幅时钟偏差和随机抖动。官方示例中的 fallback 秒数不是生产 SLA。
- 每条连接使用分布式锁和凭证版本 CAS，防止并发刷新覆盖新 refresh token；若返回新 refresh token，密文与版本原子更新。
- 不确定刷新请求是否成功时，遵守厂商重用策略，不盲目重放旧 refresh token。
- 用户点击断开后，先冻结连接和待执行任务，再按已确认的厂商方式撤销 token、删除 API Key 或撤销 agent，最后清理本地密文与缓存。
- **删除 refresh token 不会自动证明 API Key 已失效；撤销 token 与撤销派生 API Key 可能是两套动作。** 必须以厂商书面说明和验证结果为准。
- 撤权失败进入 `revocation_pending` 并提示用户在交易所管理页撤销，不得显示“已完全撤销”。
- 解除授权不保证已有挂单取消，也不保证已经建立的仓位平仓；在用户选择下先处理挂单，再撤权。已被交易所接收的操作可能不可逆。

建议连接状态：

`pending_authorization → validating → active → refreshing / degraded → reauthorization_required → revocation_pending → revoked`

`degraded` 不允许自动降级为绕过权限的旧 API Key；备用凭证也必须有独立授权和审计。

## 交易权限与资金风险限制

默认策略：只读模式先上线；用户另外授权后才开启交易。合约仓位管理通常需要读仓位、读挂单、下单、撤单、调整仓位相关能力，具体字段由交易所映射。

| 控制 | 实施位置 | 是否能阻挡凭证被盗后绕开本服务 |
| --- | --- | --- |
| 禁提现、禁转账和无关账户管理 | 交易所实际权限 | 有相应厂商权限隔离时可以 |
| 固定 IP 白名单 | 交易所加网络出口 | 可限制外部滥用，但不能阻止受信出口被控制 |
| 独立子账户与有限资金 | 账户结构 | 可限制资金风险边界；主账户授权和调拨权限须另审 |
| 只减仓、杠杆与名义本金上限、币对白名单 | 我方交易网关 | 仅在攻击者不能绕过网关时有效，不可宣称为交易所原生限制 |
| 每租户凭证、熔断与速率限制 | 我方服务 | 限制服务路径内的影响，不替代交易所侧权限 |

不申请 Withdraw、内部划转、子账户资金调拨或借贷权限来实现普通仓位管理。若产品确实依赖它们，须单独列为高风险功能、单独授权与审批。

## Hyperliquid 特殊控制

- 用户主钱包和助记词永不进入我方服务器。浏览器钱包签署主账户授权；agent 私钥由隔离签名器生成与托管，或采用独立的端侧模式。
- 用户、环境、策略或签名进程使用独立 agent；尽可能选择 named agent，避免覆盖用户既有 unnamed agent。主账户对子账户的授权范围要在界面说明，不能假定 agent 天然只作用于一个子账户。[H1]、[H2]
- nonce 按 **signer 地址** 而非业务账户地址维护原子分配器；共用 agent 的子账户会共享 nonce 空间。[H1]
- 使用支持的 `expiresAfter` 限制交易意图存活期，但它不是 agent 授权过期时间。过期请求的限流成本也须考虑。[H2]
- 已撤销、过期或被 pruning 的 agent 地址不复用；重新连接生成新地址，避免 nonce 状态清理后的旧签名重放风险。[H1]
- agent 撤销与 Builder fee approval 分开处理；Builder approval 的撤销不会自动撤销交易 agent，反之亦然。[H5]
- 授权失效后应冻结签名任务；恢复旧数据库备份不应使旧私钥重新进入活动集合。

## 运维、审计与事件响应

审计仅记录：连接标识、授权操作者、exchange UID 的受控标识、权限变化、凭证版本、KMS 操作、签名动作类型、订单 ID、撤权结果和时间。不要记录完整钱包签名载荷中的敏感业务信息，更不要记录 token、Secret、私钥、code 或 code verifier。

对日志、APM、异常追踪、消息队列和数据库慢查询统一脱敏。凭证不得进入 CI 输出、镜像层、shell 历史、聊天机器人或公开 issue。生产调试需要按租户、限时、双人批准和审计。[S3]

凭证疑似泄露时按顺序执行：

1. 全局或单连接 kill switch 停止策略、签名与队列消费。
2. 使用交易所安全入口撤销 API Key、agent 和相关授权；必要时停用出口并联系交易所。
3. 对账挂单、成交和资金变化；按用户预先选择处理挂单与仓位，不擅自平仓。
4. 区分轮换平台 client secret、响应解密私钥、用户 token、用户 API Key 与 KMS 密钥。
5. 通知受影响用户，保留脱敏取证材料，修复后要求重新授权。

生产验收至少覆盖：跨租户解密失败、callback 重放、state 不匹配、refresh 并发、权限缩减、上游撤权、agent pruning、重启后 nonce 连续性、日志泄密扫描与备份恢复。

[B5]: ../references/official-sources.md#b5
[B6]: ../references/official-sources.md#b6
[B7]: ../references/official-sources.md#b7
[N2]: ../references/official-sources.md#n2
[N4]: ../references/official-sources.md#n4
[H1]: ../references/official-sources.md#h1
[H2]: ../references/official-sources.md#h2
[H5]: ../references/official-sources.md#h5
[H6]: ../references/official-sources.md#h6
[S1]: ../references/official-sources.md#s1
[S2]: ../references/official-sources.md#s2
[S3]: ../references/official-sources.md#s3
[S4]: ../references/official-sources.md#s4
