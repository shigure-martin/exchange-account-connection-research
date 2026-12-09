# Gate 授权接入专项

核查日期：2026 年 12 月 9 日。来源编号对应 [官方来源索引](../../references/official-sources.md)。

## 适用于本项目的结论

截至本次核查，**Gate 官方公开的 API v4 文档和 Broker 主页均未发布面向普通第三方 SaaS 的通用 OAuth 2.0 商户协议或 Fast Connect 自动发 Key 接口规范**。[G1]、[G2]、[G3] 虽然第三方量化平台（如 3Commas、Bitsgap，亦列名于 Gate Broker 合作伙伴展示区）面向终端用户提供 Gate 快捷连接体验，但公开资料不足以推导其私有协议，更不能据此推定我方无需商务审批即可接入。[G1]

另一方面，Gate 官方已在其 **Gate for AI / Gate MCP** 仓库中公开了面向 `https://api.gatemcp.ai/mcp/exchange` 的 **OAuth 2.0 + PKCE** 机制，证明 Gate 账户体系底层已具备 OAuth 2.0 交易授权能力；但该官方 MCP 规范**明确禁止将 MCP OAuth Token 复用于 CLI APIv4 或其他资源**，且其 `base` scope 并非只读开关，不能直接照搬为多租户 SaaS 后台仓位管理通道。[G4]、[G5]

