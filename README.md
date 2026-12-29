# 交易所账户一键连接与授权机制调研

面向已有仓位管理产品，评估如何让用户不再亲自生成、复制和管理 API Key 与 Secret，覆盖 5 家中心化交易所（Bybit、Binance、OKX、Bitget、Gate）与 3 家去中心化交易所（Hyperliquid、Lighter、Aster）的官方机制、准入流程及凭证安全管理。

调研基准日：**2026 年 12 月 28 日，Asia/Shanghai**（初核于 2026-12-08 至 2026-12-10；五家 CEX 商务准入与三家 DEX 技术/可行性复核更新于 2026-12-28）。这是公开资料研究与架构建议，不是已获交易所准入或已完成实盘集成的声明。

## 核心结论

### 中心化交易所（CEX）

| 交易所 | 推荐考察路线 | 需要特别注意 |
| --- | --- | --- |
| Bybit | 申请 API Broker 的正式 `scope=openapi` OAuth | 官方已公开商户申请、授权码兑换及取得用户 API Key/Secret 的完整主流程；不要误用只面向 AI 子账户的另一套 OAuth |
| Binance | OMS Toolkit / Fast API，加对应 OAuth 合作权限 | 旧 Link 页面已指向 OMS Toolkit；普通 Binance Login 不等于交易授权，Fast API 仍产生需托管的 API Key/Secret |
| OKX | 申请 Fully Disclosed OAuth Broker（OKX Connect）+ Fast API + 第三方 IP 白名单 | OAuth Bearer 直调的 access 仅 1 小时、refresh 仅 3 天且不含子账户模块；Fast API 更适合 7×24 后台仓位管理，但完整 OAuth 接口文档须通过 BD 获取 |
| Bitget | 申请 OAuth Broker + FastAPI（配合 API Broker `X-CHANNEL-API-CODE`） | 官方已直出完整规范：非标准 RFC 6749，而是 2048-bit RSA 签名跳转 + 密文回调推送 `apiKey`/`passphrase`/`secret`；默认禁提现/P2P 且 IP 白名单更新自动同步，RSA 公钥提交后不可自助修改 |
| Gate | 联系 Gate Broker BD 核实是否向获批 API Broker 私下提供 Fast Connect / OAuth 发 Key 协议 | 公开 API v4 与 Broker 文档未公布商户 OAuth/Fast Connect 协议；`X-Gate-Channel ID` 仅为返佣归因；官方 MCP OAuth2 禁止复用于其他资源且 `base` 并非只读，获批前勿承诺一键上线 |

### 去中心化交易所（DEX）

| 交易所 | 推荐考察路线 | 需要特别注意 |
| --- | --- | --- |
| Hyperliquid | 钱包连接加 `approveAgent` 批准专用 API wallet | 不是 OAuth；用户主钱包不交给平台，agent 私钥仍是高风险交易凭证；Builder fee approval 是另外的授权 |
| Lighter | 钱包连接 + `ChangeECDSAPubKey` 注册专用 secp256k1 ECDSA Key + `setApiKeyRestrictions` | 未加限制的 Key 可发起退回原 L1 的 Secure Withdrawal，须用 L1 签名下发市场/IP 白名单与到期时间锁死边界；支持 `L2TxAttributes: {"9": 1}` 自撤销（无需 L1 签名）；Core 与 Robinhood Chain 统一将于 **2027-01-15** 弃用旧 Schnorr Key |
| Aster | 钱包连接 + 一次签名调用 `POST /fapi/v3/registerAndApproveAgent`（支持 EVM/Solana） | V1 已于 2026-03-25 停止新建 Key；须区分授权 `chainId=56` 与交易 `chainId=1666`；主钱包未充值报 `-5050`；交易权 Agent 仍可发起主/子账户内部划转；限流按 IP 计费（418 封禁） |

**产品目标应是“用户无须处理交易密钥”，不是“服务端无需保存高风险凭证”。** 建议优先推进 3 家 DEX（Hyperliquid、Lighter、Aster）测试网验证（均公开免 BD 审批），同时并行启动 5 家 CEX 的商务准入（优先协议已完整公开的 Bybit、Bitget 及具备成熟 Fast API 的 OKX、Binance；Gate 先向 BD 核实私有 Fast Connect 资格）；现有仓位能否被授权账户覆盖，必须作为首要验收项。

