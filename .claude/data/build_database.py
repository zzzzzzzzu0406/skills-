"""
Build the HDU Course Radar database from the Excel spreadsheet.
Parses raw data, resolves "同上" references, and maps to the skill's schema.
"""
import json
import re
import os

BASE = r'd:\cc\.claude\data'

with open(os.path.join(BASE, '选课推荐.json'), 'r', encoding='utf-8') as f:
    raw = json.load(f)

# ============================================================
# Helper functions
# ============================================================
def clean(v):
    """Normalize a cell value: strip, replace nbsp, flatten newlines"""
    if v is None:
        return None
    v = str(v).strip()
    v = v.replace('\xa0', ' ')
    v = v.replace('\n', ' ')
    v = re.sub(r'\s+', ' ', v).strip()
    return v if v else None

def is_tongshang(v):
    """Check if raw cell is literally '同上'"""
    if v is None:
        return False
    return str(v).strip() == '同上'

def get_or_carry(idx, row, prev_val):
    """Get cell value, carrying forward only if literally '同上'"""
    raw_val = row[idx] if idx < len(row) else None
    if is_tongshang(raw_val):
        return prev_val
    val = clean(raw_val)
    return val  # can be None, won't carry forward

# ============================================================
# SECTION 1: 通识选修 (rows 2-28)
# ============================================================
general_courses = []
prev = {}  # only for "同上" carry-forward

for i in range(2, 29):
    row = raw[i]
    name = clean(row[0])
    if name is None:
        break

    course_name = prev['course_name'] if is_tongshang(row[0]) else name
    module = get_or_carry(1, row, prev.get('module'))
    teacher = get_or_carry(2, row, prev.get('teacher'))
    grading = get_or_carry(3, row, prev.get('grading'))
    workload = get_or_carry(4, row, prev.get('workload'))
    notes = get_or_carry(5, row, prev.get('notes'))

    entry = {
        'course_name': course_name,
        'module': module,
        'teacher': teacher,
        'grading': grading,
        'workload': workload,
        'notes': notes,
        'course_type': '通识选修'
    }
    general_courses.append(entry)
    prev = entry  # update for next row's 同上 check

print(f"Section 1 通识选修: {len(general_courses)} courses")

# Fix: remove the last entry if it's the "空行" separator (may have happened at boundary)
general_courses = [c for c in general_courses if c['course_name']]

# ============================================================
# SECTION 2: 体育 (rows 31-36)
# ============================================================
pe_courses = []
for i in range(31, 37):
    row = raw[i]
    name = clean(row[0])
    if name is None:
        break
    entry = {
        'course_name': clean(row[0]),
        'module': clean(row[1]),
        'teacher': clean(row[2]),
        'grading': clean(row[3]),
        'workload': clean(row[4]),
        'notes': clean(row[5]),
        'course_type': '体育'
    }
    pe_courses.append(entry)

print(f"Section 2 体育: {len(pe_courses)} courses")

# ============================================================
# SECTION 3: 马院课程 (rows 39-42)
# Special: row 39 has courses + teacher in col 2
# Rows 40-42 have additional teachers in col 2
# ============================================================
row39 = raw[39]
teacher1 = clean(row39[2])  # 钱卉
teachers_notes = clean(row39[3])  # 鲁贵宝和张爱芳...给分一般化，不高不低

marx_teachers = []
if teacher1:
    marx_teachers.append(teacher1)
for i in range(40, 43):
    t = clean(raw[i][2])
    if t:
        marx_teachers.append(t)

# The 4 Marx courses
marx_course_names = [
    '思想道德修养与法律基础',
    '中国近现代史纲要',
    '毛泽东思想和中国特色社会主义理论体系概论',
    '马克思主义基本原理'
]

marx_courses = []
for cname in marx_course_names:
    for t in marx_teachers:
        marx_courses.append({
            'course_name': cname,
            'module': None,
            'teacher': t,
            'grading': '一般',
            'workload': None,
            'notes': teachers_notes,
            'course_type': '必修'
        })

print(f"Section 3 马院: {len(marx_courses)} courses ({len(marx_teachers)} teachers x {len(marx_course_names)} courses)")

