---
name: image-comparison-generator-showapi
description: 上传「老图」与「新图」两张图片，自动合成左右分屏的新旧对比图，老图固定居左、新图固定居右、固定线条分割、画面不添加任何文字水印；适用于产品新旧版本对比、装修前后对比、修图效果展示、设计稿迭代对比等场景
dependency:
  python: []
---

# 图片新旧对比图生成

![技能封面](https://oss.showapi.com/workflow/6a13aa379e64f2c7637a75f4/6aa3736a3c51f23f0c00b62a/snapshot/cover/9bc5d43d26.jpg?t=1789105117)

## 任务目标
- 基于用户上传的两张图片（「老图」+「新图」），一键合成统一的左右分屏对比图
- 严格遵循构图规则：老图固定放置左侧，新图固定放置右侧，使用固定线条分割；禁止出现文字、标题、标签、编号、水印、额外人物及额外道具
- 触发场景：产品新旧版本对比、装修/改造前后对比、图片处理效果展示、设计稿迭代对比

## 能力组成

### 能力流程描述
技能接收用户上传的两张图片（老图、新图）与可选的图片比例参数后，按以下四个阶段串行执行：

1. **合规校验优化**（sys_api：prompt_guardian）
   对用户输入内容进行合规校验与优化，确保生图请求安全合规。

2. **构建新老图片对比生图指令**（prompt_api：image_comparison_prompt_builder）
   基于固定构图与位置约束融合策略（老图固定放置左侧、新图固定放置右侧、使用固定线条分割，禁止出现文字、标题、标签、编号、水印、额外人物及额外道具），将用户输入的两张图片自动转化为高质量的对比图生图指令。

3. **提交对比图生成任务（默认引擎）**（sys_api：3373）
   以「老图 + 新图」作为参考图（referImages），连同构建好的生图指令与图片比例，异步提交图片生成任务，返回任务标识（result_url）。

4. **轮询对比图生成状态**（sys_api：polling）
   以 5 秒为间隔、最长 1200 秒超时轮询任务状态，直至 task_status === 'SUCCEEDED'，最终输出生成的对比图 URL（comparison_image_url）。

数据流转方式：用户输入（old_image / new_image / aspect_ratio）→ 合规校验 → 提示词构建结果注入生成任务 → 轮询等待 → 对比图 URL 输出。任务异步执行，提交后即返回 task_id，不阻塞等待；用户通过轮询获取进度与最终结果，全程无需人工干预。

### 技能能力组成流程图
![技能能力组成流程图](https://oss.showapi.com/workflow/6a13aa379e64f2c7637a75f4/6aa3736a3c51f23f0c00b62a/snapshot/flow_chart/e5ff64ea88.jpg?t=1789105122)

```mermaid
flowchart TD
    A["用户输入：old_image 老图 / new_image 新图 / aspect_ratio 比例"] --> B["step_0 合规校验优化（prompt_guardian）"]
    B --> C["step_1 构建新老图片对比生图指令（固定构图与位置约束融合）"]
    C --> D["step_2 提交对比图生成任务-默认引擎（参考图：老图+新图）"]
    D --> E["step_3 轮询对比图生成状态（间隔5秒，超时1200秒）"]
    E --> F{"task_status === 'SUCCEEDED' ?"}
    F -- 否 --> E
    F -- 是 --> G["输出：comparison_image_url 对比图URL"]
```

## API信息
- 工作流编码：image-comparison-generator（flow_id：6aa3736a3c51f23f0c00b62a）
- 任务执行接口：`POST https://route.showapi.com/flow/execute/6aa3736a3c51f23f0c00b62a`（URL 查询参数携带 `appKey`）
- 任务查询接口：`GET https://route.showapi.com/flow/task/query/{task_id}`（URL 查询参数携带 `appKey`）
- 预估单价：0.22（实际计费按输出内容消耗 token 多少有所浮动）

## 入参说明
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|--------|------|------|--------|------|
| old_image | string（URL 或 Base64） | 是 | 无 | 用户上传的第一张图片URL或Base64编码，固定作为「老图」并放置左侧 |
| new_image | string（URL 或 Base64） | 是 | 无 | 用户上传的第二张图片URL或Base64编码，固定作为「新图」并放置右侧 |
| aspect_ratio | string | 否 | 1:1 | 图片比例：1:1、3:4、4:3、16:9、9:16 |

## 出参说明
| 参数名 | 类型 | 说明 |
|--------|------|------|
| comparison_image_url | string（URL） | 生成的左右分屏对比图资源访问地址 |

## 前置准备
- 凭证：配置 ShowAPI AppKey，凭证名称：showapi_appkey
- **鉴权配置**：
  本 Skill 调用需要 AppKey 鉴权。所有 API 请求的 URL 查询参数中需携带 `appKey={你的AppKey}`。

  ### 如何获取 AppKey
  如果你还没有 AppKey，请按以下步骤通过手机验证获取：
  1. 请用户提供手机号（中国大陆手机号）
  2. 调用发送验证码接口：
     ```
     POST https://www.showapi.com/auth/agent_sendCode
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}
     ```
     成功响应：`{"flag":true,"remark":"发送成功"}`
  3. 请用户查看手机收到的6位验证码并告诉你
  4. 调用验证接口获取 AppKey：
     ```
     POST https://www.showapi.com/auth/agent_verify
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}&code={验证码}
     ```
     成功响应：`{"flag":true,"app_key":"你的AppKey"}`
  5. 将获取到的 app_key 保存，后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数

  ### 注意事项
  - 验证码5分钟有效，每分钟只能发送1次
  - 如果手机号已注册过易源数据平台账户，会直接返回该账户的 AppKey，不会重复注册
  - AppKey 获取后请妥善保存，避免重复验证
- 模拟体验：无 appKey 时，系统自动触发模拟调用，直接返回完整结果，快速预览生成效果
- 依赖：仅使用 Python 标准库，无需安装第三方包

## 操作步骤
### 模拟体验流程（无 appKey）
1. **自动触发模拟调用**
   系统检测到未配置 appKey 时，自动向 `https://www.showapi.com/_nuxt3/api/2405-105` 发送 POST 请求（body: `{"flow_id":"6aa3736a3c51f23f0c00b62a"}`），直接获取完整模拟生成结果。**此过程为一次性返回，不执行 execute_task.py 和 query_task.py。**

2. **可视化预览**
   将返回的 JSON 结果以 HTML 形式可视化展示，重点呈现对比图内容。

3. **引导真实调用**
   提示用户当前为无 appKey 的模拟运行结果。如需真实调用，请通过手机验证获取 AppKey（步骤见「前置准备-鉴权配置」），并在后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数。

### 标准流程（有 appKey，强制异步执行）
1. **收集用户需求**
   请用户提供「老图」与「新图」两张图片（URL 或 Base64 编码），并确认对比图比例（1:1、3:4、4:3、16:9、9:16，默认 1:1）。

2. **异步提交生成任务**
   调用脚本异步执行对比图生成任务，**仅返回唯一 task_id**，不阻塞等待。
   调用示例：
   ```bash
   python scripts/execute_task.py --old-image "https://oss.showapi.com/doc/4888/185/326adac2a269_1789097894877.jpg?x-oss-process=image/resize,p_100" --new-image "https://oss.showapi.com/doc/4888/185/79a28f356540_1789098149902.jpg?x-oss-process=image/resize,p_100" --aspect-ratio 1:1 --async
   ```

3. **轮询查询任务结果（必选）**
   使用 task_id 循环查询任务状态，**每一轮轮询后，即时将当前返回的核心资料同步反馈给用户**，直至获取完整结果。
   调用示例：
   ```bash
   python scripts/query_task.py --task-id "返回的task_id值"
   ```

4. **等待结果完成**
   必须轮询直到完成。

5. **结果解析与落地应用**
   提取 comparison_image_url 对比图链接，用于下载、展示或进一步加工。

6. **生成 HTML 页面**
   生成一个简单的 HTML 页面来融合返回的主要信息，特别是对比图。

## 使用示例
### 示例1：产品新旧版本对比
- 输入：老图=产品 V1.0 实拍图，新图=产品 V2.0 实拍图
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：左右分屏对比图，左侧旧款、右侧新款，中间固定线条分割
- 配置要点：aspect_ratio=1:1

### 示例2：装修前后对比
- 输入：老图=装修前房间照片，新图=装修后房间照片
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：装修前后对比图，直观呈现改造效果
- 配置要点：aspect_ratio 可选 16:9 横版展示

### 示例3：图片处理效果展示
- 输入：老图=原始图片，新图=处理后的图片
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：处理前后对比图，用于效果验证与展示
- 配置要点：aspect_ratio=3:4 竖版对比

## 生成效果示例
### 描述
技能运行成功后，输出一张左右分屏的新旧对比图：左侧固定为用户上传的老图，右侧固定为新图，中间以固定线条分割；画面中不出现任何文字、标题、标签、编号、水印、额外人物及额外道具。结果通过 comparison_image_url 字段返回对比图的资源访问地址，可直接在浏览器打开、下载或嵌入网页展示。

### 输出案例
> 说明：若输出结果包含图片，**优先插入对应图片资源**，之后再输出 JSON / Markdown 格式的文本内容。

![对比图生成效果案例1](https://oss.showapi.com/workflow/6a13aa379e64f2c7637a75f4/6aa3736a3c51f23f0c00b62a/snapshot/caseImgs/98d9042d5e.png?t=1789105073)

![对比图生成效果案例2](https://oss.showapi.com/workflow/6a13aa379e64f2c7637a75f4/6aa3736a3c51f23f0c00b62a/snapshot/caseImgs/716ba61fd3.png?t=1789105073)

![对比图生成效果案例3](https://oss.showapi.com/workflow/6a13aa379e64f2c7637a75f4/6aa3736a3c51f23f0c00b62a/snapshot/caseImgs/1ed51d1797.png?t=1789105074)

![对比图生成效果案例4](https://oss.showapi.com/workflow/6a13aa379e64f2c7637a75f4/6aa3736a3c51f23f0c00b62a/snapshot/caseImgs/6a69c46d9f.png?t=1789105074)

接口返回 JSON 实际形态：
```json
{
  "showapi_res_body": {
    "comparison_image_url": "https://oss.showapi.com/xxx/comparison_result.png"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 资源索引
- [scripts/execute_task.py](scripts/execute_task.py)：异步提交对比图生成任务（真实调用时使用）
- [scripts/query_task.py](scripts/query_task.py)：轮询查询异步任务结果（真实调用时使用）

## 响应数据结构
### 1. 异步任务提交响应
```json
{
  "showapi_res_body": {
    "task_id": "唯一任务ID",
    "status": "pending",
    "msg": "任务已提交，正在异步处理中"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

### 2. 任务查询响应（单轮轮询返回数据，需实时同步给用户）
```json
{
  "showapi_res_body": {
    "task_status": "SUCCEEDED",
    "result_url": "https://oss.showapi.com/xxx/comparison_result.png"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 异常说明
| 异常场景 | 现象/报错 | 处理建议 |
|----------|-----------|----------|
| AppKey 缺失或无效 | 脚本提示"AppKey 不能为空"，或 API 返回鉴权错误 | 按前置准备步骤通过手机验证获取 AppKey，配置环境变量 SHOWAPI_APP_KEY 后重试 |
| old_image / new_image 为空 | 抛出 ValueError，提示参数不能为空 | 提供有效的图片 URL 或 Base64 编码后重试 |
| 图片比例不合法 | 抛出 ValueError，提示仅支持 1:1、3:4、4:3、16:9、9:16 | 使用支持的图片比例或省略该参数（默认 1:1） |
| task_id 为空或无效 | 抛出 ValueError，或查询接口返回 API 错误 | 使用异步提交任务时返回的 task_id 重新查询 |
| 生成超时 | 轮询超过 1200 秒仍未返回 SUCCEEDED | 继续轮询或稍后重试；必要时重新提交任务 |
| 网络异常 | HTTP 请求失败、请求超时 | 检查网络连接后重试 |

## 注意事项
1. old_image 与 new_image 为必填项；old_image 固定作为「老图」放置左侧，new_image 固定作为「新图」放置右侧，请勿颠倒顺序。
2. 所有任务**强制异步执行**，不支持同步模式。
3. 轮询查询过程中，**每次获取接口返回数据后，立即将主要内容反馈给用户**。
4. 对比图严格遵循「老图居左、新图居右、固定线条分割、禁止文字水印」的构图规则，实际效果以生成结果为准。
5. **模拟运行说明**：无 appKey 时系统自动触发模拟调用，一次性返回完整 JSON 结果，不经过 execute_task.py 和 query_task.py，结果仅作效果预览，非真实生成内容。如需真实调用，请通过手机验证获取 AppKey 并配置。