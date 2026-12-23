# 第 3 周 · 调试与 HTTP / SQL 基础

## 要交什么

- 动手：用 `curl -v` 请求一个网站，在浏览器开发者工具的「网络」面板里看请求头和状态码
- SQL 之母（中文、闯关式、浏览器里直接写）：做完基础语法，进阶一直做到分组和关联查询

## 我的说明

### 1. 我做了什么
本周完成了两项练习：
1. **HTTP 请求与抓包对照**：分别在 WSL2 终端（`curl -v`）和浏览器开发者工具「网络」面板中请求 `https://example.com`，查看并对比了代理隧道、TLS 握手、HTTP/2 伪标头、请求头/响应头及状态码。
2. **SQL 之母闯关练习**：在浏览器中完成了基础语法与进阶（含分组和关联查询）练习，并一路通关至最后一关。

### 2. `curl -v` 实验记录与截图

使用 `curl -v -o /dev/null https://example.com` 丢弃正文、保留握手与报文头信息，核心输出节选如下：

```text
* Uses proxy env variable https_proxy == '[http://127.0.0.1:7897](http://127.0.0.1:7897)'
* Connected to 127.0.0.1 (127.0.0.1) port 7897
> CONNECT example.com:443 HTTP/1.1
> Host: example.com:443
> User-Agent: curl/8.5.0
> Proxy-Connection: Keep-Alive
>
< HTTP/1.1 200 Connection established
<
* SSL connection using TLSv1.3 / TLS_AES_256_GCM_SHA384 / X25519 / id-ecPublicKey
* ALPN: server accepted h2
*  SSL certificate verify ok.
* [HTTP/2] [1] [:method: GET]
* [HTTP/2] [1] [:scheme: https]
* [HTTP/2] [1] [:authority: example.com]
* [HTTP/2] [1] [:path: /]
* [HTTP/2] [1] [user-agent: curl/8.5.0]
* [HTTP/2] [1] [accept: */*]
> GET / HTTP/2
> Host: example.com
> User-Agent: curl/8.5.0
> Accept: */*
>
< HTTP/2 200
< date: Wed, 23 Dec 2026 09:07:32 GMT
< content-type: text/html; charset=utf-8
< server: cloudflare
< last-modified: Tue, 22 Dec 2026 17:31:19 GMT
< allow: GET, HEAD
< accept-ranges: bytes
< age: 7
< cf-cache-status: HIT
< cf-ray: a6e6376ddff39b41-HKG
< alt-svc: h3=":443"; ma=86400
<
100   577    0   577    0     0   2943      0 --:--:-- --:--:-- --:--:--  2958
```

**代理隧道与 TLS 握手：**
![curl 代理与 TLS 握手](./curl_01_handshake.png)

**响应头与原始 HTML 正文：**
![curl 响应头与 HTML 正文](./curl_02_response_body.png)

**`curl -v -o /dev/null` 请求/响应头与传输统计：**
![curl 请求与响应头](./curl_03_headers_only.png)

### 3. 浏览器「网络」面板截图

在开发者工具中先开启「网络」面板、勾选「禁用缓存」、筛选「文档」，访问 `https://example.com` 后点击 `example.com` 查看「标头」：

**常规与请求标头：**
![浏览器常规与请求标头](./devtools_request.png)

**常规与响应标头：**
![浏览器常规与响应标头](./devtools_response.png)

### 4. HTTP 关键对照与发现

| 对比项 | `curl -v` 输出 | 浏览器「网络 → 标头」 | 原因说明 |
| :--- | :--- | :--- | :--- |
| **状态码** | 先 `HTTP/1.1 200 Connection established`，后 `HTTP/2 200` | `200 OK` | 前一个 `200` 是本地代理 `127.0.0.1:7897` 建立隧道的响应；后一个 `200` 才是目标服务器返回的真实状态码 |
| **协议与伪标头** | `:method: GET`、`:scheme: https`、`:authority: example.com`、`:path: /` | 同左 | 双方均通过 ALPN 协商使用 HTTP/2，用 `:authority` 代替 HTTP/1.1 的 `Host` |
| **请求头差异** | 较精简（含 `User-Agent: curl/8.5.0`、`Accept: */*` 等） | 携带完整 `Accept`、`Accept-Encoding: gzip, deflate, br, ...` 等更多字段 | 浏览器会自动附带内容协商、缓存与安全相关请求头 |
| **压缩与大小** | 未发 `Accept-Encoding`，无 `content-encoding`，接收正文 `577` 字节 | 响应头含 `Content-Encoding: br`，已传输 `0.4 kB` | 浏览器请求了 Brotli 压缩，传输体积更小 |
| **节点与缓存** | `cf-cache-status: HIT`、`cf-ray: ...-HKG` | `Cf-Cache-Status: HIT`、`Cf-Ray: ...-HKG` | 均通过同一代理出口 `127.0.0.1:7897` 命中 Cloudflare 香港节点缓存 |
| **页面内容** | 仅返回原始英文 HTML（含 `<script src=/s.js></script>`） | 显示图标及中、英、阿、法、俄、西等多语言文字 | `curl` 只下载响应正文不执行 JS；浏览器会加载并执行 `/s.js` 渲染完整页面 |

### 5. SQL 之母通关截图

**基础语法阶段截图：**
![SQL 之母基础语法](./sql_mother_basic.png)

**进阶最后一关通关截图：**
![SQL 之母最后一关通关截图](./sql_mother_advanced.png)

### 6. 遇到的问题与解决
- **HTML 正文刷屏**：直接执行 `curl -v` 会输出整段 HTML，加上 `-o /dev/null` 后只保留连接与报文头信息，方便对照查看。
- **初次抓包漏看请求头**：最初只停留在请求列表看到状态码 `200`；点击 `example.com` 并折叠「响应标头」后，才能在同一屏里同时展示「常规」和「请求标头」。