## 阅读导航

- [完整调研报告](docs/research-report.md)：8 家交易所横向比较、选型建议与迁移路径。
- **跨职能评审与分发报告（`docs/onboarding/`，面向主管、产品、运营与技术）**：
  - [CEX OAuth 准入前置条件总览与评审会主文档](docs/onboarding/README.md)
  - [DEX 免 Key 代理授权开发可行性评估报告（Hyperliquid / Lighter / Aster）](docs/onboarding/dex-development-feasibility.md)
  - [Bybit 商务准入前置条件报告](docs/onboarding/bybit-oauth-requirements.md)
  - [Binance 商务准入前置条件报告](docs/onboarding/binance-oauth-requirements.md)
  - [OKX 商务准入前置条件报告](docs/onboarding/okx-oauth-requirements.md)
  - [Bitget 商务准入前置条件报告](docs/onboarding/bitget-oauth-requirements.md)
  - [Gate 商务准入前置条件报告](docs/onboarding/gate-oauth-requirements.md)
- CEX 专项：
  - [Bybit 专项](docs/exchanges/bybit.md)：正式 OpenAPI OAuth、Broker 准入、AI 路线区别和存量账户适配。
  - [Binance 专项](docs/exchanges/binance.md)：OMS Toolkit、Fast API、OAuth 和登录权限的区别。
  - [OKX 专项](docs/exchanges/okx.md)：FD OAuth Broker / OKX Connect、Bearer 短生命周期 vs Fast API 与 BD 门控文档。
  - [Bitget 专项](docs/exchanges/bitget.md)：OAuth Broker FastAPI RSA 密文回调协议、自助 IP 同步与 Agent Hub 区分。
  - [Gate 专项](docs/exchanges/gate.md)：API Broker 归因、未公开 Fast Connect 核实路径与 Gate MCP OAuth2 边界。
- DEX 专项：
  - [Hyperliquid 专项](docs/exchanges/hyperliquid.md)：代理钱包授权、撤权、nonce 与 Builder codes。
  - [Lighter 专项](docs/exchanges/lighter.md)：ECDSA Key 注册、`setApiKeyRestrictions` 协议级禁提现、只读 Token 与自吊销。
  - [Aster 专项](docs/exchanges/aster.md)：V3 `registerAndApproveAgent`、双 `chainId`、充值门槛、内部划转边界与 IP 限流。
- [准入申请与验证清单](docs/admission-and-validation.md)：官方申请入口、商务问题和 PoC 验收标准。
- [凭证安全架构](docs/security-architecture.md)：KMS、密文存储、隔离签名、轮换与应急撤权。
- [官方来源索引](references/official-sources.md)：可追溯链接、证据等级与短引文。
- [来源目录](references/source-catalog.json)、[抓取清单](references/retrieval-manifest.json)、[访问限制记录](references/access-limitations.json)。

## 证据与使用范围

区分三种判断：**官方已公开**、**基于官方示例可观察**、**需商务或测试确认**。未公开的 scope、审批门槛、费用、接口参数或撤权语义不作为已知事实。

部分官方页面为动态页面或返回 HTTP 202/403 的访问验证。本仓库对相应页面使用 Jina Reader 读取公开官方 URL 的文本渲染，目录中保留原始官方 URL、实际获取 URL 与哈希；这不是直接访问成功，也不是官方对第三方渲染完整性的背书。关键合作条件仍需以交易所正式答复为准。

仓库只发布自行编写的研究、少量必要引文和来源元数据，不批量转载官方文档全文。完整抓取缓存在 `.research-cache/`，已排除 Git 跟踪；不包含用户凭证、账户资产或私有业务资料。引用文档和商标的权利归各自权利人。

## 复核资料

需要 Python 3，脚本仅使用标准库。联网复核会更新本地缓存及指定的清单文件；可能受网络验证影响。

```bash
python3 scripts/fetch_sources.py \
  --catalog references/source-catalog.json \
  --cache .research-cache \
  --manifest .research-cache/recheck-manifest.json
```

`retrieved` 仅表示获取到非空内容，不代表内容已通过语义审核、仍有效或接口实测可用。哈希对应实际下载的原始响应；使用文本渲染时，它不是官方 HTML 原文的哈希。不要在本仓库中执行任何交易所授权示例或填入真实密钥。