# ============================================================
# SECTION 4: 外语模块 (rows 45-47)
# ============================================================
foreign_courses = []
for i in range(45, 48):
    row = raw[i]
    name = clean(row[0])
    if name is None:
        break
    entry = {
        'course_name': clean(row[0]),
        'module': clean(row[1]),
        'teacher': clean(row[2]),
        'grading': clean(row[3]),
        'workload': clean(row[4]),
        'notes': clean(row[5]),
        'course_type': '通识选修'
    }
    foreign_courses.append(entry)

print(f"Section 4 外语: {len(foreign_courses)} courses")

# ============================================================
# SECTION 5: 心理课 (rows 50-52)
# ============================================================
psych_courses = []
for i in range(50, 53):
    row = raw[i]
    name = clean(row[0])
    if name is None:
        break
    entry = {
        'course_name': clean(row[0]),
        'module': clean(row[1]),
        'teacher': clean(row[2]),
        'grading': clean(row[3]),
        'workload': clean(row[4]),
        'notes': clean(row[5]),
        'course_type': '通识选修'
    }
    psych_courses.append(entry)

print(f"Section 5 心理: {len(psych_courses)} courses")

# ============================================================
# SECTION 6: 高数/大物 (rows 55-59)
# Special: Row 55 = 高数+谢强军, Rows 56-57 = more 高数 teachers
# Row 58 = 大物+陈江星, Row 59 = 大物+邵春强
# Notes are in column 4 (index 4), not 5
# ============================================================
math_phys_courses = []

# Row 55: 高数, null, 谢强军, null, notes_in_col4
math_phys_courses.append({
    'course_name': '高等数学',
    'module': None,
    'teacher': clean(raw[55][2]),
    'grading': None,
    'workload': None,
    'notes': clean(raw[55][4]),
    'course_type': '必修'
})

for i in range(56, 58):
    math_phys_courses.append({
        'course_name': '高等数学',
        'module': None,
        'teacher': clean(raw[i][2]),
        'grading': None,
        'workload': None,
        'notes': clean(raw[i][4]),
        'course_type': '必修'
    })

for i in range(58, 60):
    math_phys_courses.append({
        'course_name': '大学物理',
        'module': None,
        'teacher': clean(raw[i][2]),
        'grading': None,
        'workload': None,
        'notes': clean(raw[i][4]),
        'course_type': '必修'
    })

print(f"Section 6 高数/大物: {len(math_phys_courses)} courses")

# ============================================================
# Combine all parsed data
# ============================================================
all_parsed = general_courses + pe_courses + marx_courses + foreign_courses + psych_courses + math_phys_courses
# Remove entries with no course_name
all_parsed = [c for c in all_parsed if c['course_name']]
print(f"\nTotal parsed entries: {len(all_parsed)}")

with open(os.path.join(BASE, 'parsed_courses_v3.json'), 'w', encoding='utf-8') as f:
    json.dump(all_parsed, f, ensure_ascii=False, indent=2)

# ============================================================
# MAP TO DATABASE SCHEMA
# ============================================================
# Schema fields:
#   course_name, teacher_name, course_type, module,
#   score_given, homework_load, checkin, teaching_quality,
#   final_hint, interesting, exam_difficulty, exam_format, tags

def map_grading(grade_text):
    """Map raw grading text to schema values"""
    if not grade_text:
        return '较好'  # default optimistic
    g = grade_text
    if g in ('极高', '很高', '超好'):
        return '超好'
    if g in ('高',):
        return '较好'
    if g in ('中偏高', '害行'):
        return '较好'
    if g in ('一般',):
        return '一般'
    if g in ('不高',):
        return '较严'
    if g in ('不想说', '未知'):
        return '一般'
    return '一般'

def infer_checkin(notes, workload):
    """Infer check-in strictness from notes"""
    text = (notes or '') + (workload or '')
    if '不点名' in text or '不管' in text or '干自己的事' in text:
        return '从不'
    if '旷课' in text or '花式签到' in text:
        return '每次'
    if '回答问题' in text or '叫人回答' in text or '讨论参与度' in text:
        return '经常'
    if '偶尔' in text:
        return '偶尔'
    return '偶尔'  # default for electives