**推荐推进策略**：立即通过 [Gate Broker Program](https://www.gate.com/broker) 对接专属 BD，书面确认是否存在**仅向获批 API Broker 私下发放的 Fast Connect / OAuth 发 Key 接入文档**。在取得 Gate 正式确认与私密协议前，**不承诺 Gate 免手工 Key 上线排期**；如需先行支持业务，应以“API Broker 渠道归因（`X-Gate-Channel ID`）+ 用户手工创建受限 IP 白名单 APIv4 Key”作为明确边界的过渡方案。[G1]、[G2]、[G3]

## 四种路线的区别

| 路线 | 已核实事实 | 对现有系统的影响 |
| --- | --- | --- |
| API Broker + 私有 Fast Connect（待商务确认） | Gate Broker 页面展示 3Commas、Bitsgap 等合作方，并设 1 对 1 BD 经理接入；但公开站未公布 Fast Connect / OAuth Broker 协议 | **商务首选询问方向**；未获官方书面文档前，工程侧视为“未公开 / 待确认” |
| API Broker 渠道归因（`X-Gate-Channel ID`） | 官方 FAQ 明确：通过审核的 API Broker 可额外申请 `X-Gate-Channel ID`，覆盖存量 Gate 用户交易返佣 | 仅提供商业归因与返佣，**不替代用户授权**；用户仍需自行创建 APIv4 Key |
| 常规 APIv4 Key（手工创建） | 公开文档以 HMAC-SHA512 签名的 APIv4 Key/Secret 为主，支持绑定 IP 白名单及区分 Read Only / Read and Write | 当前公开可验证的确定方案，但不满足“用户免复制 Key/Secret”的产品目标 |
| Gate for AI / Remote MCP OAuth2 | `gate/gate-mcp` 固定文档公开 `/mcp/exchange` 使用 Gate OAuth2 + PKCE，覆盖 300+ CEX 交易与账户工具 | 面向 AI 客户端（Cursor/Claude 等）的 MCP 远端服务，**官方禁止把该 token 用于其他资源**，不可直接充当通用 SaaS 交易接口 |

依据：[G1]、[G2]、[G3]、[G4]、[G5]。本次核查中，猜测或历史文章提及的 `https://www.gate.com/docs/broker-api/`、`https://www.gate.io/docs/broker-api/` 与 `https://www.gate.com/docs/developers/broker/en/` 均返回 404 或空页面，未作为有效协议证据，详见 [访问限制记录](../../references/access-limitations.json)。

## 已核实的官方信息拆解

### 1. Gate Broker Program 公开能力

从 [Gate Broker Program](https://www.gate.com/broker) 可核实以下官方信息：[G1]

- **两类合作模式**：**Portal Broker**（站外推广链接，面向社区/KOL）与 **API Brokers**（面向量化机器人、聚合交易终端、跟单平台、资管平台等）。页面标注通过 `[Apply Now]` 提交申请，由 BD 团队直接对接（宣传文案提及“onboard in as fast as one week”，仅作页面说明，不作为审批 SLA）。
- **存量用户归因机制**：官方 FAQ 明确回答 `Can API brokers earn rebates from existing Gate users?` → `Yes. API brokers who pass our review can apply for an additional "X-Gate-Channel ID" and earn rebates from transactions of existing Gate users.`。这确认了 Gate 在商业层面支持服务**既有 Gate 用户**，但未提及免手工 API Key 的 OAuth 发 Key 接口。
- **产品覆盖面**：页面强调支持 Unified Account（统一账户），涵盖现货、合约、期权、交割合约与 CrossEx 等；API v4 变更日志亦可见 `BrokerCommission` / `BrokerTransaction` 模型覆盖 Spot、Futures、Options、Alpha、TradFi 等。[G1]、[G2]

### 2. 官方 Gate MCP OAuth 2.0 机制（仅作能力佐证，不可直接挪用）

从官方固定提交的 `gate/gate-for-ai` 与 `gate/gate-mcp` 仓库文档中，可观察到 Gate 现有 OAuth 2.0 架构的关键边界：[G4]、[G5]

| 项目 | 官方固定文档中的已核实事实 |
| --- | --- |
| 受保护远端入口 | `https://api.gatemcp.ai/mcp/exchange`（Streamable HTTP / SSE，CEX 交易与账户工具）；另设 `/mcp/dex`（Google / Gate OAuth） |
| 发现与授权模式 | OAuth 2.0 + PKCE，使用 `resource=https://api.gatemcp.ai/mcp/exchange`；客户端须遵循 HTTP 401 `WWW-Authenticate` 中的 `resource_metadata` 完成独立授权流 |
| 严禁跨资源复用 | 官方明确规定：**`do not reuse tokens issued for CLI APIv4 or other resources`** |
| Scope 细粒度与陷阱 | 支持 `base`、`spot_trade`、`futures_trade`、`earn`、`cfd`、`stock` 等；**官方明确警告 `base` 包含 `read` 和 `asset`，不是只读开关**，且普通 token 对旧 scope（`market`/`profile`/`trade`/`wallet`/`account`）保持按工具 OR 兼容 |
| 账户与能力限制 | 远端 MCP 已下线子账户与 API Key 管理（administration）工具；Agentic 账户还被禁用主账户 Key 查询、子账户间划转与 STP 组管理 |

这些事实非常关键：它说明 Gate 技术团队**已经建成支持细粒度交易 scope 的 OAuth 2.0 授权中心**，但在公开形态下该 OAuth 仅绑定在 MCP / CLI 等官方产品资源上，尚未公开面向外部 SaaS 商户注册 `client_id`/`client_secret` 的自助控制台或 Fast API 发 Key 文档。

## 商务推进与架构应对建议

```mermaid
flowchart TD
    Start[提交 Gate Broker Program 申请并联系 BD] --> Q1{是否向我方开放私有 Fast Connect / OAuth 发 Key 协议?}
    Q1 -->|是| PathA[获取私密技术文档 -> 评估凭证类型/IP白名单/撤权语义 -> 隔离 PoC]
    Q1 -->|否或暂不开放| Q2{是否允许以 API Broker 方式接管存量仓位?}
    Q2 -->|是| PathB[过渡方案：用户手工创建仅交易+绑定我方 IP 的 APIv4 Key + X-Gate-Channel ID]
    Q2 -->|否| PathC[暂缓 Gate 一键连接，不采用任何模拟登录或非官方抓取方案]
```

- **绝不采取的替代捷径**：不要用浏览器插件自动帮用户点击生成 Gate API Key，不要抓取用户登录态 Cookie，也不要把面向本地 AI 客户端的 `gate-mcp` 封装成多租户云端代理并绕过其 `resource` 绑定与条款。
- **如果采用过渡期手工受限 APIv4 Key**：必须引导用户在 Gate API 管理页关闭提现与无关资金权限、强制绑定我方固定出口 IP，并在产品界面清晰标注为“标准 API Key 连接（非一键 OAuth）”，待获批官方快捷连接后再平滑迁移。[G3]

## 准入步骤

1. 通过 [Gate Broker Program](https://www.gate.com/broker) 点击 `Apply Now` 提交 **API Broker** 申请，准备企业主体、产品演示、仓位管理说明（非托管、禁提现）、目标用户区域与安全架构文档。[G1]
2. 在首次 BD 会议中直接核实：**“Gate 是否面向获批 API Broker 提供类似 3Commas/Bitsgap 的 Fast Connect / Fast API（OAuth 自动创建并绑定 IP 白名单的 APIv4 Key）私密接入文档，以及准入门槛是什么？”**
3. 同步申请 `X-Gate-Channel ID`，明确存量用户的归因方式与产品覆盖（Unified Account、Spot、USDT/BTC 永续与交割合约）。[G1]
4. 如获批私有 Fast Connect / OAuth 协议，先拿到正式技术规范与测试环境，再进入 PoC；若 Gate 提出仅支持 ND Broker 子账户模式，则需向产品经理反馈其**无法覆盖用户原有主账户存量仓位**的边界限制。

## 必须解决的上线阻断项

- Gate 是否存在面向商业 SaaS API Broker 开放的 Fast Connect / OAuth 自动发 Key 正式接口？准入门槛（交易量、主体资质、安全审计）是什么？
- 若存在私有 Fast Connect，是否像其他交易所一样自动绑定我方固定出口 IP、默认关闭提现/划转，以及是否支持统一账户（Unified Account）与合约仓位管理？
- 若存在私有 Fast Connect，单用户重复绑定、Key 有效期（是否豁免常规过期）、用户侧撤权与服务端主动吊销接口如何定义？
- 若短期无法获得 Fast Connect 资格，产品经理是否接受 Gate 暂采用手工受限 APIv4 Key 或延后支持一键连接？
- 美国等受限司法辖区（Gate 页面访问时明确提示地区切换）的合规与域名隔离要求是什么？[G1]

详细商务问题见 [准入清单](../admission-and-validation.md)，生产凭证管理见 [安全方案](../security-architecture.md)。

[G1]: ../../references/official-sources.md#g1
[G2]: ../../references/official-sources.md#g2
[G3]: ../../references/official-sources.md#g3
[G4]: ../../references/official-sources.md#g4
[G5]: ../../references/official-sources.md#g5
