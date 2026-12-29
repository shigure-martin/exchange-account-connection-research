# Hyperliquid 代理钱包授权专项

核查日期：2026 年 12 月 28 日（初核 2026-12-08，2026-12-28 复核核心协议与 Python SDK 无变更，补充核实 Info endpoint 新增 `userAuthState` 语义）。来源编号对应 [官方来源索引](../../references/official-sources.md)。

## 适用于本项目的结论

使用官方 **API wallet / agent wallet** 授权机制，而非 OAuth。用户连接自己的主钱包并批准我方专用 agent；我方只持有 agent 私钥，不索取主钱包私钥或助记词。[H1]、[H2]、[H6]

官方 SDK 示例明确 agent 可以交易，但没有转账或提现权限。这个边界不能消除恶意交易、杠杆变化、手续费与清算风险，也不能泛化为每一种账户管理动作都允许 agent 代签。[H6]

## 用户连接与后台运行

```mermaid
sequenceDiagram
    participant Wallet as 用户主钱包
    participant App as 我方连接服务
    participant Signer as 隔离签名服务
    participant HL as Hyperliquid
    App->>Signer: 为该用户及环境创建新 agent
    Signer-->>App: 仅返回 agent 公共地址
    App->>Wallet: 展示账户与 agent 并请求授权签名
    Wallet-->>App: 主钱包签署 approveAgent
    App->>HL: 提交主钱包签署的授权
    App->>HL: 查询真实账户状态并验证授权
    App->>Signer: 提交经过策略检查的订单意图
    Signer->>HL: 使用 agent 签名发送交易
```

“连接钱包”与“批准 agent”必须是两个可理解的步骤。只获取地址或签登录消息，不代表可后台交易。登录身份可额外用带 nonce 和域名绑定的消息证明，不能把交易授权签名当作随意复用的登录凭证。

两种产品模式应明确区分：

| 模式 | 私钥位置 | 取舍 |
| --- | --- | --- |
| 后台托管 agent | 隔离签名服务与加密凭证库 | 可持续自动管理仓位；平台承担高风险交易私钥管理义务 |
| 用户设备侧 agent | 用户设备或专用本地客户端 | 减少服务端私钥暴露，但离线、换机、浏览器关闭和恢复需要单独设计 |

本项目若要求 24 小时后台运行，优先设计托管 agent，但对主钱包坚持非托管。不要笼统宣传为“完全没有托管或凭证风险”。

## 授权 schema 与账户范围

官方 `/exchange` 的 `approveAgent` action 包含：[H2]

- `hyperliquidChain`：Mainnet 或 Testnet。
- `signatureChainId`：用于签名的链 ID，不能与 Hyperliquid 主网/测试网标识混淆。
- `agentAddress`：新 agent 地址。
- `agentName`：可选名称；当前文档写明一个 unnamed 和最多三个 named，另有每子账户额外 named 配额。
- 可在名称后附加 `valid_until {timestamp}` 指定自定义到期，当前文档给出的最长上限为未来 180 天；精确单位与格式仍须按 SDK 和测试核对，不能与交易 `expiresAfter` 混用。
- nonce 与主钱包签名。

配额与期限属于当前文档状态，不应未经复核固化到长期产品合同。优先使用 named agent，并检查已有授权，避免覆盖用户其他工具的 unnamed agent。

官方文档说主账户可批准 API wallets 代表主账户或其子账户签名；同一个 agent 用于多个子账户会共享 signer nonce 空间。不能根据我方数据库的 `subaccount_id` 就认为协议授权只局限于该子账户。[H1]

查询资产、订单和仓位时传**实际主账户或子账户地址**，不传 agent 地址。错误地查询 agent 地址可能得到空数据，而不是授权失败。[H1]、[H3]、[H7]

## 撤销、到期与重放

官方列出 agent 与 nonce 状态可能被清理的情况：同名或 unnamed 替换、到期、注册账户不再有资金。旧 nonce 集被清理后，复用旧 agent 地址可能让已签操作再次可重放，因此官方强烈建议不要复用 agent 地址。[H1]

产品断开流程：先冻结执行器与签名 → 按用户选择处理挂单 → 用户通过官方管理界面或经确认支持的主钱包签名方式撤销/替换授权 → 核对撤权结果 → 删除我方密文。不要凭空设计一个未公开的 `revokeAgent` REST endpoint。（另注：2026-12-28 复核见 `POST /info` 新增 `{"type": "userAuthState", "user": "0x..."}`，但其当前文档响应仅返回后量子签名公钥 `slhPubKey` 而非 EVM agent 列表，agent 授权与撤权状态仍须通过实测核对。）[H1]、[H3]

仅删除本地私钥不等于 Hyperliquid 上的 agent 授权已撤销；仅撤销 agent 也不保证现有挂单和仓位自动消失。

nonce 按 signer 地址维护原子分配器，不能只按业务账户分配。官方保存每地址最高的 100 个 nonce，并要求位于当前链时间附近的窗口。使用官方 SDK 和持久化/原子计数来处理并发与重启，不以一串未经协调的本地时间戳代替完整方案。[H1]、[H4]

部分交易动作支持 `expiresAfter`，它是这次动作的截止时间，不是 agent 的授权有效期；因过期失效的动作还可能消耗更高的地址限流额度。[H2]

## Builder codes 是可选的额外授权

`approveBuilderFee` 由用户**主钱包**签署，不由 agent 签署。用户批准的是某 builder 的最高费用，不是交易代理身份；订单可另带 builder 参数收取相应费用。[H5]

当前官方条件与限制包括：

- builder 的 perps account value 至少 100 USDC，且使用 standard account abstraction 模式。
- builder fee 最高为 perps 0.1%、spot 1%；实际应用范围是 quote/collateral 资产收费，现货买入侧不适用。
- 每用户最多 10 个活跃 builder approvals；这些是当前文档值，生产前复核。
- `approveAgent` 与 `approveBuilderFee` 独立，同意其中一个不代表同意另一个。

初版建议先不收费或不引入 Builder codes，降低用户首次授权复杂度。若启用，展示费率、单笔费用、上限和撤回入口，不把费用授权隐含在连接按钮中。

## 准入及验证重点

公开 API 与 SDK 允许技术验证，不需要从普通 CEX Broker 团队取得 OAuth client ID；但地域可用性、服务条款、隐私和代客交易合规仍需审查，不能表述为“任何地区都无需审核”。

测试网至少验证：钱包切换、拒签、主/子账户关联、下单撤单、禁转账/提现、权限到期、替换/撤销、nonce 并发、pruning 后不复用地址，以及备份恢复后不会复活旧 agent。[H1]、[H2]、[H6]

工程细节见 [安全架构](../security-architecture.md)，生产放行条件见 [准入与验证](../admission-and-validation.md)。

[H1]: ../../references/official-sources.md#h1
[H2]: ../../references/official-sources.md#h2
[H3]: ../../references/official-sources.md#h3
[H4]: ../../references/official-sources.md#h4
[H5]: ../../references/official-sources.md#h5
[H6]: ../../references/official-sources.md#h6
[H7]: ../../references/official-sources.md#h7
