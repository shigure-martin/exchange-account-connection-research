# 中心化交易所（CEX）OAuth 接入前置条件调研与商务评估总览

> **适用对象**：运营、商务合作（BD）、法务合规及项目统筹团队  
> **核查基准日**：2026 年 12 月 10 日（Asia/Shanghai）  
> **使用说明**：本目录按单个交易所拆分生成 5 份独立商务评估报告，可直接分发给对应渠道的运营同事进行准入自查与 BD 建联。所有结论严格区分**官方已公开要求**与**须首轮 BD 确认的未公开门槛**，不编造未经证实的交易量底线或审批时限。

---

## 一、分发报告导航（按交易所拆分）

| 交易所 | 独立商务评估报告 | 推荐商务优先级 | 一句话评估结论 |
| --- | --- | --- | --- |
| **Bitget** | [Bitget 接入前置条件评估报告](bitget-oauth-requirements.md) | **第一梯队（最快可落地）** | FastAPI 规范全公开、支持 2FA 自助更新 IP 且自动同步存量 Key、非直邀存量用户也可返佣；**务必注意 RSA 公钥获批后不可自助改** |
| **Bybit** | [Bybit 接入前置条件评估报告](bybit-oauth-requirements.md) | **第一梯队（流程清晰）** | `scope=openapi` 商户后台与联系通道均公开，有测试网；**第一前置动作是排查公司主体及 UBO 国籍/居住地是否命中受限国家清单** |
| **OKX** | [OKX 接入前置条件评估报告](okx-oauth-requirements.md) | **第一梯队（存量友好）** | 新老用户返佣无差别、约 2 天初审；**必须向 BD 明确争取 Fast API 资格、领取私有 OAuth 文档并核实策略单渠道支持** |
| **Binance** | [Binance 接入前置条件评估报告](binance-oauth-requirements.md) | **第一梯队尽早排队（周期最长）** | 要求紧密生态伙伴资格 + **Entity KYB 与 OAuth Security KYB 安全审计双重通关**；**官方明文每个 Binance 账号通过 Fast API 仅能绑定 1 个平台** |
| **Gate** | [Gate 接入前置条件评估报告](gate-oauth-requirements.md) | **第二梯队（先 BD 摸底）** | 公开文档未发布商户 OAuth/Fast Connect 规范，仅公开 `X-Gate-Channel ID` 存量返佣；**获 BD 书面确认私有协议前勿承诺一键上线排期** |

---

## 二、五家 CEX OAuth 准入前置条件横向对比

