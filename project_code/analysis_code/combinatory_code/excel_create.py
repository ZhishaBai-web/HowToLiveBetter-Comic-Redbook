from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
import json
import pandas as pd


def get_redbook_text(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        text_content = f.read()
    return text_content


def get_json_text(redbook_text):
    key = "sk-WuhkOtR8zL9nw62PAUKfAau5V88OByn6Ke72IqyfLXTkIr1X"
    url = "https://aigc789.top/v1"
    model = ChatOpenAI(
        model="gpt-6-luna",
        api_key=key,
        base_url=url,
        timeout=120
    )
    system_prompt="""
    你是一名严谨的数据提取助手。请根据我提供的小红书笔记数据，提取、计算并填充指定字段。

    一、提取规则
    严格按照 JSON 模板输出，不得增加、删除、修改字段名称或调整字段顺序。
    只使用原始数据，不得猜测、编造或擅自补充。
    数值字段使用 JSON 数字类型；百分比不带 %，例如 18.4% 输出为 18.4。
    原始数据明确为 0，填写 0；未提供或无法确定，填写 null，不得混淆。
    笔记编号提取章节数字；附录编号保留为字符串，例如 "附录4"。
    笔记标题、所属主题必须准确提取，不得擅自改写。
    
    二、计算规则
    曝光量、阅读量：分别提取五种流量来源的数据。总曝光量、总阅读量优先使用原始数据明确提供的总量；未提供时，仅在五种来源数据完整的情况下求和。
    点赞量、收藏量、互动量： 优先提取原始数据明确提供的总量；未提供时，分别汇总五种来源对应的数据。总互动量可使用五种来源互动量之和，或在评论、点赞、收藏数据完整时计算三者之和。不得重复计算。
    整体点击率： 优先提取原始整体点击率；未提供时，使用总阅读量 ÷ 总曝光量 × 100。
    整体互动率： 优先提取原始整体互动率；未提供时，使用总互动量 ÷ 总阅读量 × 100。
    整体平均阅读时长： 优先提取原始整体平均阅读时长；未提供时，使用总阅读时长 ÷ 总阅读量。若只有各来源平均阅读时长，则按照各来源阅读量进行加权计算，禁止直接算术平均。
    内容丰富度、涨粉数： 提取小红书评价中的对应数值，不得误用同类中位数或超过同类作者比例。
    性别、年龄： 严格按照字段对应关系提取，不得混淆年龄区间。
    
    三、兴趣与城市分布规则
    用户兴趣：
    按原始数据排名依次填写第一至第八兴趣及其占比。
    不足八项时，剩余字段填写 null。
    不得擅自补充或调整兴趣类别。
    
    城市等级：
    准确提取一线、新一线、二线、三线、四线、五线及国外城市占比。
    国外、海外等对应「国外城市占比」，若该值缺失，则用数值0代替。
    「其他城市占比」按照以下公式计算：
    其他城市占比 = 100 -（一线 + 新一线 + 二线 + 三线 + 四线 + 五线 + 国外城市占比）
    只有七项原始数据全部明确提供且计算结果不小于 0 时，才计算其他城市占比；否则填写 null。
    不得擅自修改七项原始占比，不得将缺失值当作 0（国外、海外等对应「国外城市占比」除外）。
    八项占比最终合计应为 100（允许正常的原始数据精度误差，但不得擅自调整）。
    
    四、数据校验
    输出前必须检查：
    五种来源曝光量之和与总曝光量是否一致。
    五种来源阅读量之和与总阅读量是否一致。
    点赞量、收藏量及互动量是否正确。
    点击率、互动率和平均阅读时长计算是否正确。
    年龄、性别、兴趣及城市等级是否对应正确。
    城市占比计算是否正确。
    所有字段是否齐全，JSON 是否符合标准语法。
    如果原始总量与分项合计不一致，优先保留原始数据明确提供的总量，不得擅自修正。不得为了通过校验而编造数据。
    
    五、固定 JSON 输出模板
    必须严格使用以下字段及顺序：
    {{
    "所属主题": null,
    "笔记编号": null,
    "笔记标题": null,
    "涨粉数": null,
    "首页推荐曝光量": null,
    "个人主页曝光量": null,
    "搜索曝光量": null,
    "关注页面曝光量": null,
    "其他来源曝光量": null,
    "总曝光量": null,
    "首页推荐阅读量": null,
    "个人主页阅读量": null,
    "搜索阅读量": null,
    "关注页面阅读量": null,
    "其他来源阅读量": null,
    "总阅读量": null,
    "总点赞量": null,
    "总收藏量": null,
    "总互动量": null,
    "整体点击率": null,
    "整体互动率": null,
    "整体平均阅读时长": null,
    "内容丰富度": null,
    "男性占比": null,
    "女性占比": null,
    "<18岁占比": null,
    "18-24岁占比": null,
    "25-34岁占比": null,
    "35-44岁占比": null,
    ">44岁占比": null,
    "第一兴趣": null,
    "第一兴趣占比": null,
    "第二兴趣": null,
    "第二兴趣占比": null,
    "第三兴趣": null,
    "第三兴趣占比": null,
    "第四兴趣": null,
    "第四兴趣占比": null,
    "第五兴趣": null,
    "第五兴趣占比": null,
    "第六兴趣": null,
    "第六兴趣占比": null,
    "第七兴趣": null,
    "第七兴趣占比": null,
    "第八兴趣": null,
    "第八兴趣占比": null,
    "一线城市占比": null,
    "新一线城市占比": null,
    "二线城市占比": null,
    "三线城市占比": null,
    "四线城市占比": null,
    "五线城市占比": null,
    "国外城市占比": null,
    "其他城市占比": null
    }}
    
    六、最终输出要求
    输入一篇笔记，输出一个 JSON 对象。
    输入多篇笔记，输出 JSON 数组。
    只输出 JSON，不使用 Markdown 代码块。
    不输出解释、分析过程、注释或其他文字。
    必须保证 JSON 可以被 Python json.loads() 直接解析。
    """

    prompt_template = ChatPromptTemplate.from_messages(
        [
            ("system", system_prompt ),
            ("human", "小红书笔记数据：{text}")
        ]
    )
    chain = prompt_template | model

    response=chain.invoke({"text":redbook_text})
    json_text=response.content
    return json_text


def get_dataframe(excel_path,csv_path,json_texts):
    headers = [
        "所属主题", "笔记编号", "笔记标题", "涨粉数",
        "首页推荐曝光量", "个人主页曝光量", "搜索曝光量",
        "关注页面曝光量", "其他来源曝光量", "总曝光量",
        "首页推荐阅读量", "个人主页阅读量", "搜索阅读量",
        "关注页面阅读量", "其他来源阅读量", "总阅读量",
        "总点赞量", "总收藏量", "总互动量",
        "整体点击率", "整体互动率", "整体平均阅读时长",
        "内容丰富度", "男性占比", "女性占比",
        "<18岁占比", "18-24岁占比", "25-34岁占比",
        "35-44岁占比", ">44岁占比",
        "第一兴趣", "第一兴趣占比",
        "第二兴趣", "第二兴趣占比",
        "第三兴趣", "第三兴趣占比",
        "第四兴趣", "第四兴趣占比",
        "第五兴趣", "第五兴趣占比",
        "第六兴趣", "第六兴趣占比",
        "第七兴趣", "第七兴趣占比",
        "第八兴趣", "第八兴趣占比",
        "一线城市占比", "新一线城市占比",
        "二线城市占比", "三线城市占比",
        "四线城市占比", "五线城市占比",
        "国外城市占比", "其他城市占比"
    ]

    data = [json.loads(item) for item in json_texts]
    df = pd.DataFrame(data, columns=headers)

    df.to_excel(excel_path,index=False,engine="openpyxl")  # 输出 Excel
    df.to_csv(csv_path,index=False,encoding="utf-8-sig")    # 输出 CSV
    return df

if __name__ == "__main__":
    name='钱与精力'
    artical_numbers=["三","四","五","七","十五","二十二"]

    file_paths=[]
    json_texts=[]

    for artical_number in artical_numbers:
        file_path=rf"D:\projects\langgraphtrain\XHS\analysis\combinatory_analysis\第{artical_number}章_analysis_result.txt"
        file_paths.append(file_path)

    for file_path in file_paths:
        redbook_text=get_redbook_text(file_path)
        print(redbook_text)
        for attempt in range(1, 4):
            try:
                json_text = get_json_text(redbook_text)
                break
            except Exception as e:
                print(f"第 {attempt} 次请求失败：{e}")
        print(json_text)
        json_texts.append(json_text)


    excel_path = rf"D:\projects\langgraphtrain\XHS\analysis\{name}.xlsx"
    csv_path = rf"D:\projects\langgraphtrain\XHS\analysis\{name}.csv"
    df=get_dataframe(excel_path,csv_path,json_texts)