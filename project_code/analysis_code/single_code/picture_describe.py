import base64
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate


def get_picture_describe(image_path):
    key = "sk-WuhkOtR8zL9nw62PAUKfAau5V88OByn6Ke72IqyfLXTkIr1X"
    url = "https://aigc789.top/v1"
    # 1. 初始化视觉模型
    llm = ChatOpenAI(
        model="gpt-5.6-luna",
        temperature=0,
        api_key=key,
        base_url=url
    )

    with open(image_path, "rb") as f:
        image_data = base64.b64encode(f.read()).decode("utf-8")
    image_url = f"data:image/jpg;base64,{image_data}"

    system_text="""
    你是一名专业的图片内容识别助手。请准确识别图片中的统计指标、类别名称及对应数值，按照占比从高到低排序，并转换为文字描述。
    
    输出格式：
    用户城市等级分布：城市等级占X%，城市等级2占X%，城市等级3占X%。
    例如：用户城市等级分布：国外占19%，三线城市占19%，新一线城市占16%，二线城市占15%，四线城市占13%，一线城市占11%，五线城市占4%。
    
    要求：
    1. 完整识别所有类别，类别数量不限。
    2. 严格依据图片数据，不得遗漏、编造或推测。
    3. 保留原始数值精度。
    4. 多个统计指标分别独立成行。
    5. 只输出识别结果，不添加解释、分析或其他内容。
    6. 无法辨认的数据明确标注为“无法识别”。
    """

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_text),
        (
            "human",
            [
                {"type": "text", "text": "请将图片内容转为文字描述。"},
                {
                    "type": "image_url",
                    "image_url": {"url": "{image_url}"}
                }
            ]
        )
    ])

    chain = prompt | llm

    response = chain.invoke({"image_url": image_url})

    return response.content
