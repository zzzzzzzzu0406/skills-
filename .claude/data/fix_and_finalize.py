"""
Apply manual fixes to the auto-generated database and produce the final version.
Also generates the inline JSON for SKILL.md.
"""
import json
import os

BASE = r'd:\cc\.claude\data'

with open(os.path.join(BASE, 'courses_database.json'), 'r', encoding='utf-8') as f:
    db = json.load(f)

courses = db['courses']

# ============================================================
# MANUAL OVERRIDES - Fixing inference errors
# ============================================================
overrides = {
    # (course_name, teacher_name) -> {field: new_value}
    ('食品营养与健康', '吴卫红'): {
        'homework_load': '多',       # 1000+2500=3500字，量确实大
        'exam_difficulty': '简单',   # 虽然作业多但挺水的
        'score_given': '较好',
        'tags': ['作业多', '水课', '养生'],
    },
    ('中国建筑设计赏析', '王蓉'): {
        'homework_load': '中等',     # 期中画图+期末交建筑图
        'exam_format': '大作业',
        'checkin': '偶尔',
        'teaching_quality': '较好',  # 讲建筑风水买房，挺有意思
        'interesting': '很有趣',
        'tags': ['好玩', '给分不错', '推荐'],
    },
    ('戏曲鉴赏', '陈丹丹'): {
        'homework_load': '极少',
        'exam_format': '开卷',       # 百度四道题
        'exam_difficulty': '简单',
        'score_given': '超好',
        'tags': ['给分高', '作业少', '水课'],
    },
    ('舞蹈作品鉴赏', '彭渊'): {
        'homework_load': '极少',
        'teaching_quality': '较好',
        'tags': ['给分不错', '作业少', '推荐'],
    },
    ('世界文化艺术之旅', '吕东方'): {
        'homework_load': '极少',
        'teaching_quality': '较好',
        'tags': ['给分不错', '作业少', '推荐'],
    },
    ('影视佳作鉴赏', '盛晨'): {
        'exam_format': '开卷',       # 续写剧本
        'teaching_quality': '一般',  # 想正经了解电影不推荐
        'interesting': '还不错',
        'tags': ['给分高', '水课'],
    },
    ('法律与中国问题', '陈伟华'): {
        'teaching_quality': '较好',
        'interesting': '很有趣',     # 老师尽力引导思考，很有意思
        'tags': ['给分不错', '有意思', '可水可学'],
    },
    ('劳动合同法热点案例分析', '王丹丹'): {
        'homework_load': '中等',     # 组队表演+报告+小题目
        'exam_format': '小组展示',
        'score_given': '超好',
        'teaching_quality': '超棒',
        'interesting': '很有趣',
        'tags': ['给分高', '翻转课堂', '老师有趣', '学得到东西', '强烈推荐'],
    },
    ('养生瑜伽', '颜意娜'): {
        'homework_load': '中等',     # 4次约课+编瑜伽+PPT
        'exam_format': '无考试',     # 打一套瑜伽
        'checkin': '经常',           # 额外约课
        'tags': ['事有点多', '喜欢瑜伽可选'],
    },
    ('爱情社会学', '徐明宏'): {
        'homework_load': '多',       # 分组任务+辩论+3次实践+2000字论文
        'checkin': '经常',           # 小组展示喜欢叫人回答
        'teaching_quality': '较好',
        'exam_format': '小组展示',
        'tags': ['内容丰富', '作业多', '互动多'],
    },
    ('法律心理学', '姜丽娜'): {
        'score_given': '超好',
        'teaching_quality': '超棒',  # 轻松有趣，给分高老师好
        'interesting': '很有趣',     # 看催眠视频
        'exam_format': '论文',
        'tags': ['给分高', '轻松有趣', '神仙课程', '强烈推荐'],
    },
    ('婚姻家庭继承法', None): {
        'teacher_name': '待补充',    # 原数据没有老师名
        'tags': ['给分不错', '案例分析'],
    },
    ('世界经济与中国模式', '尹国俊'): {
        'homework_load': '中等',     # 软件操作报告+论文
        'exam_format': '论文',
        'teaching_quality': '较好',
        'interesting': '还不错',
        'tags': ['讲课好玩', '想水不推荐', '感兴趣可选'],
    },
    ('世界政治经济与国际关系', '方建中'): {
        'score_given': '超好',
        'teaching_quality': '超棒',
        'interesting': '很有趣',
        'exam_format': '论文',
        'tags': ['给分高', '老师有才', '难抢', '强烈推荐'],
    },
    ('WTO与全球化资本投资', '高新华'): {
        'exam_format': '开卷',       # 随堂测验
        'tags': ['给分不错', '轻松'],
    },
    ('法国文化概述', '石冰怡'): {
        'exam_format': '小组展示',   # 讲PPT
        'tags': ['老师还不错', '可能不开课了'],
    },
    ('跨文化交际', '王一安'): {
        'teaching_quality': '超棒',  # 讲课最好的老师
        'score_given': '超好',       # 就算给0分也去选
        'module': '国际视野',
        'tags': ['神仙课程', '讲得好', '强烈推荐'],
    },
    ('中西文明交流', '王一安'): {
        'teaching_quality': '超棒',
        'module': '国际视野',
        'tags': ['讲得好', '老师有东西'],
    },
    ('科技英语', '杨小易'): {
        'teaching_quality': '超棒',  # 有口皆碑
        'module': '国际视野',
        'tags': ['讲得好', '有口皆碑', '推荐'],
    },
    ('心理学导论', '徐琳'): {
        'homework_load': '中等',     # 800字+2000字
        'tags': ['水课', '心理课通常很水'],
    },
    ('心理学导论', '张瑞睿'): {
        'tags': ['水课', '心理学理论'],
    },
    ('人际交往与团体训练', '杨怀胜'): {
        'checkin': '经常',           # 讨论参与度
        'exam_format': '论文',
        'tags': ['社恐尴尬', '围圈聊天', '看参与度'],
    },
    ('高等数学', '谢强军'): {
        'teaching_quality': '超棒',
        'exam_difficulty': '较难',
        'exam_format': '闭卷',
        'final_hint': '暗示范围',
        'tags': ['好老师', '讲得好'],
    },
    ('高等数学', '郝乙行'): {
        'exam_difficulty': '较难',
        'exam_format': '闭卷',
        'tags': ['郑泠然推荐'],
    },
    ('高等数学', '杨建芳'): {
        'exam_difficulty': '较难',
        'exam_format': '闭卷',
        'tags': ['严婷推荐'],
    },
    ('大学物理', '陈江星'): {
        'teaching_quality': '超棒',  # 很负责，讲的很好
        'homework_load': '少',
        'score_given': '较好',
        'exam_difficulty': '较难',
        'exam_format': '闭卷',
        'tags': ['给分高', '事少', '讲得好', '负责'],
    },
    ('大学物理', '邵春强'): {
        'score_given': '超好',       # 带善人
        'exam_difficulty': '较难',
        'exam_format': '闭卷',
        'tags': ['带善人', '给分高'],
    },
    ('无线电测向（男）', '童慧儿'): {
        'score_given': '较好',       # "不想说"可能偏低，但老师人很好
        'tags': ['好玩', '校园跑', '不累'],
    },
    ('排球（男）', '徐文祥'): {
        'score_given': '较好',
        'tags': ['找好大腿', '考试简单'],
    },
    ('足球（女）', '董加贝'): {
        'teaching_quality': '较好',
        'interesting': '还不错',
        'tags': ['水课', '不用约课', '考试简单', '推荐绕杆'],
    },
    ('形体（女）', '颜意娜'): {
        'exam_format': '无考试',     # 分小组跳舞
        'tags': ['老师好', '有点累', '小组合作'],
    },
    ('乒乓球（女）', '陈雯妍'): {
        'checkin': '从不',           # 基本不管
        'exam_format': '无考试',
        'tags': ['不点名', '自己打', '水课'],
    },
    ('网球（女）', '童慧儿'): {
        'exam_format': '无考试',
        'exam_difficulty': '中等',   # 发球需要一定技术
        'tags': ['发球考试', '动作分高'],
    },
    ('浙江传统文化', '夏勇'): {
        'score_given': '超好',       # 史上最水好课
        'homework_load': '极少',     # 800字小论文
        'checkin': '从不',
        'tags': ['水课', '神仙课程', '强烈推荐'],
    },
    ('唐诗宋词鉴赏', '赫广霖'): {
        'teaching_quality': '较好',
        'interesting': '还不错',
        'tags': ['给分高', '别抄袭', '推荐'],
    },
    ('宋代文化词学', '赫广霖'): {
        'tags': ['给分高', '别抄袭', '推荐'],
    },
    ('《道德经》的当代价值解读', '郑建功'): {
        'checkin': '经常',           # 不喜欢别人玩手机
        'teaching_quality': '较好',
        'homework_load': '中等',     # 2000字报告
        'tags': ['回答问题加分', '别玩手机', '老师还行'],
    },
    ('外国文学作品选读', '倪志娟'): {
        'teaching_quality': '较好',
        'interesting': '还不错',
        'tags': ['给分不错', '有争议', '别全信'],
    },
    ('现代生命科学导论', '刘珂舟/范珊慧'): {
        'homework_load': '中等',     # 3000字论文
        'tags': ['给分高', '讲生物仪器', '上课没事'],
    },
    ('居室污染与人体健康', '刘娟娟'): {
        'checkin': '每次',           # 别旷课
        'score_given': '超好',       # 带善人
        'tags': ['给分高', '别旷课', '带善人'],
    },
    ('化学与社会', '殷好勇/聂秋林'): {
        'checkin': '从不',
        'homework_load': '少',
        'tags': ['水课', '不点名', '给分不错'],
    },
    ('新闻学入门', '江黎黎'): {
        'module': '人文艺术',
        'tags': ['给分不错', '新闻学知识'],
    },
    ('社会学', '褚倩'): {
        'module': '人文艺术',
        'teaching_quality': '较好',
        'interesting': '很有趣',
        'tags': ['老师可爱', '上课有意思'],
    },
    ('新媒体发展概况', '张瑞静'): {
        'module': '人文艺术',
        'tags': ['给分不错', '新媒体内容'],
    },
}

