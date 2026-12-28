import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

from matplotlib.lines import Line2D
from pathlib import Path
from matplotlib.colors import LinearSegmentedColormap


# ============================================================
# 01. 全局配置
# ============================================================

# Nature 风格 · 莫兰迪低饱和度配色
COLORS = {
    "blue":   "#526F84",  # 蓝灰：主色
    "orange": "#B69B6B",  # 赭石：次要色
    "green":  "#829A91",  # 灰绿
    "red":    "#B98270",  # 陶土红：强调色
    "purple": "#9289A3",  # 灰紫
    "yellow": "#C3B17A",  # 柔和芥末黄
    "cyan":   "#8AA9A9",  # 灰调青色
    "gray":   "#9A9FA2",  # 中性灰
}

# 性别配色：蓝灰 + 陶土色
GENDER_COLORS = [
    "#526F84",
    "#B98270",
]

# 年龄配色：5 种不同色相，兼顾类别辨识度
AGE_COLORS = [
    "#526F84",  # 蓝灰
    "#B69B6B",  # 赭石
    "#829A91",  # 灰绿
    "#9289A3",  # 灰紫
    "#B98270",  # 陶土红
]

# 城市配色：8 种颜色，适用于城市分布图
CITY_COLORS = [
    "#526F84",  # 蓝灰
    "#7893A2",  # 浅蓝灰
    "#829A91",  # 灰绿
    "#A5B4A9",  # 浅灰绿
    "#B69B6B",  # 赭石
    "#B98270",  # 陶土红
    "#9289A3",  # 灰紫
    "#9A9FA2",  # 中性灰
]

# 图表基础色
TEXT_COLOR = "#333B40"       # 标题、正文
SECONDARY_TEXT = "#7D858B"   # 次级文字、刻度
BACKGROUND_COLOR = "#FFFFFF" # 纯白背景
AXIS_COLOR = "#C9CED2"       # 坐标轴
GRID_COLOR = "#E9ECEF"       # 网格线

# 连续数值渐变：蓝灰单色系
SEQUENTIAL_COLORS = [
    "#F1F4F6",
    "#DCE4E9",
    "#BBCBD4",
    "#8FA8B7",
    "#688499",
    "#435F74",
]

# 兴趣字段：注意使用中文数字
INTEREST_NAMES = [
    "第一兴趣",
    "第二兴趣",
    "第三兴趣",
    "第四兴趣",
    "第五兴趣",
    "第六兴趣",
    "第七兴趣",
    "第八兴趣"
]

INTEREST_VALUES = [
    "第一兴趣占比",
    "第二兴趣占比",
    "第三兴趣占比",
    "第四兴趣占比",
    "第五兴趣占比",
    "第六兴趣占比",
    "第七兴趣占比",
    "第八兴趣占比"
]


# ============================================================
# 02. 全局绘图规范
# ============================================================

sns.set_theme(style="ticks",context="paper")

plt.rcParams.update({
    # 字体
    "font.family": "sans-serif",
    "font.sans-serif": ["Microsoft YaHei","Arial"],
    "axes.unicode_minus": False,
    # 字号
    "font.size": 9,
    "axes.titlesize": 11,
    "axes.labelsize": 9,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "legend.fontsize": 8,
    # 坐标轴
    "axes.linewidth": 0.8,
    "xtick.major.width": 0.8,
    "ytick.major.width": 0.8,
    "xtick.major.size": 3,
    "ytick.major.size": 3,
    # 背景
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
    # 字体嵌入
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    # 输出分辨率
    "figure.dpi": 120,
    "savefig.dpi": 600
})


# ============================================================
# 03. 读取 Excel，转换为 DataFrame
# ============================================================

def get_dataframe(excel_path):

    df = pd.read_excel(
        excel_path,
        header=0,
        index_col="笔记编号",
        sheet_name=0,
        engine="openpyxl"
    )

    # 将笔记编号恢复为普通列
    df = df.reset_index()

    # 数值字段
    numeric_columns = [
        "涨粉数",
        "首页推荐曝光量",
        "个人主页曝光量",
        "搜索曝光量",
        "关注页面曝光量",
        "其他来源曝光量",
        "总曝光量",

        "首页推荐阅读量",
        "个人主页阅读量",
        "搜索阅读量",
        "关注页面阅读量",
        "其他来源阅读量",
        "总阅读量",

        "总点赞量",
        "总收藏量",
        "总互动量",

        "整体点击率",
        "整体互动率",
        "整体平均阅读时长",
        "内容丰富度",

        "男性占比",
        "女性占比",

        "<18岁占比",
        "18-24岁占比",
        "25-34岁占比",
        "35-44岁占比",
        ">44岁占比",

        "一线城市占比",
        "新一线城市占比",
        "二线城市占比",
        "三线城市占比",
        "四线城市占比",
        "五线城市占比",
        "国外城市占比",
        "其他城市占比"
    ]

    # 添加八种兴趣占比字段
    numeric_columns.extend(INTEREST_VALUES)

    # 检查必要字段
    required_columns = [
        "笔记编号",
        "笔记标题",
        "涨粉数",
        "总曝光量",
        "总阅读量",
        "总互动量",
        "整体点击率",
        "整体互动率",
        "内容丰富度",
        "男性占比",
        "女性占比",

        "<18岁占比",
        "18-24岁占比",
        "25-34岁占比",
        "35-44岁占比",
        ">44岁占比",

        "一线城市占比",
        "新一线城市占比",
        "二线城市占比",
        "三线城市占比",
        "四线城市占比",
        "五线城市占比",
        "国外城市占比",
        "其他城市占比"
    ]

    required_columns.extend(INTEREST_NAMES)
    required_columns.extend(INTEREST_VALUES)

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Excel 缺少以下字段：{missing_columns}"
        )

    # 数值类型转换
    for col in numeric_columns:
        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    # 按笔记编号排序
    df["_排序编号"] = pd.to_numeric(
        df["笔记编号"],
        errors="coerce"
    )

    df = df.sort_values(
        "_排序编号"
    ).drop(
        columns="_排序编号"
    )

    df = df.reset_index(drop=True)

    print("DataFrame 读取成功")
    print(f"笔记数量：{len(df)}")
    print(f"字段数量：{len(df.columns)}")
    print(df.head())

    return df


