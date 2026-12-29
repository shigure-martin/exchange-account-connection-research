# 中心化交易所（CEX）OAuth 接入前置条件调研与商务评估总览

> **适用对象**：业务主管（拍板节奏与主体合规）、产品经理、运营与商务（BD 建联与提审）、研发与安全（前置参数与审计配合）  
> **核查基准日**：2026 年 12 月 28 日（Asia/Shanghai；Bybit / OKX / Bitget / Gate 已完成最新复核，Binance 官网受 WAF 限制沿用 2026-12-10 原文快照并确认截至 2026-12-28 公开渠道未见破坏性调整）  
> **延伸阅读（DEX 专项）**：如需同步评估去中心化交易所（Hyperliquid、Lighter、Aster）免商务审批的研发可行性与双轨排期建议，见 **[DEX 开发可行性评估报告](dex-development-feasibility.md)**。  
> **角色阅读导引**：**主管/产品**重点看「第一、二、三节」+ [DEX 开发可行性评估报告](dex-development-feasibility.md)；**技术/安全**重点看「第一节 + 第五节 + 第六节（4）」；**运营/BD**重点看「第三、四、六、七节」及对应交易所分报告。所有结论严格区分**官方已公开要求**与**须首轮 BD 确认的未公开门槛**，不编造交易量底线或审批时限。

---

## 一、核心机制共识（先对齐三方认知：OAuth 一键连接 ≠ 平台不再保管密钥）

在进入商务分工前，主管、运营与技术三方需先对齐一个容易误解的事实：**五家 CEX 的一键 OAuth / Fast API 方案，并非“无密钥登录”，而是“通过官方授权页替用户自动生成并加密下发 API Key / Secret（自动绑定我方固定 IP、默认禁用提现）”**。

| 维度 | 对主管 / 运营的价值与边界 | 对研发 / 安全的实际影响 |
| --- | --- | --- |
| **用户侧体验** | 用户免去手工创建、勾选权限、填 IP、复制粘贴 API Key/Secret，一键授权完成绑定，大幅降低绑号流失 | 前端仅需对接 OAuth 跳转与回调页；须做好授权失败、已绑竞品冲突（Binance）及解绑引导 |
| **底层凭证形态** | Bybit（`scope=openapi`）、Binance（Fast API）、Bitget（FastAPI）、OKX（Fast API）**底层仍由我方服务端接收并加密保管用户专属 API Key/Secret**；OKX 纯 OAuth Bearer 模式的 `refresh_token` 仅 3 天，不适合 7×24 后台仓位管理 [B7]、[N4]、[O1]、[BG1] | **现有交易下单与风控底座大部分可复用**；新增研发量集中在 OAuth 授权换 Key、回调 RSA 解密（Binance/Bitget）、Broker 归因参数及异常撤权巡检，**仍需严格的 KMS/Vault（密钥安全托管系统）加密与固定出口 IP** |
| **安全与合规收益** | 自动绑定我方固定出口 IP、默认/强约束禁用提现权限，显著降低用户误开提现或泄露明文 Key 的风险 | Binance 强制要求通过 **OAuth Security KYB（安全审计）** 才放行 Fast API，安全与研发需提前备好对外版架构说明 [N6] |

---

## 二、本次评审会需拍板的 4 个关键决策（供主管定调）

1. **决策 1 — 申报主体与 UBO（最终实控人）合规排查（最优先，一票否决项）**  
   Bybit KYB 明确穿透审查**公司注册地及全部 UBO 的国籍与居住地**（公开排除清单含美国、中国大陆、香港、新加坡、加拿大等）[B12]、[B13]；OKX 与 Gate 区分全球站与美区站。[O2]、[G1] 需在会上明确：**拟用哪家法人主体申请、是否覆盖全部 5 家，或按合规主体拆分推进？**
2. **决策 2 — 接入梯队与并行节奏**  
   建议确认以下分批策略：
   - **第一批（立即建联与提审）**：**Bitget**（落地最快）、**Bybit**（流程清晰、有测试网）、**OKX**（存量返佣友好，同步争取 Fast API 资格与私有文档）；
   - **第一批同步排队（长周期）**：**Binance**（尽早递交 OMS Toolkit 表单与邮件启动排队，并行筹备安全审计）；
   - **第二批（仅先 BD 摸底）**：**Gate**（公开未发布商户 OAuth 规范，拿到 BD 书面确认私有 Fast Connect 文档前，**不承诺研发排期与上线时间**）。
