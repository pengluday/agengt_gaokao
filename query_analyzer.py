import re
import pandas as pd
import json
import os

### 现在 Query Analyzer 已经实现了完整的功能：
# 1. 意图识别 - 识别用户查询意图
# 2. 分数解析 - 提取分数并计算分数区间
# 3. 一分一档查询 - 获取各分数对应的累计人数
# 4. 投档线查询 - 按年份分组查询匹配的大学
# 5. 科类映射 - 支持新高考科类转换

# Excel 文件路径
EXCEL_PATH = "/Users/jack/IdeaProjects/agent_build/22-24年一分一档.xlsx"

# 投档线文件路径
ADMISSION_FILES = [
    "/Users/jack/IdeaProjects/agent_build/22年投档线.xlsx",
    "/Users/jack/IdeaProjects/agent_build/23年投档线.xlsx",
    "/Users/jack/IdeaProjects/agent_build/24年投档线.xlsx"
]

# 招生计划文件路径
ENROLLMENT_PLAN_FILE = "/Users/jack/IdeaProjects/agent_build/22-24招生计划.xlsx"

# 省份列表
PROVINCES = [
    "安徽", "江苏", "浙江", "山东", "河南", "湖北", "湖南", "江西", "广东", "四川", "重庆",
    "北京", "天津", "河北", "山西", "内蒙古", "辽宁", "吉林", "黑龙江", "上海",
    "福建", "广西", "海南", "贵州", "云南", "西藏", "陕西", "甘肃", "青海", "宁夏", "新疆"
]

# 科类列表
SUBJECTS = ["理科", "文科", "物理组", "历史组", "化学组", "生物组", "地理组", "政治组"]

# 意图关键词映射
INTENT_KEYWORDS = {
    "score_rank": ["排名", "排位", "位次"],
    "score_population": ["人数", "多少人", "累计"],
    "university_recommendation": ["大学", "院校", "学校", "能上", "推荐", "志愿"]
}


def parse_score(query: str) -> int:
    """
    解析分数
    
    Args:
        query: 用户查询
    
    Returns:
        分数，未找到返回 None
    """
    pattern = r"(\d+)分"
    match = re.search(pattern, query)
    if match:
        return int(match.group(1))
    return None


def parse_intent(query: str) -> str:
    """
    识别意图
    
    Args:
        query: 用户查询
    
    Returns:
        意图类型
    """
    query_lower = query.lower()
    
    # 按优先级匹配关键词
    for intent, keywords in INTENT_KEYWORDS.items():
        for keyword in keywords:
            if keyword in query_lower:
                return intent
    
    return "unknown"


def parse_province(query: str) -> str:
    """
    识别省份
    
    Args:
        query: 用户查询
    
    Returns:
        省份，未找到返回 None
    """
    for province in PROVINCES:
        if province in query:
            return province
    return None


def parse_subject(query: str) -> str:
    """
    识别科类
    
    Args:
        query: 用户查询
    
    Returns:
        科类，未找到返回 None
    """
    for subject in SUBJECTS:
        if subject in query:
            return subject
    return None


def calculate_score_range(score: int) -> list:
    """
    计算分数区间
    
    Args:
        score: 用户分数
    
    Returns:
        分数区间 [score+20, score, score-20]
    """
    if score is None:
        return None
    return [score + 20, score, score - 20]


def query_score_rank(score: int, province: str = None, subject: str = None) -> list:
    """
    查询分数对应的所有匹配数据
    
    Args:
        score: 分数
        province: 省份（可选）
        subject: 科类（可选）
    
    Returns:
        匹配的数据列表，每个元素包含：省份、年份、科类、分数、累计人数
    """
    try:
        # 读取 Excel 文件
        df = pd.read_excel(EXCEL_PATH)
        
        # 过滤条件
        filtered_df = df[df['分数'].astype(str).str.contains(str(score))]
        
        if province:
            filtered_df = filtered_df[filtered_df['省份'] == province]
        
        if subject:
            # 科类映射规则：理科和物理组是一个类别，文科和历史组是一个类别
            if subject == "理科":
                filtered_df = filtered_df[filtered_df['科类'].isin(["理科", "物理组"])]
            elif subject == "文科":
                filtered_df = filtered_df[filtered_df['科类'].isin(["文科", "历史组"])]
            else:
                filtered_df = filtered_df[filtered_df['科类'] == subject]
        
        # 返回所有匹配的数据
        results = []
        for _, row in filtered_df.iterrows():
            results.append({
                "省份": row['省份'],
                "年份": row['年份'],
                "科类": row['科类'],
                "分数": row['分数'],
                "累计人数": row['累计人数']
            })
        
        return results
    except Exception as e:
        print(f"查询分数排名时出错: {e}")
        return []