# ============================================================
# 04. 通用绘图函数
# ============================================================

def save_figure(fig, filename):
    save_path = save_dir / filename
    fig.savefig(
        save_path,
        dpi=600,
        bbox_inches="tight",
        pad_inches=0.12
    )
    plt.close(fig)
    print(f"图片已导出：{save_path}")


def get_note_labels(df):

    return [
        f"笔记{int(x)}"
        for x in df["笔记编号"]
    ]


def get_normalized_data(df, columns):

    """
    获取原始数据和归一化数据。

    原始数据用于百分比标签。
    归一化数据用于100%堆叠图。
    不修改原始DataFrame。
    """

    raw = df[columns].apply(
        pd.to_numeric,
        errors="coerce"
    )

    if raw.isna().any().any():
        raise ValueError(
            f"以下字段存在缺失值："
            f"{raw.columns[raw.isna().any()].tolist()}"
        )

    row_sum = raw.sum(axis=1)

    if (row_sum <= 0).any():
        raise ValueError(
            "存在合计为0的笔记，无法绘制100%堆叠图。"
        )

    normalized = raw.div(
        row_sum,
        axis=0
    ) * 100

    return raw, normalized


# ============================================================
# 05. 医疗健康－用户性别结构分析图
# ============================================================

def plot_gender(df,theme_name):

    columns = [ "男性占比","女性占比"]       # 指定需要绘图的列名：男性占比、女性占比
    raw, data = get_normalized_data(df, columns)   # 数据预处理：raw 原始百分比数据，data 用于绘图的归一化后数据
    labels = get_note_labels(df)           # 获取x轴标签（笔记名称/笔记编号标签）

    fig, ax = plt.subplots(figsize=(7.2, 4.6))   # 创建画布与子图，设置画布尺寸

    x = np.arange(len(df))                   # 生成x轴坐标序列，每个样本对应一个x位置
    bottom = np.zeros(len(df))               # 堆叠柱状图bottom初始值，从0开始累加


    for col, color in zip( columns, GENDER_COLORS):  # 循环遍历性别列和对应配色，依次绘制堆叠柱

        values = data[col].values            # 当前这一组的绘图数值
        original = raw[col].values           # 当前这一组的原始百分比数值（用于标注文字）
        ax.bar(                  # 绘制堆叠柱状
            x,
            values,
            bottom=bottom,       # 堆叠底部起始位置
            width=0.58,          # 柱子宽度
            color=color,         # 填充颜色
            edgecolor="white",   # 柱子边框白色
            linewidth=0.7,       # 边框线宽
            label=col.replace("占比", "")  # 图例名称，去掉“占比”二字
        )

        # 在柱子内部添加百分比文本标注，只在占比≥7%时才显示文字，避免小字拥挤
        for i, value in enumerate(values):
            if value >= 7:
                ax.text(
                    x[i],
                    bottom[i] + value / 2,     # 文字垂直居中在当前色块内
                    f"{original[i]:g}%",
                    ha="center",               # 水平居中
                    va="center",               # 垂直居中
                    fontsize=8,
                    color="#222222"
                )

        bottom += values        # 更新bottom，下一组柱子叠在当前柱子上方

    # 设置x轴刻度位置和刻度标签
    ax.set_xticks(x)
    ax.set_xticklabels(labels)

    ax.set_ylim(0, 100)       # y轴范围固定0~100%

    ax.set_xlabel("")                 # x轴标题
    ax.set_ylabel("用户占比（%）")      # y轴标题

    ax.set_title(               # 图表主标题，pad控制标题和图的间距
        f"{theme_name}-用户性别结构分析图",
        pad=14
    )

    ax.yaxis.set_major_locator(        # y轴主刻度间隔20
        mticker.MultipleLocator(20)
    )

    ax.tick_params(axis='both', direction='in', length=4)  #刻度设置

    # ax.grid(                          # 开启横向网格线（仅y轴方向），浅灰色细网格
    #     axis="y",
    #     color="#E6E6E6",
    #     linewidth=0.6,
    #     alpha=0.8
    # )
    # ax.set_axisbelow(True)             # 网格放到柱子下层，不会遮挡柱子


    ax.legend(                           # 图例放在图表底部居中，两列排布，去掉图例边框
        loc="upper center",
        bbox_to_anchor=(0.5, -0.05),
        ncol=2,
        frameon=False
    )

    sns.despine(ax=ax)                  # 移除上、右边框（seaborn去边框）

    fig.tight_layout()                  # 自动紧凑排版，防止标签被截断

    save_figure(                        # 保存图片到指定文件名
        fig,
        f"{theme_name}1-用户性别结构分析.png"
    )