| 分类维度 | Bybit | Binance | OKX | Bitget | Gate |
| --- | --- | --- | --- | --- | --- |
| **目标申请项目** | API Broker + OAuth 商户后台（`scope=openapi`） | OMS Toolkit（原 Link）+ Fast API（`create:apikey` 等） | FD API/OAuth Broker（美区 OKX Connect）+ Fast API | OAuth Broker（FastAPI）+ API Broker | API Broker + 核实私有 Fast Connect（+ `X-Gate-Channel ID`） |
| **企业账号与 KYB 要求** | 独立企业号（不可与个人 KYC 共用）；KYB Portal 提审；**限制国家穿透 UBO 国籍与居住地** | 必须企业认证账号；**双重审核：Entity KYB + OAuth Security KYB（安全审计）** | 机构账号 + 资质初审（约 2 天）+ 签署正式入驻合同 | 企业账号 KYB + Broker Portal **强 2FA 验证** | 企业账号 KYB + BD 审核 + 反洗钱/合规审查 |
| **公开的业务形态门槛** | 交易平台/策略/机器人/资管/社交交易 | OMS / 交易技术提供方 / 非托管资管 / 算法服务；限紧密生态伙伴 | 聚合/策略/技术提供方/机器人/资管/社交社区；Fast API 仅限选定经纪商 | 聚合交易/跟单/终端/机器人/资管/量化 | 量化机器人/聚合/跟单/资管等（Portal Broker 不适用） |
| **公开交易量规则性质** | 公开 Tier 1–3（Spot ≥\$2M 或衍生品 ≥\$10M 起）为**返佣分级**，非明文 OAuth 底线 | 当前 OMS 页面未公开固定底线，由 VIP & 机构团队评估 | 未公开固定准入底线；按月度数据复核动态定级 | 60 天 30M–300M+ 为**新客营销奖励**，非明文准入底线 | 未公开私有 Fast Connect 体量门槛 |
| **存量老用户覆盖与返佣** | 支持（已绑代理按 Affiliated 档计；排除 Pro 用户） | 历史 Link 返佣排除加入前老用户/已有推荐人/VIP 3+；OMS 现行规则须确认 | **极友好**：新老用户无差别计佣（排除 VIP 7+/自营/MM/返佣卡/托管子账户） | **极友好**：明确支持无邀请关系的存量 API 用户返佣 | 获批 `X-Gate-Channel ID` 后支持存量用户返佣（VIP ≤10 实时） |
| **必须准备的品牌与配置项** | UID、应用名、邮箱、Logo、`redirect_uri`、OpenAPI IP | Verified 企业号、**60×60 Logo**、`callback url`、`thirdPartyName`、可信 IP（≤30） | 5 项：服务器 IP（CIDR）、Redirect URL、Logo、Fast API 权限、跨域域名 | 6 项：`name`、`contact`、**64×64 PNG Logo**、`ip`（≤30/回调）、`callbackUrl`、**2048-bit RSA PKCS8 公钥** | 公开未列；建议按同业标准预备 IP、Callback、Logo、RSA 公钥 |
| **关键不可逆/高危约束** | UBO 地域一票否决；不支持巴西/阿根廷国际账户 OAuth | **安全审计不过即禁 Fast API**；**单用户仅可连 1 个 Fast API 平台** | 完整 OAuth 文档须找 BD 领；单用户仅限 1 个 Fast API Key（`50116`）；策略单渠道须核实 | **`rsaPublicKey`、`name`、`contact`、`logo` 获批后均不可自助修改**；`userId` 须申请白名单 | 公开无 OAuth 规范；**严禁挪用 `gate-mcp` OAuth Token** |
| **官方入口与联络** | [bybit.com/en/broker](https://www.bybit.com/en/broker)<br>`broker_program@bybit.com`<br>`@Bybit_Broker_Support` | [binance.com/en/oms-toolkit](https://www.binance.com/en/oms-toolkit)<br>`link@binance.com`<br>`@BinanceBrokerTeam` | [okx.com/en/broker](https://www.okx.com/en/broker)<br>表单后由客户经理对接 | [bitget.com/broker](https://www.bitget.com/broker)<br>`broker@bitget.com`<br>`@Bitget_Broker_Ops` | [gate.com/broker](https://www.gate.com/broker)<br>表单后由专属 BD 对接 |

依据：[B1]、[B7]、[B10]、[B11]、[B12]、[B13]、[B14]、[N1]、[N2]、[N3]、[N4]、[N5]、[N6]、[N7]、[O1]、[O2]、[O3]、[O4]、[O5]、[O6]、[O7]、[BG1]、[BG2]、[BG3]、[BG4]、[BG5]、[G1]、[G2]、[G3]、[G4]、[G5]。

---

## 三、跨交易所前置筹备分工清单（一次性准备，五家复用）

在运营同事分别向 5 家递交申请前，建议由内部四个职能同步备齐一份**“统一商务准入母包”**：

### 1. 法务与主体合规组（最优先）
- [ ] 确认拟用于申请的**企业实体注册地**与**全部 UBO（实控人）国籍/居住地**，优先对照 Bybit 受限辖区清单（含美国、中国大陆、香港、新加坡、加拿大等）排查是否存在一票否决项。[B12]、[B13]
- [ ] 备齐标准企业 KYB 文件包：公司注册证书、章程、近 12 个月公司查册/存续证明、董事与股东名册、签字股权架构图、实际办公地址证明、董事/授权人/UBO 有效护照及 **3 个月内**合规地址证明（水电/银行官方账单，勿用手机账单或交易回单）。[B12]
- [ ] 明确产品法律定位声明：**非托管交易技术提供方 / 仓位管理软件（OMS/Trading Tech Provider）**，不接触用户资金归集与提现，不承担代客理财或全权资产托管职责。

### 2. 运营与商务组
- [ ] 为五家交易所分别注册**全新、独立、未绑定个人 KYC 或其他普通代理关系**的企业主账号，妥善管理账号密码与 2FA（尤其是 Bitget Broker Portal 强依赖 2FA）。[B12]、[BG2]
- [ ] 统一口径的《公司与产品介绍 Deck》及演示视频：覆盖产品定位、既有用户与月交易量区间（实事求是）、目标服务国家、一键授权与撤权演示流程。
- [ ] 确认各家专属商务联络人（公司邮箱 + Telegram），建立 5 家申请进度与书面答复台账。

### 3. 品牌与设计组
- [ ] 统一确定平台正式展示名称、官方业务域名（含跨域域名）与支持邮箱。
- [ ] 按最严格式一次性导出多尺寸应用 Logo：**60 × 60**（Binance）、**64 × 64 PNG**（Bitget，获批后不可自助改）以及通用高清透明 PNG（Bybit / OKX / Gate）。[N6]、[BG1]

### 4. 技术与安全组
- [ ] 规划并固定生产与测试环境的**公网出口 IP 列表**（建议控制在 **≤30 个**以内以满足 Binance/Bitget 上限，并整理为标准 IPv4/IPv6 CIDR 供 OKX 使用）。[N4]、[O6]、[BG2]
- [ ] 提前备好 HTTPS 正式回调地址（`callbackUrl` / `redirect_uri`），并在隔离 KMS/Vault 中生成 **Bitget 专用生产级 2048-bit RSA PKCS8 密钥对**（切记不可拿测试私钥提交 Bitget 审核！）。[BG1]、[BG2]
- [ ] 输出一份面向 **Binance OAuth Security KYB** 及各家风控审查的《平台安全与密钥托管架构说明》（可基于仓库中的 [安全架构方案](../security-architecture.md) 整理对外版本；如有 ISO 27001 / SOC 2 / 渗透测试报告一并附上）。[N6]

---

## 四、给运营负责人与产品经理的关键风险提示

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
[G1]: ../../references/official-sources.md#g1
[G2]: ../../references/official-sources.md#g2
[G3]: ../../references/official-sources.md#g3
[G4]: ../../references/official-sources.md#g4
[G5]: ../../references/official-sources.md#g5
