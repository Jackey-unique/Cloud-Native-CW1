# COM682 CW2 录屏脚本

**Travel Journal Share · 目标时长 4 分 40 秒**。按时间段操作页面，英文口播可以直接念。最后留 20 秒给页面加载和切换。

## 开录前准备

- 用 Edge InPrivate 打开网站，确认 **The collection** 能加载。第 2 段使用桌面上的 `8111.jpg_wh860.jpg`。若想展示视频，提前上传一段可公开演示的短 MP4，并确认能播放。[线上网站](https://traveljournal.z1.web.core.windows.net/)
- 预开 Azure Portal 的资源组 `rg-travel-journal-cw1`、`traveljournal` 存储账户的 `assets` 容器、`jackey → Data Explorer → traveljournal → assets → Items`、`traveljournal-translate-func` 的函数列表，以及 `traveljournal-translator` 的 **Overview**。
- 预开 Pipeline 运行页，定位 **Jobs → Job → Publish build artifact**。录制时展示 `#20261202.1`、绿色状态和 `travel-journal-build`。 [Pipeline 运行结果](https://dev.azure.com/Yuan-B/Cloud_Native/_build/results?buildId=1&view=results)
- 在 Postman 点 **Import → Files**，选择一次 [CW2_VIDEO.postman_collection.json](/C:/Users/18712/Desktop/cloud-native-cw1/Cloud-Native-CW1/docs/CW2_VIDEO.postman_collection.json)。左侧会出现 **Travel Journal CW2 - Video Demo**，里面六个请求的完整 URL、方法和正文都已填好。录制时按第 2 段在网站上传照片，第 4 段按顺序发送 **02** 和 **03**，Postman 会自动带入这次上传的记录 ID。若 02 没选中，把记录 `id` 粘到集合 **Variables** 的 `assetId` 当前值即可，03–06 会直接使用。

- 用 Panopto Capture 录屏，条件允许时开启摄像头。演示 API URI 时直接展示集合里的请求地址和文末的路径清单。签名回调 URL、函数密钥和 Translator 密钥留在录制画面之外。

## 1. 0:00–0:20 介绍项目

**页面**　Travel Journal 首页

**操作**　短暂停留在首页，再点 **Share a memory**。

**确认画面**　网站标题、Azure 静态网站域名和上传表单。

**英文口播**

Hi, I’m Boyu Yuan. This is Travel Journal Share, my COM682 Cloud Native Development project. The live application lets users share travel photos and short videos, manage their entries, and translate descriptions.

## 2. 0:20–0:55 上传照片

**页面**　Travel Journal → Share a memory

**操作**　标题填 `CW2 Mountain Walk`，描述填 `A mountain walk under clear skies`，选择桌面上的 `8111.jpg_wh860.jpg`，点 **Publish memory**。

**确认画面**　显示 `Memory published.`，随后列表中出现带图片的新记录。

**英文口播**

I’ll create an entry with a photo, title, and description. The IUPS workflow writes the image to Azure Blob Storage and the metadata to Cosmos DB. The new entry appears in the collection.

## 3. 0:55–1:20 浏览、搜索和筛选

**页面**　Travel Journal → The collection

**操作**　点 **Refresh collection**，在 **Search memories** 搜 `CW2 Mountain Walk`，再选 **Type → Images**。如果已预上传 MP4，可清空搜索、选 **Videos**，播放几秒后切回测试图。

**确认画面**　先看到列表，再看到搜索结果和媒体筛选。

**英文口播**

RAI retrieves the collection. I can search by title or description and filter images and videos. Here I’m narrowing the collection to the entry I just created.

## 4. 1:20–1:50 查询单条记录

**页面**　Postman → Collections → Travel Journal CW2 - Video Demo

**操作**　打开 **02 List and select web upload**，点 **Send**。看到 **Demo upload selected** 测试通过后，打开 **03 Get selected record**，再点 **Send**。第二条请求会自动使用刚选中的 ID。第 02 条会选中最近 7 天内标题以 `CW2` 开头的最新图片记录，文件名 `8111.jpg_wh860.jpg` 的记录优先，所以标题写成 `CW2 mountain` 也能选中。

**确认画面**　`200 OK`，返回一个对象。指给观众看 `id`、`title` 和 `blobName`。

**英文口播**

This GET request retrieves one asset by ID. The Azure Function calls the RIPS workflow, which reads the Cosmos DB document. The response shows the title and the Blob name that links this record to its file.

## 5. 1:50–2:20 编辑和翻译

**页面**　Travel Journal → 刚上传的测试卡片

**操作**　点 **Edit**，标题改为 `CW2 Mountain Walk Edited`，描述改为 `A morning walk in the mountains`。保存后等卡片更新，再点 **Translate**。

**确认画面**　卡片显示新标题、新描述和西语译文，原图仍显示。

**英文口播**

UIPS updates the title and description while keeping the same image. The Translate button sends the description to an HTTP-triggered Azure Function. Azure AI Translator returns the Spanish text, which appears on the card.

## 6. 2:20–3:05 展示 Azure 资源

**页面**　Azure Portal → 资源组、Blob、Cosmos DB、Function App 和 Translator

**操作**　打开资源组展示五个 Logic Apps，再依次显示 Blob 的 `assets` 文件和 Cosmos DB **Items** 中同 ID 的文档。快速切到 Function 列表和 Translator **Overview**。

**确认画面**　同一个 ID 或 `blobName` 把 Blob 和文档对应起来。画面分别出现 Function App 与 Translator。

**英文口播**

These five Logic Apps implement the REST operations. Blob Storage holds the media and Cosmos DB holds the metadata. In CW2, I added a Python Azure Function between the browser and the workflows. It keeps the callback signatures on the server and uses a managed identity to read private media. Azure AI Translator is the second advanced feature.

## 7. 3:05–3:35 删除测试记录

**页面**　Travel Journal → 刚编辑的测试卡片

**操作**　点 **Delete** 并确认，再点 **Refresh collection**。时间允许时切回 Cosmos DB 和 Blob 容器刷新，核对刚才的 ID。

**确认画面**　测试卡片消失。若展示 Azure，指给观众看对应文档和文件已移除。

**英文口播**

DIPS deletes the media file and its Cosmos DB document. After I confirm the deletion and refresh, the test entry is gone from the collection.

## 8. 3:35–4:15 展示构建结果

**页面**　Azure DevOps → 构建 #20261202.1

**操作**　打开运行 `#20261202.1` 的 **Jobs**，展示绿色的测试、检查、打包和发布步骤，再点 **Publish build artifact**。

**确认画面**　同一运行显示 GitHub `main`、成功状态和 `travel-journal-build`。

**英文口播**

Azure DevOps builds the project from the GitHub main branch. This run passed the API tests and the Python and JavaScript checks. It packaged the application and published the travel-journal-build artifact.

## 9. 4:15–4:40 结束和 AI 使用说明

**页面**　Travel Journal 首页

**操作**　切回首页，镜头停在网站标题。

**确认画面**　网站标题和最终页面。

**英文口播**

The deployed application connects the travel journal interface to Azure storage, metadata, REST workflows, and translation. I used Codex to help adapt the frontend, write the Azure Function integration, and troubleshoot and test the deployment. Thank you for watching.

## 演示时可放在屏幕上的 API 路径

Postman 集合已填好 Function App 域名。第 01 条可用内置样例在 Postman 彩排上传，第 04 至 06 条已填好编辑、翻译和删除请求。正式录制仍按上面的页面指示操作。第 06 条会删除当前选中的演示记录，在用同一条记录做网页演示时留到最后。路径中的 `{id}` 由集合自动填入，也可在集合 **Variables** 中手动填写 `assetId`。

- **创建**　`POST /api/journal/assets` → IUPS · `traveljournal-iups`
- **列表**　`GET /api/journal/assets` → RAI · `travel-journal`
- **详情**　`GET /api/journal/assets/{id}` → RIPS · `traveljournal-rips`
- **更新**　`PUT /api/journal/assets/{id}` → UIPS · `traveljournal-uips`
- **删除**　`DELETE /api/journal/assets/{id}` → DIPS · `traveljournal-dips`
- **翻译**　`POST /api/journal/translate` → `traveljournal-translate-func` 调用 Azure AI Translator

如果 Azure 页面加载慢，优先保留 CRUD、两个高级功能和 Pipeline 的镜头，略过额外的 MP4 播放和删除后的 Portal 刷新。录完核对总时长低于 5 分钟，再通过 Blackboard Ultra 提交。
