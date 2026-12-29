import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

from pathlib import Path
from matplotlib import font_manager
from matplotlib.lines import Line2D


# ============================================================
# 1. 基础配置
# ============================================================

EXCEL_PATH = Path( r"D:\projects\langgraphtrain\XHS\analysis\笔记列表明细表.xlsx")
OUTPUT_DIR = EXCEL_PATH.parent / "整体分析图表"
DPI = 600

# Nature 风格低饱和度配色
COLORS = {
    "blue": "#7294A8",
    "orange": "#D5A16D",
    "green": "#85A895",
    "red": "#C77C79",
    "purple": "#A18BAA",
    "gray": "#A7A7A7",
    "dark": "#454545",
    "light": "#E8E8E5",
    "grid": "#EAEAEA",
    "white": "#FFFFFF",
}


# ============================================================
# 2. 设置绘图风格和微软雅黑字体
# ============================================================

def setup_style():

    # 先设置 Seaborn 风格，避免后续覆盖字体设置
    sns.set_style("white")

    # Windows 微软雅黑字体文件
    font_candidates = [
        Path(r"C:\Windows\Fonts\msyh.ttc"),
        Path(r"C:\Windows\Fonts\msyh.ttf"),
    ]

    font_path = next(
        (path for path in font_candidates if path.exists()),
        None
    )

    if font_path is None:
        raise FileNotFoundError(
            "未找到 Windows 微软雅黑字体文件，请检查："
            r"C:\Windows\Fonts\msyh.ttc"
        )

    # 注册微软雅黑字体
    font_manager.fontManager.addfont(str(font_path))

    # 获取字体名称
    font_name = font_manager.FontProperties(
        fname=str(font_path)
    ).get_name()

    plt.rcParams.update({

        # 强制使用微软雅黑
        "font.family": font_name,
        "font.sans-serif": [font_name],

        # 负号正常显示
        "axes.unicode_minus": False,

        # 背景
        "figure.facecolor": COLORS["white"],
        "axes.facecolor": COLORS["white"],
        "savefig.facecolor": COLORS["white"],

        # 坐标轴
        "axes.edgecolor": "#B8BEC3",
        "axes.linewidth": 0.8,
        "axes.labelcolor": COLORS["dark"],

        # 文字
        "text.color": COLORS["dark"],
        "font.size": 10,
        "axes.labelsize": 11,
        "axes.titlesize": 13,

        # 刻度
        "xtick.color": COLORS["dark"],
        "ytick.color": COLORS["dark"],
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,

        # 图例
        "legend.fontsize": 9,
        "legend.frameon": False,

        # 保存
        "savefig.dpi": DPI,
        "savefig.bbox": "tight",
    })

    print(f"当前绘图字体：{font_name}")


# ============================================================
# 3. 读取和预处理数据
# ============================================================

def load_data():

    print("=" * 55)
    print("开始进行整体数据分析")
    print("=" * 55)

    print(f"正在读取：{EXCEL_PATH.name}")

    if not EXCEL_PATH.exists():
        raise FileNotFoundError(
            f"未找到 Excel 文件：{EXCEL_PATH}"
        )

    df = pd.read_excel(EXCEL_PATH)

    required_columns = [
        "笔记编号",
        "笔记标题",
        "曝光",
        "观看量",
        "封面点击率（%）",
        "点赞",
        "评论",
        "收藏",
        "涨粉",
        "分享",
        "笔记CES",
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Excel 缺少以下字段：{missing_columns}"
        )

    # 数值字段转换
    numeric_columns = [
        "笔记编号",
        "曝光",
        "观看量",
        "封面点击率（%）",
        "点赞",
        "评论",
        "收藏",
        "涨粉",
        "分享",
        "笔记CES",
    ]

    for col in numeric_columns:

        if df[col].dtype == "object":

            df[col] = (
                df[col]
                .astype(str)
                .str.replace("%", "", regex=False)
                .str.replace(",", "", regex=False)
                .str.strip()
            )

        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    df = df.dropna(
        subset=[
            "笔记编号",
            "曝光",
            "观看量",
            "封面点击率（%）",
            "笔记CES",
        ]
    ).copy()

    # 缺失数值按照 0 处理
    for col in [
        "曝光",
        "观看量",
        "点赞",
        "评论",
        "收藏",
        "涨粉",
        "分享",
        "笔记CES",
    ]:
        df[col] = df[col].fillna(0)

    # 笔记编号标签
    df["编号标签"] = df["笔记编号"].apply(
        lambda x: f"{int(x):02d}"
    )

    # 平均 CES
    df["平均CES"] = np.where(
        df["观看量"] > 0,
        df["笔记CES"] / df["观看量"],
        0
    )

    # 按笔记编号排序
    df = df.sort_values(
        "笔记编号"
    ).reset_index(drop=True)

    print(f"\n共读取 {len(df)} 篇笔记。")

    print(f"总曝光量：{df['曝光'].sum():,.0f}")
    print(f"总观看量：{df['观看量'].sum():,.0f}")
    print(f"总涨粉量：{df['涨粉'].sum():,.0f}")

    return df