def query_score_range_ranks(score_range: list, province: str = None, subject: str = None) -> dict:
    """
    查询分数区间对应的排名（三档）
    
    Args:
        score_range: 分数区间 [冲刺, 稳妥, 保底]
        province: 省份（可选）
        subject: 科类（可选）
    
    Returns:
        三档排名 {score: [匹配数据列表]}
    """
    if score_range is None:
        return {}
    
    results = {}
    for score in score_range:
        data_list = query_score_rank(score, province, subject)
        results[score] = data_list
    
    return results


def query_admission_lines(cumulative_rank: int, score: int, subject: str = None) -> list:
    """
    根据累计人数和分数查询投档线
    
    Args:
        cumulative_rank: 累计人数（位次）
        score: 分数
        subject: 科类（可选）
    
    Returns:
        匹配的投档线数据列表，按最低分位次正序排序，取前5条
    """
    try:
        all_data = []
        
        # 读取所有投档线文件
        for file_path in ADMISSION_FILES:
            df = pd.read_excel(file_path)
            
            # 转换最低分位次为数字类型
            df['最低分位次'] = pd.to_numeric(df['最低分位次'], errors='coerce')
            df['最低分'] = pd.to_numeric(df['最低分'], errors='coerce')
            
            # 过滤条件
            # 1. 累计人数 <= 最低分位次
            # 2. 分数 >= 最低分
            filtered_df = df[
                (df['最低分位次'] >= cumulative_rank) &
                (df['最低分'] <= score)
            ]
            
            # 科类过滤
            if subject:
                # 科类映射规则
                if subject == "理科":
                    filtered_df = filtered_df[filtered_df['科目'].isin(["理科", "物理组"])]
                elif subject == "文科":
                    filtered_df = filtered_df[filtered_df['科目'].isin(["文科", "历史组"])]
                else:
                    filtered_df = filtered_df[filtered_df['科目'] == subject]
            
            # 转换为字典列表
            for _, row in filtered_df.iterrows():
                all_data.append({
                    "年份": row['年份'],
                    "学校": row['学校'],
                    "批次": row['批次'],
                    "科目": row['科目'],
                    "最低分": row['最低分'],
                    "最低分位次": row['最低分位次'],
                    "录取人数": row['录取人数']
                })
        
        # 按照 |学生位次 - 学校最低位次| 取最小值，不区分年份，取前5条
        # 计算每个学校的位次差值
        for data in all_data:
            data['位次差值'] = abs(cumulative_rank - data['最低分位次'])
        
        # 按位次差值排序（从小到大），取前5条
        all_data.sort(key=lambda x: x['位次差值'])
        result = all_data[:5]
        
        # 移除临时字段
        for data in result:
            del data['位次差值']
        
        return result
    except Exception as e:
        print(f"查询投档线时出错: {e}")
        return []


def analyze_query(query: str) -> dict:
    """
    分析用户查询
    
    Args:
        query: 用户查询
    
    Returns:
        解析结果
    """
    result = {
        "intent": None,
        "score": None,
        "score_range": None,
        "province": None,
        "subject": None,
        "raw_query": query
    }
    
    # 解析分数
    result["score"] = parse_score(query)
    
    # 计算分数区间
    result["score_range"] = calculate_score_range(result["score"])
    
    # 识别意图
    result["intent"] = parse_intent(query)
    
    # 识别省份
    result["province"] = parse_province(query)
    
    # 识别科类
    result["subject"] = parse_subject(query)
    
    return result