3. **决策 3 — 两条产品降级/冲突预案**  
   - **Binance**：官方 FAQ 明文规定**每个 Binance 账号通过 Fast API 仅能绑定 1 个平台** [N6]——若目标老用户此前已用 Fast API 绑定过其他平台，产品侧是提示用户解绑切换，还是保留受限 IP 白名单手工 API Key 兜底？
   - **Gate**：若 BD 确认冷启动阶段暂不开放私有 Fast Connect，是否先接受以 `X-Gate-Channel ID` + 手工受限 APIv4 Key 过渡？
4. **决策 4 — 安全审计与技术前置投入**  
   确认授权研发/安全团队在 **第 1 周** 优先交付 5 项提审硬参数（见第五节），并启动面向 **Binance OAuth Security KYB** 的对外版安全与密钥托管说明文档（可基于仓库 [安全架构方案](../security-architecture.md) 整理）。

---

## 三、分发报告导航（按交易所拆分）

| 交易所 | 独立商务评估报告 | 推荐商务优先级 | 一句话评估结论 |
| --- | --- | --- | --- |
| **Bitget** | [Bitget 接入前置条件评估报告](bitget-oauth-requirements.md) | **第一梯队（最快可落地）** | FastAPI 规范全公开、支持 2FA 自助更新 IP 且自动同步存量 Key、非直邀存量用户也可返佣；**务必注意 RSA 公钥获批后不可自助改** |
| **Bybit** | [Bybit 接入前置条件评估报告](bybit-oauth-requirements.md) | **第一梯队（流程清晰）** | `scope=openapi` 商户后台与联系通道均公开，有测试网；**第一前置动作是排查公司主体及 UBO 国籍/居住地是否命中受限国家清单** |
| **OKX** | [OKX 接入前置条件评估报告](okx-oauth-requirements.md) | **第一梯队（存量友好）** | 新老用户返佣无差别、约 2 天初审；**必须向 BD 明确争取 Fast API 资格、领取私有 OAuth 文档并核实策略单渠道支持** |
| **Binance** | [Binance 接入前置条件评估报告](binance-oauth-requirements.md) | **第一梯队尽早排队（周期最长）** | 要求紧密生态伙伴资格 + **Entity KYB 与 OAuth Security KYB 安全审计双重通关**；**官方明文每个 Binance 账号通过 Fast API 仅能绑定 1 个平台** |
| **Gate** | [Gate 接入前置条件评估报告](gate-oauth-requirements.md) | **第二梯队（先 BD 摸底）** | 公开文档未发布商户 OAuth/Fast Connect 规范，仅公开 `X-Gate-Channel ID` 存量返佣；**获 BD 书面确认私有协议前勿承诺一键上线排期** |
| **DEX（Hyperliquid / Lighter / Aster）** | [DEX 开发可行性评估报告](dex-development-feasibility.md) | **无商务审批（可与 CEX 双轨并行）** | 三家均免 Broker 审批、可直接测试网 PoC；**建议第 1 优先落地 Hyperliquid**，随后视需求接入 Lighter（注意 2027-01-15 弃用 Schnorr）与 Aster V3 |

---

## 四、五家 CEX OAuth 准入前置条件横向对比