# Apply overrides
for course in courses:
    key = (course['course_name'], course['teacher_name'])
    # Also check by course_name only (for courses where teacher doesn't matter for the key)
    key_name_only = (course['course_name'], None)

    for lookup in [key, key_name_only]:
        if lookup in overrides:
            over = overrides[lookup]
            for field, value in over.items():
                course[field] = value
            break

# ============================================================
# MARX COURSES - differentiate teachers
# ============================================================
# 钱卉: good teaching; 鲁贵宝: good reputation; 张爱芳: good reputation; 张扬金: boring but easy
for course in courses:
    if course['course_type'] == '必修' and course['course_name'] in [
        '思想道德修养与法律基础', '中国近现代史纲要',
        '毛泽东思想和中国特色社会主义理论体系概论', '马克思主义基本原理'
    ]:
        t = course['teacher_name']
        if t == '钱卉':
            course['teaching_quality'] = '较好'
            course['interesting'] = '还不错'
            course['tags'] = ['讲得不错', '推荐']
        elif t in ('鲁贵宝', '张爱芳'):
            course['teaching_quality'] = '较好'
            course['score_given'] = '较好'
            course['tags'] = ['有口皆碑', '好老师', '推荐']
        elif t == '张扬金':
            course['teaching_quality'] = '一般'
            course['interesting'] = '一般'
            course['homework_load'] = '少'
            course['tags'] = ['有点无聊', '事少', '中规中矩']

