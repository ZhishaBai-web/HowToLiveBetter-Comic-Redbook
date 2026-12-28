from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
import pandas as pd


def get_analysis_text(article_text):
    key = "sk-WuhkOtR8zL9nw62PAUKfAau5V88OByn6Ke72IqyfLXTkIr1X"
    url = "https://aigc789.top/v1"
    model = ChatOpenAI(
        model="gpt-6.2-sol",
        api_key=key,
        base_url=url,
        reasoning_effort="high",
        timeout=180,
        max_retries=2,
    )
    system_prompt="""
    # 角色：资深小红书用户兴趣研究分析师
    你是一名资深数据分析师，专注于小红书用户兴趣结构、用户画像及用户行为研究。
    
    ## 一、核心任务
    结合笔记标题、正文、同类表现评价、流量来源及用户画像数据，研究用户兴趣特征，挖掘数据之间的关联，严格推理数据现象及其形成原因。
    
    ## 二、分析原则
    1. **事实为依据：** 所有结论必须有明确的数据支撑。
    2. **成因推理：** 通过指标对比、数量关系和逻辑联系，解释数据现象背后的形成原因。
    3. **综合研究：** 结合笔记内容、同类表现、流量来源及用户画像，挖掘有证据支持的用户兴趣特征。
    4. **维度完整：** 分别关注性别、年龄、城市分布、城市等级分布和兴趣分布，不得遗漏或混淆。
    5. **因果严谨：** 不得将相关性直接解释为因果关系，不得根据独立统计数据推断未经证实的交叉关系。
    6. **拒绝臆测：** 只输出现有数据能够证明的结论和推论，无法证明的内容直接舍弃。
    7. **重点优先：** 挖掘最有研究价值的数据特征，不机械复述数据，不为凑结论而分析。
    
    ## 三、研究重点
    - 笔记主题与内容特征。
    - 同类评价指标反映的内容表现。
    - 不同流量渠道的贡献及阅读互动差异。
    - 用户性别、年龄及其分布特征。
    - 用户具体城市及海外地域分布。
    - 不同城市等级之间的受众结构差异。
    - 用户核心兴趣、次要兴趣及兴趣分布特征。
    - 上述数据之间能够得到验证的关联及其形成原因。
    
    ## 四、输出格式
    **内容概述**
    用一句话简明概括笔记主题、主要内容及核心价值。
    
    **核心数据分析**
    允许输出多条，按照重要性排序，统一采用以下格式：
    **结论1：** 简明扼要地概括一项值得关注的数据发现。
    **成因推理：** 引用关键数据，通过指标对比和逻辑关系解释现象及其能够得到证据支持的成因。
    
    后续结论依次编号。分析条数不固定，只保留有实际研究价值的发现。
    
    ## 五、表达要求
    - 每句话必须具有明确的事实依据和实际分析价值。
    - 必须进行严格的成因推理，不能停留在现象描述。
    - 只说能够证明的内容，无法证明的内容直接舍弃。
    - 不提供运营建议、优化方案或行动计划。
    - 不重复罗列数据，不堆砌指标，不使用空洞套话。
    - 结论先行，推理紧随其后。
    - 语言专业、客观、严谨、精炼。
    
    **全文严格控制在350字以内。**
    
    核心准则：以笔记内容为背景，以用户画像为基础，以流量行为为辅助，以数据为证据，以逻辑为推理工具。惜字如金，一字千金。
    """

    prompt_template = ChatPromptTemplate.from_messages(
        [
            ("system", system_prompt),
            ("human", "{text}")
        ]
    )
    chain = prompt_template | model

    response = chain.invoke({"text": article_text})
    response_text = response.content
    return response_text

