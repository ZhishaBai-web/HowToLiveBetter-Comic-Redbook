import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm


def save_figure(fig, save_path):           # PNG 图片保存函数
    fig.savefig(
        save_path,
        dpi=600,                          # 分辨率600dpi
        bbox_inches="tight",              # 自动裁掉多余白边
        facecolor="white",                # 背景白色
        format="png"
    )
    plt.close(fig)                        # 关闭画布
    print(f"图片保存成功：{save_path}")

def add_panel_label(ax, label):    # 5. 子图编号
    ax.text(
        -0.14,
        1.04,
        label,
        transform=ax.transAxes,
        fontsize=10,
        fontweight="bold",
        fontfamily="Arial",
        ha="left",
        va="bottom",
        clip_on=False
    )

def get_user_picture(name,user_path):
    excel_path = user_path
    save_path = rf"D:\projects\langgraphtrain\XHS\analysis\{name}3_用户画像分析.png"

    df = pd.read_excel(         # 读取 Excel
        excel_path,             # Excel路径
        engine="openpyxl",
        header=0,               # Excel第一行作为表头
        sheet_name=0            # Excel第一页
    )
    df["用户占比"] = pd.to_numeric(  df["用户占比"],errors="coerce").fillna(0)   # 缺失值归零

    cn_font = fm.FontProperties(family="Microsoft YaHei")
    cn_font_small = fm.FontProperties(
        family="Microsoft YaHei",
        size=7
    )
    COLORS = {                                   # Wong 色盲友好配色
        "gender_blue": "#0072B2",
        "gender_orange": "#E69F00",
        "age": "#CC79A7",
        "city": "#56B4E9",
        "interest": "#009E73"
    }
    plt.rcParams.update({
        "font.family": "Arial",                          # 字体
        "font.sans-serif": ["Arial", "Microsoft YaHei"],
        "font.size": 6.5,
        "axes.titlesize": 7,                              # 标题
        "axes.titleweight": "bold",
        "axes.labelsize": 6.5,                            # 坐标轴
        "axes.linewidth": 0.6,
        "axes.edgecolor": "#333333",
        "xtick.labelsize": 6,                             # 刻度
        "ytick.labelsize": 6,
        "xtick.color": "#333333",
        "ytick.color": "#333333",
        "xtick.major.width": 0.55,
        "ytick.major.width": 0.55,
        "text.color": "#222222",                          # 文字颜色
        "axes.labelcolor": "#222222",
        "figure.facecolor": "white",                      # 背景
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "axes.unicode_minus": False                        # 负号
    })


    fig, axes = plt.subplots(           # 创建画布
        2,
        2,
        figsize=(7.2, 5.8)
    )

    fig.subplots_adjust(              # 设留白
        left=0.18,
        right=0.97,
        top=0.86,                     # 下调子图区域，为总标题留出空间
        bottom=0.12,
        wspace=0.42,
        hspace=0.55
    )
    fig.suptitle(                     # 整张图总标题
        f"{name} 用户画像分析",
        fontsize=11,
        fontweight="bold",
        fontproperties=cn_font,
        color="#222222",
        x=0.55,
        y=0.96,
        ha="center"
    )

    # 性别分布：环形图
    ax = axes[0, 0]
    gender = df[df["统计项目"] == "性别分布"].copy()

    ax.text(
        -0.39, 1.04,
        "a",
        transform=ax.transAxes,
        fontsize=10,
        fontweight="bold",
        ha="left",
        va="bottom",
        clip_on=False
    )

    ax.set_title(
        "性别分布",
        loc="left",
        x=-0.2,
        pad=7.2,
        fontsize=9,             # 标题字号
        fontproperties=cn_font
    )
    gender_colors = [
        COLORS["gender_blue"],
        COLORS["gender_orange"]
    ]
    wedges, _ = ax.pie(
        gender["用户占比"],
        startangle=90,
        counterclock=False,
        colors=gender_colors[:len(gender)],
        wedgeprops={
            "width": 0.32,
            "edgecolor": "white",
            "linewidth": 0.8
        }
    )
    top_gender = gender.loc[gender["用户占比"].idxmax()]    # 占比最高的类别
    ax.text(    # 环形图中心
        0,
        0,
        f"{top_gender['统计类别']}: {top_gender['用户占比']:.0f}%",
        ha="center",
        va="center",
        fontsize=8,
        fontweight="bold",
        fontproperties=cn_font
    )
    ax.legend(       # 图例
        wedges,
        [
            f"{row['统计类别']}  {row['用户占比']:.0f}%"
            for _, row in gender.iterrows()
        ],
        loc="lower center",
        bbox_to_anchor=(0.5, -0.10),
        ncol=2,
        frameon=False,
        prop=cn_font_small,
        handlelength=0.9,
        handletextpad=0.4,
        columnspacing=1.0,
        labelspacing=0.4
    )

    def draw_bar(ax, project, title, color, sort=False):  # 横向柱状图绘制函数
        data = df[df["统计项目"] == project].copy()
        if sort:  # 按占比升序排列
            data = data.sort_values(
                "用户占比",
                ascending=True
            )

        panel_labels = {
            "年龄分布": "b",
            "城市分布": "c",
            "兴趣分布": "d"
        }
        add_panel_label(ax, panel_labels[project])
        ax.set_title(
            title,
            loc="left",
            pad=7.2,
            fontsize=9,
            fontproperties=cn_font
        )

        if data.empty:
            ax.text(
                0.5, 0.5,
                "无有效数据",
                transform=ax.transAxes,
                ha="center",
                va="center",
                fontproperties=cn_font
            )
            return
        # 绘制柱状图
        bars = ax.barh(
            data["统计类别"].astype(str),
            data["用户占比"],
            height=0.55,
            color=color,
            edgecolor="none",
            zorder=3
        )

        # 数值标签
        for bar in bars:
            value = bar.get_width()
            ax.annotate(
                f"{value:.0f}%",
                xy=(
                    value,
                    bar.get_y() + bar.get_height() / 2
                ),
                xytext=(3, 0),
                textcoords="offset points",
                ha="left",
                va="center",
                fontsize=6,
                fontfamily="Arial"
            )
        # X 轴范围
        max_value = data["用户占比"].max()
        ax.set_xlim(
            0,
            max_value * 1.22 if max_value > 0 else 1
        )

        ax.set_xlabel(  # X 轴标签
            "用户占比（%）",
            labelpad=3,
            fontproperties=cn_font,
            fontsize=7
        )

        # Y 轴中文字体
        for label in ax.get_yticklabels():
            label.set_fontproperties(cn_font_small)
            label.set_fontsize(7)
        # 刻度样式
        ax.tick_params(
            axis="both",
            which="major",
            direction="in",
            length=2,
            width=0.7,
            pad=3
        )

        ax.spines["top"].set_visible(False)  # 隐藏上、右边框
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_linewidth(0.6)
        ax.spines["bottom"].set_linewidth(0.6)
        ax.spines["left"].set_color("#333333")
        ax.spines["bottom"].set_color("#333333")

        ax.grid(False)  # 不显示网格线

    draw_bar(axes[0, 1],"年龄分布","年龄分布",COLORS["age"])
    draw_bar(axes[1, 0],"城市分布","城市分布",COLORS["city"],sort=True)
    draw_bar(axes[1, 1],"兴趣分布","兴趣分布", COLORS["interest"],sort=True)

    save_figure(fig, save_path)