def infer_exam_difficulty(workload, notes):
    """Infer exam difficulty"""
    text = (workload or '') + (notes or '')
    if '简单' in text or '水' in text or '百度' in text:
        return '简单'
    if '随堂测验' in text or '小测验' in text:
        return '较易'
    if '论文' in text and ('800字' in text or '1000字' in text or '600字' in text):
        return '较易'
    if '2000字' in text or '2500字' in text or '3000字' in text:
        return '中等'
    if '闭卷' in text:
        return '较难'
    return '较易'  # default for electives

def infer_exam_format(workload, notes):
    """Infer exam format from description"""
    text = (workload or '') + (notes or '')
    if '论文' in text or '报告' in text or '读后感' in text or '感想' in text:
        return '论文'
    if '百度' in text or '随堂测验' in text or '小测验' in text:
        return '开卷'
    if '闭卷' in text:
        return '闭卷'
    if 'PPT' in text or '展示' in text or '小组' in text or '表演' in text:
        return '小组展示'
    if '跳舞' in text or '编的瑜伽' in text or '打一套' in text:
        return '无考试'
    if '大作业' in text:
        return '大作业'
    return '论文'

def infer_teaching_quality(notes, workload):
    """Infer teaching quality"""
    text = (notes or '') + (workload or '')
    if '最好' in text or '有口皆碑' in text or '很尊敬' in text or '超棒' in text:
        return '超棒'
    if '讲的好' in text or '讲得' in text or '很有意思' in text or '还不错' in text or '有趣' in text:
        return '较好'
    if '有点无聊' in text:
        return '一般'
    if '催眠' in text:
        return '催眠'
    return '较好'  # default

def infer_interesting(notes, workload):
    """Infer how interesting the course is"""
    text = (notes or '') + (workload or '')
    if '有趣' in text or '好玩' in text or '轻松有趣' in text or '很喜欢' in text:
        return '很有趣'
    if '还可以' in text or '还不错' in text or '蛮有意思' in text or '有、东西' in text:
        return '还不错'
    if '无聊' in text or '枯燥' in text:
        return '一般'
    return '还不错'

def infer_final_hint(notes, workload):
    """Infer if teacher gives exam hints"""
    text = (notes or '') + (workload or '')
    if '别抄袭' in text or '百度' in text:
        return '明确划'
    if '主题会给' in text or '会给' in text:
        return '暗示范围'
    if '什么都不说' in text:
        return '什么都不说'
    return '暗示范围'

def generate_tags(entry, score_given, checkin, teaching_quality):
    """Generate tags from course data"""
    tags = []
    text = (entry.get('notes') or '') + (entry.get('workload') or '')
    course_name = entry.get('course_name', '')

    if score_given in ('超好', '较好'):
        tags.append('给分高' if score_given == '超好' else '给分不错')
    if checkin == '从不':
        tags.append('不点名')
    if '水' in text or '很水' in text:
        tags.append('水课')
    if '神仙' in text or '强烈推荐' in text:
        tags.append('强烈推荐')
    if '推荐' in text:
        tags.append('推荐')
    if '避雷' in text or '快跑' in text:
        tags.append('避雷')
    if '有趣' in text or '好玩' in text:
        tags.append('好玩')
    if '作业少' in text or '极少' in text:
        tags.append('作业少')
    if '讲得好' in text or teaching_quality == '超棒':
        tags.append('讲得好')
    if '签到' in text and '严格' in text:
        tags.append('签到严格')

    if not tags:
        tags.append('正常')
    return tags

def resolve_module_final(course_name, module):
    """Resolve module based on course name patterns and existing module"""
    if module:
        module_map = {
            '人文': '人文艺术',
            '艺术': '人文艺术',
            '社会': '人文艺术',
            '科技': '科技',
            '国际': '国际视野',
            '心理': '人文艺术',
            '体育': None,
        }
        return module_map.get(module, module)

    # Infer from course name
    if '国际' in course_name or '世界' in course_name or 'WTO' in course_name or '全球化' in course_name or '跨文化' in course_name or '中西' in course_name or '法国' in course_name:
        return '国际视野'
    if '科技' in course_name or '科学' in course_name or '化学' in course_name or '食品' in course_name:
        return '科技'
    if '心理' in course_name:
        return '人文艺术'
    if '外语' in course_name or '英语' in course_name:
        return '国际视野'
    return None

