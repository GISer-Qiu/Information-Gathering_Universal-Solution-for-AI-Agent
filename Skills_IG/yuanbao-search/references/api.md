# 元宝搜索 API 参考

## 端点

- URL：`https://api.wsa.cloud.tencent.com/Mcp`
- 方法：`POST`
- 协议：JSON-RPC 2.0 over Streamable HTTP
- 协议版本：MCP 2025-06-18
- 鉴权：HTTP 请求头 `Authorization: Bearer <WSA API KEY>`
- 工具：`SearchPro`

初始化请求不需要密钥，`tools/call` 需要密钥。未带密钥调用会返回 `UnauthorizedOperation`。

## 密钥

在腾讯云元宝搜索控制台创建 WSA API KEY，页面：

`https://console.cloud.tencent.com/wsapi/index?tab=apikey`

这不是腾讯云 SecretId/SecretKey。SecretId/SecretKey 是成对的，用于标准云 API 的 TC3 签名；WSA API KEY 是单个字符串，用于本 MCP 端点。

## 工具参数

| 参数 | 类型 | 必填 | 说明 |
| `Query` | string | 是 | 搜索词，UTF-8 不超过 1500 字节 |
| `Mode` | integer | 否 | 0 公开网页，1 优质权威垂直信源，2 混合；极速版不支持 |
| `Site` | string | 否 | 指定域名，例如 `zhihu.com`；或 `exclude:a.com\|b.com` 排除最多 5 个域名 |
| `Cnt` | string | 否 | 10、20、30、40、50；极速版不支持 |
| `Industry` | string | 否 | `gov`、`news`、`acad`、`finance`；极速版不支持 |
| `Freshness` | string | 否 | `dN`、`mN`、`yN`、`YYYY-MM-DD`、`YYYY-MM-DD,YYYY-MM-DD` |

## 请求示例

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "SearchPro",
    "arguments": {
      "Query": "广州 低空经济 政策",
      "Mode": 2,
      "Cnt": "10",
      "Freshness": "m3",
      "Industry": "news"
    }
  }
}
```

## 响应结构

MCP 返回的 `result.content[0].text` 是一个 JSON 字符串，内容形如：

```json
{
  "Response": {
    "Query": "广州 低空经济 政策",
    "Pages": [
      "{\"title\":\"标题\",\"url\":\"https://example.com/a\",\"date\":\"2026/10/23 10:00:00\",\"passage\":\"摘要\",\"content\":\"正文片段\",\"site\":\"站点\",\"score\":0.88,\"authority_level\":4}"
    ],
    "Version": "standard",
    "Msg": "",
    "RequestId": "xxxx"
  }
}
```

`Pages` 是字符串数组，每个元素都要再解析一次。`content` 在极速版不返回，`authority_level` 仅在旗舰版返回。

## 错误返回

```json
{
  "Response": {
    "Error": {
      "Code": "UnauthorizedOperation",
      "Message": "未授权操作。"
    },
    "RequestId": "xxxx",
    "Query": "????"
  }
}
```

错误响应中的 `Query` 可能显示为 `????`，以本地请求的查询词为准。

## 业务错误码

| 错误码 | 说明 |
| `InternalError` | 内部错误 |
| `InvalidParameter` | 参数错误 |
| `RequestLimitExceeded` | 请求次数超过频率限制 |
| `ResourceNotFound` | 用户资源未开通 |
| `ResourceUnavailable` | 用户资源不可用 |
| `UnauthorizedOperation` | 未授权操作 |

## 计费

来源：腾讯云元宝搜索计费概述，更新时间 2026-10-09。

| 服务版本 | 价格（元/千次调用） |
| 极速版 | 14 |
| 标准版 | 20 |
| 旗舰版 | 26 |

资源包：5 万次 950 元，100 万次 18,500 元，1000 万次 175,000 元，有效期 1 年。服务调用失败不计费。按量计费按日结算，次日出账单。

控制台活动专区可能发放免费额度，具体规则以控制台页面为准。

## 官方文档

- 产品文档：`https://cloud.tencent.com/document/product/1806`
- API 概览：`https://cloud.tencent.com/document/product/1806/121821`
- SearchPro：`https://cloud.tencent.com/document/api/1806/121811`
- MCP 广场：`https://cloud.tencent.com/developer/mcp/server/11764`
- 计费概述：`https://cloud.tencent.com/document/product/1806/121798`
