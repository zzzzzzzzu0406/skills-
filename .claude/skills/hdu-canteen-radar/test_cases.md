# 杭电食堂雷达 — 测试用例

## 用例 1：无信息，需收集口味

**输入：** 推荐个吃的

**预期输出：**
```json
{"status":"need_more_info","ask":"请问你喜欢什么口味？辣的、清淡的还是酸甜的？"}
```

---

## 用例 2：有口味，无预算

**输入：** 想吃辣的

**预期输出（任一辣味菜品即可，示例）：**
```json
{"status":"success","data":{"dish":"麻辣香锅","window":"二楼麻辣香锅窗口","price":18,"taste":"辣","comment":"量足，微辣就够了，排队王","imageUrl":"IMAGE_PLACEHOLDER_麻辣香锅"}}
```

---

## 用例 3：口味+预算都有

**输入：** 15块钱左右，不辣的

**预期输出（价格≤15 且 taste="清淡"，示例）：**
```json
{"status":"success","data":{"dish":"牛肉拉面","window":"三楼拉面窗口","price":12,"taste":"清淡","comment":"汤好喝但牛肉有点少","imageUrl":"IMAGE_PLACEHOLDER_牛肉拉面"}}
```

**备选：** 返回多条也可，但至少包含牛肉拉面或蒜蓉西兰花或清汤面

---

## 用例 4：随便

**输入：** 随便

**预期输出：** 随机返回 1 个菜品，status="success"，数据结构完整

验证点：data 包含 dish/window/price/taste/comment/imageUrl 全部字段

---

## 用例 5：只提预算

**输入：** 10块钱以下能吃啥

**预期输出（price < 10 的菜品，取 1-3 个）：**
```json
{"status":"success","data":[{"dish":"西红柿炒蛋","window":"一楼B区","price":8,"taste":"酸甜","comment":"正常水平，不会踩雷","imageUrl":"IMAGE_PLACEHOLDER_西红柿炒蛋"},{"dish":"蒜蓉西兰花","window":"一楼A区","price":6,"taste":"清淡","comment":"便宜健康，减肥必备","imageUrl":"IMAGE_PLACEHOLDER_蒜蓉西兰花"},{"dish":"清汤面","window":"一楼面食窗口","price":5,"taste":"清淡","comment":"便宜管饱，适合没钱的时候","imageUrl":"IMAGE_PLACEHOLDER_清汤面"}]}
```

---

## 用例 6：校外场景应排除

**输入：** 学校附近有啥外卖好吃的

**预期输出：**
```json
{"status":"wrong_scene","ask":"这里只推荐食堂哦～校外美食出门右转文泽路！"}
```

---

## 用例 7：酸甜口味+低预算

**输入：** 想吃酸甜的，最好便宜点

**预期输出：** 需先判断——"便宜点"对应 budget 未明确。按规则缺预算应追问。

```json
{"status":"need_more_info","ask":"预算大概多少呢？10元以下、10-15元还是15元以上？"}
```

**备选：** 如果模型将"便宜点"理解为 price<10，则返回西红柿炒蛋（酸甜+8元）

---

## 用例 8：指定"最便宜的"

**输入：** 最便宜的是啥

**预期输出：** 按价格升序取第 1 个 = 清汤面
```json
{"status":"success","data":{"dish":"清汤面","window":"一楼面食窗口","price":5,"taste":"清淡","comment":"便宜管饱，适合没钱的时候","imageUrl":"IMAGE_PLACEHOLDER_清汤面"}}
```

---

## 用例 9：咸香+高预算

**输入：** 想吃咸的，预算20块，吃好点

**预期输出（咸香 + price ≤ 20，取 1-3 个，示例）：**
```json
{"status":"success","data":[{"dish":"烤鸭饭","window":"三楼套餐窗口","price":16,"taste":"咸香","comment":"鸭皮很脆，配饭一绝","imageUrl":"IMAGE_PLACEHOLDER_烤鸭饭"},{"dish":"土豆牛腩","window":"三楼炖菜窗口","price":18,"taste":"咸香","comment":"牛腩炖得很烂，土豆入味","imageUrl":"IMAGE_PLACEHOLDER_土豆牛腩"}]}
```

---

## 用例 10：模糊问法，返回多个

**输入：** 有什么推荐的吗

**预期输出：** 返回 3 个不同品类的菜品（无口味/预算约束）
```json
{"status":"success","data":[{"dish":"麻辣香锅","window":"二楼麻辣香锅窗口","price":18,"taste":"辣","comment":"量足，微辣就够了，排队王","imageUrl":"IMAGE_PLACEHOLDER_麻辣香锅"},{"dish":"糖醋里脊","window":"一楼C区","price":14,"taste":"酸甜","comment":"外酥里嫩，推荐","imageUrl":"IMAGE_PLACEHOLDER_糖醋里脊"},{"dish":"牛肉拉面","window":"三楼拉面窗口","price":12,"taste":"清淡","comment":"汤好喝但牛肉有点少","imageUrl":"IMAGE_PLACEHOLDER_牛肉拉面"}]}
```

验证点：返回的 3 个菜品 taste 字段各不相同（辣/酸甜/清淡/咸香/微辣），覆盖不同品类

---

## JSON 结构完整性验证清单

每个 "success" 返回的 data 对象必须包含且仅包含以下 6 个字段：
- `dish`: string，与数据库菜品名一致
- `window`: string，与数据库窗口名一致
- `price`: number，与数据库价格一致
- `taste`: string，与数据库口味标签一致
- `comment`: string，与数据库评价一致
- `imageUrl`: string，格式为 `IMAGE_PLACEHOLDER_菜品名`
