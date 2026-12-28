import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

from pathlib import Path
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from adjustText import adjust_text


# ============================================================
# 01. 全局配置
# ============================================================

excel_path = Path(r"D:\projects\langgraphtrain\XHS\analysis\全组表格.xlsx")  # Excel 文件路径
save_dir = excel_path.parent  # 图片保存到 Excel 同级目录

THEME_COLORS = {              # 七个主题固定配色
    "医疗健康": "#526F84",
    "钱与精力": "#B69B6B",
    "婚恋生育": "#829A91",
    "家庭照护": "#9289A3",
    "公共安全": "#B98270",
    "个人发展": "#8AA9A9",
    "法律安全": "#9A9FA2"
}

THEME_ORDER = list(THEME_COLORS.keys())

GENDER_COLORS = {                   # 性别配色
    "男性": "#526F84",
    "女性": "#B98270"
}

AGE_COLORS = {                      # 年龄配色
    "<18岁": "#526F84",
    "18-24岁": "#B69B6B",
    "25-34岁": "#829A91",
    "35-44岁": "#9289A3",
    ">44岁": "#B98270"
}

CITY_COLORS = {                       # 城市等级配色
    "一线": "#526F84",
    "新一线": "#7893A2",
    "二线": "#829A91",
    "三线": "#A5B4A9",
    "四线": "#B69B6B",
    "五线": "#B98270",
    "国外": "#9289A3",
    "其他": "#9A9FA2"
}

CITY_COLUMNS = {             # 城市对应字段
    "一线": "一线城市占比",
    "新一线": "新一线城市占比",
    "二线": "二线城市占比",
    "三线": "三线城市占比",
    "四线": "四线城市占比",
    "五线": "五线城市占比",
    "国外": "国外城市占比",
    "其他": "其他城市占比"
}

AGE_COLUMNS = {                 # 年龄对应字段
    "<18岁": "<18岁占比",
    "18-24岁": "18-24岁占比",
    "25-34岁": "25-34岁占比",
    "35-44岁": "35-44岁占比",
    ">44岁": ">44岁占比"
}

INTEREST_NAMES = [      # 兴趣字段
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

COLORS = {                     # Nature 风格基础配置
    "blue": "#526F84",
    "orange": "#B69B6B",
    "green": "#829A91",
    "red": "#B98270",
    "purple": "#9289A3",
    "gray": "#9A9FA2",
    "grid": "#E9ECEF",
    "text": "#333B40"
}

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
        sheet_name=0,
        engine="openpyxl"
    )

    df.columns = df.columns.astype(str).str.strip()    # 清理列名

    # 必要字段
    required_columns = [
        "所属主题",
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
        *AGE_COLUMNS.values(),
        *CITY_COLUMNS.values(),
        *INTEREST_NAMES,
        *INTEREST_VALUES
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Excel 缺少以下字段：{missing_columns}"
        )

    # 主题名称清理
    df["所属主题"] = (
        df["所属主题"]
        .astype(str)
        .str.strip()
    )

    # 检查未知主题
    unknown_themes = set(df["所属主题"]) - set(THEME_ORDER)

    if unknown_themes:
        raise ValueError(
            f"发现未配置颜色的主题：{unknown_themes}"
        )

    # 笔记标题清理
    df["笔记标题"] = (
        df["笔记标题"]
        .fillna("")
        .astype(str)
        .str.strip()
    )

    # 笔记编号转换为数字
    df["笔记编号"] = pd.to_numeric(
        df["笔记编号"],
        errors="coerce"
    )

    if df["笔记编号"].isna().any():
        raise ValueError("存在无法识别的笔记编号。")

    df["笔记编号"] = df["笔记编号"].astype(int)

    # 数值字段
    numeric_columns = [
        "涨粉数",
        "总曝光量",
        "总阅读量",
        "总互动量",
        "整体点击率",
        "整体互动率",
        "内容丰富度",
        "男性占比",
        "女性占比",
        *AGE_COLUMNS.values(),
        *CITY_COLUMNS.values(),
        *INTEREST_VALUES
    ]

    for col in numeric_columns:

        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    # 排序：先主题，后笔记编号
    df["_主题排序"] = df["所属主题"].map(
        {
            name: i
            for i, name in enumerate(THEME_ORDER)
        }
    )

    df = df.sort_values(
        ["_主题排序", "笔记编号"]
    ).drop(
        columns="_主题排序"
    )

    df = df.reset_index(drop=True)

    # 唯一性检查
    if df.duplicated(
        subset=["所属主题", "笔记编号"]
    ).any():
        raise ValueError(
            "存在重复的主题与笔记编号组合。"
        )

    print("=" * 50)
    print("Excel 读取成功")
    print(f"笔记数量：{len(df)}")
    print(f"主题数量：{df['所属主题'].nunique()}")
    print("各主题笔记数量：")
    print(df["所属主题"].value_counts())
    print("=" * 50)

    return df


# ============================================================
# 04. 通用辅助函数
# ============================================================

def save_figure(fig, filename):
    save_path = save_dir / filename
    fig.savefig(
        save_path,
        dpi=600,
        bbox_inches="tight",
        pad_inches=0.15
    )
    plt.close(fig)
    print(f"图片已保存：{save_path}")


def get_theme_color(theme):

    return THEME_COLORS.get(
        theme,
        "#B0B0B0"
    )


def get_note_label(row):

    return (
        f"{int(row['笔记编号'])}｜"
        f"{row['笔记标题']}"
    )


def get_short_note_label(row):

    return f"笔记{int(row['笔记编号'])}"


def get_top10(df, column):

    """
    按指定指标降序筛选前10篇。
    占比相同时，按照笔记编号升序。
    """

    temp = df.copy()

    temp[column] = pd.to_numeric(
        temp[column],
        errors="coerce"
    )

    temp = temp.dropna(
        subset=[column]
    )

    temp = temp.sort_values(
        [column, "笔记编号"],
        ascending=[False, True],
        kind="stable"
    )

    return temp.head(10).reset_index(drop=True)


