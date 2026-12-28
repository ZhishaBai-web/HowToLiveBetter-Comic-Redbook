import json
import pandas as pd
from picture1 import get_flow_and_exchange
from picture2 import get_user_picture
from ai_analysis import get_ai_response
from picture_describe import get_picture_describe
import re

def multiline_input(prompt):
    print(f"{prompt}（输入 END 结束）：")
    lines = []

    while True:
        line = input()
        if line.strip() == "END":
            break
        lines.append(line)

    return "\n".join(lines)

def get_redbook_consequence(json_str):
    data = json.loads(json_str)["data"]

    metrics = {
        item["quota"]: item
        for item in data["analyse_infos"]
    }

    click = metrics["clickRate"]
    interact = metrics["interactRate"]
    content = metrics["contentRich"]
    watch = metrics["viewTimeAvg"]
    fans = metrics["followFromDiscovery"]

    result = f"""
小红书评价（仅供参考）：
封面点击率{click['count'] * 100:.1f}%，同类中位数{click['median'] * 100:.1f}%，{click['summary']}作者；
互动率{interact['count'] * 100:.1f}%，同类中位数{interact['median'] * 100:.1f}%，{interact['summary']}作者；
内容丰富度{content['count']:.1f}，同类中位数{content['median']:.1f}，{content['summary']}作者；
平均观看时长{watch['count']:g}秒，同类中位数{watch['median']:g}秒，{watch['summary']}作者；
涨粉数{fans['count']:g}，同类中位数{fans['median']:g}，{fans['summary']}作者。
    """
    return result

def get_value(data, key):
    value = data.get(key)
    return "缺失" if value is None or value == "" else value

