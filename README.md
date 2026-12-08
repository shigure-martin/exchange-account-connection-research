# 交易所账户一键连接与授权机制调研

面向已有仓位管理产品，评估如何让用户不再亲自生成、复制和管理 API Key 与 Secret，覆盖 Bybit、Binance、Hyperliquid 的官方机制、准入流程及凭证安全管理。

调研基准日：**2026 年 12 月 8 日，Asia/Shanghai**。这是公开资料研究与架构建议，不是已获交易所准入或已完成实盘集成的声明。

## 核心结论

| 交易所 | 推荐考察路线 | 需要特别注意 |
| --- | --- | --- |
| Bybit | 申请 API Broker 的正式 `scope=openapi` OAuth | 官方已公开商户申请、授权码兑换及取得用户 API Key/Secret 的完整主流程；不要误用只面向 AI 子账户的另一套 OAuth |
| Binance | OMS Toolkit / Fast API，加对应 OAuth 合作权限 | 旧 Link 页面已指向 OMS Toolkit；普通 Binance Login 不等于交易授权，Fast API 仍产生需托管的 API Key/Secret |
| Hyperliquid | 钱包连接加 `approveAgent` 批准专用 API wallet | 不是 OAuth；用户主钱包不交给平台，agent 私钥仍是高风险交易凭证；Builder fee approval 是另外的授权 |

**产品目标应是“用户无须处理交易密钥”，不是“服务端无需保存高风险凭证”。** 建议先做 Hyperliquid 测试网验证，同时推进 Binance 和 Bybit 商务准入；现有仓位能否被授权账户覆盖，必须作为首要验收项。

## 阅读导航

- [完整调研报告](docs/research-report.md)：横向比较、选型建议与迁移路径。
- [Bybit 专项](docs/exchanges/bybit.md)：正式 OpenAPI OAuth、Broker 准入、AI 路线区别和存量账户适配。
- [Binance 专项](docs/exchanges/binance.md)：OMS Toolkit、Fast API、OAuth 和登录权限的区别。
- [Hyperliquid 专项](docs/exchanges/hyperliquid.md)：代理钱包授权、撤权、nonce 与 Builder codes。
- [准入申请与验证清单](docs/admission-and-validation.md)：官方申请入口、商务问题和 PoC 验收标准。
- [凭证安全架构](docs/security-architecture.md)：KMS、密文存储、隔离签名、轮换与应急撤权。
- [官方来源索引](references/official-sources.md)：可追溯链接、证据等级与短引文。
- [来源目录](references/source-catalog.json)、[抓取清单](references/retrieval-manifest.json)、[访问限制记录](references/access-limitations.json)。

## 证据与使用范围

区分三种判断：**官方已公开**、**基于官方示例可观察**、**需商务或测试确认**。未公开的 scope、审批门槛、费用、接口参数或撤权语义不作为已知事实。

部分官方页面为动态页面或返回 HTTP 202 的访问验证。本仓库对相应页面使用 Jina Reader 读取公开官方 URL 的文本渲染，目录中保留原始官方 URL、实际获取 URL 与哈希；这不是直接访问成功，也不是官方对第三方渲染完整性的背书。关键合作条件仍需以交易所正式答复为准。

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
