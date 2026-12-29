# 去中心化交易所（DEX）免 Key 代理授权开发可行性评估报告

> **适用对象**：产品经理、业务主管、研发与安全团队  
> **覆盖范围**：**Hyperliquid**、**Lighter（zkLighter）**、**Aster（V3）**  
> **核查基准日**：2026 年 12 月 28 日（Asia/Shanghai；来源索引见 [官方来源索引](../../references/official-sources.md)）  
> **关联文档**：[五家 CEX OAuth 接入前置条件总览](README.md) · [Hyperliquid 技术专项](../exchanges/hyperliquid.md) · [Lighter 技术专项](../exchanges/lighter.md) · [Aster 技术专项](../exchanges/aster.md) · [安全架构方案](../security-architecture.md)

---

## 一、给产品与主管的一句话总结论

**3 家 DEX（Hyperliquid、Lighter、Aster）全部具备高开发可行性，且最大的项目级优势是“零商务审批门禁（Permissionless）”**——不需要像 CEX 那样等待企业 KYB、Broker 审核或安全审计排队，**研发拿到排期即可直接在官方测试网跑通闭环**。

同时，产品、主管与研发需先对齐一个核心机制前提：
- **主钱包零托管，但后台运行仍需托管“代理私钥”**：三家 DEX 都不采用传统 OAuth，而是由**用户主钱包（EVM / Solana）链下签名授权一个专用代理密钥（Agent Wallet / API Key）**，用户免去手工创建和复制 API Key；主钱包私钥永不离开用户端。但只要产品需要 **7×24 后台自动管理仓位**，我方服务端就必须通过**隔离签名服务 + KMS/Vault（密钥安全托管系统）**保管代理私钥，因此仍须落实严格的风控与撤权治理，切勿对外宣传“完全零密钥风险”。[H1]、[L2]、[A2]
- **推荐开发落地顺序**：**Hyperliquid（第 1 优先，最稳妥） → Lighter（第 2 优先，权限粒度最细） → Aster（第 3 优先，接入最顺但多租户限流与风控防呆最重）**。

---

## 二、三家 DEX 开发可行性横向对比

| 评估维度 | **Hyperliquid** | **Lighter（zkLighter）** | **Aster（V3）** |
| --- | --- | --- | --- |
| **开发可行性与推荐顺序** | **极高｜第 1 优先落地** | **高｜第 2 优先落地** | **中高｜第 3 优先落地** |
| **商务准入门槛** | **无 Broker 审批**；公开文档、SDK 与测试网可立即 PoC（上线仍须合规审查地区与服务条款）[H1]、[H2] | **无 Broker 审批**；公开文档、Python/Go/WASM SDK 与测试网（`chain_id=300`）可立即 PoC [L2]、[L3]、[L6] | **无 Broker 审批**；公开 V3 文档与接口可立即 PoC（V1 已于 2026-03-25 停发新 Key；须提前排查受限地区）[A1]、[A4] |
| **用户一键连接体验** | 连接钱包 + **1 次主钱包签名**（`approveAgent`）[H2] | 连接钱包 + **2 次主钱包签名**（`ChangeECDSAPubKey` 注册 Key + `setApiKeyRestrictions` 锁权限）[L1]、[L2] | 连接钱包（支持 **EVM 与 Solana**）+ **1 次主钱包签名**（`POST /fapi/v3/registerAndApproveAgent` 一步完成授权+禁提现+绑 IP）[A2] |
| **协议级权限安全边界** | **天然禁提现、禁转账**（agent 仅能交易）[H6] | **高危差异**：无限制 Key 可发退回原 L1 的 **Secure Withdrawal**；须叠加市场白名单才能在协议层彻底锁死提现与转账（违规报 `71003`）[L1] | 支持强制 `canWithdraw=false` 与 `ipWhitelist`；但**交易权 Agent 仍可调 `subAccountTransfer` 发起主/子账户内部划转** [A2] |
| **有效期与只读支持** | 支持在 `agentName` 附加 `valid_until`，最长 **180 天**；公开读接口可直接用主地址查仓位（无需授权）[H2]、[H3]、[H7] | 限制有效期最长 **180 天**；原生支持超长只读 **`ro:` token**（5 分钟–10 年，创建耗 10,000 weight 须复用）[L1] | 授权参数必填毫秒级 **`expired`** 自动失效；V3 鉴权读仓位须先满足主钱包充值前置条件 [A2]、[A3] |
| **撤权能力与 Kill Switch** | 无公开 `revokeAgent` REST 接口；断开需冻结执行器 + 引导主钱包撤销/替换 [H1] | **最友好**：支持**无须 L1 签名的 API Key 自撤销**（`L2TxAttributes: {"9": 1}`），可由平台直接触发 Kill Switch [L1]、[L3] | 官方网页可删除，Changelog 提及 delete 端点（须在 PoC 实测补齐 REST 撤权契约）[A3]、[A4] |
| **多子账户覆盖** | 单一 agent 可代表主账户及子账户签名（共享 signer nonce 空间）[H1] | **每个子账户须单独注册 API Key**（槽位 4–254，不得覆盖 0–3）[L1]、[L2] | 通过主钱包授权关联，须注意交易权 Agent 具备主/子账户间内部划转能力 [A2] |
| **收费/归因扩展（可选）** | `approveBuilderFee`（须主钱包另签一次，builder 账户 ≥100 USDC，perps ≤0.1%）[H5] | `ApproveIntegrator`（无审批，每用户最多 4 个；非零费率需 Plus/Advanced 档 + L1 签名；主网部分档位强制单单携带归因）[L5] | V3 内置 Builder 查询与费率参数（注意用户开启隐私模式会屏蔽部分 Builder 查询）[A2] |
| **核心研发难点与硬约束** | 按 signer 维护原子 nonce（保留最高 100 个）；**严禁复用旧 agent 地址**（防 pruning 重放）；优先用 named agent [H1]、[H4] | **必须直接用 secp256k1 ECDSA**（Core 与 Robinhood Chain **2027-01-15 统一弃用 Schnorr**）；SDK 版本与自撤销属性支持差异；吃单/撤单双 Key 防 Speed Bump 阻塞 [L1]、[L3]、[L4] | **按 IP 而非按 Key 计费限流（超限触发 HTTP 418 封禁 2 分钟–3 天）**；授权（`chainId=56`）与交易（`1666`）双签名域；未充值报 `-5050` [A2]、[A3]、[A5] |

