# Travel Journal Share CW2 交接文档

更新时间：2026 年 12 月 2 日  
项目目录：`/Users/jackey/Desktop/cloudnative/Cloud-Native-CW1`

## 1. 项目目标

本项目是 COM682 CW2 的 Travel Journal Share。用户可以上传旅行照片或短视频，填写标题和描述，并查看、搜索、编辑、删除媒体记录。

目标 Azure 架构：

```text
Browser
  ↓
Azure Static Website
  ↓
Logic Apps REST API
  ├── Azure Blob Storage：保存图片和视频二进制文件
  ├── Cosmos DB：保存媒体元数据
  ├── Azure Function：提供高级处理接口
  └── Azure AI Translator：翻译旅行描述
```

CW2 要求完整 CRUD：

```text
POST   /assets       创建资产
GET    /assets       获取全部资产
GET    /assets/{id}  获取单条资产
PUT    /assets/{id}  更新标题和描述
DELETE /assets/{id}  删除资产及关联 Blob
```

提交截止时间为 2027 年 1 月 6 日星期三中午 12:00。视频最长 5 分钟。

## 2. 当前已完成内容

### 前端和本地原型

- 本地静态前端：`prototype/static/index.html`
- 页面逻辑：`prototype/static/app.js`
- 页面样式：`prototype/static/style.css`
- 本地 API：`prototype/server.py`
- 本地数据：SQLite 和 `prototype/data/`
- 已支持创建、列表、单条获取、编辑、删除
- 已增加按标题或描述搜索
- 已增加图片和视频筛选
- 已增加翻译按钮
- 已增加 `/health` 健康检查
- 已增加 CORS 响应头

本地运行：

```bash
cd /Users/jackey/Desktop/cloudnative/Cloud-Native-CW1/prototype
python3 server.py
```

浏览器打开：`http://127.0.0.1:8000/`

### Azure 相关代码和文档

- Azure Function：`azure/function_translate/function_app.py`
- Function 配置：`azure/function_translate/function.json`
- Function 依赖：`azure/function_translate/requirements.txt`
- Logic Apps 接口约定：`azure/logic-apps/assets-api-contract.json`
- Azure DevOps Pipeline：`azure-pipelines.yml`
- API 说明：`docs/API_ENDPOINTS.md`
- 测试说明：`docs/TESTING_SUMMARY.md`
- CW2 实现说明：`docs/CW2_IMPLEMENTATION.md`
- 简略 Azure 步骤：`docs/AZURE_NEXT_STEPS.md`

## 3. 尚未完成的工作

这些项目需要在 Azure 门户或 Azure DevOps 中完成：

1. 创建 Resource Group。
2. 创建 Storage Account 和 Blob Container。
3. 建立 Cosmos DB 数据库和容器。
4. 建立五个 Logic Apps REST 工作流。
5. 创建 Azure Function App 和 Translator 资源。
6. 将前端静态网站发布到 Azure Storage Static Website。
7. 把 GitHub 连接到 Azure DevOps Pipeline。
8. 用真实 Azure URL 测试五个 CRUD 接口。
9. 录制 5 分钟以内的视频。

## 4. Azure 命名建议

名称必须全局唯一的资源建议使用自己的缩写，例如 `jb`：

| 资源 | 建议名称 | 备注 |
|---|---|---|
| Resource Group | `rg-traveljournal-cw2` | 统一管理资源 |
| Storage Account | `sttraveljournaljb` | 只能使用小写字母和数字 |
| Blob Container | `media` | 建议保持私有 |
| Cosmos DB | `cosmos-traveljournal-jb` | 记录元数据 |
| Cosmos Database | `traveljournal` | 项目数据库 |
| Cosmos Container | `assets` | 分区键先用 `/id` |
| Function App | `func-traveljournal-jb` | Translator 接口 |
| Translator | `translator-traveljournal-jb` | 高级功能 |
| Logic Apps | `la-assets-create-jb` 等 | 每个操作一个工作流 |

名称已经存在时，在末尾加入自己的学号或随机数字。不要把访问密钥写进 GitHub、Markdown 或视频画面中。

## 5. Azure 部署顺序

### 第一步：创建 Resource Group