# ============================================================
# 4. 通用绘图辅助函数
# ============================================================

def format_axis(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # 只对 bottom、left 设置向内刻度
    ax.tick_params(
        axis='x',
        which='major',
        direction='in',
        length=4,
        top=False,   # 上边不显示刻度
        bottom=True
    )
    ax.tick_params(
        axis='y',
        which='major',
        direction='in',
        length=4,
        right=False, # 右边不显示刻度
        left=True
    )

    # # 轻量网格
    # ax.grid(
    #     axis="both",
    #     linestyle="--",
    #     linewidth=0.6,
    #     alpha=0.6,
    #     color=COLORS["grid"]
    # )
    #
    # ax.set_axisbelow(True)

    # ax.tick_params(
    #     direction="out",
    #     length=3,
    #     width=0.7
    # )


def annotate_points(ax, x, y, labels, fontsize=8):

    for xi, yi, label in zip(x, y, labels):

        ax.text(
            xi,
            yi,
            str(label),
            fontsize=fontsize,
            color=COLORS["dark"],
            ha="center",
            va="center",
            fontweight="bold",
            zorder=5
        )


def save_figure(fig, filename):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    save_path = OUTPUT_DIR / filename

    fig.savefig(
        save_path,
        dpi=DPI,
        bbox_inches="tight",
        facecolor="white"
    )

    plt.close(fig)

    print(f"已保存：{save_path}")


def add_reference_line(ax,value,orientation="horizontal",color=None, linestyle="--",linewidth=1.3,alpha=0.9):
    if color is None:
        color = COLORS["red"]
    if orientation == "horizontal":
        ax.axhline(
            value,
            color=color,
            linestyle=linestyle,
            linewidth=linewidth,
            alpha=alpha,
            zorder=2
        )

    else:

        ax.axvline(
            value,
            color=color,
            linestyle=linestyle,
            linewidth=linewidth,
            alpha=alpha,
            zorder=2
        )


# ============================================================
# 5. 图表一：曝光量与观看量分布图
# ============================================================

def plot_exposure_views(df):

    fig, ax = plt.subplots( figsize=(10, 7))
    x = df["曝光"]
    y = df["观看量"]

    # 散点
    ax.scatter(
        x,
        y,
        s=170,
        color=COLORS["blue"],
        # edgecolors="blue",
        linewidths=1.2,
        alpha=0.85,
        zorder=3
    )

    # 标注笔记编号
    annotate_points(
        ax,
        x,
        y,
        df["编号标签"],
        fontsize=8
    )

    # 整体加权点击率
    total_exposure = df["曝光"].sum()
    total_views = df["观看量"].sum()

    weighted_ctr = (
        total_views / total_exposure
        if total_exposure > 0
        else 0
    )

    # 加权点击率参考线
    x_line = np.linspace(
        0,
        max(x.max() * 1.08, 1),
        200
    )

    ax.plot(
        x_line,
        x_line * weighted_ctr,
        color=COLORS["red"],
        linestyle="--",
        linewidth=1.5,
        label=f"整体加权点击率：{weighted_ctr:.2%}"
    )

    ax.set_xlabel("曝光量")
    ax.set_ylabel("观看量")
    ax.set_xlim(left=0,right=14000)
    ax.set_ylim(top=3000)

    ax.set_title(
        "整体分析-曝光量与观看量分布图",
        pad=20,
        fontsize = 14,
    )

    ax.xaxis.set_major_formatter(
        mticker.StrMethodFormatter("{x:,.0f}")
    )

    ax.yaxis.set_major_formatter(
        mticker.StrMethodFormatter("{x:,.0f}")
    )

    ax.legend( loc="upper left",fontsize = 9)

    format_axis(ax)

    fig.tight_layout()

    save_figure(fig,"01_曝光量与观看量分布图.png")


# ============================================================
# 6. 图表二：观看量集中程度分析图（洛伦兹曲线）
# ============================================================

def plot_view_lorenz(df):

    fig, ax = plt.subplots(figsize=(9, 7))

    views = df["观看量"].to_numpy()

    total_views = views.sum()

    if total_views <= 0:
        print("观看量总和为 0，跳过洛伦兹曲线。")
        plt.close(fig)
        return

    # 从低到高排序
    sorted_views = np.sort(views)

    # 累计笔记数量占比
    cumulative_notes = np.arange(
        1,
        len(sorted_views) + 1
    ) / len(sorted_views)

    # 累计观看量占比
    cumulative_views = (
        np.cumsum(sorted_views) / total_views
    )

    # 起点补 0
    x = np.insert(
        cumulative_notes,
        0,
        0
    )

    y = np.insert(
        cumulative_views,
        0,
        0
    )

    # 洛伦兹曲线
    ax.plot(
        x,
        y,
        color=COLORS["blue"],
        linewidth=2.3,
        label="观看量洛伦兹曲线",
        zorder=3
    )

    # 完全平等线
    ax.plot(
        [0, 1],
        [0, 1],
        color=COLORS["gray"],
        linestyle="--",
        linewidth=1.4,
        label="完全平等线"
    )

    # ===== 新增填充 =====
    ax.fill_between(
        x,
        y,
        x,
        color=COLORS["blue"],
        alpha=0.15,
        zorder=2
    )
    # ===================

    # 基尼系数
    gini = 1 - 2 * np.trapezoid(y,x)

    gini = max(0, min(1, gini))

    # 观看量前 5 篇占比
    sorted_desc = np.sort(views)[::-1]

    top5_ratio = (sorted_desc[:5].sum() / total_views)

    # 观看量前 10 篇占比
    top10_ratio = ( sorted_desc[:10].sum() / total_views)

    # 重点数据
    info = (
        f"基尼系数：{gini:.3f}\n"
        f"观看量前5篇占比：{top5_ratio:.1%}\n"
        f"观看量前10篇占比：{top10_ratio:.1%}"
    )

    ax.text(
        0.04,
        0.908,
        info,
        transform=ax.transAxes,
        fontsize=9,
        va="top",
        ha="left",
        linespacing=1.5,
        # bbox={
        #     "boxstyle": "round,pad=0.5",
        #     "facecolor": "white",
        #     "edgecolor": COLORS["light"],
        #     "alpha": 0.95
        # }
    )

    ax.set_xlabel("累计笔记数量占比")
    ax.set_ylabel("累计观看量占比")

    ax.set_title(
        "整体分析-观看量集中程度分析图",
        pad=20,
        fontsize=14,
    )

    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)

    # ========= 加在这里 =========
    ax.xaxis.set_major_formatter(mticker.PercentFormatter(1))

    def y_formatter(x, pos):
        return "" if abs(x) < 1e-9 else f"{x:.0%}"

    ax.yaxis.set_major_formatter(mticker.FuncFormatter(y_formatter))
    # =============================




    # ax.xaxis.set_major_formatter(
    #     mticker.PercentFormatter(1)
    # )
    #
    # ax.yaxis.set_major_formatter(
    #     mticker.PercentFormatter(1)
    # )

    ax.legend(loc="upper left", bbox_to_anchor=(0.028, 0.99))

    format_axis(ax)

    fig.tight_layout()

    save_figure(fig,"02.1_观看量集中程度分析图.png")