---

## 三、逐家可行性深度评估与产品 PRD 必拍板项

### 1. Hyperliquid —— 第 1 优先落地（研发风险最低、权限边界最干净）

- **开发可行性评价**：**极高**。协议设计天然把资金划转/提现排除在 agent 权限之外，前端仅需 1 次主钱包签名，官方 Python SDK 与文档稳定度高，且查询仓位与资产直接传用户主地址即可，不需要为了“先看仓位”额外折腾鉴权。[H1]、[H3]、[H6]、[H7]
- **产品与研发必须提前拍板的 4 个细节**：
  1. **固定使用 Named Agent**：文档注明每账号仅有 1 个 unnamed 与最多 3 个 named 配额；务必为我方产品申请固定前缀的 named agent，避免覆盖用户已绑在其他工具上的 unnamed agent。[H2]
  2. **撤权交互设计**：Hyperliquid 没有公开的纯后端 `revokeAgent` REST 端点，断开连接流程必须设计为“平台先冻结策略执行器 → 按用户选择处理挂单 → 引导用户通过主钱包撤销/替换授权 → 核验授权失效 → 销毁本地密文”。（注：2026 年 12 月 `POST /info` 新增的 `userAuthState` 当前文档示例仅返回后量子公钥 `slhPubKey`，并非 EVM agent 列表，agent 有效性核验须在测试网按实际接口验证。）[H1]、[H3]
  3. **严禁复用旧 Agent 地址**：一旦到期或账户余额归零触发 nonce pruning，复用旧地址存在历史签名重放风险；每次重连必须生成全新 agent 密钥对。[H1]
  4. **V1 建议不叠加 Builder Fee 收费**：`approveBuilderFee` 需主钱包单独签名，与交易授权相互独立；首期聚焦“仓位管理免 Key 连接”闭环，降低用户首次授权跳失。[H5]

### 2. Lighter（zkLighter）—— 第 2 优先落地（协议级风控最强，但须紧跟 12 月底最新协议变更）