1. 登录 Azure Portal：<https://portal.azure.com>。
2. 搜索 `Resource groups`。
3. 选择 `Create`。
4. 选择订阅。
5. Resource group 填：`rg-traveljournal-cw2`。
6. Region 选择课程要求或离你最近的区域，例如 `UK South`。
7. 选择 `Review + create`，再选择 `Create`。

后续所有资源都放在这个 Resource Group 中，便于查看和删除。

### 第二步：创建 Storage Account

1. 搜索 `Storage accounts`，选择 `Create`。
2. 选择订阅和 `rg-traveljournal-cw2`。
3. Storage account name 填一个全局唯一的名称，例如 `sttraveljournaljb`。
4. Performance 选择 `Standard`。
5. Redundancy 选择课程允许的最低成本选项，例如 `Locally-redundant storage (LRS)`。
6. 在 `Advanced` 中保持默认，除非课程 Lab 指定其他设置。
7. 选择 `Review + create`，检查通过后选择 `Create`。
8. 创建完成后打开 Storage Account，记录：
   - Storage account name
   - Blob service endpoint
   - 静态网站地址（稍后开启后出现）

### 第三步：创建 Blob Container

1. 打开 Storage Account。
2. 左侧选择 `Data storage` → `Containers`。
3. 选择 `+ Container`。
4. Name 填：`media`。
5. Public access level 选择 `Private (no anonymous access)`。
6. 选择 `Create`。
7. 打开 `media` 容器，确认可以进入空容器页面。

CW2 中的文件应该由 Logic Apps 使用连接器写入 Blob。不要让前端直接持有 Storage Account key。

### 第四步：开启静态网站

1. 在 Storage Account 左侧选择 `Data management` → `Static website`。
2. 选择 `Enabled`。
3. Index document name 填：`index.html`。
4. Error document path 填：`index.html`。
5. 保存。
6. 记下 Primary endpoint。
7. 后续把 `prototype/static/index.html`、`app.js` 和 `style.css` 上传到系统生成的 `$web` 容器。

### 第五步：创建 Cosmos DB

1. 搜索 `Azure Cosmos DB`，选择创建 `Azure Cosmos DB for NoSQL`。
2. 选择同一个订阅和 Resource Group。
3. Account name 使用全局唯一名称，例如 `cosmos-traveljournal-jb`。
4. 选择课程允许的容量模式。开发和演示阶段优先选择成本较低的选项。
5. 创建完成后进入 `Data Explorer`。
6. 创建数据库：`traveljournal`。
7. 创建容器：`assets`。
8. 初始 partition key 使用 `/id`，与当前 JSON 记录中的 `id` 一致。
9. 保存 Cosmos DB endpoint 和连接信息到安全位置，只在 Logic Apps 的连接配置中使用。

建议文档结构：

```json
{
  "id": "asset-uuid",
  "title": "Mountain walk",
  "description": "A short description",
  "mediaType": "image/jpeg",
  "fileName": "mountain.jpg",
  "blobName": "asset-uuid/mountain.jpg",
  "uploadedAt": "2026-12-02T10:00:00Z"
}
```

## 6. Logic Apps 工作流交接要求

每个工作流使用 HTTP trigger，并在最后返回 JSON 响应。建议分别创建：

- `la-assets-create-jb`
- `la-assets-list-jb`
- `la-assets-get-jb`
- `la-assets-update-jb`
- `la-assets-delete-jb`

### POST 创建

顺序：

1. HTTP trigger 接收标题、描述、文件名、MIME 类型和文件内容。
2. 验证标题、文件类型和文件大小。
3. 生成唯一 `id`。
4. 将文件写入 `media` Blob Container。
5. 将元数据写入 Cosmos DB。
6. 返回 `201` 和完整 JSON 记录。
7. 如果 Cosmos DB 写入失败，删除刚刚写入的 Blob，避免孤立文件。

### GET 全部

1. HTTP trigger。
2. 使用 Cosmos DB 查询读取 `assets` 容器。
3. 可按 `q` 参数过滤标题或描述。
4. 返回 JSON 数组。

### GET 单条

1. 从 URI 读取 `id`。
2. 使用 Cosmos DB Get document。
3. 找不到时返回 `404`。
4. 找到时返回元数据和可访问的媒体定位信息。

### PUT 更新

只更新：

- `title`
- `description`

