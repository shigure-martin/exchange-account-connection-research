# OKX OAuth / Fast API 接入前置条件调研与商务评估报告

> **适用对象**：运营 / 商务合作（BD）团队（附技术前置核对项）  
> **核查日期**：2026 年 12 月 28 日（2026-12-28 复核官方文档与 Broker 规则无实质变更；来源索引见 [官方来源索引](../../references/official-sources.md)）  
> **适用范围**：基于 OKX 公开官方资料整理，用于商务准入前置评估与申请材料筹备，不代表已获 OKX 批准或构成官方审批承诺。

---

## 一、商务评估速览

| 评估维度 | 结论摘要 |
| --- | --- |
| **目标申请路径** | **Fully Disclosed Broker — 同时申请 API Broker + OAuth Broker，并开通 Fast API 与 Third-Party App IP Whitelist**（美国/部分区域站品牌为 **OKX Connect**）[O1]、[O2]、[O3]、[O5]、[O7] |
| **不要误选的路径** | 不要误选 Non-Disclosed / DMA Broker（管理经纪商名下子账户，不覆盖用户原有独立主账户）；7×24 后台仓位管理不要只依赖纯 OAuth Bearer 模式（refresh token 仅 3 天）[O1] |
| **公开透明度与准入体感** | **中等（接口文档受 BD 门控）**。申请条件、提交字段、审核步骤与商业返佣规则均公开，但**完整 OAuth 技术文档明确要求联系 BD 领取**，且官方注明 **Fast API 仅向选定经纪商开放** [O1]、[O5]、[O7] |
| **官方申请入口与联络** | 全球 Broker 主页：[OKX Broker](https://www.okx.com/en/broker)（美区跳转 `https://www.okx.com/en-us/connect/home`） · 客户经理审核后 1 对 1 对接签约与文档发放 [O2]、[O4]、[O7] |
| **核心卡点预警** | 1. **Fast API 非默认全量开放**（`Only selected brokers support the Fast API function`），须向 BD 明确争取 [O5]<br>2. **策略单渠道限制预警（官方 FAQ 明文）**：全球与美区规则 FAQ 均写明“**当前仅 API 渠道支持止盈止损、计划单、冰山、TWAP 等多类策略单**”——必须向 BD 确认 Fast API 生成的 Key 是否归属完整 API 渠道 [O4]、[O7]<br>3. 公开 OAuth scopes（`read_only`/`trade`）均明确**不包含子账户模块**，且全球站与美区（OKX Connect 仅列现货）产品范围差异极大 [O1]、[O4] |

---

## 二、前置条件分类汇总

### 1. 主体资质与合规条件（企业账号 / 签约 / 区域站点拆分）

| 条件项 | 证据等级 | 官方要求与运营评估要点 |
| --- | --- | --- |
| **OKX 企业账号与主体 KYB** | 官方已公开 / 需确认细节 | 申请流程第一步要求先注册并登录机构 OKX 账号；正式准入需通过 OKX 资质审核并由客户经理跟进完成**正式入驻合同（Onboarding Contract）签署**。具体企业 KYB 清单（注册证书、股权架构、UBO 证件及合规反洗钱问卷）按目标实体区域在申请/签约阶段提交。[O1]、[O4]、[O7] |
| **全球站与区域站独立运营** | 官方已公开 | OKX 按访问地区自动分流为全球站 **OKX Broker**（公开规则明确覆盖**全量现货、USDT/币本位合约及期权**）与美区站 **OKX Connect**（`okx.com/en-us/connect/home`，公开规则仅列明 OKX US **现货 All spots**），两者可交易产品范围差异极大。[O2]、[O4]、[O7] 运营务必按目标用户所在司法辖区确认需要申请全球站（Global）、EEA 还是 US 主体。 |
| **严格禁止自营混同** | 官方已公开 | 官方 Broker 规则明确：经纪商在协议下是合作方而非普通客户，经纪商自有机构账户的自营交易不计入返佣。[O7] |

### 2. 业务类型与商业门槛

| 条件项 | 证据等级 | 官方要求与运营评估要点 |
| --- | --- | --- |
| **官方认可的 6 类业务形态** | 官方已公开 | OKX Broker / Connect 规则明确列明六类符合条件的加密货币服务平台：**Trading aggregator platform（交易聚合平台）**、**Trading strategy platform（交易策略平台）**、**Technical strategy provider（技术策略提供方）**、**Trading bot platform（交易机器人平台）**、**Asset management and payment platform（资管与支付平台）**、**Social trading community（社交交易社区）**。我方仓位管理平台完全命中。[O4]、[O7] |
| **商业返佣与月度定级机制** | 官方已公开 | 官方未在公开规则中给出固定准入最低交易量；返佣比例“按经纪商实际情况、合作模式及交易量阶梯确定”，**每月初进行数据复核并动态升降级**，按小时结算、T+1 自动以 USDT 发放至绑定账户（FD 宣传最高可达 50%）。[O1]、[O7] |
| **存量老用户商业覆盖友好** | 官方已公开 | 官方 FAQ 明确答复：**新用户与存量老用户在返佣上无差别（均可贡献返佣）**；即使经 Affiliate 邀请注册的用户，在 Broker 平台通过 API 下单也可分别向 Affiliate 与 Broker 结算返佣（仅统计用户通过 Broker API 下单的交易量，不含用户在 OKX App 手工交易量）。[O7] |
| **不计返佣的 6 类排除场景** | 官方已公开 | 运营做收益测算时须扣除：① 非 OKX 对手盘交易；② 经纪商自营交易；③ **VIP 7 及以上用户**；④ 享受特殊费率（如做市商/吃单激励计划）的用户；⑤ 使用返佣卡抵扣手续费的交易；⑥ **托管交易子账户（managed trading sub accounts）**的交易。[O7] |

### 3. 账号与品牌素材前置条件

| 条件项 | 证据等级 | 官方要求与运营评估要点 |
| --- | --- | --- |
| **OAuth Broker 申请 5 项必填信息** | 官方已公开 | 官方 Broker 文档与 Fast API 帮助文章一致列出申请 OAuth Broker 须提交的 **5 项核心信息**：<br>1. **Third-Party Servers IP Whitelist**（第三方服务器公网 IP 白名单）<br>2. **Redirect URL**（OAuth 回调地址）<br>3. **Logo**（平台品牌图标）<br>4. **Fast API permissions**（申请开通的 Fast API 权限范围，如 `read_only`、`trade`）<br>5. **Cross Domain Name**（跨域域名配置）[O1]、[O5] |
| **审批后发放的凭证** | 官方已公开 | 审核通过后，OKX 将通过邮件发送 **`client_id`** 与 **`client_secret`**，并在后台生成专属 **Broker Code / Connect Code**（下单须填入 `tag` 字段）。[O1]、[O5]、[O7] |

### 4. 技术与安全前置条件

| 条件项 | 证据等级 | 官方要求与运营评估要点 |
| --- | --- | --- |
| **前置申请 Third-Party App IP Whitelist** | 官方已公开 | 官方明确建议/要求在开通 Fast API 前**先申请第三方应用 IP 白名单**：须提供**公网 IP（不可为内网 IP），支持 IPv4 或 IPv6 CIDR 格式**。OKX 承诺不向用户暴露我方服务器 IP；后续变更 IP 须人工通知 OKX 更新。[O5]、[O6] |
| **BD 私有技术文档交接** | 官方已公开 | 官方文档明文标注 **`To receive documents for OAuth, please contact your BD.`**，研发无法仅靠公开网页完成对接，必须由运营向 BD 索取完整私有 OAuth / Fast API 规范。[O1]、[O3] |
| **权限边界与单 Key 限制** | 官方已公开 | 公开 OAuth scope 为 `read_only` 与 `trade`，均明确 **`not include sub-account modules`**；且 V5 错误码包含 `50116`（`Fast API is allowed to create only one API key`）。[O1] |

### 5. 产品与运营关键注意事项

- **务必区分 OAuth Bearer 模式与 Fast API 模式**：纯 OAuth Bearer 模式下 `access_token` 仅 1 小时、`refresh_token` 仅 **3 天**（刷新会立即作废旧 access token），且官方 FAQ 提示仅 API 渠道支持 TP/SL、计划单、冰山、TWAP 等策略单。[O1]、[O7] **因此商务申请时必须坚持同时申请并开通 Fast API**，而非只拿一个纯 OAuth 通道。

---

## 三、官方申请流程与提交核对清单

### 申请推进路径

1. **步骤 1（注册账号并提交表单）**：登录企业 OKX 账号，前往 [OKX Broker / Connect 主页](https://www.okx.com/en/broker) 选择 **Fully Disclosed API + OAuth Broker** 模式填写在线申请表（带红星为必填），同步提出 **Third-Party App IP Whitelist** 与 **Fast API** 开通申请。[O1]、[O5]、[O7]
2. **步骤 2（初审与分配客户经理）**：官方规则说明提交表单后约 **2 天**完成初审，通过后由 OKX 客户经理主动联系并邮件发放 `client_id` 与 `client_secret`。[O1]、[O7]
3. **步骤 3（签署入驻合同与领取私有文档）**：配合客户经理完成企业 KYB / 合规审核与**正式入驻合同签署**，并向 BD 领取**完整 OAuth / Fast API 私有技术文档**。[O1]、[O7]
4. **步骤 4（技术对接与联调）**：按公共 V5 API 文档 + 私有 OAuth/Fast API 文档开发，配置下单 `tag`（Broker Code），完成实盘小额联调与 T+1 返佣核验。[O7]

### 运营申请材料准备勾选清单

- [ ] 企业 OKX 账号及完整公司 KYB / 签约资料（主体证明、股权架构、实控人证件、反洗钱/业务合规说明）
- [ ] 明确目标合作站点（OKX 全球站为主，如需覆盖 EEA/US 另列主体清单）
- [ ] OAuth Broker 5 项必填配置：
  - [ ] **Third-Party Servers IP Whitelist**（公网 IPv4/IPv6 CIDR）
  - [ ] **Redirect URL**（HTTPS 回调地址）
  - [ ] **Logo**（高分辨率透明背景品牌图标）
  - [ ] **Fast API permissions**（明确仅需 `read_only` + `trade`，无需提现/划转）
  - [ ] **Cross Domain Name**（前端业务域名）
- [ ] 业务介绍与演示材料（突出属于官方认可的策略/机器人/资管技术平台，服务存量及新用户）

---

## 四、首轮 BD 沟通必问清单（未公开待确认项）

1. **Fast API 开通门槛**：由于帮助中心写明“仅选定经纪商支持 Fast API”，我方需要满足哪些具体条件（交易量、安全审核、公司资质）才能同步开通 Fast API 而非仅普通 API Broker？
2. **获取完整私有文档**：审核进入沟通阶段后，何时可提供 OAuth 2.0 与 Fast API 的完整私有 API 文档（含授权/令牌/刷新/撤销/创建 Key 端点及 Passphrase 机制）？
3. **策略单与合约兼容性**：官方 FAQ 提到仅 API 渠道支持 TP/SL、计划单、TWAP 等策略单——通过 **Fast API 自动创建的 API Key** 是否等同于标准 API 渠道，完整支持现货、永续/交割合约、Unified Account 与全部策略单？
4. **单 Key 限制与撤权联动**：Fast API 单用户仅允许 1 个 Key（`50116`）在用户解绑重连时如何处理？用户在 OKX 端撤销 OAuth 是否自动吊销已创建的 Fast API Key？
5. **IP 白名单变更 SLA**：公网出口 IP 扩容或迁移时，通知 OKX 更新 Third-Party App IP Whitelist 需要多久生效？是否自动同步至已有 Fast API Key？
6. **子账户支持**：用户存量仓位若在普通子账户中，是否支持子账户独立走 OAuth / Fast API 授权？

---

## 五、给运营同事的评估建议

- **推荐优先级：第一梯队（与 Bybit、Bitget 同步推进）**。OKX 商业条款对**存量老用户极其友好**（新老用户无差别计佣），且申请初审反馈较快（约 2 天），非常适合我方已有存量用户的仓位管理业务。
- **关键谈判焦点**：不要在首轮沟通中只停留在“成为 API Broker”——**务必把“开通 Fast API + 获取 OAuth 私有技术文档 + 确认策略单/合约完整支持”作为核心合作前提写入商务沟通清单**。

[O1]: ../../references/official-sources.md#o1
[O2]: ../../references/official-sources.md#o2
[O3]: ../../references/official-sources.md#o3
[O4]: ../../references/official-sources.md#o4
[O5]: ../../references/official-sources.md#o5
[O6]: ../../references/official-sources.md#o6
[O7]: ../../references/official-sources.md#o7
