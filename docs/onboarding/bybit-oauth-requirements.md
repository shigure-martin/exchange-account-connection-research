# Bybit OAuth 接入前置条件调研与商务评估报告

> **适用对象**：运营 / 商务合作（BD）团队（附技术前置核对项）  
> **核查日期**：2026 年 12 月 28 日（2026-12-28 复核官方文档与 Broker FAQ 无实质变更；来源索引见 [官方来源索引](../../references/official-sources.md)）  
> **适用范围**：基于 Bybit 公开官方资料整理，用于商务准入前置评估与申请材料筹备，不代表已获 Bybit 批准或构成官方审批承诺。

---

## 一、商务评估速览

| 评估维度 | 结论摘要 |
| --- | --- |
| **目标申请路径** | **Bybit Broker Program — API Broker**，并在获批后开通 **OAuth 商户后台（`scope=openapi`）** [B1]、[B7]、[B11] |
| **不要误选的路径** | 不要申请 Exchange Broker（托管子账户体系，无法直接接管用户既有主账户）；不要用官方 AI 工具的 `ai-agent` OAuth 替代商户应用 [B4]、[B5]、[B6] |
| **公开透明度与准入体感** | **高**。申请表、联系邮箱、商户后台配置项及 OAuth 协议主流程均已公开，有明确 1 对 1 客户经理对接机制 [B1]、[B7]、[B11] |
| **官方申请入口与联络** | 申请主页：[Bybit Broker Program](https://www.bybit.com/en/broker) · 商务邮箱：`broker_program@bybit.com` · 支持 Telegram：`@Bybit_Broker_Support` [B1]、[B7]、[B14] |
| **核心卡点预警** | 1. **KYB 与受限国家规则穿透至 UBO（实控人国籍与居住地）**，包含美国、中国大陆、香港、新加坡、加拿大等 [B12]、[B13]<br>2. OAuth 当前**明确不支持巴西与阿根廷国际账户**，且 EU 站受 API Broker 区域限制 [B3]、[B7]<br>3. 需书面确认 OAuth 商户开通是否有独立的最低交易量门槛（官方公开的 Tier 1–3 为返佣分级，而非明文写的 OAuth 准入底线）[B1]、[B10] |

---

## 二、前置条件分类汇总

### 1. 主体资质与合规条件（KYB / 地域 / 实控人）

| 条件项 | 证据等级 | 官方要求与运营评估要点 |
| --- | --- | --- |
| **独立企业账号完成 KYB** | 官方已公开 | Bybit **同一账号不可同时持有个人 KYC 与企业 KYB**；必须使用独立注册的公司账号通过 KYB Portal 提交企业认证（**官方不处理邮件发送的 KYB 材料**）。常规审核约 2–3 个工作日，复杂股权结构可能更久。[B12] |
| **KYB 身份与地址证明标准** | 官方已公开 | 接受原籍国签发的含照片、姓名、出生日期、证件号及签发日的护照/身份证/居留证/驾照（**不接受学生签、工作签、旅游签**）；地址证明须在 **3 个月内**（水电账单、银行官方对账单、政府居住证明、固话/宽带账单、税单等；**拒收手机账单、银行交易回单、介绍信、手写发票**）。[B12] |
| **受限司法辖区（穿透 UBO 最终实控人）** | 官方已公开 | **极高风险项**：Bybit 限制国家/地区不仅审查**公司注册地**，还同时穿透审查 **UBO（最终受益人/实控人）的国籍或居住地**。[B12] 公开排除辖区包括：**美国、中国大陆、香港、新加坡、加拿大**、朝鲜、古巴、伊朗、乌兹别克斯坦、乌克兰克里米亚及顿涅茨克/卢甘斯克/赫尔松/扎波罗热非政府控制区、苏丹、叙利亚（BVAPO LLC 另排除迪拜；塞舌尔仅允许按 2016 IBC 法案设立的国际商业公司），以及受美/欧/英制裁清单控制 ≥50% 的主体。[B13] |
| **OAuth 特定区域不可用** | 官方已公开 | 官方 OAuth 集成指南明确标注：**当前不支持巴西和阿根廷国际账户的 OAuth 授权**；EU 站 API 仅支持 API Broker 用户的 “Connect to Third-Party Applications”。[B3]、[B7] |

### 2. 业务类型与商业门槛

| 条件项 | 证据等级 | 官方要求与运营评估要点 |
| --- | --- | --- |
| **适用业务类型** | 官方已公开 | API Broker 计划明确面向五类平台（不限于）：**Trading Platform（交易平台）、Trading Strategies（交易策略）、Trading Bots（交易机器人）、Asset Management（资管平台）、Social Trading（社交/跟单交易）**。我方仓位管理 SaaS 属于典型目标业态。[B10] |
| **申请表单需披露月交易量** | 官方已公开 | 申请表包含 `Monthly trading volume (USD)` 与 `Business description` 字段，运营需如实提供现有平台交易量区间与用户规模，切勿夸大预测。[B1] |
| **返佣阶梯（注意区分于准入门槛）** | 官方已公开 | 公开的 API Broker 返佣分级（现货 / 衍生品 / 期权三选一达标，日结 T+1 07:00 UTC 到账）：<br>• **Tier 1（30% 非代理 / 3% 已绑代理）**：Spot ≥ \$2M 或 Derivatives ≥ \$10M 或 Options ≥ \$5M<br>• **Tier 2（40% / 5%）**：Spot ≥ \$5M 或 Derivatives ≥ \$100M 或 Options ≥ \$40M<br>• **Tier 3（50% / 10%）**：Spot ≥ \$10M 或 Derivatives ≥ \$500M 或 Options ≥ \$80M<br>**注意**：这是**返佣分级标准**，并非书面明示的“开通 OAuth 的最低门槛”，首轮沟通须确认冷启动/未达 Tier 1 时能否先批 OAuth 测试与上线。[B1]、[B10]、[B14] |
| **不计入返佣的排除项** | 官方已公开 | Tier 模式下 **Pro 用户交易量不计入有效返佣交易量**；若用户已归属其他 Affiliate，经 Broker 产生的返佣按 Affiliated 档位（3%/5%/10%）计算且 Affiliate 总返佣存在上限；0 费率做市单在 Revenue Share 模式下被排除。[B10]、[B14] |
| **不要混淆低延迟专线门槛** | 官方已公开 | Broker Dedicated Connection（低延迟专线）有单独的交易量与推荐用户考核及季度复核，**不是开通基础 OAuth 的前置条件**。[B9] |

### 3. 账号与品牌素材前置条件

| 条件项 | 证据等级 | 官方要求与运营评估要点 |
| --- | --- | --- |
| **专用 Bybit 账户 UID** | 官方已公开 | 须先注册企业 Bybit 账号并取得 **Bybit UID**，该 UID 同时用于：提交 Broker 申请、接收返佣、登录 Broker Dashboard 以及登录 **OAuth 管理后台**（`https://www.bybit.com/app/user/oauth-admin`）。[B1]、[B7]、[B10]、[B14] |
| **商户品牌信息** | 官方已公开 | 获批后在 OAuth Admin Portal 配置：**Application Name（应用名称）**、**Email（联系邮箱）**、**App Logo（品牌图标）**、**App Homepage / `redirect_uri`**。[B7]、[B11] |
| **是否已有 Affiliate 身份** | 官方已公开 | 申请表会询问 `Are you a Bybit Affiliate?` 与目标 `Site`，运营须提前确认公司主体是否已注册过 Bybit 代理账号，避免账号归属冲突。[B1] |

### 4. 技术与安全前置条件

| 条件项 | 证据等级 | 官方要求与运营评估要点 |
| --- | --- | --- |
| **固定 OpenAPI 白名单 IP** | 官方已公开 | 发邮件至 `broker_program@bybit.com` 申请 OAuth 开通时，必须同步提交 **OpenAPI Whitelist IP**（仅对 OpenAPI 生效，OAuth 管理后台不限 IP）。[B7]、[B11] 另据页面说明，API Broker IP 白名单可实现无到期期限的持续交易访问。[B1] |
| **可访问的回调地址（`redirect_uri`）** | 官方已公开 | OAuth Admin Portal 支持配置多条 `redirect_uri`；注意若传入未匹配的回调地址，Bybit 会默认回退至第一条，研发与安全需做严格前置校验。[B7] |
| **下单归因与模块核验** | 官方已公开 | 下单接口须在请求中携带获批的 Broker ID（`referer` 参数），并在测试网发完各产品测试单后通知 Bybit Broker 支持团队验证 API 模块。[B10] |
| **权限与凭证安全方案** | 需商务确认 | `scope=openapi` 最终返回用户 `api_key` 与 `api_secret`，平台仍须向 Bybit 说明无提现/无资金划转需求、加密托管方案与应急撤权机制。[B7] |

---

## 三、官方申请流程与提交核对清单

### 申请推进路径

1. **步骤 1（注册与 KYB）**：用非受限主体注册独立企业 Bybit 账号，在 KYB Portal 完成企业身份认证并获取 **Bybit UID**。[B12]
2. **步骤 2（提交 API Broker 申请）**：在 [Bybit Broker Program](https://www.bybit.com/en/broker) 填写申请表（选择 `Broker type = API_BROKER`）；页面标注客户经理将在 1 个工作日内联系（FAQ 另注 48 小时内，均仅作联系预期，不等于审批时限）。[B1]、[B10]
3. **步骤 3（申请 OAuth 商户白名单）**：向 **`broker_program@bybit.com`** 提交 **Bybit UID** 与 **OpenAPI 白名单 IP**，由 Broker Management 团队开通 OAuth 后台权限。[B7]、[B11]
4. **步骤 4（初始化 OAuth 应用）**：登录 `https://www.bybit.com/app/user/oauth-admin`，填写应用名称、邮箱、Logo、`redirect_uri` 与 OpenAPI IP，获批后取得独立 **`client_id`** 与 **`client_secret`**。[B7]、[B11]
5. **步骤 5（测试网与模块验收）**：在测试网（`https://testnet.bybit.com/oauth` / `https://api2.testnet.bybit.com/`）完成授权与下单验证，通知 Broker 团队验收 API 模块后上线。[B10]、[B11]

### 运营申请材料准备勾选清单

- [ ] 合规企业主体资料（已排查注册地与 UBO 国籍/居住地均不在 Bybit 排除辖区内）
- [ ] 已完成 KYB 的独立企业 Bybit UID（未与个人 KYC 混用）
- [ ] 表单必填项：Entity name、Site、是否 Bybit Affiliate、联系人、企业邮箱、手机号、Telegram（官方注明填 Telegram 响应更快）、月交易量区间（USD）、业务说明（明确“非托管、仅用户自有账户仓位管理、无需提现权限”）
- [ ] 研发提供的生产/测试 **OpenAPI 固定公网出口 IP 列表**
- [ ] 品牌素材与回调：应用名称、官方联系邮箱、高清 Logo、已备案/可验证的 HTTPS `redirect_uri`（含主网与测试网）
- [ ] 产品演示材料（含连接引导、权限说明与断开授权流程）

---

## 四、首轮 BD 沟通必问清单（未公开待确认项）

1. **OAuth 准入门槛**：新接入的 API Broker 在尚未达到 Tier 1 交易量前，能否直接获批开通 `scope=openapi` OAuth 管理后台？是否有最低月交易量或用户数审核门槛？
2. **存量主/子账户与权限细分**：`scope=openapi` 自动生成的 API Key 默认包含哪些权限？能否默认勾选“仅合约/现货交易、强制禁用提现与资金划转”，以及是否支持纯只读模式？用户既有主账户与普通子账户是否均可授权？
3. **区域站点覆盖**：除巴西、阿根廷国际账户明确不支持 OAuth 外，EEA（Bybit EU）、土耳其、哈萨克斯坦、日本等独立区域站点是否需要分别申请 OAuth 商户？
4. **撤权与生命周期**：派生 API Key 的有效期、刷新/撤销接口完整规范，以及用户在 Bybit 端撤销授权或修改权限后，派生 Key 是否实时失效？
5. **安全与合同**：是否要求签署正式 Broker 协议？有无额外的安全问卷或代码/渗透审计要求？

---

## 五、给运营同事的评估建议

- **推荐优先级：第一梯队（优先推进）**。Bybit 是五家 CEX 中“OAuth 商户流程公开最清晰、商务直达邮箱与 Telegram 明确、且提供 OAuth 测试网”的两家之一（另一家为 Bitget）。
- **前置第一动作**：**先做主体与 UBO 地域合规自查**！由于 Bybit KYB 明确穿透 UBO 国籍与居住地（含中国大陆、香港、新加坡、美国、加拿大），请法务与运营务必先确认用来申请的企业实体及 UBO 身份符合 Bybit 准入条件，再投入表单与商务对接，避免卡死在 KYB 环节。

[B1]: ../../references/official-sources.md#b1
[B3]: ../../references/official-sources.md#b3
[B4]: ../../references/official-sources.md#b4
[B5]: ../../references/official-sources.md#b5
[B6]: ../../references/official-sources.md#b6
[B7]: ../../references/official-sources.md#b7
[B9]: ../../references/official-sources.md#b9
[B10]: ../../references/official-sources.md#b10
[B11]: ../../references/official-sources.md#b11
[B12]: ../../references/official-sources.md#b12
[B13]: ../../references/official-sources.md#b13
[B14]: ../../references/official-sources.md#b14