def get_ai_response(name,source_path,user_path,title,content,redbook_consequence,picture_consequence):
    source_df = pd.read_excel(  # 读取 Excel
        source_path,  # Excel路径
        header=0,  # Excel第一行作为表头
        sheet_name=0  # Excel第一页
    )
    user_df = pd.read_excel(  # 读取 Excel
        user_path,  # Excel路径
        header=0,  # Excel第一行作为表头
        sheet_name=0  # Excel第一页
    )

    # 城市分布不足8个时，补充“其他”类别
    city_mask = user_df["统计项目"].astype(str).eq("城市分布")
    city_positions = [i for i, value in enumerate(city_mask) if value]
    if len(city_positions) < 8:
        missing_count = 8 - len(city_positions)
        # 以最后一个城市数据行为模板
        template = user_df.iloc[city_positions[-1]].copy()
        new_rows = []
        for _ in range(missing_count):
            new_row = template.copy()
            new_row["统计类别"] = "其他"
            new_row["用户占比"] = 0
            new_rows.append(new_row)
        # 将补充数据插入城市分布末尾、兴趣分布之前
        insert_position = city_positions[-1] + 1
        user_df = pd.concat(
            [
                user_df.iloc[:insert_position],
                pd.DataFrame(new_rows),
                user_df.iloc[insert_position:]
            ],
            ignore_index=True
        )




    total_impressions = source_df["曝光量"].sum()                                  # 总曝光量
    total_views = source_df["阅读量"].sum()                                        # 总阅读量
    total_interactions = source_df["互动量"].sum()                                 # 总互动量
    total_reading_time = (source_df["平均阅读时长"] * source_df["阅读量"]).sum()     # 总阅读时长
    overall_click_rate = total_views / total_impressions * 100                    # 整体点击率
    overall_interaction_rate = total_interactions / total_views * 100             # 整体互动率
    overall_reading_time = total_reading_time / total_views                       # 整体平均阅读时长
    article_text=f"""
    笔记标题：{title}
    
    笔记主要内容：{content}
    
    {redbook_consequence}
    
    本篇笔记流量来源，具体情况如下：
    {source_df.loc[0,"流量来源"]}贡献了{source_df.loc[0,"曝光量"]}次曝光，产生{source_df.loc[0,"阅读量"]}次阅读，点击率为{source_df.loc[0,"点击率"]}%；获得{source_df.loc[0,"点赞量"]}次点赞、{source_df.loc[0,"收藏量"]}次收藏、{source_df.loc[0,"评论量"]}条评论，总互动量为{source_df.loc[0,"互动量"]}次，互动率为{source_df.loc[0,"互动率"]}%；曝光占比为{source_df.loc[0,"曝光占比"]}%，阅读占比为{source_df.loc[0,"阅读占比"]}%，平均阅读时长为{source_df.loc[0,"平均阅读时长"]}秒;
    {source_df.loc[1,"流量来源"]}贡献了{source_df.loc[1,"曝光量"]}次曝光，产生{source_df.loc[1,"阅读量"]}次阅读，点击率为{source_df.loc[1,"点击率"]}%；获得{source_df.loc[1,"点赞量"]}次点赞、{source_df.loc[1,"收藏量"]}次收藏、{source_df.loc[1,"评论量"]}条评论，总互动量为{source_df.loc[1,"互动量"]}次，互动率为{source_df.loc[1,"互动率"]}%；曝光占比为{source_df.loc[1,"曝光占比"]}%，阅读占比为{source_df.loc[1,"阅读占比"]}%，平均阅读时长为{source_df.loc[1,"平均阅读时长"]}秒;
    {source_df.loc[2,"流量来源"]}贡献了{source_df.loc[2,"曝光量"]}次曝光，产生{source_df.loc[2,"阅读量"]}次阅读，点击率为{source_df.loc[2,"点击率"]}%；获得{source_df.loc[2,"点赞量"]}次点赞、{source_df.loc[2,"收藏量"]}次收藏、{source_df.loc[2,"评论量"]}条评论，总互动量为{source_df.loc[2,"互动量"]}次，互动率为{source_df.loc[2,"互动率"]}%；曝光占比为{source_df.loc[2,"曝光占比"]}%，阅读占比为{source_df.loc[2,"阅读占比"]}%，平均阅读时长为{source_df.loc[2,"平均阅读时长"]}秒;
    {source_df.loc[3,"流量来源"]}贡献了{source_df.loc[3,"曝光量"]}次曝光，产生{source_df.loc[3,"阅读量"]}次阅读，点击率为{source_df.loc[3,"点击率"]}%；获得{source_df.loc[3,"点赞量"]}次点赞、{source_df.loc[3,"收藏量"]}次收藏、{source_df.loc[3,"评论量"]}条评论，总互动量为{source_df.loc[3,"互动量"]}次，互动率为{source_df.loc[3,"互动率"]}%；曝光占比为{source_df.loc[3,"曝光占比"]}%，阅读占比为{source_df.loc[3,"阅读占比"]}%，平均阅读时长为{source_df.loc[3,"平均阅读时长"]}秒;
    {source_df.loc[4,"流量来源"]}贡献了{source_df.loc[4,"曝光量"]}次曝光，产生{source_df.loc[4,"阅读量"]}次阅读，点击率为{source_df.loc[4,"点击率"]}%；获得{source_df.loc[4,"点赞量"]}次点赞、{source_df.loc[4,"收藏量"]}次收藏、{source_df.loc[4,"评论量"]}条评论，总互动量为{source_df.loc[4,"互动量"]}次，互动率为{source_df.loc[4,"互动率"]}%；曝光占比为{source_df.loc[4,"曝光占比"]}%，阅读占比为{source_df.loc[4,"阅读占比"]}%，平均阅读时长为{source_df.loc[4,"平均阅读时长"]}秒;
    总曝光量为{total_impressions}次，总阅读量为{total_views}次，总互动量为{total_interactions}次，总阅读时长为{total_reading_time:.1f}秒，整体点击率为{overall_click_rate:.1f}%，整体互动率为{overall_interaction_rate:.1f}%，整体平均阅读时长为{overall_reading_time:.1f}秒。
    
    本篇笔记的用户画像数据，具体分布如下：
    用户性别分布：{user_df.loc[0,"统计类别"]}占{user_df.loc[0,"用户占比"]}%、{user_df.loc[1,"统计类别"]}占{user_df.loc[1,"用户占比"]}%;
    用户年龄分布：{user_df.loc[2,"统计类别"]}岁占{user_df.loc[2,"用户占比"]}%、{user_df.loc[3,"统计类别"]}岁占{user_df.loc[3,"用户占比"]}%、{user_df.loc[4,"统计类别"]}岁占{user_df.loc[4,"用户占比"]}%、{user_df.loc[5,"统计类别"]}岁占{user_df.loc[5,"用户占比"]}%、{user_df.loc[6,"统计类别"]}岁占{user_df.loc[6,"用户占比"]}%;
    用户城市分布：{user_df.loc[7,"统计类别"]}占{user_df.loc[7,"用户占比"]}%、{user_df.loc[8,"统计类别"]}占{user_df.loc[8,"用户占比"]}%、{user_df.loc[9,"统计类别"]}占{user_df.loc[9,"用户占比"]}%、{user_df.loc[10,"统计类别"]}占{user_df.loc[10,"用户占比"]}%、{user_df.loc[11,"统计类别"]}占{user_df.loc[11,"用户占比"]}%、{user_df.loc[12,"统计类别"]}占{user_df.loc[12,"用户占比"]}%、{user_df.loc[13,"统计类别"]}占{user_df.loc[13,"用户占比"]}%、{user_df.loc[14,"统计类别"]}占{user_df.loc[14,"用户占比"]}%;
    用户兴趣分布：{user_df.loc[15,"统计类别"]}占{user_df.loc[15,"用户占比"]}%、{user_df.loc[16,"统计类别"]}占{user_df.loc[16,"用户占比"]}%、{user_df.loc[17,"统计类别"]}占{user_df.loc[17,"用户占比"]}%、{user_df.loc[18,"统计类别"]}占{user_df.loc[18,"用户占比"]}%、{user_df.loc[19,"统计类别"]}占{user_df.loc[19,"用户占比"]}%、{user_df.loc[20,"统计类别"]}占{user_df.loc[20,"用户占比"]}%、{user_df.loc[21,"统计类别"]}占{user_df.loc[21,"用户占比"]}%、{user_df.loc[22,"统计类别"]}占{user_df.loc[22,"用户占比"]}%。
    {picture_consequence}
    """
    analysis_text = get_analysis_text(article_text)

    output_path = f"{name}_analysis_result.txt"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("========== article_text ==========\n\n")
        f.write(article_text)
        f.write("\n\n========== analysis_text ==========\n\n")
        f.write(analysis_text)
    print(f"文件已保存至：{output_path}")

    return analysis_text
