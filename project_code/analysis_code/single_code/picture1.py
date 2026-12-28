import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import seaborn as sns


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

def get_flow_and_exchange(name,source_path):
    excel_path = source_path                                                                    # Excel路径
    chart1_path = rf"D:\projects\langgraphtrain\XHS\analysis\{name}1_阅读流量来源分析.png"          # 阅读流量来源分析图文件路径
    chart2_path = rf"D:\projects\langgraphtrain\XHS\analysis\{name}2_流量转化质量分析.png"          # 流量转化质量分析图文件路径

    df = pd.read_excel(         # 读取 Excel
        excel_path,             # Excel路径
        header=0,               # Excel第一行作为表头
        sheet_name=0            # Excel第一页
    )

    sns.set_theme(style="ticks", context="paper")   # 设置 Seaborn 绘图主题，ticks，带刻度线；paper，适合论文、期刊小图的尺寸风格
    font_name = "Microsoft YaHei"                   # 选择字体
    cn_font = fm.FontProperties(family=font_name)   # 构造 matplotlib 字体对象，后续中文文本使用这个对象
    plt.rcParams.update({                           # Nature 期刊风格全局绘图参数
        "font.family": "Arial",                     # 默认字体族
        "font.sans-serif": ["Arial"],               # 无衬线字体用Arial
        "font.size": 8,                             # 基础字号
        "axes.titlesize": 9,                        # 子图标题字号
        "axes.labelsize": 8,                        # 坐标轴标签字号
        "xtick.labelsize": 7,                       # x轴刻度文字字号
        "ytick.labelsize": 7,                       # y轴刻度文字字号
        "legend.fontsize": 7,                       # 图例字号
        "axes.linewidth": 0.7,                      # 坐标轴边框线宽
        "xtick.major.width": 0.7,                   # x主刻度线宽
        "ytick.major.width": 0.7,                   # y主刻度线宽
        "xtick.major.size": 3,                      # x主刻度长度
        "ytick.major.size": 3,                      # y主刻度长度
        "axes.unicode_minus": False,                # 解决负号显示方框问题
        "figure.facecolor": "white",                # 画布底色白色
        "savefig.facecolor": "white"                # 保存图片底色白色
    })
    COLORS = {                                      # 色盲友好配色
        "blue": "#0072B2",
        "orange": "#E69F00",
        "sky": "#56B4E9",
        "green": "#009E73",
        "purple": "#CC79A7",
        "gray": "#999999",
        "mean": "#D55E00"
    }

    numeric_columns = ["曝光量","阅读量","点击率","互动率", "阅读占比","平均阅读时长"]            # 数值字段

    for col in numeric_columns:                                                           # 缺失值统一按数值 0 处理
        df[col] = pd.to_numeric(
            df[col]
            .astype(str)
            .str.replace(",", "", regex=False)
            .str.replace("%", "", regex=False)
            .replace(["缺失", "", "nan", "None"], np.nan),
            errors="coerce"
        ).fillna(0).clip(lower=0)

    # y轴位置：流量来源的顺序，用于横向柱状图y坐标
    source_order = ['首页推荐', '个人主页', '搜索', '关注页面', '其他来源']
    y = np.arange(5)

    # =====================================================
    #第一张图：流量来源与获取分析
    # a. 阅读流量来源环形图
    # b. 曝光量与阅读量分组柱状图
    # =====================================================
    fig, axes = plt.subplots(
        1, 2,                               # 一行两列子图画布
        figsize=(7.2, 3.7),                             # 画布尺寸
        gridspec_kw={"width_ratios": [0.95, 1.55] }     # 设置两列宽度比例
    )
    ax1, ax2 = axes             # ax1对应环形图；ax2对应分组横向柱状图
    fig.subplots_adjust(        # 手动调整子图边距、子图之间间距
        left=0.09,
        right=0.98,
        top=0.82,
        bottom=0.24,
        wspace=0.38
    )

    fig.suptitle(                      # 整张图总标题
        f"{name} 阅读流量来源分析",
        fontsize=11,
        fontweight="bold",
        y=0.98,
        fontproperties=cn_font
    )

    # a：阅读流量来源环形图

    share_values = df["阅读占比"].values
    share_total = share_values.sum()
    pie_labels = source_order.copy()
    pie_values = share_values.copy()
    pie_colors = [
        COLORS["blue"],
        COLORS["orange"],
        COLORS["sky"],
        COLORS["purple"],
        COLORS["green"]
    ]

    wedges, _ = ax1.pie(                      # 生成环
        pie_values,
        startangle=90,                        # 起始角度90度（正上方开始）
        counterclock=False,                   # 顺时针排布
        colors=pie_colors[:len(pie_values)],  # 颜色选取
        radius=0.85,                          # 饼图外半径
        wedgeprops={
            "width": 0.30,                    # 环形宽度（小于radius就是环形图）
            "edgecolor": "white",
            "linewidth": 0.8
        }
    )

    homepage_share = df.loc[df["流量来源"]=="首页推荐","阅读占比"].sum()  # 获取首页推荐阅读占比
    ax1.text(                                    # 环中心文字
        0,
        0.07,
        "首页推荐占比",
        ha="center",
        va="center",
        fontsize=7,
        fontproperties=cn_font,
        fontweight = "bold"
    )
    ax1.text(                                     # 环中数据文字
        0,
        -0.15,
        f"{homepage_share:.1f}%",
        ha="center",
        va="center",
        fontsize=9,
        fontweight="bold"
    )

    legend_labels = [                                  # 图例文本列表
        f"{label}  {value:.1f}%" for label, value in zip(pie_labels, pie_values)
    ]

    ax1.legend(                                        # 添加图例
        wedges,                                        # 图例标记：一一对应饼图的各个扇形块
        legend_labels,                                 # 图例上显示的文字标签
        title="流量来源",                               # 图例的标题文字
        loc="upper center",                           # 图例自身的参考锚点位置：图例的上部中心
        bbox_to_anchor=(0.5, 0.13),                  # 把图例放在坐标系的(0.5,-0.04)；0.5水平居中，负数代表放到饼图下方
        ncol=2,                                      # 图例分成2列排布
        frameon=False,                               # 关闭图例外围边框，不要方框
        handlelength=0.8,                            # 图例里色块标记的长度
        handletextpad=0.4,                           # 色块标记 和 后面文字之间的间距
        columnspacing=0.9,                          # 多列情况下，列与列之间的距离
        labelspacing=0.6,                           # 同一列里，上下两行图例条目之间的距离
        prop=fm.FontProperties(
            family=font_name,
            size=7
        ),  # 图例文字使用中文字体
        title_fontproperties=fm.FontProperties(
            family=font_name,
            size=8
        )                # 图例标题使用的字体（同样中文字体，防止乱码）
    )

    ax1.set_title(                                  # 环图标题
        "阅读流量来源分布",                            # 标题显示文本
        pad=12,                                      # 标题距离绘图区域顶部的间距（像素级，数值越大离图越远）
        fontweight="bold",                          # 字体加粗
        fontproperties=cn_font                      # 使用预定义的中文字体，避免中文乱码
    )

    ax1.text(                                      # 环图编号
        -0.08, 1.09,                               # 文字坐标（transform=ax1.transAxes代表相对子图坐标系）
        "a",                                       # 要写的文字内容
        transform=ax1.transAxes,                   # 坐标系模式：相对子图，原点(0,0)子图左下角，(1,1)子图右上角
        fontsize=10,                               # 文字字号
        fontweight="bold"                          # 文字加粗
    )

    # b：曝光量与阅读量分组柱状图

    bar_height = 0.32                              # 单根横向条形的高度

    bars1 = ax2.barh(                              # 画第一组横向条形：曝光量
        y - bar_height / 2,                        # 条形的y坐标：基准y往上偏移一半条高（往下放）
        df["曝光量"],                               # 条形长度对应的数值：曝光量
        height=bar_height,                         # 这根条本身的高度
        color=COLORS["blue"],                      # 填充颜色，蓝色
        label="曝光量"                               # 图例标签
    )

    bars2 = ax2.barh(                              # 画第二组横向条形：阅读量
        y + bar_height / 2,                        # 条形的y坐标：基准y往下偏移一半条高（往上放）
        df["阅读量"],                               # 条形长度对应的数值：阅读量
        height=bar_height,                          # 和上面保持一样条高
        color=COLORS["orange"],                     # 填充颜色，橙色
        label="阅读量"                              # 图例标签
    )

    # 添加数值标签
    for bars in [bars1, bars2]:                 # 循环遍历两组条形
        for bar in bars:                        # 遍历这一组里面每一根横向条形
            value = bar.get_width()             # 获取当前这根条形的长度
            ax2.annotate(                       # 在条形上添加文字标注
                f"{value:,.0f}",                # 格式化文本：数字加千分位分隔，保留0位小数（整数）
                xy=(                            # 标注的基准锚点坐标
                    value,                      # x坐标：条形的右端点（条的末尾）
                    bar.get_y() + bar.get_height() / 2   # y坐标：条形垂直方向中点
                ),
                xytext=(4, 0),                  # 文字相对xy点的偏移量：向右偏移4个点，上下不偏移
                textcoords="offset points",     # 上面xytext的单位是【点(points)】，不是坐标轴数值
                ha="left",                      # 文字水平对齐：文字左边缘对齐锚点
                va="center",                    # 文字垂直对齐：文字垂直居中
                fontsize=7                      # 标注文字字号7
            )

    ax2.set_yticks(y)                          # 设置y轴刻度的位置：刻度放在y数组对应的坐标上（0,1,2...）
    ax2.set_yticklabels(                       # 给刻度位置，配上显示的文字标签
        source_order,                          # 标签内容：就是之前保存的流量来源名称列表，顺序和原始表格一致
        fontproperties=fm.FontProperties(
            family=font_name,
            size=8
        ),                # 使用指定中文字体，防止中文乱码
    )
    ax2.invert_yaxis()                          # 反转y轴方向
    ax2.set_title(                              # 条形图的标题
        "各来源曝光量与阅读量",                    # 标题文字内容
        pad=9,                                  # 标题距离绘图区域上边缘的距离
        fontweight="bold",                      # 标题字体加粗
        fontproperties=cn_font                  # 使用预设中文字体，避免中文乱码
    )
    ax2.set_xlabel(                            # 设置x轴（横轴）标签
        "数量（次）",                            # x轴显示文字
        fontproperties=fm.FontProperties(
            family=font_name,
            size=8
        ),                # 中文字体
    )

    max_value = max(                           # 计算一个最大值，用来控制横轴范围
        df["曝光量"].max(),                     # 曝光量这一列的最大值
        df["阅读量"].max(),                     # 阅读量这一列的最大值
        1                                      # 兜底：防止所有数据都是0时max取0，后续乘1.18报错
    )
    ax2.set_xlim(0, max_value * 1.18)          # 设置x轴左右边界：从0开始，右端到最大值的1.18倍

    ax2.legend(                                  # 给条形子图添加图例
        frameon=False,                           # 关闭图例外围边框，不要方框
        loc="lower right",                       # 图例放在自身的右下角
        prop=fm.FontProperties(
            family=font_name,
            size=7
        ),  # 图例文字使用中文字体
    )

    ax2.text(                                    # 在条形子图上添加子图编号文字
        -0.08, 1.06,                             # 文字坐标（相对子图坐标系）
        "b",                                     # 显示的文字：编号b
        transform=ax2.transAxes,                 # 使用子图相对坐标系：(0,0)子图左下角，(1,1)子图右上角
        fontsize=10,                             # 字号10
        fontweight="bold"                        # 文字加粗
    )
    ax2.grid(False)                             # 关闭背景网格线
    ax2.spines["top"].set_visible(False)        # 隐藏顶部边框（上脊线）
    ax2.spines["right"].set_visible(False)      # 隐藏右侧边框（右脊线）
    ax2.tick_params(                            # 设置坐标轴刻度的样式
        direction="in",                         # 刻度线朝向：向外（朝绘图区域外面）
        length=2,                               # 刻度线长度 2pt
        width=0.7,                              # 刻度线粗细 0.7pt
        pad=3                                   # 刻度线 和 刻度数字之间的距离 3pt
    )

    save_figure(fig, chart1_path)                # 保存第一张图

    # =====================================================
    # 第二张图：流量转化与用户质量分析
    # a. 点击率
    # b. 互动率
    # c. 平均阅读时长
    # =====================================================

    total_impressions = df["曝光量"].sum()       # 总曝光量
    total_views = df["阅读量"].sum()             # 总阅读量
    total_interactions = df["互动量"].sum()      # 总互动量
    total_reading_time = (df["平均阅读时长"] * df["阅读量"]).sum()         # 总阅读时长
    overall_click_rate = total_views / total_impressions * 100          # 整体点击率
    overall_interaction_rate = total_interactions / total_views * 100   # 整体互动率
    overall_reading_time = total_reading_time / total_views             # 整体平均阅读时

    fig, axes = plt.subplots(                 # 创建画布
        3, 1,                     # 3行1列
        figsize=(7.2, 5.8)                    # 整张画布尺寸：宽7.2英寸，高5.8英寸
    )
    fig.subplots_adjust(           # 手动调整画布的边距、子图之间的间距
        left=0.19,                 # 画布左侧留白距离（占画布宽度比例，0~1）
        right=0.96,                # 画布右侧留白距离
        top=0.90,                  # 画布顶部留白距离
        bottom=0.09,               # 画布底部留白距离
        hspace=0.70                # 上下子图之间的垂直间距
    )
    fig.suptitle(                         # 设置整张图的总标题
        f"{name} 流量转化质量分析",       # 标题文本
        fontsize=11,                      # 标题字号
        fontweight="bold",                # 字体加粗
        y=0.98,                           # 标题纵向位置（画布坐标系，越大越靠上）
        fontproperties=cn_font            # 指定中文字体对象，防止中文乱码
    )
    chart_configs = [                          # 子图表配置列表,方便循环批量绘图
        {
            "column": "点击率",                # 对应DataFrame里的字段名
            "title": "各来源点击率",           # 该子图的标题
            "xlabel": "点击率（%）",           # X轴标签文字
            "unit": "%",                       # 数值单位，后续绘图标注用
            "color": COLORS["blue"],           # 柱子/线条颜色，从颜色字典取蓝色
            "panel": "a",                      # 子图标识（用于标注(a)(b)(c)）
            "mean_value": overall_click_rate,  # 全局均值：整体点击率，用于画参考线
            "mean_label": "整体点击率"         # 均值参考线的图例文字
        },
        {
            "column": "互动率",
            "title": "各来源互动率",
            "xlabel": "互动率（%）",
            "unit": "%",
            "color": COLORS["orange"],
            "panel": "b",
            "mean_value": overall_interaction_rate, # 全局整体互动率
            "mean_label": "整体互动率"
        },
        {
            "column": "平均阅读时长",
            "title": "各来源平均阅读时长",
            "xlabel": "平均阅读时长（秒）",
            "unit": "秒",
            "color": COLORS["green"],
            "panel": "c",
            "mean_value": overall_reading_time, # 全局整体平均阅读时长
            "mean_label": "整体平均阅读时长"
        }
    ]

    # 绘制三个横向柱状图及总体指标虚线

    for ax, config in zip(axes, chart_configs):
        column = config["column"]
        values = df[column].values
        bars = ax.barh(                    # 绘制横向柱状图
            y,
            values,
            height=0.48,
            color=config["color"],
            edgecolor="none"
        )

        for bar in bars:                  # 遍历每一根条形，给每个条形添加数值标签
            value = bar.get_width()       # 获取当前水平条形的宽度
            if config["unit"] == "%":     # 判断单位是不是百分比
                label = f"{value:.1f}%"   # 百分比格式：保留1位小数，带上%符号
            else:
                label = f"{value:.1f}"     # 非百分比（秒等）：只保留1位小数，不带单位
            ax.annotate(                   # 在图上数值标签
                label,                     # 要显示的标签文本
                xy=(                       # 标注锚点坐标：标签附着点
                    value,                 # x坐标：条形末端x值
                    bar.get_y() + bar.get_height() / 2        # y坐标：条形垂直中点
                ),
                xytext=(4, 0),               # 文字相对于锚点的偏移量：向右偏移4个点，上下不偏移
                textcoords="offset points",  # 偏移单位：以点（points）为基准，不是坐标轴比例
                ha="left",                   # 文字水平对齐：左对齐（文字左边贴着xytext位置）
                va="center",                 # 文字垂直对齐：居中对齐
                fontsize=7                   # 标签字号大小
            )


        mean_value = config["mean_value"]
        ax.axvline(                 # 绘制整篇笔记总体指标虚线
            x=mean_value,           # 参考线在X轴上的位置，也就是均值数值
            color=COLORS["mean"],   # 参考线颜色，从颜色字典取均值线专用色
            linestyle="--",         # 线型：虚线
            linewidth=1.2,          # 线条粗细
            label=f"{config['mean_label']}：{mean_value:.1f}{config['unit']}",  # 图例文字，拼接均值+单位
            zorder=3                # 图层优先级，数值越大画在越上层，避免被条形挡住
        )

        ax.set_yticks(y)            # 设置Y轴刻度位置，y是预先准备好的刻度位置数组
        ax.set_yticklabels(         # 设置Y轴刻度文字标签
            source_order,
            fontproperties=cn_font  # 指定中文字体，防止中文乱码
        )
        ax.invert_yaxis()           # 翻转Y轴

        max_value = max(values.max(),mean_value)    # 取指标最大值：数据里的最大值 和 均值 两者中更大的那个
        ax.set_xlim(                               # 设置X轴范围，起点固定0；终点为最大值的1.25倍，留出空白放数值标签
            0,
            max_value * 1.25 if max_value > 0 else 1  # 兜底：max_value<=0时x上限设为1，避免报错
        )

        ax.set_title(               # 设置子图标题
            config["title"],        # 标题文本，取自配置字典
            loc="left",             # 标题靠左对齐
            fontsize=9,             # 标题字号
            fontweight="bold",      # 加粗
            pad=7,                  # 标题距离子图顶部的间距
            fontproperties=cn_font  # 中文字体
        )

        ax.set_xlabel(               # 设置X轴标签
            config["xlabel"],
            fontproperties=fm.FontProperties(
            family=font_name,
            size=8
        ),
            labelpad=4               # X轴标签和刻度之间的距离
        )

        ax.legend(                   # 显示图例（就是均值虚线的说明）
            loc="lower right",       # 图例放在子图右下角
            frameon=False,           # 关闭图例边框
            prop=fm.FontProperties(
                family=font_name,
                size=7
            ),          # 图例文字使用中文字体
            handlelength=1.5,         # 图例里线条标记的长度
            handletextpad=0.4,
        )
        ax.grid(False)               # 关闭网格线

        ax.text(                     # 子图编号 a / b / c
            -0.17, 1.08,
            config["panel"],
            transform=ax.transAxes,
            fontsize=10,
            fontweight="bold"
        )

        # 隐藏多余边框
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["bottom"].set_linewidth(0.7)

        ax.tick_params(        # 刻度线设置
            axis="both",
            direction="in",
            length=2,
            width=0.7,
            pad=3
        )

    save_figure(fig, chart2_path)   # 保存第二张图

    print("\n全部图表生成完成！")    # 输出结果
    print(f"1. {chart1_path}")
    print(f"2. {chart2_path}")