不要因为编辑标题而重新上传 Blob。找不到记录时返回 `404`。

### DELETE 删除

1. 读取 Cosmos DB 文档。
2. 删除关联 Blob。
3. 删除 Cosmos DB 文档。
4. 返回删除结果。
5. 找不到记录时返回 `404`。

如果课程 Lab 的删除顺序与此不同，以 Lab 8 的实际操作为准，并在视频中说明。

## 7. Azure Function 和 Translator

Function 源码位于：`azure/function_translate/`。

创建 Function App 后配置以下 Application settings：

```text
TRANSLATOR_ENDPOINT=https://<translator-name>.cognitiveservices.azure.com
TRANSLATOR_KEY=<secret>
TRANSLATOR_REGION=<region>
```

部署 Function 后使用 POST 测试：

```json
{
  "text": "A mountain walk",
  "targetLanguage": "es"
}
```

预期返回：

```json
{
  "sourceText": "A mountain walk",
  "targetLanguage": "es",
  "translatedText": "..."
}
```

不要在截图或视频中暴露 `TRANSLATOR_KEY`。

## 8. CI/CD 交接要求

1. 将 `Cloud-Native-CW1` 推送到 GitHub。
2. 在 Azure DevOps 创建 Project。
3. 选择 `Pipelines` → `New pipeline`。
4. 选择 GitHub。
5. 选择项目仓库。
6. 选择 `Existing Azure Pipelines YAML file`。
7. 选择 `/azure-pipelines.yml`。
8. 运行 Pipeline。
9. 确认以下步骤成功：
   - Run API tests
   - Check Python sources
   - Package application
   - Publish build artifact
10. 在视频中展示成功的 Pipeline run 和 `travel-journal-build` artifact。

## 9. 本地验证命令

```bash
cd /Users/jackey/Desktop/cloudnative/Cloud-Native-CW1
python3 -m compileall -q prototype azure/function_translate
python3 -m unittest discover -s tests -v
node --check prototype/static/app.js
```

如果本机的 HTTP 服务测试无法启动，先单独运行语法检查，再在 Azure 部署后用 Postman 对真实 Logic Apps URL 进行 CRUD 验证。视频中只展示已经实际成功的结果。

## 10. 提交前检查清单

- [ ] Storage Account 已创建
- [ ] `media` Blob Container 已创建
- [ ] Static Website 已开启
- [ ] Cosmos DB、数据库和 `assets` 容器已创建
- [ ] Logic Apps 五个 CRUD 接口可访问
- [ ] Blob 中能看到上传文件
- [ ] Cosmos DB 中能看到对应元数据
- [ ] GET 单条、PUT、DELETE 已测试
- [ ] Azure Function 已部署
- [ ] Translator 翻译已成功
- [ ] GitHub 和 Azure DevOps Pipeline 已连接
- [ ] Pipeline 成功并生成 artifact
- [ ] 前端已改成 Azure API URL
- [ ] 浏览器端 CRUD 已测试
- [ ] 视频不超过 5 分钟
- [ ] 视频中没有暴露密钥
- [ ] 代码和提交材料已整理

## 11. 交接时需要提供的变量

继续操作时，需要把以下值填入自己的安全笔记，不要提交到 Git：

```text
AZURE_SUBSCRIPTION_ID=
AZURE_RESOURCE_GROUP=rg-traveljournal-cw2
AZURE_REGION=
AZURE_STORAGE_ACCOUNT=
AZURE_BLOB_ENDPOINT=
COSMOS_ENDPOINT=
COSMOS_DATABASE=traveljournal
COSMOS_CONTAINER=assets
LOGIC_APP_CREATE_URL=
LOGIC_APP_LIST_URL=
LOGIC_APP_GET_URL=
LOGIC_APP_UPDATE_URL=
LOGIC_APP_DELETE_URL=
TRANSLATOR_ENDPOINT=
FUNCTION_TRANSLATE_URL=
FRONTEND_STATIC_URL=
```

## 12. 当前接手后的第一步

先完成第 5 节中的 Storage Account、`media` Container 和 Static Website。完成后记录 Storage Account 名称、Blob endpoint 和静态网站 endpoint，再继续 Cosmos DB。每完成一个资源就使用第 10 节清单打勾，并保存 Azure Portal 的资源名称和测试结果。