def plot_exposure_lorenz(df):

    fig, ax = plt.subplots(figsize=(9, 7))

    exposures = df["曝光"].to_numpy()

    total_exposure = exposures.sum()

    if total_exposure <= 0:
        print("曝光量总和为 0，跳过洛伦兹曲线。")
        plt.close(fig)
        return

    # 从低到高排序
    sorted_exposures = np.sort(exposures)

    # 累计笔记数量占比
    cumulative_notes = np.arange(
        1,
        len(sorted_exposures) + 1
    ) / len(sorted_exposures)

    # 累计曝光量占比
    cumulative_exposure = (
        np.cumsum(sorted_exposures) / total_exposure
    )

    # 起点补 0
    x = np.insert(
        cumulative_notes,
        0,
        0
    )

    y = np.insert(
        cumulative_exposure,
        0,
        0
    )

    # 洛伦兹曲线
    ax.plot(
        x,
        y,
        color=COLORS["orange"],
        linewidth=2.3,
        label="曝光量洛伦兹曲线",
        zorder=3
    )

    # 完全平等线
    ax.plot(
        [0, 1],
        [0, 1],
        color=COLORS["gray"],
        linestyle="--",
        linewidth=1.4,
        label="完全平等线"
    )

    # 填充洛伦兹曲线与完全平等线之间的区域
    ax.fill_between(
        x,
        y,
        x,
        color=COLORS["orange"],
        alpha=0.15,
        zorder=2
    )

    # 基尼系数
    gini = 1 - 2 * np.trapezoid(y, x)

    gini = max(0, min(1, gini))

    # 曝光量前 5 篇占比
    sorted_desc = np.sort(exposures)[::-1]

    top5_ratio = sorted_desc[:5].sum() / total_exposure

    # 曝光量前 10 篇占比
    top10_ratio = sorted_desc[:10].sum() / total_exposure

    # 重点数据
    info = (
        f"基尼系数：{gini:.3f}\n"
        f"曝光量前5篇占比：{top5_ratio:.1%}\n"
        f"曝光量前10篇占比：{top10_ratio:.1%}"
    )

    ax.text(
        0.04,
        0.908,
        info,
        transform=ax.transAxes,
        fontsize=9,
        va="top",
        ha="left",
        linespacing=1.5,
    )

    ax.set_xlabel("累计笔记数量占比")
    ax.set_ylabel("累计曝光量占比")

    ax.set_title(
        "整体分析-曝光量集中程度分析图",
        pad=20,
        fontsize=14,
    )

    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)

    # 横纵坐标百分比格式
    ax.xaxis.set_major_formatter(
        mticker.PercentFormatter(1)
    )

    def y_formatter(x, pos):
        return "" if abs(x) < 1e-9 else f"{x:.0%}"

    ax.yaxis.set_major_formatter(
        mticker.FuncFormatter(y_formatter)
    )

    ax.legend(
        loc="upper left",
        bbox_to_anchor=(0.028, 0.99)
    )

    format_axis(ax)

    fig.tight_layout()

    save_figure(
        fig,
        "02.2_曝光量集中程度分析图.png"
    )



