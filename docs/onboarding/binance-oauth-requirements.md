# Binance OAuth / Fast API 接入前置条件调研与商务评估报告

> **适用对象**：运营 / 商务合作（BD）团队（附技术与安全审计前置核对项）  
> **核查日期**：2026 年 12 月 28 日（原文快照基线 2026-12-10；2026-12-28 官网抓取受 WAF 限制未能自动重抓，公开渠道未见破坏性调整；来源索引见 [官方来源索引](../../references/official-sources.md)）  
> **适用范围**：基于 Binance 公开官方资料整理，用于商务准入前置评估与申请材料筹备，不代表已获 Binance 批准或构成官方审批承诺。

---

## 一、商务评估速览

| 评估维度 | 结论摘要 |
| --- | --- |
| **目标申请路径** | **Binance OMS Toolkit（原 Binance Link / Link and Trade）** + **Fast API（OAuth 2.0 自动创建用户 API Key，核心 scope 包括 `create:apikey`、`user:status`、`account:status`、`user:openId`）** [N3]、[N4]、[N5]、[N6] |
| **不要误选的路径** | 不要只申请普通 Binance Login（仅面向紧密生态伙伴且不含交易发 Key 权限）；不要把 Exchange Broker 托管子账户与管理用户既有主账户混淆 [N1]、[N2] |
| **公开透明度与准入体感** | **门槛最高、审核最严**。明确要求**“紧密生态伙伴”资格 + 双重 KYB（Entity KYB + OAuth Security KYB 安全审计）**，公开 FAQ 写明“**安全审计不通过则无法使用 Fast API**” [N1]、[N6] |
| **官方申请入口与联络** | 机构入口：[Binance OMS Toolkit](https://www.binance.com/en/oms-toolkit)（原 `binance.com/en/link` 已重定向至此） · Fast API 激活邮箱：`link@binance.com` · Telegram：`@BinanceBrokerTeam` / `@BinanceBrokerNews` · 开发者后台：`https://developers.binance.com/en/oauth-management` [N2]、[N3]、[N6]、[N7] |
| **核心卡点预警** | 1. **必须通过 OAuth Security KYB（安全审计）**，且 Binance Login 明确仅向 `close ecosystem partners` 开放 [N1]、[N6]<br>2. **重大业务限制（官方 FAQ 明文）**：**每个 Binance 账号通过 Fast API 只能绑定 1 个 Link 平台**！若用户此前已用 Fast API 连过 3Commas 等平台，将无法再直接通过 Fast API 绑定我方 [N6]<br>3. 历史 Link 返佣规则明确排除存量老用户、已有推荐人用户及 VIP 3 及以上用户（OMS Toolkit 现行政策须向机构团队确认）[N7] |

---

## 二、前置条件分类汇总

### 1. 主体资质与合规条件（双重 KYB + 安全审计）

| 条件项 | 证据等级 | 官方要求与运营评估要点 |
| --- | --- | --- |
| **企业实体账号完成 Entity Verification (KYB)** | 官方已公开 | 接入 OMS Toolkit 与 Fast API 的绝对前提是拥有**已通过企业认证（Verified Entity / Enterprise Account）的 Binance 主账号**，并以此登录 Binance Developer Center。[N2]、[N3]、[N6] |
| **双重审核：Entity KYB + OAuth Security KYB** | 官方已公开 | 官方 Fast API 激活指引明确规定两道独立关卡：**`Apply for "Entity KYB" & "OAuth Security KYB"`**，并注明 **`If you cannot pass the security audit, you won't be able to use the Fast API function.`**。运营需提前联动安全/研发团队准备信息安全审计文档（架构、加密、密钥隔离、访问控制、渗透测试或合规认证材料）。[N6] |
| **紧密生态伙伴（Close Ecosystem Partners）准入** | 官方已公开 | Binance Login OAuth 2.0 介绍与 Web 集成文档均明确注明：**`Binance Login (Oauth2.0), is exclusively offered to close ecosystem partners. Please reach to our business team for further information.`** 普通开发者无法自助开通交易类 OAuth scope。[N1]、[N2] |
| **VIP and Institutional 机构团队 Onboarding** | 官方已公开 | OMS Toolkit 落地页将流程定义为：`提交申请 -> 配合专属 VIP & Institutional 团队完成 Onboarding 与 KYB -> 平台 API 对接 -> 配置上线`。[N3] |

### 2. 业务类型与商业门槛

| 条件项 | 证据等级 | 官方要求与运营评估要点 |
| --- | --- | --- |
| **官方认可的业务形态** | 官方已公开 | OMS Toolkit 表单的 `Nature of Business` 给出五类标准选项：**Whitelabel Infrastructure Provider**、**Trading Technology Provider**、**Non-custodial Asset Manager**、**Algorithmic Service**、**Order Management System (OMS)**（另含 Others）。我方仓位管理产品建议精准定位为 **`Trading Technology Provider`** 或 **`Order Management System (OMS)`** / **`Non-custodial Asset Manager`**（避免误选引发资产托管合规审查）。[N3] |
| **免责声明与非托管定位** | 官方已公开 | OMS Toolkit 免责声明明确其面向“支持订单管理与执行的技术解决方案提供商”，Binance 不对第三方交易决策及附加收费负责。[N3] |
| **商业规模与历史返佣规则提醒** | 部分公开 / 需确认 | 当前 OMS Toolkit 页面未公开固定最低月交易量或用户数门槛，须由机构团队评估；但官方仍在维护的 API Link ID FAQ 提示：**历史 Link 返佣不覆盖“加入前已注册的老用户”、“已有他人推荐码的用户”以及“VIP 3 及以上用户”**（`rebateWorking` 与 `ifNewUser` 均须为 true）。运营须向机构团队确认现行 OMS Toolkit 下我方主要诉求（免 Key 连接存量用户）是否受限，以及返佣与商业合作考核指标。[N3]、[N7] |

### 3. 账号与品牌素材前置条件

| 条件项 | 证据等级 | 官方要求与运营评估要点 |
| --- | --- | --- |
| **Binance Developer Center 应用创建** | 官方已公开 | 通过 Entity KYB 与 OAuth Security KYB 后，在 `https://developers.binance.com/en/oauth-management` 创建应用，获得平台 `Client ID` 与邮件发放的 `Client Secret`。[N2]、[N6] |
| **应用 Logo 与回调地址** | 官方已公开 | 官方 Fast API 指引明确要求上传 **`logo (60x60)`** 并配置 **`callback url`**。[N6] |
| **服务端登记的第三方名称（`thirdPartyName`）** | 官方已公开 | Fast API 创建用户 Key 接口包含 `thirdPartyName` 字段，要求**与 Binance 服务端登记的第三方平台名称完全一致**，用于绑定可信第三方 IP 模式。[N4] |

### 4. 技术与安全前置条件

| 条件项 | 证据等级 | 官方要求与运营评估要点 |
| --- | --- | --- |
| **强制限制 IP（最多 30 个）** | 官方已公开 | Fast API 文档明确红线：**`If you want to enable any Trade permission (including Spot, Margin or Futures), you must restrict the IP access.`** 接口支持最多 **30 个可信 IP**（含 Trusted Third Party IP 模式）。无固定出口 IP 无法开通交易权限。[N4] |
| **RSA 响应加密公钥（及可选非对称交易 Key）** | 官方已公开 | 调用 `POST /v1/api-key/create` 时须提供 **`publicKey`**（RSA 公钥，用于加密返回的 `apiKey`/`secretKey`，私钥由我方隔离保管）；接口还支持 `apiKeyPublicKey`（Ed25519 或 RSA 非对称交易 Key 公钥），具体填充与启用规则须与技术对接确认。[N4] |
| **明确申请 OAuth Scopes** | 官方已公开 | 审核通过后须单独申请所需 OAuth scopes，公开列表 [N5] 中与 Fast API 及账号识别直接相关的包括：**`create:apikey`**（创建 API Key）、**`user:status`**（查询用户状态，如 `isExistFutureAccount`）、**`account:status`**（查询账户状态）与 **`user:openId`**（获取用户 openId）。若涉及保证金/期权等细分权限 scope，须以机构团队交付文档为准。[N4]、[N5]、[N6] |
| **下单标识（Link ID）** | 官方已公开 | 如同时参与 Link/OMS 归因，订单 `newClientOrderId` 须以 `x-<LinkID>` 开头（总长度 < 36 字符），具体现行 OMS 标识规则以机构团队交付文档为准。[N7] |

### 5. 重大业务限制（运营与产品必须提前评估）

- **单账号唯一 Fast API 平台绑定限制**：官方 FAQ 明确写明 **`Each Binance account can only connect to one link platform via the Fast API.`** [N6]。这意味着如果目标用户已经用 Fast API 绑定过其他主流交易机器人/终端，再次通过我方 Fast API 连接将冲突或受阻——运营与产品必须向 Binance 确认该限制目前是否依然生效、冲突时的用户引导体验，以及是否需要保留替代连接方案。

---

## 三、官方申请流程与提交核对清单

### 申请推进路径

1. **步骤 1（准备企业账号与基础 KYB）**：注册 Binance 企业主账号并完成基础 Entity Verification (KYB)。[N6]
2. **步骤 2（双通道提交合作意向）**：
   - 在 [Binance OMS Toolkit](https://www.binance.com/en/oms-toolkit) 提交机构申请表单；
   - 同步发邮件至 **`link@binance.com`**（并可联系官方 Telegram `@BinanceBrokerTeam`），明确说明我方为非托管仓位管理技术提供方，申请 **OMS Toolkit + Fast API** 及对应 OAuth 权限。[N3]、[N6]、[N7]
3. **步骤 3（通过双重 KYB 与安全审计）**：使用已认证企业账号登录 `https://developers.binance.com/en/`，完成 **Entity KYB** 与 **OAuth Security KYB（安全审计）**。[N6]
4. **步骤 4（配置 OAuth 应用与申请 Scopes）**：两项审核全部通过后，创建 `Client ID`、上传 **60×60 Logo**、配置 `callback url`、登记 `thirdPartyName` 与可信出口 IP（≤30 个），查收邮件中的 `Client Secret`，并提交 `create:apikey`、`user:status`、`account:status`、`user:openId` 等 scope 申请。[N4]、[N5]、[N6]
5. **步骤 5（技术联调与上线）**：完成 Fast API 创建 Key、RSA 密文解密、权限校验与撤权验证后上线。[N3]、[N4]

### 运营申请材料准备勾选清单

- [ ] 已完成或可完成 Binance Entity Verification (KYB) 的合规法人主体及企业主账号
- [ ] OMS Toolkit 表单必填项：First Name、Last Name、Business Email、Company Name、Alternate Contact（Telegram/Slack/WhatsApp 等）、Preferred Contact Language、Nature of Business（建议选 Trading Technology Provider / OMS）、详细业务说明（强调非托管、仅仓位管理、禁提现）
- [ ] **OAuth Security KYB 安全审计材料包**（系统安全架构图、KMS/Vault 加密与租户隔离说明、固定出口 IP 管理、漏洞与应急响应机制、若有 ISO 27001 / SOC 2 认证强烈建议附上）
- [ ] 品牌与技术素材：**60×60 像素 Logo**、官方登记的 `thirdPartyName`、HTTPS `callback url`、固定公网出口 IP 列表（≤30 个）
- [ ] 现有产品演示视频、用户地域分布与交易量区间说明

---

## 四、首轮 BD 沟通必问清单（未公开待确认项）

1. **Fast API 资格与准入门槛**：我方当前体量与产品形态（仓位管理 SaaS）能否进入 **OMS Toolkit + Fast API** 白名单？是否存在最低月交易量、活跃用户数或机构合作门槛？
2. **OAuth Security KYB 具体审查项与周期**：安全审计的具体评估清单、是否要求第三方渗透测试/SOC 2 报告，以及完整审核周期大约多久？
3. **单用户“只能连一个 Fast API 平台”限制**：FAQ 中的 `Each Binance account can only connect to one link platform via the Fast API` 目前是否仍严格执行？如果用户已绑定其他平台，界面提示与解绑流程如何？
4. **存量用户与产品覆盖**：Fast API 创建的 Key 是否完整支持**既有存量 Binance 用户**、Spot / Margin / USDⓈ-M / COIN-M / Options / Portfolio Margin 以及普通子账户？
5. **受限主体与地区覆盖**：哪些国家/地区的 Binance 用户或主体支持 Fast API？
6. **商业模式与考核**：OMS Toolkit 是否强制要求新拉新考核或季度交易量考核？若不以拉新返佣为主（主要服务存量用户仓位管理），是否允许保持 Fast API 资格？

---

## 五、给运营同事的评估建议

- **推荐优先级：第一梯队尽早递交，但排期预期放长**。Binance 体量最大、用户覆盖广，但**准入门槛和 OAuth Security KYB 审计周期在五家 CEX 中预计最严、最长**。建议越早递交 OMS Toolkit 表单与 `link@binance.com` 邮件启动排队，同时**在安全审计材料上提前让技术/安全团队介入把关**。
- **务必向产品经理同步“单账号限连 1 个 Fast API 平台”的已知官方限制**，避免上线前才发现部分竞品老用户无法一键绑定。

[N1]: ../../references/official-sources.md#n1
[N2]: ../../references/official-sources.md#n2
[N3]: ../../references/official-sources.md#n3
[N4]: ../../references/official-sources.md#n4
[N5]: ../../references/official-sources.md#n5
[N6]: ../../references/official-sources.md#n6
[N7]: ../../references/official-sources.md#n7