def resolve_course_type(course_type, course_name):
    """Final course type resolution"""
    if course_type == '通识选修':
        # Check if it might be in a specific module
        return '通识选修'
    return course_type

def map_to_schema(entry):
    """Map a parsed entry to the database schema"""
    notes = entry.get('notes') or ''
    workload = entry.get('workload') or ''

    score_given = map_grading(entry.get('grading'))
    checkin = infer_checkin(notes, workload)
    exam_difficulty = infer_exam_difficulty(workload, notes)
    exam_format = infer_exam_format(workload, notes)
    teaching_quality = infer_teaching_quality(notes, workload)
    interesting = infer_interesting(notes, workload)
    final_hint = infer_final_hint(notes, workload)
    homework_load = map_homework_load(workload, notes)
    tags = generate_tags(entry, score_given, checkin, teaching_quality)
    course_type = resolve_course_type(entry.get('course_type'), entry.get('course_name'))
    module = resolve_module_final(entry.get('course_name'), entry.get('module'))

    return {
        'course_name': entry['course_name'],
        'teacher_name': entry['teacher'] if entry['teacher'] else '待确认',
        'course_type': course_type if course_type else '通识选修',
        'module': module,
        'score_given': score_given,
        'homework_load': homework_load,
        'checkin': checkin,
        'teaching_quality': teaching_quality,
        'final_hint': final_hint,
        'interesting': interesting,
        'exam_difficulty': exam_difficulty,
        'exam_format': exam_format,
        'tags': tags
    }

def map_homework_load(workload, notes):
    """Map workload text to schema value"""
    text = (workload or '') + (notes or '')
    # Count paper word count
    words = re.findall(r'(\d+)字', text)
    total_words = sum(int(w) for w in words)

    if total_words <= 800:
        return '极少'
    if total_words <= 1500:
        return '少'
    if total_words <= 3000:
        return '中等'
    if total_words > 3000:
        return '多'

    if '没什么事' in text or '基本不管' in text or '干自己的事' in text:
        return '极少'
    if '几次' in text or '两次' in text or '三次' in text or '一次' in text:
        return '少'
    if '组队' in text or '作报告' in text or 'PPT' in text:
        return '中等'
    return '少'  # default

# ============================================================
# Build final database
# ============================================================
database = []
for entry in all_parsed:
    try:
        db_entry = map_to_schema(entry)
        database.append(db_entry)
    except Exception as e:
        print(f"Error mapping: {entry.get('course_name')} - {e}")

print(f"\nFinal database: {len(database)} entries")

# Save as JSON database
db_path = os.path.join(BASE, 'courses_database.json')
with open(db_path, 'w', encoding='utf-8') as f:
    json.dump({'courses': database}, f, ensure_ascii=False, indent=2)

print(f"Saved to {db_path}")

# Print summary stats
by_type = {}
by_module = {}
for c in database:
    ct = c['course_type']
    by_type[ct] = by_type.get(ct, 0) + 1
    m = c['module'] or '无模块'
    by_module[m] = by_module.get(m, 0) + 1

print(f"\nBy course type: {json.dumps(by_type, ensure_ascii=False)}")
print(f"By module: {json.dumps(by_module, ensure_ascii=False)}")

# Save a human-readable summary
with open(os.path.join(BASE, 'database_summary.txt'), 'w', encoding='utf-8') as f:
    for c in database:
        f.write(f"{c['course_name']:30s} | {c['teacher_name']:8s} | {c['course_type']:6s} | {str(c['module']):8s} | ")
        f.write(f"给分:{c['score_given']:4s} | 作业:{c['homework_load']:4s} | 签到:{c['checkin']:4s} | ")
        f.write(f"讲课:{c['teaching_quality']:4s} | 有趣:{c['interesting']:4s} | ")
        f.write(f"考试:{c['exam_difficulty']:4s}({c['exam_format']:6s}) | {c['tags']}\n")

print("Summary written to database_summary.txt")
print("Done!")