def get_normalized_data(df, columns):

    """
    返回原始数据和归一化数据。

    原始数据用于百分比标签。
    归一化数据用于100%堆叠图。
    """

    raw = df[columns].apply(
        pd.to_numeric,
        errors="coerce"
    )

    if raw.isna().any().any():
        raise ValueError(
            f"堆叠图存在缺失数据：{columns}"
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


def add_theme_legend(fig, bottom=0.065,middle=0.5):

    """
    七个主题图例：统一一行。
    """

    handles = []

    for theme in THEME_ORDER:

        handles.append(
            Patch(
                facecolor=get_theme_color(theme),
                edgecolor="none",
                label=theme
            )
        )

    fig.legend(
        handles=handles,
        loc="lower center",
        bbox_to_anchor=(middle, bottom),
        ncol=7,
        frameon=False,
        fontsize=8,
        columnspacing=1.5,
        handletextpad=0.5
    )


def add_category_legend(fig,names,colors,bottom=0.16,ncol=None,middle=0.5):

    """
    年龄、性别、城市等级图例。
    每类图例统一排列在一行。
    """

    if ncol is None:
        ncol = len(names)

    handles = [
        Patch(
            facecolor=color,
            edgecolor="none",
            label=name
        )
        for name, color in zip(names, colors)
    ]

    fig.legend(
        handles=handles,
        loc="lower center",
        bbox_to_anchor=(middle, bottom),
        ncol=ncol,
        frameon=False,
        fontsize=8,
        columnspacing=1.5,
        handletextpad=0.5
    )


def color_tick_labels(ax, themes, axis="x"):

    """
    根据所属主题给笔记编号及标题着色。
    """

    if axis == "x":
        tick_labels = ax.get_xticklabels()
    else:
        tick_labels = ax.get_yticklabels()

    for tick, theme in zip(
        tick_labels,
        themes
    ):

        tick.set_color(
            get_theme_color(theme)
        )

        tick.set_fontweight("normal")


def add_adjusted_labels( ax, x_values, y_values, labels,themes, fontsize=7):

    """
    使用 adjustText 自动调整标签位置，
    减少气泡图文字重叠。
    """

    texts = []

    for x, y, label, theme in zip(
        x_values,
        y_values,
        labels,
        themes
    ):

        text = ax.text(
            x,
            y,
            label,
            fontsize=fontsize,
            color=get_theme_color(theme),
            ha="center",
            va="center",
            zorder=5
        )

        texts.append(text)

    ax.figure.canvas.draw()

    adjust_text(
        texts,
        ax=ax,
        force_text=(0.35, 0.55),
        force_static=(0.25, 0.4),
        force_pull=(0.02, 0.03),
        expand=(1.15, 1.25),
        max_move=(20, 20),
        iter_lim=300,
        arrowprops={
            "arrowstyle": "-",
            "color": "#A8AFB3",
            "lw": 0.5,
            "alpha": 0.7
        }
    )


def add_stacked_labels( ax, values, originals,positions, colors, horizontal=False, threshold=6):

    """
    为堆叠图标注原始百分比。

    threshold：归一化后的占比低于该值时不显示标签。
    """

    for col_index, (column, color) in enumerate(
        zip(values.columns, colors)
    ):

        current_values = values[column].values

        original_values = originals[column].values

        if horizontal:

            previous = (
                values.iloc[:, :col_index]
                .sum(axis=1)
                .values
            )

            for i, value in enumerate(current_values):

                if value >= threshold:

                    ax.text(
                        previous[i] + value / 2,
                        positions[i],
                        f"{original_values[i]:g}%",
                        ha="center",
                        va="center",
                        fontsize=7,
                        color="#273238"
                    )

        else:

            previous = (
                values.iloc[:, :col_index]
                .sum(axis=1)
                .values
            )

            for i, value in enumerate(current_values):

                if value >= threshold:

                    ax.text(
                        positions[i],
                        previous[i] + value / 2,
                        f"{original_values[i]:g}%",
                        ha="center",
                        va="center",
                        fontsize=7,
                        color="#273238"
                    )


def make_theme_handles():

    return [
        Line2D(
            [0], [0],
            marker="o",
            linestyle="none",
            markerfacecolor=get_theme_color(theme),
            markeredgecolor="white",
            markersize=7,
            label=theme
        )
        for theme in THEME_ORDER
    ]


def make_size_handles( ax, values, max_value, scale, label_prefix):

    """
    创建气泡大小图例。
    """

    positive_values = [
        v for v in values
        if v > 0
    ]

    if not positive_values:
        return []

    samples = np.quantile(
        positive_values,
        [0.25, 0.60, 1.0]
    )

    samples = sorted({
        max(1, int(round(v)))
        for v in samples
    })

    handles = []

    for value in samples:

        area = value / max_value * scale

        handles.append(
            ax.scatter(
                [],
                [],
                s=area,
                facecolor="#AAB5BB",
                edgecolor="white",
                alpha=0.75,
                label=f"{label_prefix}{value:,}"
            )
        )

    return handles


# ============================================================
# 05. 用户性别结构分析图
# ============================================================

def plot_gender(df):

    gender_columns = ["男性占比", "女性占比"]
    gender_names = [ "男性","女性"]

    gender_colors = [ GENDER_COLORS[name]for name in gender_names ]

    for target in gender_columns:

        selected = get_top10(df,target)
        raw, data = get_normalized_data( selected, gender_columns)

        labels = [get_note_label(row) for _, row in selected.iterrows() ]

        themes = selected["所属主题"].tolist()

        x = np.arange(len(selected))

        fig, ax = plt.subplots( figsize=(15, 8) )

        bottom = np.zeros(len(selected))

        for col, color in zip(gender_columns,gender_colors):

            values = data[col].values

            ax.bar(
                x,
                values,
                bottom=bottom,
                width=0.62,
                color=color,
                edgecolor="white",
                linewidth=0.7
            )

            bottom += values

        # 标注原始百分比
        add_stacked_labels(
            ax,
            data,
            raw,
            x,
            gender_colors,
            threshold=7
        )

        ax.set_xticks(x)

        ax.set_xticklabels(
            labels,
            rotation=48,
            ha="right",
            fontsize=7.5
        )

        color_tick_labels(
            ax,
            themes,
            axis="x"
        )

        ax.set_ylim(0, 100)

        # 不添加重复的“笔记编号与标题”大标签
        ax.set_ylabel("用户占比（%）")

        target_name = target.replace("占比", "")

        ax.set_title(
            f"组间分析-{target_name}占比前10笔记性别结构图",
            pad=20,
            fontsize=14,
        )

        ax.yaxis.set_major_locator(
            mticker.MultipleLocator(20)
        )

        ax.tick_params(axis='both', direction='in', length=4)  # 刻度设置

        # ax.grid(
        #     axis="y",
        #     color=COLORS["grid"],
        #     linewidth=0.7
        # )
        # ax.set_axisbelow(True)

        sns.despine(ax=ax)

        # 性别图例：第一行
        add_category_legend(
            fig,
            gender_names,
            gender_colors,
            bottom=0.12,
            ncol=2
        )

        # 主题图例：第二行
        add_theme_legend(
            fig,
            bottom=0.075
        )

        fig.text(
            0.04,
            0.09,
            "注：柱体按每篇笔记归一化至100%；标签保留原始百分比。",
            fontsize=7,
            color="#777777"
        )

        fig.subplots_adjust(
            left=0.07,
            right=0.98,
            top=0.91,
            bottom=0.34
        )

        filename = (f"组间分析-用户性别结构-{target_name}前10.png")
        save_figure(fig,filename)


# ============================================================
# 06. 用户年龄结构分析图
# ============================================================

def plot_age(df):

    age_names = list(AGE_COLUMNS.keys())

    age_columns = list(AGE_COLUMNS.values())

    age_colors = [AGE_COLORS[name] for name in age_names]

    for target_name, target_column in AGE_COLUMNS.items():

        selected = get_top10(df,target_column)
        raw, data = get_normalized_data(selected,age_columns)
        labels = [get_note_label(row) for _, row in selected.iterrows()]

        themes = selected["所属主题"].tolist()
        y = np.arange(len(selected))

        fig, ax = plt.subplots(figsize=(14, 7.8))

        left = np.zeros(len(selected))

        for col, color in zip(age_columns,age_colors):
            values = data[col].values
            ax.barh(
                y,
                values,
                left=left,
                height=0.62,
                color=color,
                edgecolor="white",
                linewidth=0.7
            )

            left += values

        # 标注原始百分比
        add_stacked_labels(
            ax,
            data,
            raw,
            y,
            age_colors,
            horizontal=True,
            threshold=7
        )

        ax.set_yticks(y)

        ax.set_yticklabels( labels,fontsize=8)

        color_tick_labels(
            ax,
            themes,
            axis="y"
        )

        ax.invert_yaxis()

        ax.set_xlim(0, 100)

        ax.set_xlabel("用户占比（%）")

        # 删除重复的纵轴大标签
        ax.set_ylabel("")

        ax.set_title(
            f"组间分析-{target_name}占比前10笔记年龄结构图",
            pad=20,
            fontsize=14,
        )

        ax.xaxis.set_major_locator(mticker.MultipleLocator(20))

        ax.tick_params(axis='both', direction='in', length=4)  # 刻度设置

        # ax.grid(
        #     axis="x",
        #     color=COLORS["grid"],
        #     linewidth=0.7
        # )
        # ax.set_axisbelow(True)

        sns.despine(ax=ax)

        # 年龄图例：第一行，放在图片下方
        add_category_legend(
            fig,
            age_names,
            age_colors,
            bottom=0.22,
            ncol=5,
            middle=0.68
        )

        # 主题图例：第二行
        add_theme_legend(
            fig,
            bottom=0.18,
            middle=0.68
        )

        fig.text(
            0.25,
            0.197,
            "注：每篇笔记归一化至100%；标签保留原始百分比。",
            fontsize=7,
            color="#777777"
        )

        fig.subplots_adjust(
            left=0.39,
            right=0.97,
            top=0.91,
            bottom=0.34
        )

        # Windows 文件名特殊字符处理
        safe_target_name = (
            target_name
            .replace("<", "小于")
            .replace(">", "大于")
        )

        filename = (f"组间分析-用户年龄结构-{safe_target_name}前10.png")
        save_figure(fig, filename)


# ============================================================
# 07. 用户城市等级分布图
# ============================================================

def plot_city(df):

    city_names = list(CITY_COLUMNS.keys())

    city_columns = list(CITY_COLUMNS.values())

    city_colors = [CITY_COLORS[name] for name in city_names]

    for target_name, target_column in CITY_COLUMNS.items():

        # 不单独绘制其他城市前10
        if target_name == "其他":
            continue

        selected = get_top10(df,target_column)

        raw, data = get_normalized_data(selected, city_columns)

        labels = [get_note_label(row) for _, row in selected.iterrows()]

        themes = selected["所属主题"].tolist()

        x = np.arange(len(selected))

        fig, ax = plt.subplots(figsize=(15, 8))

        bottom = np.zeros(len(selected))

        for col, color in zip(city_columns,city_colors):

            values = data[col].values

            ax.bar(
                x,
                values,
                bottom=bottom,
                width=0.62,
                color=color,
                edgecolor="white",
                linewidth=0.6
            )

            bottom += values

        # 标注原始百分比
        add_stacked_labels(
            ax,
            data,
            raw,
            x,
            city_colors,
            threshold=9
        )

        ax.set_xticks(x)

        ax.set_xticklabels(
            labels,
            rotation=48,
            ha="right",
            fontsize=7.5
        )

        color_tick_labels(
            ax,
            themes,
            axis="x"
        )

        ax.set_ylim(0, 100)

        # 不添加重复的横轴大标签
        ax.set_ylabel("城市用户占比（%）")

        ax.set_title(
            f"组间分析-{target_name}城市占比前10笔记城市等级分布图",
            pad=20,
            fontsize=14,
        )

        ax.yaxis.set_major_locator(mticker.MultipleLocator(20))

        ax.tick_params(axis='both', direction='in', length=4)  # 刻度设置

        # ax.grid(
        #     axis="y",
        #     color=COLORS["grid"],
        #     linewidth=0.7
        # )
        # ax.set_axisbelow(True)

        sns.despine(ax=ax)

        # 城市等级图例：第一行，八种颜色一行
        add_category_legend(
            fig,
            city_names,
            city_colors,
            bottom=0.11,
            ncol=8
        )

        # 主题图例：第二行，七个主题一行
        add_theme_legend(
            fig,
            bottom=0.07
        )

        fig.text(
            0.01,
            0.085,
            "注：柱体按每篇笔记归一化至100%；标签保留原始百分比。",
            fontsize=7,
            color="#777777"
        )

        fig.subplots_adjust(
            left=0.07,
            right=0.98,
            top=0.91,
            bottom=0.34
        )

        filename = (f"组间分析-用户城市等级-{target_name}城市前10.png")
        save_figure(fig,filename)


# ============================================================
# 08. 用户兴趣分布热力图
# ============================================================

def plot_interest(df):

    records = []

    for row_index, row in df.iterrows():

        for name_col, value_col in zip(INTEREST_NAMES,INTEREST_VALUES):

            name = row[name_col]
            value = row[value_col]

            if pd.isna(name):
                continue

            name = str(name).strip()

            if not name:
                continue

            if pd.isna(value):
                continue

            records.append({
                "行索引": row_index,
                "兴趣类别": name,
                "用户占比": float(value)
            })

    long_df = pd.DataFrame(records)

    if long_df.empty:
        raise ValueError("没有提取到有效兴趣数据。")

    # 按覆盖频次和平均占比排序
    interest_summary = (
        long_df.groupby("兴趣类别")
        .agg(
            上榜次数=("用户占比", "count"),
            平均占比=("用户占比", "mean")
        )
        .sort_values(
            ["上榜次数", "平均占比"],
            ascending=[False, False]
        )
    )

    interest_order = (interest_summary.index.tolist())

    # 构建热力图矩阵
    matrix = long_df.pivot_table(
        index="行索引",
        columns="兴趣类别",
        values="用户占比",
        aggfunc="first"
    )

    matrix = matrix.reindex(
        index=range(len(df)),
        columns=interest_order
    )

    # 缺失数据填充为0
    matrix = matrix.fillna(0)

    # 渐变色
    from matplotlib.colors import LinearSegmentedColormap

    cmap = LinearSegmentedColormap.from_list(
        "nature_blue",
        [
            "#F5F7F8",
            "#DCE4E9",
            "#BBCBD4",
            "#8FA8B7",
            "#688499",
            "#435F74"
        ]
    )

    # 单元格标签
    annotations = np.array([
        [
            f"{value:g}%"
            for value in row
        ]
        for row in matrix.to_numpy()
    ])

    # 画布大小
    fig_width = max(
        16,
        len(interest_order) * 0.48
    )

    fig_height = max(
        13,
        len(df) * 0.34
    )

    fig, ax = plt.subplots(figsize=(fig_width, fig_height))

    sns.heatmap(
        matrix,
        ax=ax,
        cmap=cmap,
        vmin=0,
        vmax=max(
            15,
            float(matrix.to_numpy().max())
        ),
        annot=annotations,
        fmt="",
        linewidths=0.45,
        linecolor="white",
        annot_kws={
            "fontsize": 6.5,
            "color": "#273238"
        },
        cbar_kws={
            "label": "用户兴趣占比（%）",
            "shrink": 0.75,
            "pad": 0.015
        }
    )

    # 完整笔记标签
    labels = [get_note_label(row) for _, row in df.iterrows()]

    ax.set_yticklabels(
        labels,
        rotation=0,
        fontsize=7
    )

    # 主题颜色区分
    color_tick_labels(ax,df["所属主题"].tolist(),axis="y")
    ax.set_xlabel("")
    ax.set_ylabel("")

    ax.set_title(
        "组间分析-不同主题用户兴趣分布热力图",
        pad=20,
        fontsize=14,
    )

    ax.set_xticklabels(
        ax.get_xticklabels(),
        rotation=45,
        ha="right"
    )

    # 不同主题之间添加分割线
    themes = df["所属主题"].tolist()

    ax.tick_params(axis='both', direction='in', length=4)  # 刻度设置

    for i in range(1, len(themes)):

        if themes[i] != themes[i - 1]:

            ax.axhline(
                i,
                color="white",
                linewidth=2.2
            )

    fig.text(
        0.18,
        0.01,
        "注：未进入前八名的兴趣填充为0，不代表真实用户占比为0。",
        fontsize=8,
        color="#777777"
    )

    fig.subplots_adjust(
        left=0.30,
        right=0.94,
        top=0.95,
        bottom=0.12
    )

    add_theme_legend(
        fig,
        bottom=0.035,
        middle=0.55,
    )

    save_figure(
        fig,
        "组间分析-用户兴趣分布热力图.png"
    )


# ============================================================
# 09. 单篇笔记点击率与互动率散点图
# ============================================================

def plot_performance(df):

    x = pd.to_numeric(df["整体点击率"],errors="coerce")
    y = pd.to_numeric(df["整体互动率"],errors="coerce")
    reads = pd.to_numeric( df["总阅读量"],errors="coerce")
    exposure = pd.to_numeric( df["总曝光量"], errors="coerce")
    interactions = pd.to_numeric( df["总互动量"], errors="coerce")
    check = pd.concat([x, y, reads, exposure, interactions],axis=1)

    if check.isna().any().any():
        raise ValueError("内容表现数据存在缺失值。")

    if (reads <= 0).any():
        raise ValueError( "总阅读量必须大于0。")

    total_exposure = exposure.sum()
    total_reads = reads.sum()
    total_interactions = interactions.sum()

    if total_exposure <= 0:
        raise ValueError( "总曝光量必须大于0。")

    # 全组加权平均点击率
    mean_ctr = ( total_reads / total_exposure * 100)

    # 全组加权平均互动率
    mean_interaction = (total_interactions / total_reads * 100)

    # 气泡面积与阅读量成正比
    size_scale = 750

    bubble_sizes = (
        reads / reads.max() * size_scale
    )

    themes = df["所属主题"].tolist()

    fig, ax = plt.subplots( figsize=(10, 7))

    # 按主题分别绘制气泡
    for theme in THEME_ORDER:

        mask = ( df["所属主题"] == theme)

        if not mask.any():
            continue

        ax.scatter(
            x[mask],
            y[mask],
            s=bubble_sizes[mask],
            color=get_theme_color(theme),
            alpha=0.75,
            edgecolors="white",
            linewidths=0.9,
            zorder=3
        )

    # 自动标签
    note_labels = [get_short_note_label(row) for _, row in df.iterrows()]

    add_adjusted_labels(
        ax,
        x.values,
        y.values,
        note_labels,
        themes,
        fontsize=7
    )

    # 加权平均参考线
    ax.axvline(
        mean_ctr,
        color="#B98270",
        linestyle="--",
        linewidth=1.3
    )

    ax.axhline(
        mean_interaction,
        color="#829A91",
        linestyle="--",
        linewidth=1.3
    )

    # 阅读量图例
    size_handles = make_size_handles(
        ax,
        reads.values,
        reads.max(),
        size_scale,
        "阅读量 "
    )

    reference_handles = [
        Line2D(
            [0], [0],
            color="#B98270",
            linestyle="--",
            linewidth=1.3,
            label=f"整体加权平均点击率：{mean_ctr:.2f}%"
        ),
        Line2D(
            [0], [0],
            color="#829A91",
            linestyle="--",
            linewidth=1.3,
            label=f"整体加权平均互动率：{mean_interaction:.2f}%"
        )
    ]

    ax.legend(
        handles=reference_handles + size_handles,
        loc="upper right",
        frameon=False,
        fontsize=7,
        title="",
        title_fontsize=8
    )

    ax.set_xlabel("点击率（%）")
    ax.set_ylabel("互动率（%）")

    ax.set_title(
        "组间分析-单篇笔记点击率与互动率图",
        pad=20,
        fontsize=14,
    )

    ax.tick_params(axis='both', direction='in', length=4)  # 刻度设置

    # ax.grid(
    #     color=COLORS["grid"],
    #     linewidth=0.7
    # )
    # ax.set_axisbelow(True)

    sns.despine(ax=ax)

    # 主题图例：一行
    fig.legend(
        handles=make_theme_handles(),
        loc="lower center",
        bbox_to_anchor=(0.5, 0.08),
        ncol=7,
        frameon=False,
        fontsize=8
    )

    # fig.text(
    #     0.02,
    #     0.09,
    #     "注：气泡面积与总阅读量成正比；参考线使用全组加权平均值。",
    #     fontsize=7,
    #     color="#777777"
    # )

    fig.tight_layout( rect=[0, 0.13, 1, 1])

    save_figure(fig,"组间分析-点击率与互动率气泡散点图.png")


# ============================================================
# 10. 内容丰富度、互动率与涨粉表现对比图
# ============================================================

def plot_richness_followers(df):


    x = pd.to_numeric(df["内容丰富度"],errors="coerce")
    y = pd.to_numeric(df["整体互动率"],errors="coerce")
    followers = pd.to_numeric( df["涨粉数"],errors="coerce")

    if pd.concat( [x, y, followers],  axis=1).isna().any().any():
        raise ValueError("内容丰富度、互动率或涨粉数存在缺失值。" )

    if (followers < 0).any():
        raise ValueError(  "涨粉数不能为负数。")

    # 全组平均内容丰富度
    mean_richness = x.mean()

    # 全组加权平均互动率
    total_reads = df["总阅读量"].sum()

    total_interactions = df["总互动量"].sum()

    if total_reads <= 0:
        raise ValueError( "总阅读量必须大于0。"  )

    mean_interaction = (total_interactions / total_reads * 100)

    themes = df["所属主题"].tolist()

    note_labels = [ get_short_note_label(row) for _, row in df.iterrows() ]

    max_followers = followers.max()

    size_scale = 700

    # 正数涨粉气泡面积与涨粉数成正比
    if max_followers > 0:
        positive_sizes = ( followers / max_followers * size_scale )
    else:
        positive_sizes = pd.Series(    np.zeros(len(df)),   index=df.index )

    # 零涨粉气泡使用固定最小面积
    zero_size = 38

    fig, ax = plt.subplots(  figsize=(10, 7) )

    # 按主题绘图
    for theme in THEME_ORDER:

        theme_mask = (  df["所属主题"] == theme)

        # 正数涨粉
        positive_mask = (
            theme_mask &
            (followers > 0)
        )

        if positive_mask.any():

            ax.scatter(
                x[positive_mask],
                y[positive_mask],
                s=positive_sizes[positive_mask],
                color=get_theme_color(theme),
                alpha=0.75,
                edgecolors="white",
                linewidths=0.9,
                zorder=3
            )

        # 零涨粉：空心圆
        zero_mask = (
            theme_mask &
            (followers == 0)
        )

        if zero_mask.any():

            ax.scatter(
                x[zero_mask],
                y[zero_mask],
                s=zero_size,
                facecolors="none",
                edgecolors=get_theme_color(theme),
                linewidths=1.5,
                alpha=1,
                zorder=4
            )

    # 自动标签避让
    add_adjusted_labels(
        ax,
        x.values,
        y.values,
        note_labels,
        themes,
        fontsize=7
    )

    # 参考线
    ax.axvline(
        mean_richness,
        color="#B69B6B",
        linestyle="--",
        linewidth=1.3
    )

    ax.axhline(
        mean_interaction,
        color="#829A91",
        linestyle="--",
        linewidth=1.3
    )

    # 零涨粉图例
    zero_handle = Line2D(
        [0], [0],
        marker="o",
        linestyle="none",
        markerfacecolor="none",
        markeredgecolor="#555555",
        markeredgewidth=1.4,
        markersize=6,
        label="涨粉数为0（最小空心圆）"
    )

    # 正数涨粉气泡大小图例
    size_handles = make_size_handles(
        ax,
        followers.values,
        max_followers if max_followers > 0 else 1,
        size_scale,
        "涨粉 "
    )

    reference_handles = [
        Line2D(
            [0], [0],
            color="#B69B6B",
            linestyle="--",
            linewidth=1.3,
            label=f"整体平均内容丰富度：{mean_richness:.2f}"
        ),
        Line2D(
            [0], [0],
            color="#829A91",
            linestyle="--",
            linewidth=1.3,
            label=f"整体加权平均互动率：{mean_interaction:.2f}%"
        )
    ]

    ax.legend(
        handles=(
            reference_handles +
            [zero_handle] +
            size_handles
        ),
        loc="upper right",
        frameon=False,
        fontsize=7,
        title="",
        title_fontsize=8
    )

    ax.set_xlabel("内容丰富度")
    ax.set_ylabel("互动率（%）")

    ax.set_title(
        "组间分析-内容丰富度、互动率与涨粉表现图",
        pad=20,
        fontsize=14,
    )

    ax.tick_params(axis='both', direction='in', length=4)    # 刻度设置

    # ax.grid(
    #     color=COLORS["grid"],
    #     linewidth=0.7
    # )
    # ax.set_axisbelow(True)

    sns.despine(ax=ax)

    # 主题颜色图例：一行
    fig.legend(
        handles=make_theme_handles(),
        loc="lower center",
        bbox_to_anchor=(0.5, 0.08),
        ncol=7,
        frameon=False,
        fontsize=8
    )

    # fig.text(
    #     0.02,
    #     0.09,
    #     "注：正数涨粉气泡面积与涨粉数成正比；零涨粉使用最小空心圆。",
    #     fontsize=7,
    #     color="#777777"
    # )

    fig.tight_layout( rect=[0, 0.13, 1, 1] )

    save_figure( fig, "组间分析-内容丰富度互动率与涨粉表现.png")




# ============================================================
# 11. 生成17张图表的完整自然语言数据描述
# ============================================================

def save_chart_descriptions(df):

    """
    将17张图表中的所有数据完整转换为自然语言，
    最终合并写入一个 TXT 文件。

    不进行数据分析、趋势判断或原因推测。
    只完整描述图表中实际展示的数据。
    """

    lines = []

    # ========================================================
    # 1. 通用格式化函数
    # ========================================================

    def fmt(value, decimals=2):

        """数字格式化，保留必要的小数位。"""

        if pd.isna(value):
            return "缺失"

        value = float(value)

        if value.is_integer():
            return f"{int(value):,}"

        return f"{value:,.{decimals}f}".rstrip("0").rstrip(".")


    def pct(value):

        """百分比格式化。"""

        if pd.isna(value):
            return "缺失"

        return f"{fmt(value)}%"


    def note_info(row):

        """完整笔记信息。"""

        return (
            f"所属主题：{row['所属主题']}；"
            f"笔记编号：{int(row['笔记编号'])}；"
            f"笔记标题：《{row['笔记标题']}》"
        )


    def stacked_detail(row, columns, names):

        """
        只描述Excel中的原始百分比，不计算或输出归一化比例。
        """

        values = pd.to_numeric(
            pd.Series([row[col] for col in columns]),
            errors="coerce"
        )

        raw_parts = []

        for name, value in zip(names, values):

            raw_parts.append(
                f"{name}{pct(value)}"
            )

        return "原始占比：" + "、".join(raw_parts)


    # ========================================================
    # 2. 报告基本信息
    # ========================================================

    lines.append("组间分析——17张图表完整数据描述")
    lines.append("=" * 80)

    lines.append(
        f"数据范围：共{len(df)}篇笔记，"
        f"涉及{df['所属主题'].nunique()}个主题。"
    )

    lines.append("")

    lines.append("主题颜色对应关系：")

    for theme in THEME_ORDER:

        if theme in df["所属主题"].values:

            lines.append(
                f"{theme}：{THEME_COLORS[theme]}"
            )

    lines.append("")

    lines.append("统一说明：")
    lines.append(
        "1. TOP10图表按照对应指标原始数值降序排列，"
        "相同数值按照笔记编号升序排列。"
    )
    lines.append(
        "2. 性别、年龄和城市等级图仅记录Excel中的原始占比，"
        "不记录100%堆叠图归一化后的展示比例。"
    )
    lines.append(
        "3. 兴趣热力图仅记录原始数据中实际提供的兴趣类别及占比；"
        "未提供的数据标记为缺失，不补写为0%。"
    )
    lines.append(
        "4. 气泡散点图完整记录每篇笔记的横轴、纵轴和气泡大小对应数据。"
    )

    lines.append("")


    # ========================================================
    # 3. 用户性别结构分析图：2张
    # ========================================================

    gender_columns = [
        "男性占比",
        "女性占比"
    ]

    gender_names = [
        "男性",
        "女性"
    ]

    lines.append("\n" + "=" * 80)
    lines.append("一、用户性别结构分析图")
    lines.append("=" * 80)

    for target in gender_columns:

        target_name = target.replace("占比", "")

        selected = get_top10(
            df,
            target
        )

        lines.append(
            f"\n【{target_name}占比前10笔记】"
        )

        lines.append(
            f"按照{target_name}占比从高到低排列，"
            f"本图共展示{len(selected)}篇笔记。"
        )

        for rank, (_, row) in enumerate(
            selected.iterrows(),
            start=1
        ):

            lines.append(
                f"\n第{rank}名，{note_info(row)}。"
            )

            lines.append(
                stacked_detail(
                    row,
                    gender_columns,
                    gender_names
                ) + "。"
            )


    # ========================================================
    # 4. 用户年龄结构分析图：5张
    # ========================================================

    age_names = list(AGE_COLUMNS.keys())

    age_columns = list(AGE_COLUMNS.values())

    lines.append("\n" + "=" * 80)
    lines.append("二、用户年龄结构分析图")
    lines.append("=" * 80)

    for target_name, target_column in AGE_COLUMNS.items():

        selected = get_top10(
            df,
            target_column
        )

        lines.append(
            f"\n【{target_name}占比前10笔记】"
        )

        lines.append(
            f"按照{target_name}占比从高到低排列，"
            f"本图共展示{len(selected)}篇笔记。"
        )

        for rank, (_, row) in enumerate(
            selected.iterrows(),
            start=1
        ):

            lines.append(
                f"\n第{rank}名，{note_info(row)}。"
            )

            lines.append(
                stacked_detail(
                    row,
                    age_columns,
                    age_names
                ) + "。"
            )


    # ========================================================
    # 5. 用户城市等级分布图：7张
    # ========================================================

    city_names = list(CITY_COLUMNS.keys())

    city_columns = list(CITY_COLUMNS.values())

    lines.append("\n" + "=" * 80)
    lines.append("三、用户城市等级分布图")
    lines.append("=" * 80)

    for target_name, target_column in CITY_COLUMNS.items():

        # 不单独制作其他城市前10
        if target_name == "其他":
            continue

        selected = get_top10(
            df,
            target_column
        )

        lines.append(
            f"\n【{target_name}城市占比前10笔记】"
        )

        lines.append(
            f"按照{target_name}城市占比从高到低排列，"
            f"本图共展示{len(selected)}篇笔记。"
        )

        for rank, (_, row) in enumerate(
            selected.iterrows(),
            start=1
        ):

            lines.append(
                f"\n第{rank}名，{note_info(row)}。"
            )

            lines.append(
                stacked_detail(
                    row,
                    city_columns,
                    city_names
                ) + "。"
            )


    # ========================================================
    # 6. 用户兴趣分布热力图：1张
    # ========================================================

    lines.append("\n" + "=" * 80)
    lines.append("四、用户兴趣分布热力图")
    lines.append("=" * 80)

    interest_records = []

    for row_index, row in df.iterrows():

        for name_col, value_col in zip(
            INTEREST_NAMES,
            INTEREST_VALUES
        ):

            name = row[name_col]
            value = row[value_col]

            if pd.isna(name):
                continue

            name = str(name).strip()

            if not name:
                continue

            if pd.isna(value):
                continue

            interest_records.append({

                "行索引": row_index,

                "兴趣类别": name,

                "用户占比": float(value)
            })

    long_df = pd.DataFrame(
        interest_records
    )

    if long_df.empty:

        raise ValueError(
            "没有提取到有效兴趣数据，无法生成热力图描述。"
        )

    # 兴趣类别排序：与热力图保持一致
    interest_summary = (
        long_df.groupby("兴趣类别")
        .agg(
            上榜次数=("用户占比", "count"),
            平均占比=("用户占比", "mean")
        )
        .sort_values(
            ["上榜次数", "平均占比"],
            ascending=[False, False]
        )
    )

    interest_order = interest_summary.index.tolist()

    # 构建原始热力图矩阵
    matrix_raw = long_df.pivot_table(
        index="行索引",
        columns="兴趣类别",
        values="用户占比",
        aggfunc="first"
    )

    matrix_raw = matrix_raw.reindex(
        index=range(len(df)),
        columns=interest_order
    )

    lines.append(
        f"\n本图共展示{len(df)}篇笔记、"
        f"{len(interest_order)}种兴趣类别。"
    )

    lines.append(
        "横轴兴趣类别排列顺序："
        + "、".join(interest_order)
        + "。"
    )

    lines.append(
        "以下按照图片纵轴顺序，逐篇记录所有兴趣类别的数据。"
    )

    # 逐篇记录热力图全部单元格
    for i, row in df.iterrows():

        lines.append(
            f"\n{note_info(row)}。"
        )

        interest_details = []

        for interest in interest_order:

            original_value = matrix_raw.loc[
                i,
                interest
            ]

            if pd.isna(original_value):

                interest_details.append(
                    f"{interest}：缺失（该笔记未提供该兴趣数据，"
                    "可能未进入该笔记前八名）"
                )

            else:

                interest_details.append(
                    f"{interest}：{pct(original_value)}"
                )

        lines.append(
            "；".join(interest_details) + "。"
        )


    # ========================================================
    # 7. 单篇笔记点击率与互动率散点图：1张
    # ========================================================

    lines.append("\n" + "=" * 80)
    lines.append("五、单篇笔记点击率与互动率气泡散点图")
    lines.append("=" * 80)

    x = pd.to_numeric(
        df["整体点击率"],
        errors="coerce"
    )

    y = pd.to_numeric(
        df["整体互动率"],
        errors="coerce"
    )

    reads = pd.to_numeric(
        df["总阅读量"],
        errors="coerce"
    )

    exposure = pd.to_numeric(
        df["总曝光量"],
        errors="coerce"
    )

    interactions = pd.to_numeric(
        df["总互动量"],
        errors="coerce"
    )

    performance_data = pd.concat(
        [x, y, reads, exposure, interactions],
        axis=1
    )

    if performance_data.isna().any().any():

        raise ValueError(
            "点击率、互动率、阅读量、曝光量或互动量存在缺失数据。"
        )

    if reads.max() <= 0 or exposure.sum() <= 0 or reads.sum() <= 0:

        raise ValueError(
            "阅读量或曝光量总和为0，无法生成完整气泡图描述。"
        )

    total_reads = reads.sum()
    total_exposure = exposure.sum()
    total_interactions = interactions.sum()

    # 全组加权平均点击率
    mean_ctr = (
        total_reads / total_exposure * 100
    )

    # 全组加权平均互动率
    mean_interaction = (
        total_interactions / total_reads * 100
    )

    lines.append(
        f"\n本图共展示{len(df)}篇笔记。"
    )

    lines.append(
        "横轴为整体点击率，纵轴为整体互动率，"
        "气泡面积与总阅读量成正比，"
        "气泡颜色对应所属主题，气泡标签为笔记编号。"
    )

    lines.append(
        f"全部笔记总曝光量：{fmt(total_exposure)}；"
        f"总阅读量：{fmt(total_reads)}；"
        f"总互动量：{fmt(total_interactions)}。"
    )

    lines.append(
        f"垂直参考线：全组加权平均点击率"
        f"{pct(mean_ctr)}。"
    )

    lines.append(
        f"水平参考线：全组加权平均互动率"
        f"{pct(mean_interaction)}。"
    )

    lines.append(
        "以下逐篇记录所有气泡对应的数据："
    )

    for _, row in df.iterrows():

        lines.append(
            f"{note_info(row)}："
            f"整体点击率{pct(row['整体点击率'])}；"
            f"整体互动率{pct(row['整体互动率'])}；"
            f"总阅读量{fmt(row['总阅读量'])}；"
            f"主题颜色{get_theme_color(row['所属主题'])}。"
        )


    # ========================================================
    # 8. 内容丰富度、互动率与涨粉表现气泡图：1张
    # ========================================================

    lines.append("\n" + "=" * 80)
    lines.append("六、内容丰富度、互动率与涨粉表现气泡散点图")
    lines.append("=" * 80)

    richness = pd.to_numeric(
        df["内容丰富度"],
        errors="coerce"
    )

    interaction_rate = pd.to_numeric(
        df["整体互动率"],
        errors="coerce"
    )

    followers = pd.to_numeric(
        df["涨粉数"],
        errors="coerce"
    )

    richness_data = pd.concat(
        [richness, interaction_rate, followers],
        axis=1
    )

    if richness_data.isna().any().any():

        raise ValueError(
            "内容丰富度、互动率或涨粉数存在缺失数据。"
        )

    if (followers < 0).any():

        raise ValueError(
            "涨粉数不能为负数。"
        )

    # 平均内容丰富度
    mean_richness = richness.mean()

    # 全组加权平均互动率
    total_reads = pd.to_numeric(
        df["总阅读量"],
        errors="coerce"
    ).sum()

    total_interactions = pd.to_numeric(
        df["总互动量"],
        errors="coerce"
    ).sum()

    if total_reads <= 0:

        raise ValueError(
            "总阅读量为0，无法计算互动率参考线。"
        )

    mean_interaction = (
        total_interactions / total_reads * 100
    )

    lines.append(
        f"\n本图共展示{len(df)}篇笔记。"
    )

    lines.append(
        "横轴为内容丰富度，纵轴为整体互动率，"
        "气泡面积与涨粉数成正比，"
        "气泡颜色对应所属主题，气泡标签为笔记编号。"
    )

    lines.append(
        f"垂直参考线：全组平均内容丰富度"
        f"{fmt(mean_richness)}。"
    )

    lines.append(
        f"水平参考线：全组加权平均互动率"
        f"{pct(mean_interaction)}。"
    )

    lines.append(
        "涨粉数为0的笔记使用最小空心圆表示；"
        "涨粉数大于0的笔记，其气泡面积与涨粉数成正比。"
    )

    lines.append(
        "以下逐篇记录所有气泡对应的数据："
    )

    for _, row in df.iterrows():

        follower_value = row["涨粉数"]

        if follower_value == 0:

            bubble_description = (
                "涨粉数为0，使用最小空心圆"
            )

        else:

            bubble_description = (
                f"涨粉数为{fmt(follower_value)}，"
                "气泡面积按照涨粉数比例显示"
            )

        lines.append(
            f"{note_info(row)}："
            f"内容丰富度{fmt(row['内容丰富度'])}；"
            f"整体互动率{pct(row['整体互动率'])}；"
            f"{bubble_description}；"
            f"主题颜色{get_theme_color(row['所属主题'])}。"
        )


    # ========================================================
    # 9. 汇总并保存 TXT
    # ========================================================

    lines.append("\n" + "=" * 80)
    lines.append("数据描述结束")
    lines.append("=" * 80)

    # 文件保存到 Excel 同级目录
    save_path = (
        save_dir /
        "组间分析-17张图表完整数据描述.txt"
    )

    with open(
        save_path,
        "w",
        encoding="utf-8-sig"
    ) as f:

        f.write(
            "\n".join(lines)
        )

    print("=" * 60)
    print("17张图表的完整数据描述已生成！")
    print(f"文件保存位置：{save_path}")
    print(f"描述文本行数：{len(lines)}")
    print("=" * 60)

    return save_path




# ============================================================
# 11. 主程序
# ============================================================

if __name__ == "__main__":

    # 读取 Excel
    df = get_dataframe(excel_path)

    # --------------------------------------------------------
    # 用户性别结构：2张
    # --------------------------------------------------------
    plot_gender(df)

    # --------------------------------------------------------
    # 用户年龄结构：5张
    # --------------------------------------------------------
    plot_age(df)

    # --------------------------------------------------------
    # 用户城市等级：7张
    # --------------------------------------------------------
    plot_city(df)

    # --------------------------------------------------------
    # 用户兴趣分布：1张
    # --------------------------------------------------------
    plot_interest(df)

    # --------------------------------------------------------
    # 点击率与互动率：1张
    # --------------------------------------------------------
    plot_performance(df)

    # --------------------------------------------------------
    # 内容丰富度、互动率与涨粉表现：1张
    # --------------------------------------------------------
    plot_richness_followers(df)

    # ========================================================
    # 生成17张图表的完整自然语言数据描述
    # ========================================================

    save_chart_descriptions(df)

    print("\n" + "=" * 55)
    print("全部组间分析图表生成完成！")
    print("共生成17张图片。")
    print(f"保存目录：{save_dir}")
    print("=" * 55)