# ============================================================
# 7. 图表三：封面点击率分布图
# ============================================================

def plot_ctr_distribution(df):

    fig, ax = plt.subplots( figsize=(10, 5.5) )

    ctr = df["封面点击率（%）"].dropna().to_numpy()

    if len(ctr) == 0:
        print("没有有效点击率数据，跳过点击率分布图。")
        plt.close(fig)
        return

    # 箱线图
    ax.boxplot(
        ctr,
        orientation="horizontal",
        widths=0.35,
        patch_artist=True,
        showfliers=False,
        boxprops={
            "facecolor": COLORS["blue"],
            "edgecolor": COLORS["blue"],
            "alpha": 0.25,
            "linewidth": 1.3
        },
        medianprops={
            "color": COLORS["dark"],
            "linewidth": 1.8
        },
        whiskerprops={
            "color": COLORS["blue"],
            "linewidth": 1.2
        },
        capprops={
            "color": COLORS["blue"],
            "linewidth": 1.2
        }
    )

    # 原始数据散点
    rng = np.random.default_rng(42)

    y_jitter = rng.normal(
        loc=1,
        scale=0.035,
        size=len(df)
    )

    ax.scatter(
        df["封面点击率（%）"],
        y_jitter,
        s=170,
        color=COLORS["orange"],
        # edgecolors="orange",
        linewidths=1.2,
        alpha=0.85,
        zorder=3
    )

    # 笔记编号直接标记在散点中心
    for i, (_, row) in enumerate(df.iterrows()):
        ax.text(
            row["封面点击率（%）"],
            y_jitter[i],
            row["编号标签"],
            fontsize=7,
            color=COLORS["dark"],
            ha="center",
            va="center",
            fontweight="bold",
            zorder=5
        )

    # 点击率算术平均值
    mean_ctr = df["封面点击率（%）"].mean()

    # 点击率中位数
    median_ctr = df["封面点击率（%）"].median()

    # 整体加权点击率
    total_exposure = df["曝光"].sum()
    total_views = df["观看量"].sum()

    weighted_ctr = (
        total_views / total_exposure * 100
        if total_exposure > 0
        else 0
    )

    # 参考线
    add_reference_line(
        ax,
        mean_ctr,
        orientation="vertical",
        color=COLORS["green"],
        linestyle="--"
    )

    add_reference_line(
        ax,
        median_ctr,
        orientation="vertical",
        color=COLORS["purple"],
        linestyle="--"
    )

    add_reference_line(
        ax,
        weighted_ctr,
        orientation="vertical",
        color=COLORS["red"],
        linestyle="--"
    )

    # 参考线图例
    legend_elements = [

        Line2D(
            [0], [0],
            color=COLORS["green"],
            linestyle="--",
            label=f"算术平均值：{mean_ctr:.2f}%"
        ),

        Line2D(
            [0], [0],
            color=COLORS["purple"],
            linestyle="--",
            label=f"中位数：{median_ctr:.2f}%"
        ),

        Line2D(
            [0], [0],
            color=COLORS["red"],
            linestyle="--",
            label=f"整体加权点击率：{weighted_ctr:.2f}%"
        )
    ]

    ax.legend(
        handles=legend_elements,
        loc="upper right"
    )

    ax.set_xlabel("封面点击率（%）")

    ax.set_ylabel("")

    ax.set_yticks([])

    ax.set_title(
        "整体分析-封面点击率分布图",
        pad=20,
        fontsize=14,
    )

    format_axis(ax)

    fig.tight_layout()

    save_figure(fig,"03_封面点击率分布图.png")


