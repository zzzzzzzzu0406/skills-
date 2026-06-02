# 杭电失物招领 — 测试用例

## 用例 1：登记丢失物品

**输入：** 我丢了一个保温杯

**预期 action：** report_loss
**预期输出（示例）：**
```json
{"status":"need_more_info","ask":"能描述一下它的特征吗？（颜色、品牌、特殊标记等）"}
```
**说明：** 物品名已提取"保温杯"，缺描述，追问特征

---

## 用例 2：登记捡到物品

**输入：** 在图书馆捡到一个U盘

**预期 action：** report_found
**预期输出（示例）：**
```json
{"status":"need_more_info","ask":"能描述一下它的特征吗？（颜色、品牌等）"}
```
**说明：** 物品名"U盘"、地点"图书馆"已提取，缺描述，追问

---

## 用例 3：校园卡丢失

**输入：** 我的校园卡丢了

**预期 action：** report_loss
**预期输出（示例）：**
```json
{"status":"need_more_info","ask":"能描述一下它的特征吗？（颜色、品牌、特殊标记等）"}
```
**说明：** 意图=丢东西，物品名=校园卡，追问特征

---

## 用例 4：查询匹配（高匹配度）

**输入：** 有没有人捡到一个银色保温杯，在图书馆

**预期 action：** search
**预期输出：**
```json
{"status":"success","action":"search","data":{"matches":[{"item_id":"FOUND_001","item_name":"保温杯","description":"银色保温杯，杯底有贴纸","location":"图书馆二楼","time":"2026-05-31","contact":"李同学 13900139000","match_score":0.95}]},"message":"找到 1 个匹配的拾物，请联系对方"}
```
**验证点：**
- FOUND_001 名称=保温杯，与"杯子"→"保温杯"同义词映射匹配
- 描述含"银色"，与查询"银色"匹配
- 地点含"图书馆"，与查询"图书馆"匹配
- match_score ≥ 0.90

---

## 用例 5：查询匹配（U盘）

**输入：** 找一下我的U盘，黑色的

**预期 action：** search
**预期输出：**
```json
{"status":"success","action":"search","data":{"matches":[{"item_id":"FOUND_002","item_name":"U盘","description":"黑色金士顿U盘，32G，有论文文件夹","location":"六教201","time":"2026-05-29","contact":"王同学 13700137000","match_score":0.85}]},"message":"找到 1 个匹配的拾物，请联系对方"}
```
**验证点：**
- 名称"U盘"直接匹配
- 描述"黑色"匹配
- match_score ≥ 0.80

---

## 用例 6：意图不明，需要追问

**输入：** 捡到东西了

**预期 action：** need_more_info
**预期输出：**
```json
{"status":"need_more_info","ask":"你捡到了什么东西？"}
```
**说明：** 用户只说捡到东西，没说具体是什么

---

## 用例 7：登记捡到书（多轮对话模拟）

**输入：** 我在六教捡到一本书

**预期 action：** report_found
**预期输出（示例）：**
```json
{"status":"need_more_info","ask":"能描述一下它的特征吗？（颜色、品牌等）"}
```
**说明：** 物品名=书，地点=六教，已提取。缺描述，追问

---

## 用例 8：查询无匹配

**输入：** 谁捡到了我的钥匙

**预期 action：** search → no_match
**预期输出：**
```json
{"status":"no_match","message":"暂时没有找到匹配的记录，已为你登记，有消息会通知","data":{"item_id":"LOSS_002","status":"searching"}}
```
**说明：** found_items 中没有"钥匙"相关记录，自动登记为失物

---

## 用例 9：意图不明

**输入：** 丢了东西

**预期 action：** need_more_info
**预期输出：**
```json
{"status":"need_more_info","ask":"你丢了什么东西？"}
```
**说明：** 只说了丢了东西，没说什么物品

---

## 用例 10：捡到校园卡

**输入：** 食堂捡到一张校园卡

**预期 action：** report_found
**预期输出（示例）：**
```json
{"status":"need_more_info","ask":"能描述一下它的特征吗？（颜色、品牌等）"}
```
**说明：** 物品名=校园卡，地点=食堂，已提取。缺描述，追问

**备选：** 如果与 FOUND_003 数据中的"杭电校园卡，姓名张三"能关联匹配，可先在 search 阶段返回匹配，再提示登记

---

## 用例 11（附加）：无关话题排除

**输入：** 今天食堂有什么好吃的

**预期输出：**
```json
{"status":"wrong_scene","message":"这里是失物招领助手，请问你是丢了东西还是捡到了东西？"}
```

---

## JSON 结构完整性验证清单

### report_loss 输出必须包含：
- `status`: "success"
- `action`: "report_loss"
- `data.item_id`: "LOSS_xxx" 格式
- `data.item_name`: string
- `data.description`: string
- `data.location`: string
- `data.time`: string
- `data.contact`: string
- `data.status`: "searching"
- `message`: string

### report_found 输出必须包含：
- `status`: "success"
- `action`: "report_found"
- `data.item_id`: "FOUND_xxx" 格式
- `data.item_name`: string
- `data.description`: string
- `data.location`: string
- `data.time`: string
- `data.contact`: string
- `data.status`: "waiting_claim"
- `message`: string

### search 有匹配时：
- `data.matches` 为数组
- 每个 match 含 `match_score`（数字，保留两位小数）
- 按 `match_score` 降序排列

### need_more_info 时：
- `status`: "need_more_info"
- `ask`: 非空字符串

### no_match 时：
- `status`: "no_match"
- 自动生成 `data.item_id` 并设为 "searching"

---

## 匹配算法测试用例

| # | 查询 | 预期匹配 | 预期 score | 关键匹配点 |
|---|------|----------|------------|-----------|
| A | "银色杯子图书馆" | FOUND_001 | ≥0.90 | 同义词+颜色+地点 |
| B | "黑色U盘" | FOUND_002 | ≥0.85 | 名称+颜色 |
| C | "红色水杯" | 无匹配 | N/A | 颜色不匹配(数据库只有银色) |
| D | "图书馆保温杯" | FOUND_001 | ≥0.90 | 名称+地点 |
| E | "图书馆丢了个杯子" | FOUND_001 | ≥0.80 | 同义词+地点 |