# ============================================================
# 06. 医疗健康－用户年龄结构分析图
# ============================================================

def plot_age(df,theme_name):

    columns = [            # 定义需要绘图的5个年龄占比列名，顺序对应堆叠顺序
        "<18岁占比",
        "18-24岁占比",
        "25-34岁占比",
        "35-44岁占比",
        ">44岁占比"
    ]

    raw, data = get_normalized_data(df, columns)   # raw：原始百分比数据；data：归一化后总和=100%的数据，用于堆叠绘图
    labels = get_note_labels(df)                   # 调用自定义函数，获取y轴标签（笔记名称/编号）

    # 创建画布和子图，设置画布尺寸 宽8.2英寸，高5.0英寸
    fig, ax = plt.subplots(figsize=(8.2, 5.0))

    y = np.arange(len(df))    # 生成y轴位置数组，每个df里的一行对应一个y坐标
    left = np.zeros(len(df))  # left 用来记录每一段堆叠条形的起始x位置，初始全部为0

    # 循环遍历年龄列 + 预先定义好的AGE_COLORS颜色列表，一一配对
    for col, color in zip( columns,AGE_COLORS):

        values = data[col].values      # 获取当前这一组归一化后的数值（用来画堆叠条，总和每行100%）
        original = raw[col].values     # 获取原始百分比数值，用来显示文字标签

        ax.barh(                 # 绘制水平堆叠条形图 barh
            y,                   # y轴位置
            values,              # 条形长度（归一化后的值）
            left=left,           # 条形左起始位置，实现堆叠效果
            height=0.58,         # 条形高度
            color=color,         # 当前分段颜色
            edgecolor="white",   # 条形边框白色
            linewidth=0.7,       # 边框线宽
            label=col.replace("占比", "")   # 图例文字，把“占比”二字删掉
        )

        for i, value in enumerate(values):     # 遍历每一条数据，在条形内部添加百分比文字
            if value >= 5:                     # 只在分段长度≥5%的时候才显示文字，避免小字挤在一起看不清
                ax.text(
                    left[i] + value / 2,       # x坐标：当前段中点
                    y[i],                      # y坐标
                    f"{original[i]:g}%",    # 展示原始百分比，:g自动去掉多余尾零
                    ha="center",               # 水平居中
                    va="center",               # 垂直居中
                    fontsize=7.5,              # 字号
                    color="#222222"            # 文字深灰色
                )

        left += values           # 更新left：把当前这一段的长度加上，作为下一段的起始位置（堆叠核心）


    ax.set_yticks(y)             # 设置y轴刻度位置
    ax.set_yticklabels(labels)   # 设置y轴刻度文字标签
    ax.invert_yaxis()            # y轴反转，第一行数据放在图表最上方
    ax.set_xlim(0, 100)          # x轴范围固定0~100百分比
    ax.set_xlabel("用户占比（%）")   # x轴标题
    ax.set_ylabel("")              # y轴标题

    # 设置图表主标题，pad控制标题和图之间的间距
    ax.set_title(f"{theme_name}-用户年龄结构分析图",pad=14)

    # x轴主刻度，每隔20%一个刻度
    ax.xaxis.set_major_locator(
        mticker.MultipleLocator(20)
    )

    ax.tick_params(axis='both', direction='in', length=4)  # 刻度设置

    # ax.grid(              # 开启x方向网格线
    #     axis="x",        # 只画横向网格线（平行x轴）
    #     color="#E6E6E6", # 网格浅灰色
    #     linewidth=0.6,   # 网格线粗细
    #     alpha=0.8        # 透明度
    # )
    # ax.set_axisbelow(True)  # 网格线放到图形底层，不会盖住条形

    ax.legend(      # 设置图例：放在图表顶部居中，锚点在图外下方，5列并排，无边框
        loc="upper center",
        bbox_to_anchor=(0.5, -0.13),
        ncol=5,
        frameon=False
    )

    sns.despine(ax=ax)      # seaborn工具，隐藏上、右边框

    # fig.text(             # 在整个画布左下角添加注释文本
    #     0.01,          # 相对画布x位置
    #     0.01,          # 相对画布y位置
    #     "注：柱体归一化至100%，标签保留原始百分比。",
    #     fontsize=7,
    #     color="#666666"
    # )

    # 自动调整布局，rect=[左,下,右,上]，留出底部注释、图例的空间，防止被截断
    fig.tight_layout(rect=[0, 0.04, 1, 1])

    # 调用自定义保存函数，输出图片
    save_figure(fig,f"{theme_name}2-用户年龄结构分析.png")


# ============================================================
# 07. 医疗健康－用户城市等级分布图
# ============================================================