# ============================================================
# 8. 图表四：CES 与观看量关系图
# ============================================================

def plot_ces_views(df):

    fig, ax = plt.subplots(figsize=(10, 7))

    x = df["观看量"]
    y = df["平均CES"]

    # 气泡大小根据笔记CES确定
    max_ces = df["笔记CES"].max()

    if max_ces > 0:
        bubble_sizes = (        100 + 650 * df["笔记CES"] / max_ces  )

    else:
        bubble_sizes = np.full(    len(df),    100 )

    # 散点气泡图
    ax.scatter(
        x,
        y,
        s=bubble_sizes,
        color=COLORS["blue"],
        # edgecolors="blue",
        linewidths=1.2,
        alpha=0.85,
        zorder=3
    )

    # 笔记编号
    annotate_points(
        ax,
        x,
        y,
        df["编号标签"],
        fontsize=8
    )

    # 整体加权平均CES
    total_views = df["观看量"].sum()
    total_ces = df["笔记CES"].sum()

    weighted_ces = (
        total_ces / total_views
        if total_views > 0
        else 0
    )

    # 观看量中位数
    median_views = df["观看量"].median()

    # 参考线
    add_reference_line(
        ax,
        weighted_ces,
        orientation="horizontal",
        color=COLORS["red"]
    )

    add_reference_line(
        ax,
        median_views,
        orientation="vertical",
        color=COLORS["green"]
    )

    # 图例
    legend_elements = [

        Line2D(
            [0], [0],
            color=COLORS["red"],
            linestyle="--",
            label=f"整体加权平均CES：{weighted_ces:.4f}"
        ),

        Line2D(
            [0], [0],
            color=COLORS["green"],
            linestyle="--",
            label=f"观看量中位数：{median_views:,.0f}"
        )
    ]

    ax.legend(
        handles=legend_elements,
        loc="upper right",
        fontsize=9,
        handlelength=2.5
    )

    ax.set_xlabel("观看量")
    ax.set_ylabel("平均CES")
    ax.set_xlim(left=0,right=3000)
    ax.set_title(
        "整体分析-CES与观看量关系",
        pad=20,
        fontsize=14
    )

    ax.xaxis.set_major_formatter(
        mticker.StrMethodFormatter("{x:,.0f}")
    )

    format_axis(ax)

    fig.tight_layout()

    save_figure(fig,"04_CES与观看量关系图.png")


