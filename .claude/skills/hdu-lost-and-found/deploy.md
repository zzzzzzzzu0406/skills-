# 杭电失物招领 — 部署说明

## 方式一：阿里云百炼

1. 登录 [百炼控制台](https://bailian.console.aliyun.com)
2. 进入 **应用管理 → 创建应用 → 对话型应用**
3. 在「提示词」编辑区，粘贴 **prompt.txt** 的全部内容
4. 模型选择：推荐 `qwen-max` 或 `qwen-plus`
5. 保存并发布

## 方式二：Matrix 平台

1. 在 Matrix 中创建新 Skill
2. 将 **SKILL.md** 完整内容粘贴到 Skill 编辑区
3. Matrix 会自动解析 frontmatter 中的 name 和 description
4. 触发词已配置在 description 中：丢了、捡到、失物、招领、找东西、谁捡到了、谁丢了
5. 保存并启用

## 方式三：Claude Code

1. SKILL.md 已放置于 `.claude/skills/hdu-lost-and-found/` 目录
2. Claude Code 会自动加载该 Skill
3. 通过 `/hdu-lost-and-found` 或直接描述需求触发

## 测试验证

### 快速验证清单

按顺序测试以下输入，确认输出符合预期：

| 步骤 | 输入 | 预期行为 |
|------|------|----------|
| 1 | "丢了东西" | 返回 need_more_info，询问丢什么 |
| 2 | "保温杯" | 继续追问特征 |
| 3 | "捡到东西了" | 返回 need_more_info，询问捡到什么 |
| 4 | "有没有人捡到一个银色保温杯" | 返回 search 结果，匹配到 FOUND_001 |
| 5 | "谁捡到了我的钥匙" | 返回 no_match，自动登记为 LOSS_002 |
| 6 | "今天食堂吃什么" | 返回 wrong_scene |

### 匹配算法验证

重点测试语义匹配能力：

1. **同义词测试：** 输入"杯子"是否能匹配到"保温杯"
2. **模糊描述测试：** 输入"银色的"是否能缩小范围
3. **地点筛选测试：** 输入"只看图书馆的"是否能正确过滤
4. **无匹配测试：** 输入数据库中没有的物品，是否自动登记

## 扩展数据库

如需添加更多示例数据，编辑 SKILL.md 或 prompt.txt 中的 `lost_items` 和 `found_items` 数组：

```json
{
  "id": "FOUND_004",
  "name": "耳机",
  "desc": "白色AirPods，带保护壳，壳上有贴纸",
  "location": "图书馆三楼",
  "time": "2026-06-01",
  "contact": "赵同学 13800138001",
  "status": "waiting_claim"
}
```

## 注意事项

1. item_id 需要手动维护递增，建议用 Excel/Notion 跟踪
2. 如果对接真实数据库，替换掉 prompt 中嵌入的 JSON 示例数据即可
3. 匹配算法依赖 LLM 的语义理解能力，更换模型时建议重新验证同义词映射效果