def query_enrollment_plans_by_schools(admission_data: list) -> dict:
    """
    根据投档线数据中的学校名称查询招生计划
    
    Args:
        admission_data: 投档线数据列表
    
    Returns:
        学校名称到招生计划的映射
    """
    try:
        # 读取招生计划文件
        df = pd.read_excel(ENROLLMENT_PLAN_FILE)
        
        # 提取所有学校名称
        school_names = set()
        for item in admission_data:
            school_names.add(item["学校"])
        
        # 按学校分组查询
        school_plans = {}
        for school in school_names:
            # 过滤该学校的所有招生计划
            school_df = df[df["学校"] == school]
            
            # 转换为字典列表
            plans = []
            for _, row in school_df.iterrows():
                if row["年份"] != 2024:
                    continue
                plans.append({
                        "年份": row["年份"],
                        "生源地": row["生源地"],
                        "学校": row["学校"],
                        "批次": row["批次"],
                        "科类": row["科类"],
                        # "省份": row["省份"],
                        "城市": row["城市"],
                        "软科排名": row["软科排名"],
                        "_985": row["_985"],
                        "_211": row["_211"],
                        "双一流": row["双一流"],
                        # "门类": row["门类"],
                        # "一级学科": row["一级学科"],
                        "专业": row["专业"],
                        "专业代码": row["专业代码"],
                        "招生人数": row["招生人数"],
                        # "学制": row["学制"],
                        "学费": row["学费"]
                    })
            
            school_plans[school] = plans
        
        return school_plans
    except Exception as e:
        print(f"查询招生计划时出错: {e}")
        return {}


def filter_majors(enrollment_plans: dict, user_interests: list = None, subject: str = None) -> dict:
    """
    专业过滤引擎，从几十个专业里挑 2-3 个
    
    Args:
        enrollment_plans: 学校到招生计划的映射
        user_interests: 用户兴趣列表（可选）
        subject: 科类（可选）
    
    Returns:
        过滤后的招生计划，每个学校保留 2-3 个专业
    """
    # 默认优先专业类别
    default_priority_categories = [
        "计算机科学与技术",
        "软件工程",
        "电子信息工程",
        "自动化",
        "人工智能",
        "机械工程",
        "电气工程及其自动化",
        "通信工程",
        "统计学",
        "信息管理与信息系统"
    ]
    
    # 使用用户兴趣或默认优先类别
    priority_categories = user_interests if user_interests else default_priority_categories
    
    filtered_plans = {}
    
    for school, plans in enrollment_plans.items():
        if not plans:
            continue
        
        # 规则0：根据 subject 过滤（科类映射规则）
        if subject:
            filtered_by_subject = []
            for plan in plans:
                plan_subject = plan.get("科类", "")
                # 科类映射规则：理科和物理组是一个类别，文科和历史组是一个类别
                if subject == "理科":
                    if plan_subject in ["理科", "物理组", "物理"]:
                        filtered_by_subject.append(plan)
                elif subject == "文科":
                    if plan_subject in ["文科", "历史组", "历史"]:
                        filtered_by_subject.append(plan)
                else:
                    if plan_subject == subject:
                        filtered_by_subject.append(plan)
            
            # 如果有过滤结果，使用过滤后的数据
            if filtered_by_subject:
                plans = filtered_by_subject
        
        # 规则1：招生人数过滤（招生人数 >= 5）
        filtered_by_count = [p for p in plans if p.get("招生人数", 0) >= 5]
        
        if not filtered_by_count:
            # 如果没有符合招生人数要求的专业，使用原始数据
            filtered_by_count = plans
        
        # 规则2：专业类别过滤
        # 检查专业名称是否包含优先类别关键词
        priority_majors = []
        other_majors = []
        
        for plan in filtered_by_count:
            major_name = plan.get("专业", "")
            is_priority = False
            
            for category in priority_categories:
                if category in major_name:
                    priority_majors.append(plan)
                    is_priority = True
                    break
            
            if not is_priority:
                other_majors.append(plan)
        
        # 合并：优先类别在前
        all_majors = priority_majors + other_majors
        
        # 规则3：只保留招生人数 Top3
        # 按招生人数降序排序
        all_majors.sort(key=lambda x: x.get("招生人数", 0), reverse=True)
        
        # 取前2个
        top_majors = all_majors[:2]
        
        filtered_plans[school] = top_majors
    
    return filtered_plans