# ============================================================
# 9. 图表五：涨粉转化分析图
# ============================================================

def plot_follower_conversion(df):

    fig, ax = plt.subplots(figsize=(10, 7) )

    x = df["曝光"]
    y = df["涨粉"]

    # 气泡大小根据笔记CES确定
    max_ces = df["笔记CES"].max()

    if max_ces > 0:
        bubble_sizes = ( 100 + 650 * df["笔记CES"] / max_ces )

    else:
        bubble_sizes = np.full( len(df), 100  )

    # 气泡散点图
    ax.scatter(
        x,
        y,
        s=bubble_sizes,
        color=COLORS["orange"],
        # edgecolors="orange",
        linewidths=1.2,
        alpha=0.85,
        zorder=3
    )

    # 笔记编号
    annotate_points(
        ax,
        x,
        y,
        df["编号标签"],
        fontsize=8
    )

    # 整体涨粉转化率
    total_exposure = df["曝光"].sum()
    total_followers = df["涨粉"].sum()

    conversion_rate = (
        total_followers / total_exposure
        if total_exposure > 0
        else 0
    )

    # 曝光量中位数
    median_exposure = df["曝光"].median()

    # 涨粉转化率参考线
    x_line = np.linspace(
        0,
        max(x.max() * 1.08, 1),
        200
    )

    ax.plot(
        x_line,
        x_line * conversion_rate,
        color=COLORS["red"],
        linestyle="--",
        linewidth=1.5,
        label=f"整体涨粉转化率：{conversion_rate:.4%}"
    )

    # 曝光量中位数参考线
    add_reference_line(
        ax,
        median_exposure,
        orientation="vertical",
        color=COLORS["green"]
    )

    # 图例
    legend_elements = [

        Line2D(
            [0], [0],
            color=COLORS["red"],
            linestyle="--",
            label=f"整体涨粉转化率：{conversion_rate:.4%}"
        ),

        Line2D(
            [0], [0],
            color=COLORS["green"],
            linestyle="--",
            label=f"曝光量中位数：{median_exposure:,.0f}"
        )
    ]

    ax.legend(
        handles=legend_elements,
        loc="upper right",
        fontsize=9,
        handlelength=2.5
    )

    ax.set_xlabel("曝光量")
    ax.set_ylabel("涨粉量")
    ax.set_xlim(left=0,right=14000)

    ax.set_title(
        "整体分析-涨粉转化分析图",
        pad=20,
        fontsize=14
    )

    ax.xaxis.set_major_formatter(
        mticker.StrMethodFormatter("{x:,.0f}")
    )

    ax.yaxis.set_major_formatter(
        mticker.StrMethodFormatter("{x:,.0f}")
    )

    format_axis(ax)

    fig.tight_layout()

    save_figure( fig,"05_涨粉转化分析图.png")





