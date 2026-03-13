import re
import pandas as pd
import json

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
        
        # 按年份分组，每个年份按最低分位次正序排序，取前5条
        import collections
        
        # 按年份分组
        year_groups = collections.defaultdict(list)
        for data in all_data:
            year_groups[data['年份']].append(data)
        
        # 对每个年份的数据按最低分位次正序排序，取前5条
        result = []
        for year, year_data in year_groups.items():
            # 按最低分位次正序排序
            year_data.sort(key=lambda x: x['最低分位次'])
            # 取前5条
            result.extend(year_data[:5])
        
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
                if row["年份"] != "2024":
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
                        "学制": row["学制"],
                        "学费": row["学费"]
                    })
            
            school_plans[school] = plans
        
        return school_plans
    except Exception as e:
        print(f"查询招生计划时出错: {e}")
        return {}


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
        structured_result["test_queries"].append(query_result)
        print(query_result)
        print("\n")
        print(structured_result)

    
        # Step3: 投档线查询测试
        admission_data = query_admission_lines(86358, 500, "理科")
        
        if admission_data:
            # Step4: 招生计划查询测试
            enrollment_plans = query_enrollment_plans_by_schools(admission_data)
            
            structured_result["admission_test"] = {
                "cumulative_rank": 86358,
                "score": 500,
                "subject": "理科",
                "admission_data": admission_data,
                "enrollment_plans": enrollment_plans
            }
        
        # 输出 JSON 格式结果
        # print(json.dumps(structured_result, ensure_ascii=False, indent=2))