| 分类维度 | Bybit | Binance | OKX | Bitget | Gate |
| --- | --- | --- | --- | --- | --- |
| **目标申请项目** | API Broker + OAuth 商户后台（`scope=openapi`） | OMS Toolkit（原 Link）+ Fast API（`create:apikey` 等） | FD API/OAuth Broker（美区 OKX Connect）+ Fast API | OAuth Broker（FastAPI）+ API Broker | API Broker + 核实私有 Fast Connect（+ `X-Gate-Channel ID`） |
| **企业账号与 KYB 要求** | 独立企业号（不可与个人 KYC 共用）；KYB Portal 提审；**限制国家穿透 UBO（最终实控人）国籍与居住地** | 必须企业认证账号；**双重审核：Entity KYB + OAuth Security KYB（安全审计）** | 机构账号 + 资质初审（约 2 天）+ 签署正式入驻合同 | 企业账号 KYB + Broker Portal **强 2FA 验证** | 企业账号 KYB + BD 审核 + 反洗钱/合规审查 |
| **公开的业务形态门槛** | 交易平台/策略/机器人/资管/社交交易 | OMS / 交易技术提供方 / 非托管资管 / 算法服务；限紧密生态伙伴 | 聚合/策略/技术提供方/机器人/资管/社交社区；Fast API 仅限选定经纪商 | 聚合交易/跟单/终端/机器人/资管/量化 | 量化机器人/聚合/跟单/资管等（Portal Broker 不适用） |
| **公开交易量规则性质** | 公开 Tier 1–3（Spot ≥\$2M 或衍生品 ≥\$10M 起）为**返佣分级**，非明文 OAuth 底线 | 当前 OMS 页面未公开固定底线，由 VIP & 机构团队评估 | 未公开固定准入底线；按月度数据复核动态定级 | 60 天 30M–300M+ 为**新客营销奖励**，非明文准入底线 | 未公开私有 Fast Connect 体量门槛 |
| **存量老用户覆盖与返佣** | 支持（已绑代理按 Affiliated 档计；排除 Pro 用户） | 历史 Link 返佣排除加入前老用户/已有推荐人/VIP 3+；OMS 现行规则须确认 | **极友好**：新老用户无差别计佣（排除 VIP 7+/自营/MM/返佣卡/托管子账户） | **极友好**：明确支持无邀请关系的存量 API 用户返佣 | 获批 `X-Gate-Channel ID` 后支持存量用户返佣（VIP ≤10 实时） |
| **必须准备的品牌与配置项** | UID、应用名、邮箱、Logo、`redirect_uri`、OpenAPI IP | Verified 企业号、**60×60 Logo**、`callback url`、`thirdPartyName`、可信 IP（≤30） | 5 项：服务器 IP（CIDR 网段）、Redirect URL、Logo、Fast API 权限、跨域域名 | 6 项：`name`、`contact`、**64×64 PNG Logo**、`ip`（Fast API 文档仍标注 ≤30/回调；12-21 普通 Key 已扩至 60 须核实）、`callbackUrl`、**2048-bit RSA PKCS8 公钥** | 公开未列；建议按同业标准预备 IP、Callback、Logo、RSA 公钥 |
| **关键不可逆/高危约束** | UBO 地域一票否决；不支持巴西/阿根廷国际账户 OAuth | **安全审计不过即禁 Fast API**；**单用户仅可连 1 个 Fast API 平台** | 完整 OAuth 文档须找 BD 领；单用户仅限 1 个 Fast API Key（`50116`）；策略单渠道须核实 | **`rsaPublicKey`、`name`、`contact`、`logo` 获批后均不可自助修改**；`userId` 须申请白名单 | 公开无 OAuth 规范；**严禁挪用 `gate-mcp` OAuth Token** |
| **官方入口与联络** | [bybit.com/en/broker](https://www.bybit.com/en/broker)<br>`broker_program@bybit.com`<br>`@Bybit_Broker_Support` | [binance.com/en/oms-toolkit](https://www.binance.com/en/oms-toolkit)<br>`link@binance.com`<br>`@BinanceBrokerTeam` | [okx.com/en/broker](https://www.okx.com/en/broker)<br>表单后由客户经理对接 | [bitget.com/broker](https://www.bitget.com/broker)<br>`broker@bitget.com`<br>`@Bitget_Broker_Ops` | [gate.com/broker](https://www.gate.com/broker)<br>表单后由专属 BD 对接 |

依据：[B1]、[B7]、[B10]、[B11]、[B12]、[B13]、[B14]、[N1]、[N2]、[N3]、[N4]、[N5]、[N6]、[N7]、[O1]、[O2]、[O3]、[O4]、[O5]、[O6]、[O7]、[BG1]、[BG2]、[BG3]、[BG4]、[BG5]、[BG6]、[G1]、[G2]、[G3]、[G4]、[G5]。

---

## 五、提审前技术侧必须先交付的 5 项硬参数（供研发与运营交接）

运营同事填表或向交易所提审前，必须先由研发/安全交付以下 5 项确定配置，避免反复驳回或锁定不可逆的测试配置：

| 技术交付项 | 涉及交易所 | 关键硬要求与避坑要点 |
| --- | --- | --- |
| **1. 固定公网出口 IP 列表** | 全部 5 家 | 建议先统一收敛至 **≤30 个公网 IP** 以同时满足 Binance 与 Bitget Fast API 文档上限 [N4]、[BG2]；同步整理标准 **IPv4/IPv6 CIDR（网段格式）** 供 OKX 使用 [O6]。注：Bitget 12-21 已将普通 API Key IP 上限由 30 扩至 60 [BG6]，Fast API 回调是否同步放宽须首轮向 BD 核实 |
| **2. HTTPS 正式回调地址与业务域名** | 全部 5 家 | 提供生产与测试环境的 HTTPS `redirect_uri` / `callbackUrl`，并为 OKX 额外确认 **Cross Domain Name（跨域域名）** [B7]、[N6]、[O1]、[BG1] |
| **3. 生产级 RSA 公钥（严格 KMS 托管私钥）** | Bitget、Binance（Gate 预备） | **Bitget 最高危红线**：须在隔离 KMS/Vault（密钥安全托管系统）生成 **2048-bit RSA PKCS8（标准公钥格式）** 密钥对再提交，**获批后不可自助修改，严禁拿研发测试私钥占位** [BG1]、[BG2]；Binance Fast API 调用创建接口同样需提供响应加密 RSA 公钥 [N4] |
| **4. 下单归因参数与测试环境规划** | 全部 5 家 | 提前预留各家 Broker 订单归因字段：Bybit `referer`、Binance `newClientOrderId` 前缀 `x-<LinkID>`、OKX `tag`、Bitget `X-CHANNEL-API-CODE`（WS `apiCode`）、Gate `X-Gate-Channel ID` [B10]、[N7]、[O7]、[BG4]、[G1]。测试网方面，**目前仅 Bybit 公开明确提供 OAuth 测试网**，其余 4 家须由运营在首轮 BD 沟通确认沙箱方案 [B11] |
| **5. 对外版安全架构说明** | Binance（必选）及各家风控 | 面向 **Binance OAuth Security KYB** 准备系统安全架构、KMS 信封加密、多租户隔离、固定 IP 与应急撤权说明（可直接基于仓库 [安全架构方案](../security-architecture.md) 脱敏整理；若有 ISO 27001 / SOC 2 / 渗透测试报告一并附上）[N6] |

---

## 六、跨交易所前置筹备分工清单（一次性准备，五家复用）

在运营同事分别向 5 家递交申请前，建议由内部四个职能同步备齐一份**“统一商务准入母包”**：

### 1. 法务与主体合规组（最优先）
- [ ] 确认拟用于申请的**企业实体注册地**与**全部 UBO（最终实控人）国籍/居住地**，优先对照 Bybit 受限辖区清单（含美国、中国大陆、香港、新加坡、加拿大等）排查是否存在一票否决项。[B12]、[B13]
- [ ] 备齐标准企业 KYB 文件包：公司注册证书、章程、近 12 个月公司查册/存续证明、董事与股东名册、签字股权架构图、实际办公地址证明、董事/授权人/UBO 有效护照及 **3 个月内**合规地址证明（水电/银行官方账单，勿用手机账单或交易回单）。[B12]
- [ ] 审定对外统一产品法律定位声明（见第七节），明确我方为非托管交易技术提供方，不接触资金归集与提现。

### 2. 运营与商务组
- [ ] 为五家交易所分别注册**全新、独立、未绑定个人 KYC 或其他普通代理关系**的企业主账号，妥善管理账号密码与 2FA（尤其是 Bitget Broker Portal 强依赖 2FA）。[B12]、[BG2]
- [ ] 统一口径的《公司与产品介绍 Deck》及演示视频：覆盖产品定位、既有用户与月交易量区间（实事求是）、目标服务国家、一键授权与撤权演示流程。
- [ ] 确认各家专属商务联络人（公司邮箱 + Telegram），建立 5 家申请进度与书面答复台账。

### 3. 品牌与设计组
- [ ] 统一确定平台正式展示名称、官方业务域名（含跨域域名）与支持邮箱。
- [ ] 按最严格式一次性导出多尺寸应用 Logo：**60 × 60**（Binance）、**64 × 64 PNG**（Bitget，获批后不可自助改）以及通用高清透明 PNG（Bybit / OKX / Gate）。[N6]、[BG1]

### 4. 技术与安全组
- [ ] 完成第五节全部 5 项技术硬参数交付，并安排 1 名接口人对接各家 BD 发放的私有文档（特别是 OKX 私有 OAuth 文档与 Gate 私有 Fast Connect 核实）及测试联调。

---

## 七、对外统一业务定位口径（供运营填表与首轮 BD 邮件直接复用）

为避免不同渠道运营在填表时误写为“代客理财/资金托管”触发额外金融牌照审查，建议统一使用以下口径：

- **中文口径**：我方为**非托管交易技术与仓位管理软件提供方（Trading Technology Provider / Position Management OMS）**。用户资金全程留存于用户本人在贵所的既有账户中；我方通过官方 OAuth / Fast API 获授权后，仅在绑定我方固定出口 IP、严格禁用提现与资金划转的前提下，协助用户完成合约/现货仓位查询、风控与订单管理，不从事任何资金归集、代客托管或场外资金清算。
- **英文口径（填海外表单/发邮件）**：*We are a non-custodial trading technology provider and position-management OMS platform. User funds remain strictly in each user's own account at your exchange. Via official OAuth / Fast API integration—restricted to our static egress IPs with withdrawal and fund-transfer permissions strictly disabled—we only provide portfolio monitoring, risk management, and order execution tools without any custody or asset pooling.*

---

## 八、给运营负责人与产品经理的关键风险提示

1. **先合规排查，再大面积填表**：Bybit KYB 穿透 UBO 地域、Binance 要求双重 KYB 与安全审计、OKX 美区与全球站产品隔离——主体选择不当会导致全线卡审。
2. **切勿混淆“返佣阶梯”与“OAuth 准入门槛”**：Bybit 的 Tier 1–3 与 Bitget 的新客奖励表均为**激励/返佣标准**，运营在首轮沟通中应重点确认“冷启动期能否先开通 OAuth / Fast API 权限”。
3. **两条影响产品体验的官方硬约束须提前同步产品经理**：
   - **Binance**：每个用户账号通过 Fast API **仅能连接 1 个平台**（已连竞品的老用户可能冲突）。[N6]
   - **OKX**：官方 FAQ 提示策略单（TP/SL、计划单、TWAP）仅 API 渠道支持，且单用户仅限 1 个 Fast API Key（`50116`）；必须向 BD 确认 Fast API 生成的 Key 是否享有完整 API 渠道能力。[O1]、[O4]、[O7]
4. **严守合规底线**：在任何一家交易所（尤其是 Gate 或等待 Binance 审计期间）尚未正式获批前，**不得采用模拟登录、抓取 Cookie、浏览器插件代点生成 API Key 或挪用交易所官方 AI/MCP 客户端（Bybit `ai-agent` / Bitget Agent Hub / Gate MCP）的方式绕过商务准入**。

[B1]: ../../references/official-sources.md#b1
[B7]: ../../references/official-sources.md#b7
[B10]: ../../references/official-sources.md#b10
[B11]: ../../references/official-sources.md#b11
[B12]: ../../references/official-sources.md#b12
[B13]: ../../references/official-sources.md#b13
[B14]: ../../references/official-sources.md#b14
[N1]: ../../references/official-sources.md#n1
[N2]: ../../references/official-sources.md#n2
[N3]: ../../references/official-sources.md#n3
[N4]: ../../references/official-sources.md#n4
[N5]: ../../references/official-sources.md#n5
[N6]: ../../references/official-sources.md#n6
[N7]: ../../references/official-sources.md#n7
[O1]: ../../references/official-sources.md#o1
[O2]: ../../references/official-sources.md#o2
[O3]: ../../references/official-sources.md#o3
[O4]: ../../references/official-sources.md#o4
[O5]: ../../references/official-sources.md#o5
[O6]: ../../references/official-sources.md#o6
[O7]: ../../references/official-sources.md#o7
[BG1]: ../../references/official-sources.md#bg1
[BG2]: ../../references/official-sources.md#bg2
[BG3]: ../../references/official-sources.md#bg3
[BG4]: ../../references/official-sources.md#bg4
[BG5]: ../../references/official-sources.md#bg5
[BG6]: ../../references/official-sources.md#bg6
[G1]: ../../references/official-sources.md#g1
[G2]: ../../references/official-sources.md#g2
[G3]: ../../references/official-sources.md#g3
[G4]: ../../references/official-sources.md#g4
[G5]: ../../references/official-sources.md#g5