def plot_city(df,theme_name):
    # 定义绘图所需的原始数据列名，顺序对应堆叠顺序
    columns = [
        "一线城市占比",
        "新一线城市占比",
        "二线城市占比",
        "三线城市占比",
        "四线城市占比",
        "五线城市占比",
        "国外城市占比",
        "其他城市占比"
    ]
    # 图例上展示的简短名称，和上面columns一一对应
    city_names = [
        "一线",
        "新一线",
        "二线",
        "三线",
        "四线",
        "五线",
        "国外",
        "其他"
    ]

    # 调用自定义归一化函数
    raw, data = get_normalized_data(df,columns)

    labels = get_note_labels(df)     # 获取x轴标签（笔记编号/笔记名称）
    fig, ax = plt.subplots(figsize=(8.0, 4.8))  # 创建画布和绘图子图，画布尺寸：宽8.0英寸，高4.8英寸

    x = np.arange(len(df))        # 生成x轴位置数组，df每一行对应一根柱子
    bottom = np.zeros(len(df))    # bottom 记录每一段堆叠块的底部起始高度，初始全部为0

    # 同时遍历列名、图例简称、预设颜色CITY_COLORS，三者一一配对
    for col, name, color in zip(columns,city_names,CITY_COLORS):
        values = data[col].values       #  获取归一化后的数值，用来绘制堆叠柱体
        original = raw[col].values      # 获取原始百分比数值，用于柱子内部文字展示

        ax.bar(                         # 绘制垂直堆叠柱状图 bar
            x,                          # 柱子x坐标位置
            values,                     # 当前分段高度（归一化后的值）
            bottom=bottom,              # 当前分段底部起始位置，实现堆叠效果
            width=0.60,                 # 柱子宽度
            color=color,                # 当前分段填充颜色
            edgecolor="white",          # 柱子边框白色
            linewidth=0.65,             # 边框线宽
            label=name                  # 图例显示文字
        )

        # 遍历每一根柱子，在分段内部添加百分比文字
        for i, value in enumerate(values):
            if value >= 6:                     # 只有分段高度≥6的时候才显示文字，防止文字太小拥挤重叠
                ax.text(
                    x[i],                      # 文字x位置
                    bottom[i] + value / 2,     # 文字y位置：当前分段垂直中点
                    f"{original[i]:g}",     # 显示原始占比，:g自动清除多余的末尾0
                    ha="center",               # 水平居中对齐
                    va="center",               # 垂直居中对齐
                    fontsize=7,                # 字号大小
                    color="#222222"            # 文字深灰色
                )

        bottom += values                      # 更新bottom：叠加上当前段高度，作为下一段堆叠的底部起点


    ax.set_xticks(x)              # 设置x轴刻度位置
    ax.set_xticklabels(labels)    # 设置x轴刻度标签文字
    ax.set_ylim(0, 100)          # y轴范围固定0~100百分比

    ax.set_xlabel("")                  # x轴标题
    ax.set_ylabel("城市用户占比（%）")    # y轴标题

    # 设置图表主标题，pad控制标题和图之间的间距
    ax.set_title(f"{theme_name}-用户城市等级分布图",pad=14)

    # y轴主刻度，每隔20%一个刻度线
    ax.yaxis.set_major_locator(mticker.MultipleLocator(20))

    ax.tick_params(axis='both', direction='in', length=4)  #刻度设置

    # ax.grid(             # 开启y方向网格线（水平网格线）
    #     axis="y",        # 只绘制平行于x轴的网格线
    #     color="#E6E6E6", # 网格浅灰色
    #     linewidth=0.6,   # 网格线粗细
    #     alpha=0.8        # 网格透明度
    # )
    # ax.set_axisbelow(True) # 网格放在图形底层，避免网格遮挡柱子

    # 设置图例：顶部居中，放在图下方外侧，4列并排，关闭图例边框
    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.08),
        ncol=4,
        frameon=False
    )

    sns.despine(ax=ax)    # seaborn工具，隐藏上、右侧坐标轴边框
    fig.tight_layout()    # 自动调整画布布局，防止标签、图例被截断

    # 调用自定义保存函数，导出图片文件
    save_figure(fig,f"{theme_name}3-用户城市等级分布.png")


# ============================================================
# 08. 医疗健康－用户兴趣分布热力图
# ============================================================