- **开发可行性评价**：**高**。Lighter 是三家中唯一在协议层同时提供 **市场白名单 + IP 白名单 + 有效期（`setApiKeyRestrictions`）**、**原生超长只读 `ro:` token** 以及 **无需用户主钱包签名的服务端自撤销（Self-Revocation）** 的 DEX，非常契合安全要求高的仓位管理产品。[L1]、[L3]
- **2026 年 12 月底最新核查出的 4 项硬约束（立项必看）**：
  1. **必须直接按 secp256k1 ECDSA（`key_type: 1`）开发，严禁再写旧版 Schnorr**：官方已明确公告 **Lighter Core 与 Robinhood Chain 统一将于 2027 年 1 月 15 日正式弃用 ECgFp5 Schnorr API Key（`key_type: 0`）**；两条网络均已支持 ECDSA，SDK 必须升级至 **`lighter-sdk ≥ 1.3.3`** 或 **`lighter-go ≥ v1.0.17`**，并严格按网络区分 ECDSA 地址派生前缀（Core 主网 `chain_id=304` 用 `LIGHTER_L2_ECDSA_V1`，Robinhood Chain 主网 `chain_id=466324` 用 `LIGHTER_RH_ECDSA_V1`；注意双网测试网均为 `300`，不可仅凭 `chain_id` 判断前缀）。[L1]、[L2]、[L3]
  2. **产品必须拍板“16 个市场白名单 vs Secure Withdrawal”的权衡**：无限制的 Lighter API Key 虽然不能把资金转往陌生地址，但能发起退回用户原 L1 地址的 **Secure Withdrawal**（一旦触发可能打穿保证金引发强平）；而启用市场白名单虽能从协议层彻底封死提现与转账（报 `71003`），但单 Key 最多仅支持 **16 个 `market_ids` + 16 个 `series`** 且禁用全市场 `cancel-all`。[L1] 产品需在 PRD 中定调：对跨多市场用户拆多 Key，还是允许无白名单 Key 并做强风险披露？
  3. **自撤销 SDK 选型坑点**：官方新增的 `API key self-revocation`（`ChangeECDSAPubKey` 设 `PubKey = 0x02 + 32 零字节` 且**签名前**设置 `L2TxAttributes: {"9": 1}`、`L1Sig` 留空）目前在 **`lighter-go v1.0.17` 原生 Go 客户端**中已支持，但 **`lighter-sdk` 1.3.3 Python 客户端与 `lighter-go` v1.0.16 WASM 均未暴露 attribute `9`**（且 `v1.0.17` 已将 `wasm` 包改为 `web-wasm`）。[L1]、[L3] 因此若需要服务端一键自撤销，后端签名器建议直接采用 Go（`lighter-go ≥ v1.0.17`）。
  4. **合约钱包、双 Key 队列与主网归因档位**：
     - Lighter Mainnet 现已支持 Safe 等智能合约钱包通过 **ERC-1271** 签署 `setApiKeyRestrictions`（签名最大 8 KiB，时间戳允许提前至过去 24 小时以便多签收集；Robinhood Chain 暂不支持），但注册 Key 仍需合约链上调用 `changeECDSAPubKey`（65 字节非压缩公钥）。[L1]、[L2]、[L3]
     - 同一 Key 上慢单会因 Speed Bump 阻塞后续撤单，生产环境建议采用**吃单/撤单双 Key 槽位拆分**（且绝不占用保留槽位 `0–3`，Robinhood Chain 另跳过 `157`）。[L1]、[L4]
     - 若后续对接 Lighter 主网 **Integrator-bound account tier** 账户，所有下单/改单（含 reduce-only）必须携带该档位 `IntegratorAccountIndex` 及最低费率，否则报错 `62012`。[L5]

### 3. Aster（V3）—— 第 3 优先落地（连接体验最顺，但多租户工程防呆最重）

- **开发可行性评价**：**中高**。V3 公开接口 `POST /fapi/v3/registerAndApproveAgent` 允许用户用 **EVM 或 Solana 主钱包单次签名**，一步完成 Agent 注册、显式锁定 `canWithdraw=false`、绑定出口 IP 白名单与到期时间，用户连接漏斗在三家 DEX 中最丝滑。[A2] 但它在多租户 SaaS 生产落地中有 4 个必须前置解决的工程与产品硬约束：
  1. **主钱包充值前置门槛（`-5050`）**：自 2026-09-01 起，主钱包至少完成一笔充值后才能调用鉴权 V3 查仓/交易接口（但 `registerAndApproveAgent` 授权本身仍会返回成功）。[A3] 前端连接成功后必须立即探测一次鉴权读接口，遇 `-5050` 明确提示用户先完成充值，避免误判“连接故障”。
  2. **禁提现不等于禁内部划转**：`canWithdraw=false` 仅封锁外部提现，持交易权限的 Agent 仍可调用 `POST /fapi/v3/subAccountTransfer` 在主/子账户及现货/合约账户间划转资金。[A2] 必须由我方服务端策略网关在代码层硬编码白名单接口，禁止签名器签署任何划转请求。
  3. **按 IP 计费限流与 HTTP 418 封禁（多租户最高危）**：官方明文 `The limits on the API are based on the IPs, not the API keys`，超限不退避会直接触发 **HTTP 418 封禁 IP（2 分钟至 3 天递增）**。[A2] 服务端必须做到：**WebSocket User Stream 优先（严禁高频 REST 轮询）+ 出口 IP 池分片（配合空格分隔的 `ipWhitelist` CIDR）+ 租户级限流熔断**。
  4. **双 EIP-712 `chainId` 与地域限制**：授权阶段 EVM 签名域必须用 `chainId=56`（Solana 为 `101`，微秒级 `nonce` 误差 **≤10 秒**），日常交易/查询固定用 **`chainId=1666`**（绝不可混用）。[A2]、[A5] 另须注意受限司法辖区访问仅允许提现，前端须提前做好地域提示与合规隔离。[A4]