def save_chart_descriptions(df):

    """
    将六张整体分析图的全部数据转换为自然语言，
    并合并保存到一个 TXT 文件。
    仅描述原始数据及图表指标，不输出归一化数据。
    """

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path = OUTPUT_DIR / "整体分析图表数据描述.txt"

    total_exposure = df["曝光"].sum()
    total_views = df["观看量"].sum()
    total_followers = df["涨粉"].sum()
    total_ces = df["笔记CES"].sum()

    weighted_ctr = (
        total_views / total_exposure * 100
        if total_exposure > 0 else 0
    )

    weighted_ces = (
        total_ces / total_views
        if total_views > 0 else 0
    )

    conversion_rate = (
        total_followers / total_exposure * 100
        if total_exposure > 0 else 0
    )

    descriptions = []

    def add_section(title):
        descriptions.append("\n" + "=" * 65)
        descriptions.append(title)
        descriptions.append("=" * 65)

    def note_name(row):
        title = str(row["笔记标题"]).strip()

        if title.lower() == "nan" or not title:
            title = "未填写标题"

        return (
            f"《{title}》"
            f"（笔记编号：{row['编号标签']}）"
        )

    # ========================================================
    # 图表一：曝光量与观看量分布图
    # ========================================================

    add_section("一、曝光量与观看量分布图")

    descriptions.append(
        f"整体共有 {len(df)} 篇笔记，"
        f"总曝光量为 {total_exposure:,.0f}，"
        f"总观看量为 {total_views:,.0f}。"
    )

    descriptions.append(
        f"整体加权点击率为 {weighted_ctr:.2f}%，"
        "该指标以总观看量除以总曝光量计算。"
    )

    descriptions.append("\n各篇笔记的原始数据如下：")

    for _, row in df.iterrows():

        descriptions.append(
            f"{note_name(row)}："
            f"曝光量 {row['曝光']:,.0f}，"
            f"观看量 {row['观看量']:,.0f}。"
        )

    # ========================================================
    # 图表二：观看量集中程度分析图
    # ========================================================

    add_section("二、观看量集中程度分析图")

    sorted_df = df.sort_values(
        "观看量",
        ascending=True
    ).reset_index(drop=True)

    sorted_views = sorted_df["观看量"].to_numpy()

    if total_views > 0:

        cumulative_notes = (
            np.arange(1, len(sorted_df) + 1)
            / len(sorted_df)
        )

        cumulative_views = (
            np.cumsum(sorted_views) / total_views
        )

        x_lorenz = np.insert(
            cumulative_notes,
            0,
            0
        )

        y_lorenz = np.insert(
            cumulative_views,
            0,
            0
        )

        gini = 1 - 2 * np.trapezoid(
            y_lorenz,
            x_lorenz
        )

        gini = max(0, min(1, gini))

        sorted_desc = np.sort(
            df["观看量"].to_numpy()
        )[::-1]

        top5_ratio = (
            sorted_desc[:5].sum() / total_views
        )

        top10_ratio = (
            sorted_desc[:10].sum() / total_views
        )

        descriptions.append(
            f"观看量基尼系数为 {gini:.4f}。"
        )

        descriptions.append(
            f"观看量最高的前5篇笔记，"
            f"累计贡献总观看量的 {top5_ratio:.2%}。"
        )

        descriptions.append(
            f"观看量最高的前10篇笔记，"
            f"累计贡献总观看量的 {top10_ratio:.2%}。"
        )

        descriptions.append(
            "\n以下按照观看量从低到高排列，"
            "列出各篇笔记的原始观看量及累计占比："
        )

        for i, (_, row) in enumerate(sorted_df.iterrows()):

            descriptions.append(
                f"{note_name(row)}："
                f"观看量 {row['观看量']:,.0f}，"
                f"累计笔记数量占比 {cumulative_notes[i]:.2%}，"
                f"累计观看量占比 {cumulative_views[i]:.2%}。"
            )

    else:

        descriptions.append(
            "总观看量为 0，无法计算洛伦兹曲线及基尼系数。"
        )

    # ========================================================
    # 图表三：曝光量集中程度分析图
    # ========================================================

    add_section("三、曝光量集中程度分析图")

    sorted_exposure_df = df.sort_values(
        "曝光",
        ascending=True
    ).reset_index(drop=True)

    sorted_exposures = sorted_exposure_df["曝光"].to_numpy()

    if total_exposure > 0:

        cumulative_notes_exposure = (
            np.arange(1, len(sorted_exposure_df) + 1)
            / len(sorted_exposure_df)
        )

        cumulative_exposures = (
            np.cumsum(sorted_exposures) / total_exposure
        )

        x_exposure_lorenz = np.insert(
            cumulative_notes_exposure,
            0,
            0
        )

        y_exposure_lorenz = np.insert(
            cumulative_exposures,
            0,
            0
        )

        exposure_gini = 1 - 2 * np.trapezoid(
            y_exposure_lorenz,
            x_exposure_lorenz
        )

        exposure_gini = max(
            0,
            min(1, exposure_gini)
        )

        sorted_exposure_desc = np.sort(
            df["曝光"].to_numpy()
        )[::-1]

        exposure_top5_ratio = (
            sorted_exposure_desc[:5].sum()
            / total_exposure
        )

        exposure_top10_ratio = (
            sorted_exposure_desc[:10].sum()
            / total_exposure
        )

        descriptions.append(
            f"曝光量基尼系数为 {exposure_gini:.4f}。"
        )

        descriptions.append(
            f"曝光量最高的前5篇笔记，"
            f"累计贡献总曝光量的 {exposure_top5_ratio:.2%}。"
        )

        descriptions.append(
            f"曝光量最高的前10篇笔记，"
            f"累计贡献总曝光量的 {exposure_top10_ratio:.2%}。"
        )

        descriptions.append(
            "\n以下按照曝光量从低到高排列，"
            "列出各篇笔记的原始曝光量及累计占比："
        )

        for i, (_, row) in enumerate(
            sorted_exposure_df.iterrows()
        ):

            descriptions.append(
                f"{note_name(row)}："
                f"曝光量 {row['曝光']:,.0f}，"
                f"累计笔记数量占比 "
                f"{cumulative_notes_exposure[i]:.2%}，"
                f"累计曝光量占比 "
                f"{cumulative_exposures[i]:.2%}。"
            )

    else:

        descriptions.append(
            "总曝光量为 0，无法计算洛伦兹曲线及基尼系数。"
        )

    # ========================================================
    # 图表四：封面点击率分布图
    # ========================================================

    add_section("四、封面点击率分布图")

    ctr_mean = df["封面点击率（%）"].mean()

    ctr_median = df["封面点击率（%）"].median()

    descriptions.append(
        f"封面点击率算术平均值为 {ctr_mean:.2f}%。"
    )

    descriptions.append(
        f"封面点击率中位数为 {ctr_median:.2f}%。"
    )

    descriptions.append(
        f"整体加权点击率为 {weighted_ctr:.2f}%。"
    )

    descriptions.append(
        "\n各篇笔记的原始封面点击率如下："
    )

    for _, row in df.iterrows():

        descriptions.append(
            f"{note_name(row)}："
            f"封面点击率 {row['封面点击率（%）']:.2f}%。"
        )

    # ========================================================
    # 图表五：CES 与观看量关系图
    # ========================================================

    add_section("五、CES 与观看量关系图")

    descriptions.append(
        f"整体加权平均CES为 {weighted_ces:.4f}，"
        "计算方式为总笔记CES除以总观看量。"
    )

    median_views = df["观看量"].median()

    descriptions.append(
        f"观看量中位数为 {median_views:,.0f}。"
    )

    descriptions.append(
        "\n各篇笔记的原始数据如下："
    )

    for _, row in df.iterrows():

        descriptions.append(
            f"{note_name(row)}："
            f"观看量 {row['观看量']:,.0f}，"
            f"笔记CES {row['笔记CES']:,.0f}，"
            f"平均CES {row['平均CES']:.4f}。"
        )

    # ========================================================
    # 图表六：涨粉转化分析图
    # ========================================================

    add_section("六、涨粉转化分析图")

    median_exposure = df["曝光"].median()

    descriptions.append(
        f"整体涨粉转化率为 {conversion_rate:.4f}%，"
        "计算方式为总涨粉量除以总曝光量。"
    )

    descriptions.append(
        f"曝光量中位数为 {median_exposure:,.0f}。"
    )

    descriptions.append(
        "\n各篇笔记的原始数据如下："
    )

    for _, row in df.iterrows():

        descriptions.append(
            f"{note_name(row)}："
            f"曝光量 {row['曝光']:,.0f}，"
            f"涨粉量 {row['涨粉']:,.0f}，"
            f"笔记CES {row['笔记CES']:,.0f}。"
        )

    # ========================================================
    # 保存 TXT 文件
    # ========================================================

    content = "\n".join(descriptions)

    output_path.write_text(
        content,
        encoding="utf-8"
    )

    print("\n图表数据自然语言描述已生成：")
    print(output_path)

    return output_path


# ============================================================
# 10. 主程序
# ============================================================

def main():

    # 设置绘图风格
    setup_style()

    # 读取数据
    df = load_data()

    # 创建输出文件夹
    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    print("\n开始生成整体分析图表")
    print("=" * 55)

    # 图表一：曝光量与观看量
    plot_exposure_views(df)

    # 图表二：观看量集中程度
    plot_view_lorenz(df)
    plot_exposure_lorenz(df)
    # 图表三：封面点击率分布
    plot_ctr_distribution(df)

    # 图表四：CES 与观看量
    plot_ces_views(df)

    # 图表五：涨粉转化
    plot_follower_conversion(df)

    print("\n" + "=" * 55)
    print("五张整体分析图表全部生成完成！")
    print(f"保存位置：{OUTPUT_DIR}")
    print("=" * 55)
    save_chart_descriptions(df)


if __name__ == "__main__":
    main()