def get_source_excel(source_json_str,name):
    data = json.loads(source_json_str)           # 将传入的json字符串解析为python字典对象
    result = data.get("data")             # 获取data的值，如果不存在则赋值为空字典
    sources = result.get("source")               # 获取source的值，如果不存在则赋值为空字典
    if not any(item.get("source_type") == 2 for item in sources):
        search_source = {
            "title": "搜索",
            "color": "#FF2442",
            "value": 0,
            "value_with_double": 0,
            "source_type": 2,
            "info": {
                "click_rate": 0,
                "like_count": 0,
                "collect_count": 0,
                "comment_count": 0,
                "imp_rate": 0,
                "view_rate": 0,
                "view_count": 0,
                "imp_count": 0,
                "interaction_rate": 0,
                "view_time_avg": 0,
                "interaction_count": 0
            }
        }
        sources.insert(2, search_source)
    if not any(item.get("source_type") == 5 for item in sources):
        search_source = {
            "title": "关注页面",
            "color": "#FF2442",
            "value": 0,
            "value_with_double": 0,
            "source_type": 5,
            "info": {
                "click_rate": 0,
                "like_count": 0,
                "collect_count": 0,
                "comment_count": 0,
                "imp_rate": 0,
                "view_rate": 0,
                "view_count": 0,
                "imp_count": 0,
                "interaction_rate": 0,
                "view_time_avg": 0,
                "interaction_count": 0
            }
        }
        sources.insert(3, search_source)
    if not any(item.get("source_type") == 3 for item in sources):
        profile_source = {
            "title": "个人主页",
            "color": "#FF2442",
            "value": 0,
            "value_with_double": 0,
            "source_type": 3,
            "info": {
                "click_rate": 0,
                "like_count": 0,
                "collect_count": 0,
                "comment_count": 0,
                "imp_rate": 0,
                "view_rate": 0,
                "view_count": 0,
                "imp_count": 0,
                "interaction_rate": 0,
                "view_time_avg": 0,
                "interaction_count": 0
            }
        }
        sources.append(profile_source)

    source_order = {1: 0, 3: 1, 2: 2, 5: 3, 99: 4}
    sources = [
        item for item in sources
        if item.get("source_type") in source_order
    ]
    sources.sort(key=lambda item: source_order[item["source_type"]])
    timestamp = result.get("last_update_time")   # 转换数据最后更新时间
    post_days = result.get("note_post_days")     # 数据获取日距离笔记发布的时间
    if timestamp is not None:                    # 判断时间戳是否存在
        update_time = (
            pd.to_datetime(timestamp, unit="ms", utc=True)   # 将毫秒时间戳转成utc标准datetime对象
            .tz_convert("Asia/Shanghai")         # 将UTC时区转换为东八区上海时区
            .strftime("%Y-%m-%d %H:%M:%S")       # 格式化为 年-月-日 时:分:秒 的字符串格式
        )
    else:
        update_time = "缺失"

    rows = []                            # 存放字典列表，为DataFrame转换做准备
    for item in sources:                 # 遍历列表sources，获取各来源信息
        info = item.get("info") or {}         # 各来源信息详细数据
        rows.append({
            "流量来源": get_value(item, "title"),
            "来源类型": get_value(item, "source_type"),   # 1-首页推荐，2-搜索，3-个人主页，5-关注页面，99-其他来源
            "曝光量": get_value(info, "imp_count"),
            "阅读量": get_value(info, "view_count"),
            "点击率": get_value(info, "click_rate"),
            "点赞量": get_value(info, "like_count"),
            "收藏量": get_value(info, "collect_count"),
            "评论量": get_value(info, "comment_count"),
            "互动量": get_value(info, "interaction_count"),
            "互动率": get_value(info, "interaction_rate"),
            "曝光占比": get_value(info, "imp_rate"),
            "阅读占比": get_value(info, "view_rate"),
            "平均阅读时长": get_value(info, "view_time_avg"),
            "最后更新时间": update_time,
            "发布天数": post_days
        })
    columns = [                                  # 列名
        "流量来源","来源类型","曝光量","阅读量","点击率","点赞量","收藏量","评论量",
        "互动量","互动率","曝光占比","阅读占比","平均阅读时长","最后更新时间","发布天数"
    ]
    df = pd.DataFrame(rows, columns=columns)    # 获取DataFrame

    # 修正缺失值
    if df.loc[4, "曝光占比"] == "缺失":
        df.loc[4, "曝光占比"] = 100 - df.loc[0:3, "曝光占比"].sum()
        df["曝光占比"] = df["曝光占比"].round(1)
    if df.loc[4, "阅读占比"] == "缺失":
        df.loc[4, "阅读占比"] = 100 - df.loc[0:3, "阅读占比"].sum()
        df["阅读占比"] = df["阅读占比"].round(1)
    if df.loc[4, "曝光量"] == "缺失":
        df.loc[4, "曝光量"] = df.loc[0:3, "曝光量"].sum() / df.loc[0:3, "曝光占比"].sum() * df.loc[4, "曝光占比"]
        df.loc[4, "曝光量"] = int(round(df.loc[4, "曝光量"], 0))
    if df.loc[4, "阅读量"] == "缺失":
        df.loc[4, "阅读量"] = df.loc[0:3, "阅读量"].sum() / df.loc[0:3, "阅读占比"].sum() * df.loc[4, "阅读占比"]
        df.loc[4, "阅读量"] = int(round(df.loc[4, "阅读量"], 0))
    if df.loc[4, "点击率"] == "缺失":
        df.loc[4, "点击率"] = df.loc[4, "阅读量"] / df.loc[4, "曝光量"] * 100
        df["点击率"] = df["点击率"].round(1)
    if df.loc[4, "点赞量"] == "缺失":
        df.loc[4, "点赞量"] = df.loc[0:3, "点赞量"].sum() / df.loc[0:3, "阅读量"].sum() * df.loc[4, "阅读量"]
        df.loc[4, "点赞量"] = int(round(df.loc[4, "点赞量"], 0))
    if df.loc[4, "收藏量"] == "缺失":
        df.loc[4, "收藏量"] = df.loc[0:3, "收藏量"].sum() / df.loc[0:3, "阅读量"].sum() * df.loc[4, "阅读量"]
        df.loc[4, "收藏量"] = int(round(df.loc[4, "收藏量"], 0))
    if df.loc[4, "评论量"] == "缺失":
        df.loc[4, "评论量"] = df.loc[0:3, "评论量"].sum() / df.loc[0:3, "阅读量"].sum() * df.loc[4, "阅读量"]
        df.loc[4, "评论量"] = int(round(df.loc[4, "评论量"], 0))
    if df.loc[4, "互动量"] == "缺失":
        df.loc[4, "互动量"] = df.loc[4, "点赞量"] + df.loc[4, "收藏量"] + df.loc[4, "评论量"]
        df["互动量"] = df["互动量"].round(1)
    if df.loc[4, "互动率"] == "缺失":
        df.loc[4, "互动率"] = df.loc[4, "互动量"] / df.loc[4, "阅读量"] * 100
        df["互动率"] = df["互动率"].round(1)
    if df.loc[4, "平均阅读时长"] == "缺失":
        df.loc[4, "平均阅读时长"] = (df.loc[0:3, "平均阅读时长"]* df.loc[0:3, "阅读量"]).sum()/ df.loc[0:3, "阅读量"].sum()
        df["平均阅读时长"] = df["平均阅读时长"].round(1)

    output_file = f"{name}_source_14days.xlsx"   # excel文件名
    df.to_excel(                                 # df转excel
        output_file,
        index=False,                             # 不输出pandas自带的行索引列
        na_rep="缺失"                             # 将df里面的NaN空值替换成字符串“缺失”
    )
    print(f"\nExcel 导出成功：{output_file}")
    return output_file