---

## 四、给产品与研发的排期建议（CEX + DEX 双轨并行最优解）

将 DEX 与 5 家 CEX 放在同一个项目排期中看，**最省时间的方案是“DEX 先跑通研发闭环 + CEX 同步跑商务审批”**：

| 阶段 | DEX 研发主线（零外部审批阻塞） | CEX 商务与筹备主线（并行推进） | 沉淀可复用的公共底座 |
| --- | --- | --- | --- |
| **第 1–2 周** | 启动 **Hyperliquid 测试网 PoC**（钱包连接 → `approveAgent` → 隔离签名器下单/撤单 → 断开重连闭环） | 同步推进主体/UBO 排查、交付 5 项技术硬参数，向 **Bitget / Bybit / OKX / Binance** 提交申请，向 **Gate** 摸底 | **统一隔离签名服务（KMS 信封加密）** + **多租户策略风控网关** + **连接状态机** |
| **第 3–4 周** | **Hyperliquid 灰度上线**；启动 **Lighter（ECDSA 新标准 + Go 签名器）测试网 PoC** | 跟进 **Bitget / Bybit** 获批并进入联调，领取 **OKX 私有文档**，并行推进 **Binance 安全审计** | 复用同一套风控网关、订单状态机与撤权审计日志；新增 CEX 仅需补 OAuth 换 Key 适配层 |
| **第 5 周+** | 视产品目标客群推进 **Lighter 上线** 与 **Aster V3（IP 池分片 + WS 优先）PoC** | 陆续上线获批的 CEX 一键连接渠道 | 形成“CEX OAuth/Fast API + DEX Agent Wallet”双引擎统一连接中台 |

---

## 五、三家 DEX PoC 放行验收底线（供研发自检）

- [ ] **Hyperliquid**：验证 named agent 授权（不覆盖 unnamed）、主/子账户仓位查询、负向验证无法转账/提现、100-nonce 并发、到期与断连后生成全新 agent 地址（永不复用旧地址）。[H1]、[H2]、[H6]
- [ ] **Lighter**：验证仅用 **ECDSA（`key_type: 1`）** 与对应网络派生前缀（`LIGHTER_L2_ECDSA_V1` / `LIGHTER_RH_ECDSA_V1`）、空闲槽位自动探测（避开 `0–3` 与 RH `157`）、预配置 `setApiKeyRestrictions` 后验证 `71002`/`71003`/`71006` 拦截、吃单/撤单双 Key 并发，以及带 `L2TxAttributes: {"9": 1}` 自吊销后立即报 `21108`。[L1]、[L2]、[L3]、[L4]
- [ ] **Aster**：验证 EVM（`56`）/ Solana（`101`）单次签名 `registerAndApproveAgent`、未充值 `-5050` 优雅提示、`canWithdraw=false` 负向提现测试、策略网关拦截 `subAccountTransfer`、日常交易 `chainId=1666` 与 `nonceWindow` 超时拒绝（`-4227`），以及多租户 IP 限流压测不触发 HTTP 418。[A2]、[A3]、[A5]

[H1]: ../../references/official-sources.md#h1
[H2]: ../../references/official-sources.md#h2
[H3]: ../../references/official-sources.md#h3
[H4]: ../../references/official-sources.md#h4
[H5]: ../../references/official-sources.md#h5
[H6]: ../../references/official-sources.md#h6
[H7]: ../../references/official-sources.md#h7
[L1]: ../../references/official-sources.md#l1
[L2]: ../../references/official-sources.md#l2
[L3]: ../../references/official-sources.md#l3
[L4]: ../../references/official-sources.md#l4
[L5]: ../../references/official-sources.md#l5
[L6]: ../../references/official-sources.md#l6
[A1]: ../../references/official-sources.md#a1
[A2]: ../../references/official-sources.md#a2
[A3]: ../../references/official-sources.md#a3
[A4]: ../../references/official-sources.md#a4
[A5]: ../../references/official-sources.md#a5