def plot_interest(df,theme_name):
    interest_data = []       # 用来存放拆解后的兴趣明细数据

    # 遍历每一条笔记，循环提取8组【兴趣名称-用户占比】
    for _, row in df.iterrows():
        note_id = row["笔记编号"]
        for name_col, value_col in zip(INTEREST_NAMES, INTEREST_VALUES):# 兴趣名称列 和 兴趣占比列 一一配对循环读取
            interest_name = row[name_col]
            interest_value = row[value_col]
            if pd.isna(interest_name):        # 兴趣名称为空/NaN，跳过这条兴趣
                continue
            interest_name = str(interest_name).strip()
            if not interest_name:
                continue
            if pd.isna(interest_value):       # 占比数值为空，跳过
                continue
            interest_data.append(    # 组装一条长格式记录
                {
                "笔记编号": note_id,
                "兴趣类别": interest_name,
                "用户占比": float(interest_value)
            })

    long_df = pd.DataFrame(interest_data)  # 转为长格式DataFrame（一条笔记多条兴趣记录）
    if long_df.empty:                     # 没有任何有效兴趣数据则抛出异常，避免画空图
        raise ValueError("没有提取到有效的兴趣数据。")

    # 聚合统计每个兴趣：一共上榜多少次、平均占比
    # 排序规则：先按上榜次数降序，次数相同再按平均占比降序
    interest_summary = (
        long_df.groupby("兴趣类别")
        .agg(
            上榜次数=("用户占比", "count"),
            平均占比=("用户占比", "mean")
        )
        .sort_values(["上榜次数", "平均占比"], ascending=[False, False])
    )
    # 获取排序后的兴趣类别顺序，热力图X轴就按这个顺序展示
    interest_order = interest_summary.index.tolist()

    # 长表透视成矩阵：行=笔记编号，列=兴趣类别，值=用户占比
    matrix = long_df.pivot_table(
        index="笔记编号",
        columns="兴趣类别",
        values="用户占比",
        aggfunc="first"  # 同一个笔记+同一个兴趣只取第一个值（防止重复）
    )
    # 行顺序和原始df笔记顺序对齐；列顺序使用上面统计出来的热度排序
    matrix = matrix.reindex(index=df["笔记编号"], columns=interest_order)
    # 没有该兴趣的笔记填充0用于绘图（备注里说明这个0不是真实值）
    matrix = matrix.fillna(0)

    # 自定义Nature风格蓝绿色渐变色板：从极浅灰蓝 → 深蓝
    cmap = LinearSegmentedColormap.from_list(
        "nature_blue",
        [
            "#F5F7F8",
            "#D7E3E8",
            "#A5BEC8",
            "#668B9D",
            "#365E73"
        ]
    )

    # 构造标注文本数组，格式化百分比（自动去掉无意义尾随0，如 5.0 → 5%）
    annotations = np.array([
        [f"{value:g}%" for value in row]
        for row in matrix.to_numpy()
    ])

    # 根据兴趣数量、笔记数量动态计算画布尺寸，防止标签挤在一起
    fig_width = max(9, len(interest_order) * 0.65)
    fig_height = max(4.8, len(df) * 0.55)
    fig, ax = plt.subplots(figsize=(fig_width, fig_height))

    sns.heatmap(   # 绘制seaborn热力图
        matrix,
        ax=ax,
        cmap=cmap,
        vmin=0,
        vmax=max(15, float(matrix.to_numpy().max())),  # 颜色条上限至少15，或者取数据里的最大值，避免颜色压缩太厉害
        annot=annotations,                             # 使用我们自定义的百分比标注
        fmt="",                                        # fmt为空，代表annot已经是格式化好的字符串，不再自动格式化
        linewidths=0.6,                                # 单元格之间白线宽度
        linecolor="white",
        cbar_kws={
            "label": "用户兴趣占比（%）",
            "shrink": 0.8                             # 色条缩小一点，不要占满高度
        },
        annot_kws={
            "fontsize": 7,
            "color": "#222222"                        # 标注文字深色，保证浅色格子也看得清
        }
    )

    # 坐标轴与标题设置
    ax.set_xlabel("")
    ax.set_ylabel("")
    ax.set_title(f"{theme_name}-用户兴趣分布图", pad=14)

    ax.tick_params(axis='both', direction='in', length=4)  # 刻度设置

    # Y轴标签：笔记1、笔记2...，文字水平不旋转
    ax.set_yticklabels([f"笔记{x}" for x in matrix.index], rotation=0)
    # X轴兴趣标签向右倾斜45度，防止重叠
    ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha="right")

    # 在图左下角添加注释说明：填充0仅为绘图，不是真实占比
    fig.text(
        0.01,
        0.01,
        "注：未进入前八名的兴趣填充为0，"
        "不代表真实用户占比为0。",
        fontsize=7,
        color="#666666"
    )

    # tight_layout 预留底部空间放注释（rect=[左,下,右,上]）
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    # 调用封装好的保存图片函数
    save_figure(fig, f"{theme_name}4-用户兴趣分布热力图.png")


# ============================================================
# 09. 医疗健康－笔记内容表现对比图
# ============================================================