if __name__ == "__main__":
    # 测试用例
    test_queries = [
        # "500分能上什么大学",
        # "安徽500分能上什么大学",
        # "500分排名多少",
        # "500分有多少人",
        "安徽理科500分能上什么大学"
    ]
    
    # 构建结构化结果
    structured_result = {
        "test_queries": [],
        "admission_test": None
    }
    
    for query in test_queries:
        query_result = analyze_query(query)
        
        # Step2: 三档排名查询
        rank_data = {}
        if query_result["score_range"]:
            ranks = query_score_range_ranks(
                query_result["score_range"],
                query_result["province"],
                query_result["subject"]
            )
            print(ranks)
            print("\n")
            for score, data_list in ranks.items():
                rank_data[score] = data_list
        
        query_result["rank_data"] = rank_data
        
        # 使用 rank_data 中的数据查询投档线和招生计划
        query_result["admission_plans"] = []
        
        # 收集所有学校名称，避免重复查询
        all_schools = set()
        all_admission_data = []
        
        # 第一遍：收集所有学校和投档线数据
        for score, data_list in rank_data.items():
            for rank_item in data_list:
                cumulative_rank = rank_item["累计人数"]
                subject = rank_item["科类"]
                
                # 查询投档线
                admission_data = query_admission_lines(cumulative_rank, score, subject)
                
                if admission_data:
                    # 保存投档线数据
                    all_admission_data.append({
                        "score": score,
                        "cumulative_rank": cumulative_rank,
                        "subject": subject,
                        "year": rank_item["年份"],
                        "province": rank_item["省份"],
                        "admission_data": admission_data
                    })
        
        # 对all_admission_data按照 |学生位次 - 学校最低位次| 取最小值，不区分年份，取前5条
        # 展开所有学校数据并计算位次差值
        all_schools_with_rank = []
        for item in all_admission_data:
            student_rank = item["cumulative_rank"]
            for school_data in item["admission_data"]:
                school_rank = school_data.get("最低分位次", 0)
                rank_diff = abs(student_rank - school_rank)
                all_schools_with_rank.append({
                    "rank_diff": rank_diff,
                    "student_rank": student_rank,
                    "school_data": school_data,
                    "parent_item": item
                })
        
        # 按位次差值排序，取前15条
        all_schools_with_rank.sort(key=lambda x: x["rank_diff"])
        top5_schools = all_schools_with_rank[:15]
        
        # 重新构建 all_admission_data，只保留前5条数据
        filtered_admission_data = []
        for school_info in top5_schools:
            # 找到对应的父项
            parent_item = school_info["parent_item"]
            # 检查是否已添加
            existing_item = None
            for item in filtered_admission_data:
                if item["score"] == parent_item["score"] and item["cumulative_rank"] == parent_item["cumulative_rank"]:
                    existing_item = item
                    break
            
            if existing_item:
                # 添加学校数据到现有项
                existing_item["admission_data"].append(school_info["school_data"])
            else:
                # 创建新项
                filtered_admission_data.append({
                    "score": parent_item["score"],
                    "cumulative_rank": parent_item["cumulative_rank"],
                    "subject": parent_item["subject"],
                    "year": parent_item["year"],
                    "province": parent_item["province"],
                    "admission_data": [school_info["school_data"]]
                })
        
        # 使用过滤后的数据
        all_admission_data = filtered_admission_data
        
        # 收集学校名称
        for item in all_admission_data:
            for school_data in item["admission_data"]:
                all_schools.add(school_data["学校"])
        
        # 一次性查询所有学校的招生计划
        if all_schools:
            # 构建临时admission_data结构用于查询
            temp_admission_data = [{'学校': school} for school in all_schools]
            all_enrollment_plans = query_enrollment_plans_by_schools(temp_admission_data)
        else:
            all_enrollment_plans = {}
        
        # 第二遍：分配招生计划数据
        for item in all_admission_data:
            # 为当前admission_data分配招生计划
            enrollment_plans = {}
            for school in [data["学校"] for data in item["admission_data"]]:
                if school in all_enrollment_plans:
                    enrollment_plans[school] = all_enrollment_plans[school]
            
            # 专业过滤：从几十个专业里挑 2-3 个
            filtered_enrollment_plans = filter_majors(enrollment_plans, subject=subject)
            
            # item["enrollment_plans"] = enrollment_plans
            item["filtered_enrollment_plans"] = filtered_enrollment_plans
            query_result["admission_plans"].append(item)
        
        structured_result["test_queries"].append(query_result)
    
    # 输出 JSON 格式结果到临时文件
    output_file = "tmp/query_result.json"
    output_dir = os.path.dirname(output_file)
    
    # 确保输出目录存在
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(structured_result, f, ensure_ascii=False, indent=2)
    print(f"结果已输出到: {output_file}")

    # 最终输入LLM数据格式：
    # 从 structured_result 中提取数据，组合成LLM友好的格式
    llm_input_data = []
    
    for query in structured_result.get("test_queries", []):
        # 提取学生基本信息
        student_info = {
            "分数": query.get("score"),
            "位次": None,
            "省份": query.get("province"),
            "科类": query.get("subject")
        }
        
        # 从 rank_data 中获取位次信息（取用户查询分数对应的位次）
        rank_data = query.get("rank_data", {})
        query_score = query.get("score", 500)
        # 尝试整数key和字符串key
        if query_score in rank_data and rank_data[query_score]:
            student_info["位次"] = rank_data[query_score][0].get("累计人数")
        elif str(query_score) in rank_data and rank_data[str(query_score)]:
            student_info["位次"] = rank_data[str(query_score)][0].get("累计人数")
        
        # 构建推荐列表（冲刺、稳妥、保底）
        recommendations = {
            "冲刺": [],
            "稳妥": [],
            "保底": []
        }
        
        admission_plans = query.get("admission_plans", [])
        for item in admission_plans:
            score = item.get("score")
            student_rank = item.get("cumulative_rank")
            
            # 根据分数档位分类
            category = "稳妥"  # 默认
            if score > 500:
                category = "冲刺"
            elif score < 500:
                category = "保底"
            
            # 提取学校和专业信息
            admission_data = item.get("admission_data", [])
            filtered_plans = item.get("filtered_enrollment_plans", {})
            
            for school_data in admission_data:
                school_name = school_data.get("学校")
                school_rank = school_data.get("最低分位次")
                
                # 获取该学校的专业
                majors = filtered_plans.get(school_name, [])
                for major in majors[:1]:  # 只取第一个专业
                    major_name = major.get("专业", "未知专业")
                    recommendations[category].append({
                        "学校": school_name,
                        "专业": major_name,
                        "最低位次": int(school_rank) if school_rank else 0
                    })
        
        # 构建LLM输入格式
        llm_format = {
            "学生": student_info,
            "推荐": recommendations
        }
        llm_input_data.append(llm_format)
    
    # 写入新的文件（与query_result.json同级别）
    llm_output_file = "tmp/llm_input.json"
    with open(llm_output_file, "w", encoding="utf-8") as f:
        json.dump(llm_input_data, f, ensure_ascii=False, indent=2)
    print(f"LLM输入数据已输出到: {llm_output_file}")

    # top major

    
        # # Step3: 投档线查询测试
        # admission_data = query_admission_lines(86358, 500, "理科")
        
        # if admission_data:
        #     # Step4: 招生计划查询测试
        #     enrollment_plans = query_enrollment_plans_by_schools(admission_data)
            
        #     structured_result["admission_test"] = {
        #         "cumulative_rank": 86358,
        #         "score": 500,
        #         "subject": "理科",
        #         "admission_data": admission_data,
        #         "enrollment_plans": enrollment_plans
        #     }
        
        # 输出 JSON 格式结果
        # print(json.dumps(structured_result, ensure_ascii=False, indent=2))