def get_user_excel(user_json_str,name):
    data = json.loads(user_json_str)["data"]
    dimension_map = {                 # 中文映射
        "gender": "性别分布",
        "age": "年龄分布",
        "city": "城市分布",
        "interest": "兴趣分布"
    }
    update_time = pd.to_datetime(    #转换时间戳（毫秒）
        data.get("last_update_time"),
        unit="ms",
        utc=True
    ).tz_convert("Asia/Shanghai").strftime("%Y-%m-%d %H:%M:%S")

    rows = []     # 4. 提取画像数据，整理为 DataFrame
    for key, project_name in dimension_map.items():
        for item in data.get(key, []):
            rows.append({
                "统计项目": project_name,
                "统计类别": item.get("title", "缺失"),
                "用户占比": item.get("value", "缺失"),
                "最后更新时间": update_time,
                "发布天数": data.get("note_post_days", "缺失")
            })

    df = pd.DataFrame(rows, columns=[   # 5. 创建 DataFrame，并固定列顺序
        "统计项目",
        "统计类别",
        "用户占比",
        "最后更新时间",
        "发布天数"
    ])
    output_file=f"{name}_user_14days.xlsx"
    df.to_excel(         #  导出 Excel
        output_file,
        index=False,
        engine="openpyxl"
    )
    print(f"\nExcel 导出成功：{output_file}")
    return output_file


image_path=input("输入图片地址：\n")
title=input("输入文章标题：\n")
name=re.search(r"第[一二三四五六七八九十\d]+章", title).group()

content = multiline_input("输入文章内容")
source_json_str = multiline_input("输入首页推荐json")
user_json_str = multiline_input("输入男性json")
redbook_json_str = multiline_input("输入较好json")

redbook_consequence=get_redbook_consequence(redbook_json_str)
print(redbook_consequence)

source_path=get_source_excel(source_json_str,name)
user_path=get_user_excel(user_json_str,name)
get_flow_and_exchange(name,source_path)
get_user_picture(name,user_path)

picture_consequence=get_picture_describe(image_path)

ai_response=get_ai_response(name,source_path,user_path,title,content,redbook_consequence,picture_consequence)
print(ai_response)