def plot_performance(df,theme_name):

    # 转为数值类型，无法转换的置为NaN
    x = pd.to_numeric(df["整体点击率"], errors="coerce")
    y = pd.to_numeric(df["整体互动率"], errors="coerce")
    reads = pd.to_numeric(df["总阅读量"], errors="coerce")
    exposure = pd.to_numeric(df["总曝光量"], errors="coerce")
    interactions = pd.to_numeric(df["总互动量"], errors="coerce")

    # 检查数据是否存在空值
    if pd.concat(
        [x, y, reads, exposure, interactions],
        axis=1
    ).isna().any().any():
        raise ValueError("内容表现指标存在缺失数据。")

    # 获取每个点的笔记名称
    labels = get_note_labels(df)

    # 计算全组汇总总量
    total_exposure = exposure.sum()
    total_reads = reads.sum()
    total_interactions = interactions.sum()

    if total_exposure <= 0 or total_reads <= 0:                   # 校验分母不能为0
        raise ValueError("总曝光量或总阅读量为0，无法计算参考线。")

    mean_ctr = total_reads / total_exposure * 100                 # 全组加权平均点击率
    mean_interaction = total_interactions / total_reads * 100     # 全组加权平均互动率
    bubble_sizes = reads / reads.max() * 850                      # 气泡大小映射：阅读量越大，气泡面积越大

    # 为每篇笔记生成不同的低饱和度颜色
    point_colors = sns.husl_palette(n_colors=len(df),s=0.55,l=0.65)

    # 根据笔记名称数量动态调整画布宽度
    # 确保第一行所有笔记图例能够横向排列
    labels_text = [str(label) for label in labels]
    legend_width = sum(
        len(label) * 7.2 + 19
        for label in labels_text
    )
    fig_width = max(7.2, (legend_width + 30) / 72)

    fig, ax = plt.subplots(figsize=(fig_width, 5.4))      # 创建画布
    ax.scatter(                                           # 绘制气泡散点图
        x,
        y,
        s=bubble_sizes,
        c=point_colors,
        alpha=0.75,
        edgecolors="white",
        linewidths=1.0,
        zorder=3
    )

    ax.axvline(                      # 绘制垂直参考线：加权平均点击率
        mean_ctr,
        color=COLORS["red"],
        linestyle="--",
        linewidth=1.2,
        zorder=2
    )

    ax.axhline(                     # 绘制水平参考线：加权平均互动率
        mean_interaction,
        color=COLORS["green"],
        linestyle="--",
        linewidth=1.2,
        zorder=2
    )

    # 坐标轴名称
    ax.set_xlabel("点击率（%）")
    ax.set_ylabel("互动率（%）")

    # 图表标题
    ax.set_title(
        f"{theme_name}-笔记内容表现对比图",
        pad=14
    )

    # 创建第一行图例：笔记名称与气泡颜色对应
    note_handles = [
        Line2D(
            [0], [0],
            marker="o",
            linestyle="None",
            markerfacecolor=point_colors[i],
            markeredgecolor="white",
            markersize=7,
            label=str(labels[i])
        )
        for i in range(len(df))
    ]

    # 创建第二行图例：加权平均值与参考虚线对应
    reference_handles = [
        Line2D(
            [0], [0],
            color=COLORS["red"],
            linestyle="--",
            linewidth=1.2,
            label=f"主题加权平均点击率：{mean_ctr:.2f}%"
        ),
        Line2D(
            [0], [0],
            color=COLORS["green"],
            linestyle="--",
            linewidth=1.2,
            label=f"主题加权平均互动率：{mean_interaction:.2f}%"
        )
    ]

    # 调整图表布局，为底部两行图例预留空间
    fig.tight_layout(rect=[0, 0.08, 1, 1])

    # 第一行：所有笔记名称与颜色对应
    fig.legend(
        handles=note_handles,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.057),
        ncol=max(1, len(note_handles)),
        frameon=False,
        fontsize=7,
        columnspacing=0.9,
        handletextpad=0.4,
        borderaxespad=0
    )

    # 第二行：加权平均点击率、加权平均互动率
    fig.legend(
        handles=reference_handles,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.01),
        ncol=2,
        frameon=False,
        fontsize=8,
        columnspacing=2.0,
        handletextpad=0.5,
        borderaxespad=0
    )

    ax.tick_params(axis='both', direction='in', length=4)  #刻度设置
    # ax.grid(                  # 网格样式
    #     color="#E6E6E6",
    #     linewidth=0.6,
    #     alpha=0.8
    # )
    # ax.set_axisbelow(True)   # 网格放到散点下层

    sns.despine(ax=ax)         # 去除上、右边框

    ax.text(                   # 底部备注
        0.02,
        0.03,
        "注：气泡面积与总阅读量成正比。",
        transform=ax.transAxes,
        fontsize=7,
        color="#666666"
    )

    # 保存图片
    save_figure(fig,f"{theme_name}5-笔记内容表现对比.png")


# ============================================================
# 10. 医疗健康－涨粉与内容丰富度分析图
# ============================================================

def plot_followers(df,theme_name):

    labels = get_note_labels(df)    # 获取笔记标签（笔记编号）

    # 转为数值类型，无法转换的置为NaN
    followers = pd.to_numeric(df["涨粉数"],errors="coerce")
    richness = pd.to_numeric( df["内容丰富度"],errors="coerce")

    # 校验涨粉数、内容丰富度是否存在空值
    if followers.isna().any() or richness.isna().any():
        raise ValueError( "涨粉数或内容丰富度存在缺失数据。")

    x = np.arange(len(df))                         # 生成x轴位置序列
    fig, ax1 = plt.subplots(figsize=(7.5, 4.8))    # 创建画布和主坐标轴

    # ========== 左Y轴：涨粉数 柱状图 ==========
    bars = ax1.bar(
        x,
        followers,
        width=0.52,                # 柱子宽度
        color=COLORS["blue"],
        edgecolor="white",         # 柱子描白边
        linewidth=0.7,
        label="涨粉数",
        zorder=2                   # 图层，高于网格
    )
    ax1.set_xlabel("")
    ax1.set_ylabel("涨粉数")
    ax1.tick_params(                 # 设置左侧y轴刻度文字颜色和柱子颜色保持一致
        axis="y",
        labelcolor=COLORS["blue"]
    )

    ax1.set_xticks(x)               # 设置x轴刻度位置和标签
    ax1.set_xticklabels(labels)

    ax1.yaxis.set_major_locator(    # 强制左y轴刻度为整数
        mticker.MaxNLocator(integer=True)
    )

    # 循环给每根柱子顶部标注涨粉数值
    for bar in bars:
        height = bar.get_height()
        ax1.annotate(
            f"{height:.0f}",
            xy=(bar.get_x() + bar.get_width() / 2,height),
            xytext=(0, 4),           # 文字向上偏移4px
            textcoords="offset points",
            ha="center",             # 水平居中
            va="bottom",
            fontsize=8
        )

    # ========== 右Y轴：内容丰富度 折线图 ==========
    ax2 = ax1.twinx()  # 共享x轴，新建右侧y轴
    ax2.plot(
        x,
        richness,
        color=COLORS["orange"],
        marker="o",               # 圆点标记
        markersize=6,
        markerfacecolor=COLORS["orange"],
        markeredgecolor="white",  # 圆点描白边
        markeredgewidth=0.8,
        linewidth=1.8,
        label="内容丰富度",
        zorder=3                  # 折线图层高于柱状图
    )
    ax2.set_ylabel("内容丰富度")
    # 右侧y轴刻度文字颜色和折线颜色保持一致
    ax2.tick_params(
        axis="y",
        labelcolor=COLORS["orange"]
    )

    # 循环给每个折线上的点标注内容丰富度数值
    for i, value in enumerate(richness):
        ax2.annotate(
            f"{value:.0f}",
            (x[i], value),
            xytext=(0, 9),          # 文字向上偏移9px
            textcoords="offset points",
            ha="center",
            fontsize=8,
            color="#A66F36"
        )

    # 图表标题
    ax1.set_title(
        f"{theme_name}-涨粉与内容丰富度分析图",
        pad=14
    )

    ax1.tick_params(axis='both', direction='in', length=4)  #刻度设置
    ax2.tick_params(axis='both', direction='in', length=4)  # 刻度设置

    # ax1.grid(              # 只开启横向网格线（沿y轴）
    #     axis="y",
    #     color="#E6E6E6",
    #     linewidth=0.6,
    #     alpha=0.8
    # )
    # ax1.set_axisbelow(True)  # 网格放到图形下层

    # ========== 合并双轴图例 ==========
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(
        lines1 + lines2,
        labels1 + labels2,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.08), # 图例放在图框下方
        ncol=2,
        frameon=False
    )

    # 隐藏顶部边框（左右两个轴一起隐藏上边框）
    ax1.spines["top"].set_visible(False)
    ax2.spines["top"].set_visible(False)

    fig.tight_layout()# 自动排版，防止文字截断

    # 保存图片
    save_figure(fig,f"{theme_name}6-涨粉与内容丰富度分析.png")



