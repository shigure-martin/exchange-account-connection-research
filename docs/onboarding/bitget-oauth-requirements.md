# Bitget OAuth Broker FastAPI 接入前置条件调研与商务评估报告

> **适用对象**：运营 / 商务合作（BD）团队（附技术前置核对项）  
> **核查日期**：2026 年 12 月 28 日（2026-12-28 复核官方 FastAPI/Broker 文档无破坏性变更，并补录 2026-12-21 API Key IP 上限扩容动态；来源索引见 [官方来源索引](../../references/official-sources.md)）  
> **适用范围**：基于 Bitget 公开官方资料整理，用于商务准入前置评估与申请材料筹备，不代表已获 Bitget 批准或构成官方审批承诺。

---

## 一、商务评估速览

| 评估维度 | 结论摘要 |
| --- | --- |
| **目标申请路径** | **Bitget Broker Program — OAuth Broker（FastAPI）** + **API Broker（`X-CHANNEL-API-CODE`）** [BG1]、[BG2]、[BG3]、[BG4] |
| **不要误选的路径** | 不要误选 ND Broker（托管子账户体系，不覆盖用户原有主账户）；不要用面向个人 AI 助手的 **Agent Hub**（隔离的 Agentic 子账户，且每单需人工确认）[BG5] |
| **公开透明度与准入体感** | **最高（工程与运营自助度极佳）**。Bitget 不仅完整公开了 FastAPI 三步技术规范，还于 2026-10-30 推出 **OAuth Broker Fast API 后台自助管理**，且支持 IP 白名单修改后自动同步至所有已创建用户 Key [BG1]、[BG2] |
| **官方申请入口与联络** | 申请主页：[Bitget Broker Program](https://www.bitget.com/broker) · 商务邮箱：`broker@bitget.com` · Telegram：`@Bitget_Broker_Ops` · 代理/经纪商后台：`https://newaffiliates.bitget.com/login` [BG3]、[BG4] |
| **核心卡点预警** | 1. **平台 RSA 2048-bit PKCS8 公钥提交获批后不可自助修改**！首次提交前务必由研发/安全按生产级 KMS 标准生成并多重校验，不可临时用测试密钥占位 [BG1]、[BG2]<br>2. 回调中的明文 Bitget `userId` **仅对白名单经纪商返回**（默认仅返加密 `openId`），运营需在商务入驻时一并申请开通 `userId` 白名单 [BG1]<br>3. 需确认公司主体是否满足 Bitget 企业 KYB 要求（实体办公地址、UBO ≥25%、近 12 个月公司查册文件等） |

---

## 二、前置条件分类汇总

### 1. 主体资质与合规条件（企业账号 / KYB / 2FA 安全要求）

| 条件项 | 证据等级 | 官方要求与运营评估要点 |
| --- | --- | --- |
| **独立企业 Bitget 账号与 KYB** | 公开规则 / 需与 BD 确认清单 | 须先注册企业 Bitget 账号（建议全新注册、不绑定其他普通推广链接）并通过企业认证（KYB）。企业认证常规需准备公司注册证书、章程、近 12 个月公司查册/存续证明、股东与董事名册、股权架构图、实际办公地址（非信箱地址）以及董事/授权人与 UBO 身份及地址证明——具体清单以 Bitget 网页端 Business Verification 入口及 BD 最新要求为准。[BG3] |
| **经纪商后台强 2FA 验证** | 官方已公开 | 官方自助配置指南明确规定：**所有 Fast API 配置操作（首次提交、驳回后重新提交、生效后修改回调地址或 IP 白名单）均必须通过 Broker Portal 的 2FA 双重验证**。[BG2] 运营需提前规划企业主账号的安全管理与 2FA 交接机制。 |
| **受限地区与合规边界** | 需商务确认 | 须向 BD 书面确认我方企业注册地、目标用户覆盖地区以及 Bitget 新上线的股票代币（rToken）/ CFD 等非加密品类在 OAuth FastAPI 下的合规隔离边界。[BG3]、[BG4] |

### 2. 业务类型与商业门槛

| 条件项 | 证据等级 | 官方要求与运营评估要点 |
| --- | --- | --- |
| **官方认可的业务形态** | 官方已公开 | Bitget Broker 主页明确将 **OAuth Brokers** 的适用对象定位于：**Aggregated Trading Platform（聚合交易平台）**、**Copy Trading Platform（跟单平台）**、**Trading Terminal（交易终端）**、**Trading Bot Platform（交易机器人平台）**；API Broker 另涵盖资管、量化与开源交易框架。我方仓位管理产品高度匹配。[BG3]、[BG4] |
| **无公开硬性交易量准入底线（注意区分营销激励表）** | 官方已公开 / 需确认 | Bitget Broker 页面展示的 60 天累计交易量阶梯（30M–300M+ USDT，奖励 1,500–12,000 USDT）为 **New Brokers 营销奖励活动**，并非 OAuth 接入的硬性门槛。[BG3] 是否有未公开的 OAuth Broker 最低体量要求，需在首轮联系 `broker@bitget.com` 时核实。 |
| **存量无邀请关系用户也可返佣** | 官方已公开 | Bitget Broker 页面突出一项对存量仓位管理极具商业价值的权益：**`Rebates for Non-Direct Client APIs — Brokers can still earn rebates from API users without an invitation binding relationship.`**（即使没有拉新邀请绑定关系的存量 API 用户，携带 `X-CHANNEL-API-CODE` 下单也可获得返佣），数据于 **T+1 约 10:30 AM (UTC+8)** 结算更新。[BG3]、[BG4] |
| **拉新转化联动（可选）** | 官方已公开 | FastAPI 授权跳转 URL 支持附加由 Broker Ops/BD 配置的邀请参数（`channelCode`、`vipCode`），未注册用户点击注册时会自动预填推荐码，降低运营拉新流失。[BG1] |

### 3. 账号与品牌素材前置条件

| 条件项 | 证据等级 | 官方要求与运营评估要点 |
| --- | --- | --- |
| **Fast API 后台 6 项必填配置** | 官方已公开 | 获准进入 Broker Portal 的 **Fast API Configuration Management** 后，须一次性准备齐以下 6 项：[BG1]、[BG2]<br>1. **`name`**：平台名称（**生效后不可自助改**）<br>2. **`contact`**：联系邮箱或电话（**生效后不可自助改**）<br>3. **`logo`**：**PNG 格式，严格 64 × 64 像素**（**生效后不可自助改**）<br>4. **`ip`**：服务器公网 IP 白名单（Fast API 自助管理公告 [BG2] 标注**每回调最多 30 个 IP**；生效后可 2FA 自助修改；另注：2026-12-21 官方 Changelog [BG6] 已将普通 API Key IP 上限提升至 60，Fast API 后台是否同步放宽须向 BD 确认）<br>5. **`callbackUrl`**：服务端接收凭证回调地址（生效后可 2FA 自助修改）<br>6. **`rsaPublicKey`**：**RSA PKCS8、2048-bit 公钥**（**首次获批后不可修改**） |
| **自动生成 `clientId`** | 官方已公开 | 首次提交经 Bitget 审核变为 `Effective` 后，系统自动生成平台唯一 **`clientId`**（无需手工申请填写）。[BG1]、[BG2] |
| **`Channel API Code` 开通** | 官方已公开 | 登录 `https://newaffiliates.bitget.com/login` → `Manage Brokers` → `Broker overview` 复制 `Channel API Code`；若页面未显示，须联系 BD 在后台手动开启。[BG4] |

### 4. 技术与安全前置条件

| 条件项 | 证据等级 | 官方要求与运营评估要点 |
| --- | --- | --- |
| **生产级 2048-bit RSA PKCS8 密钥对** | 官方已公开 | 必须在正式提交前由安全/研发团队在隔离 KMS/Vault 中生成 2048-bit RSA PKCS8 密钥对：**公钥提交给 Bitget，私钥永久留在服务端**（用于 `SHA256withRSA` 签名跳转请求与解密回调中的用户 `apiKey`/`passphrase`/`secret`）。因为**公钥获批后不可自助更改**，严禁拿研发本机临时密钥提审！[BG1]、[BG2] |
| **固定出口 IP（≤30 个/回调，最新扩容须核实）且支持动态同步** | 官方已公开 | Fast API 自助配置公告规定每个回调地址最多绑定 **30 个 IP** [BG2]；同时官方 2026-12-21 变更日志宣布单个 API Key 可绑定的 IP 白名单上限已从 30 提升至 **60** [BG6]（Fast API 回调配置页是否同步放宽至 60 须首轮向 BD 确认，前期建议先按 ≤30 个规划）。官方 FAQ 明确：**自动创建的 API Key 自动绑定白名单 IP，且后台自助更新 IP 白名单后，存量已创建用户 Key 会自动同步更新**——运维成本在五家 CEX 中最低。[BG1]、[BG2] |
| **默认禁提现与 P2P** | 官方已公开 | 官方 FAQ 明确承诺：**FastAPI 创建的 API Key 具备读写权限，排除提现（withdrawal）与 P2P 权限**。[BG1] |
| **同时兼容 UTA 与 Classic 账户** | 官方已公开 | Bitget 正从 Classic（V2）全面转向 UTA（V3），技术侧须通过调用 UTA `Get Account Info` 探测 `40084` 错误码区分用户账户模式。[BG4] |

---

## 三、官方申请流程与提交核对清单

### 申请推进路径

1. **步骤 1（注册账号并联系 BD）**：注册企业 Bitget 账号，通过 [Bitget Broker Program](https://www.bitget.com/broker) 提交申请，同时邮件联系 **`broker@bitget.com`** 或 Telegram **`@Bitget_Broker_Ops`**，明确同时开通 **OAuth Broker（Fast API）** 与 **API Broker（Channel API Code）**。[BG3]、[BG4]
2. **步骤 2（完成企业 KYB 与资格审核）**：配合 BD 完成公司 KYB 审核、业务评估与经纪商后台权限开通（含 `Channel API Code` 与 `userId` 白名单申请）。[BG1]、[BG3]、[BG4]
3. **步骤 3（在 Broker Portal 自助提交 Fast API 配置）**：进入 `Fast API Configuration Management` → 点击 `Add Fast API Configuration` → 填入 6 项资料（含生产级 2048-bit RSA PKCS8 公钥与 64×64 PNG Logo）→ 完成 2FA 验证提交。[BG1]、[BG2]
4. **步骤 4（等待人工初审生效）**：状态变为 `Under Review`（期间表单只读，如需修改可点 `Withdraw Application` 撤回编辑）；若驳回会收到邮件/短信通知，查看原因后可点 `Reapply`；审批通过后状态变为 **`Effective`** 并自动分配 **`clientId`**。[BG2]
5. **步骤 5（技术联调与上线）**：按直读官方文档完成 3 步 OAuth FastAPI 对接、UTA/Classic 兼容测试及 `X-CHANNEL-API-CODE` 订单归因校验。[BG1]、[BG4]

### 运营申请材料准备勾选清单

- [ ] 合规企业 Bitget 主账号（已规划 2FA 安全保管机制）及企业 KYB 全套资料
- [ ] 商务介绍材料（说明非托管仓位管理定位、用户规模、预期月交易量与产品 Demo）
- [ ] 品牌素材（**不可自助修改，提交前须定稿**）：平台正式英文/展示名称 `name`、固定官方联系邮箱/电话 `contact`、**64 × 64 像素 PNG 格式 Logo**
- [ ] 研发与安全前置交付件：
  - [ ] 生产级 **2048-bit RSA PKCS8 公钥**（**提交后不可自助更改**，私钥已入 KMS/Vault）
  - [ ] 生产公网出口 IP 白名单（≤30 个）
  - [ ] 服务端接收凭证的 HTTPS `callbackUrl` 与前端回跳 `redirectUrl`
- [ ] 可选拉新需求：向 BD 申请配置 `channelCode` / `vipCode` 邀请参数

---

## 四、首轮 BD 沟通必问清单（未公开待确认项）

1. **OAuth Broker 准入门槛与审核周期**：申请开通 OAuth Broker + FastAPI 是否有最低交易量或活跃用户门槛？首次 `Under Review` 人工审核通常需要几个工作日？
2. **`userId` 白名单资格**：我方能否加入回调返回明文 `userId` 的白名单（避免仅凭加密 `openId` 难以与用户对账）？
3. **RSA 紧急轮换机制与加密细节**：若极端情况下平台 2048-bit RSA 私钥需轮换，通过人工支持更换不可自助修改的 `rsaPublicKey` 的正式流程和 SLA 是什么？回调加解密使用的精确 RSA Padding 模式是什么？
4. **只读模式与撤权接口**：FastAPI 是否支持仅申请只读权限？单用户重复走 FastAPI 授权是覆盖旧 Key 还是新建 Key？是否存在服务端主动吊销用户 Fast API Key 的接口？
5. **账户、品类与 IP 上限边界**：FastAPI 创建的 Key 是否支持普通子账户？是否默认排除非加密品类（如 rToken 股票代币、CFD）或可按需控制？另外 2026-12-21 普通 API Key 的 IP 白名单上限已扩至 60，Fast API 回调配置后台的 30 IP 上限是否同步放宽至 60？[BG6]

---

## 五、给运营同事的评估建议

- **推荐优先级：第一梯队（最快可落地标杆）**。Bitget 的 FastAPI 文档公开最完整、支持 2FA 自助更新 IP 并自动同步已发 Key、默认排除提现与 P2P、且非直邀存量用户也能贡献 API 返佣——综合商务友好度与工程落地确定性在五家 CEX 中排在前列。
- **最高优先级避坑**：在点击 Broker Portal 的 `Submit` 之前，**运营必须与研发/安全二次确认 `rsaPublicKey`、`name`、`contact`、`logo (64×64 PNG)` 全部为生产终版**，因为这四项获批后均无法自助修改，尤其是公钥！

[BG1]: ../../references/official-sources.md#bg1
[BG2]: ../../references/official-sources.md#bg2
[BG3]: ../../references/official-sources.md#bg3
[BG4]: ../../references/official-sources.md#bg4
[BG5]: ../../references/official-sources.md#bg5
[BG6]: ../../references/official-sources.md#bg6