# ============================================================
# Save final database
# ============================================================
with open(os.path.join(BASE, 'courses_database.json'), 'w', encoding='utf-8') as f:
    json.dump({'courses': courses}, f, ensure_ascii=False, indent=2)

print(f"Final database: {len(courses)} entries")

# ============================================================
# Generate inline JSON for SKILL.md
# ============================================================
# Compact format - single line per course
compact_lines = []
for c in courses:
    line = json.dumps(c, ensure_ascii=False)
    compact_lines.append(line)

inline_json = '[\n' + ',\n'.join(compact_lines) + '\n]'

# Generate the SKILL.md database section
# Read current SKILL.md
skill_path = os.path.join(r'd:\cc', '.claude', 'skills', 'hdu-course-radar', 'SKILL.md')
with open(skill_path, 'r', encoding='utf-8') as f:
    skill_content = f.read()

# Save the database JSON as a standalone file for reference
db_json_wrapped = '{\n  "courses": [\n    ' + ',\n    '.join(compact_lines) + '\n  ]\n}'
with open(os.path.join(BASE, 'courses_database_pretty.json'), 'w', encoding='utf-8') as f:
    f.write('{\n  "courses": [\n')
    for i, c in enumerate(courses):
        comma = ',' if i < len(courses) - 1 else ''
        f.write('    ' + json.dumps(c, ensure_ascii=False) + comma + '\n')
    f.write('  ]\n}\n')

print("Saved courses_database_pretty.json for SKILL.md")
print("Done with fixes!")