# ============================================================
# 11. 六张图表完整数据的自然语言描述
# ============================================================

def save_chart_descriptions(df,theme_name):

    # 用于存放所有文本段落，最后统一拼接写入文件
    sections = []

    def format_number(value):
        """格式化普通数值：空值返回'缺失'；整数去掉小数，浮点数精简显示"""
        if pd.isna(value):
            return "缺失"
        value = float(value)
        # 如果是整数形式，直接转成整数字符串；否则用精简格式，避免多余尾零
        return str(int(value)) if value.is_integer() else f"{value:.15g}"

    def format_percent(value):
        """格式化百分比数值，在数字后追加百分号"""
        return f"{format_number(value)}%"

    def format_note(row):
        """获取笔记展示标题：优先取【笔记标题】，为空则使用带编号的默认标题"""
        title = row.get("笔记标题", "")
        if pd.notna(title) and str(title).strip():
            return str(title).strip()
        return f"未填写标题（笔记编号：{row.get('笔记编号', '未知')}）"

    def append_section(title, description, rows):
        sections.extend([title, description, *rows])

    # ===================== 一、性别结构：只输出Excel原始占比，不做归一化 =====================
    gender_rows = []
    for _, row in df.iterrows():
        # 映射关系：df列名 -> 对外展示名称
        details = [
            f"{name}：原始占比 {format_percent(row[column])}"
            for column, name in [("男性占比", "男性"), ("女性占比", "女性")]
        ]
        gender_rows.append(f"《{format_note(row)}》：" + "；".join(details) + "。")
    append_section(
        f"一、{theme_name}-用户性别结构分析",
        "以下逐篇列出男性和女性用户占比的数据：",
        gender_rows
    )

    # ===================== 二、年龄结构：只输出Excel原始占比 =====================
    age_columns = ["<18岁占比", "18-24岁占比", "25-34岁占比", "35-44岁占比", ">44岁占比"]
    age_names = ["未满18岁", "18-24岁", "25-34岁", "35-44岁", "44岁以上"]
    age_rows = []
    for _, row in df.iterrows():
        details = [
            f"{name}：占比 {format_percent(row[column])}"
            for column, name in zip(age_columns, age_names)
        ]
        age_rows.append(f"《{format_note(row)}》：" + "；".join(details) + "。")
    append_section(
        f"二、{theme_name}-用户年龄结构分析",
        "以下逐篇列出五个年龄段用户占比的数据：",
        age_rows
    )

    # ===================== 三、城市等级分布：只输出Excel原始占比 =====================
    city_columns = [
        "一线城市占比", "新一线城市占比", "二线城市占比", "三线城市占比",
        "四线城市占比", "五线城市占比", "国外城市占比", "其他城市占比"
    ]
    city_names = ["一线城市", "新一线城市", "二线城市", "三线城市", "四线城市", "五线城市", "国外城市", "其他城市"]
    city_rows = []
    for _, row in df.iterrows():
        details = [
            f"{name}：原始占比 {format_percent(row[column])}"
            for column, name in zip(city_columns, city_names)
        ]
        city_rows.append(f"《{format_note(row)}》：" + "；".join(details) + "。")
    append_section(
        f"三、{theme_name}-用户城市等级分布",
        "以下逐篇列出八个城市类别用户占比的数据：",
        city_rows
    )

    # ===================== 四、兴趣分布：按Excel记录的兴趣名称+占比，跳过空数据 =====================
    interest_rows = []
    for _, row in df.iterrows():
        details = []
        # INTEREST_NAMES：兴趣名称列名列表；INTEREST_VALUES：对应兴趣占比列名列表（外部定义）
        for name_column, value_column in zip(INTEREST_NAMES, INTEREST_VALUES):
            interest_name = row[name_column]
            interest_value = row[value_column]
            # 兴趣名称为空 / 占比为空时，跳过这条兴趣，不输出0
            if pd.isna(interest_name) or not str(interest_name).strip() or pd.isna(interest_value):
                continue
            details.append(
                f"{str(interest_name).strip()}：用户占比 {format_percent(interest_value)}"
            )
        if details:
            interest_rows.append(f"《{format_note(row)}》：" + "；".join(details) + "。")
        else:
            interest_rows.append(f"《{format_note(row)}》：没有提取到有效的兴趣类别及占比数据。")
    append_section(
        f"四、{theme_name}-用户兴趣分布",
        "以为每篇笔记用户的第一至第八兴趣顺序，逐项列出实际记录的兴趣名称及用户占比：",
        interest_rows
    )

    # ===================== 五、内容表现气泡散点图：点击率、互动率、阅读量 + 加权参考线 =====================
    # 转为数值类型，无法转换的标记为NaN
    ctr = pd.to_numeric(df["整体点击率"], errors="coerce")
    interaction_rate = pd.to_numeric(df["整体互动率"], errors="coerce")
    reads = pd.to_numeric(df["总阅读量"], errors="coerce")
    exposure = pd.to_numeric(df["总曝光量"], errors="coerce")
    interactions = pd.to_numeric(df["总互动量"], errors="coerce")

    # 合并所有指标，只要任意位置存在缺失值直接抛异常
    performance_data = pd.concat([ctr, interaction_rate, reads, exposure, interactions], axis=1)
    if performance_data.isna().any().any():
        raise ValueError("内容表现指标存在缺失数据，无法生成完整的散点图描述。")

    # 计算全量汇总值，用于加权平均线
    total_exposure = exposure.sum()
    total_reads = reads.sum()
    total_interactions = interactions.sum()
    if total_exposure <= 0 or total_reads <= 0:
        raise ValueError("总曝光量或总阅读量为 0，无法计算内容表现图的加权平均参考线。")

    # 加权平均点击率 = 总阅读 / 总曝光；加权平均互动率 = 总互动 / 总阅读
    mean_ctr = total_reads / total_exposure * 100
    mean_interaction = total_interactions / total_reads * 100

    performance_rows = []
    for i, row in df.iterrows():
        performance_rows.append(
            f"《{format_note(row)}》：整体点击率（横坐标）为 {format_percent(ctr.loc[i])}；"
            f"整体互动率（纵坐标）为 {format_percent(interaction_rate.loc[i])}；"
            f"总阅读量（气泡大小对应的数据）为 {format_number(reads.loc[i])}。"
        )
    # 追加两条参考线说明文本
    performance_rows.extend([
        f"加权平均点击率参考线：全部笔记总阅读量为 {format_number(total_reads)}，总曝光量为 {format_number(total_exposure)}，加权平均点击率为 {mean_ctr:.2f}%；对应图中的竖直虚线。",
        f"加权平均互动率参考线：全部笔记总互动量为 {format_number(total_interactions)}，总阅读量为 {format_number(total_reads)}，加权平均互动率为 {mean_interaction:.2f}%；对应图中的水平虚线。"
    ])
    append_section(
        f"五、{theme_name}-笔记内容表现对比",
        "图表为气泡散点图，横轴为整体点击率，纵轴为整体互动率，气泡大小依据总阅读量确定。以下逐项列出每篇笔记的点击率、互动率和总阅读量数据，并列出加权平均参考线：",
        performance_rows
    )

    # ===================== 六、涨粉 & 内容丰富度：原始数值输出 =====================
    followers = pd.to_numeric(df["涨粉数"], errors="coerce")
    richness = pd.to_numeric(df["内容丰富度"], errors="coerce")
    if followers.isna().any() or richness.isna().any():
        raise ValueError("涨粉数或内容丰富度存在缺失数据，无法生成完整描述。")

    follower_rows = []
    for i, row in df.iterrows():
        follower_rows.append(
            f"《{format_note(row)}》：涨粉数数据为 {format_number(followers.loc[i])}；"
            f"内容丰富度数据为 {format_number(richness.loc[i])}。"
        )
    append_section(
        f"六、{theme_name}-涨粉与内容丰富度分析",
        "以下逐篇列出涨粉数和内容丰富度的数据：",
        follower_rows
    )

    # 拼接全部模块，两个换行分隔不同模块，使用utf-8-sig保证Windows记事本正常打开中文
    output_path = save_dir / f"{theme_name}-六张图表完整数据描述.txt"
    output_path.write_text("\n\n".join(sections), encoding="utf-8-sig")
    print(f"六张图表完整数据描述已导出：{output_path}")
    return output_path


# ============================================================
# 12. 主程序
# ============================================================

if __name__ == "__main__":

    theme_name = '法律安全'
    excel_path = Path(rf"D:\projects\langgraphtrain\XHS\analysis\{theme_name}.xlsx")

    # 图片保存到 Excel 同级目录
    save_dir = excel_path.parent
    # 读取 Excel
    df = get_dataframe(excel_path)

    # 绘制六张图
    plot_gender(df,theme_name)

    plot_age(df,theme_name)

    plot_city(df,theme_name)

    plot_interest(df,theme_name)

    plot_performance(df,theme_name)

    plot_followers(df,theme_name)

    # 将六张图表的全部数据点转写为自然语言，并合并保存为一个 TXT 文件
    save_chart_descriptions(df,theme_name)

    print("\n六张 Nature 风格图表及完整数据描述全部生成完成！")
    print(f"图片保存目录：{save_dir}")
