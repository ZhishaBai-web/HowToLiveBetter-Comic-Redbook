# 项目简介

**《高性价比人生指南》漫画改编与小红书用户兴趣分析**

本项目将《高性价比人生指南》改编成漫画，并以在小红书发布的 **43 篇笔记**为样本，观察不同选题的传播、互动和涨粉表现，以及触达用户的兴趣特征。仓库收录漫画成品、分析报告、数据明细、图表和配套 Python 脚本。

分析分为三个层次：使用 43 篇笔记的累计数据观察整体表现；使用其中 37 篇笔记的详细数据，对医疗健康、钱与精力、婚恋生育等主题做组合分析，并查看单篇笔记的表现。

# 主要发现

- **曝光与观看高度相关，但高曝光不一定带来更多关注。** 在本项目样本中，曝光量与观看量的相关系数为 `r = 0.958`，首页推荐是主要阅读来源。观看、收藏与涨粉的表现并不总是同步。
- **不同内容吸引的互动不同。** 风险、变故和决策类选题的点击率相对较高；提供具体应对方法或便于查阅的信息，点赞或收藏表现相对较好。
- **触达用户以女性和 25–44 岁人群为主。** 在样本中，用户较多分布于新一线、二线和三线城市，常见兴趣标签包括生活记录、影视、娱乐、美食和情感。

这些结果来自单一内容系列的描述性分析。各笔记的发布时间、观察时长和加热条件不完全一致，因此结果不能用于推断因果，也不宜直接推广到整个小红书平台。

# 快速入口

| 想看什么 | 入口 |
| --- | --- |
| 阅读漫画 | [漫画版 Markdown](<Comic_adaptation/《高性价比人生指南》漫画版.md>) · [漫画版 PDF](<Comic_adaptation/《高性价比人生指南》漫画版.pdf>) |
| 阅读分析报告 | [报告 Markdown](<redbook_analysis/基于《人生指南》对小红书用户兴趣的分析.md>) · [报告 PDF](<redbook_analysis/基于《人生指南》对小红书用户兴趣的分析.pdf>) |
| 查看兴趣图谱 | [兴趣三维图谱 HTML](<redbook_analysis/analysis_data/combination/笔记-兴趣三维图谱.html>)（下载后用浏览器打开） |
| 查阅数据与图表 | [分析数据](redbook_analysis/analysis_data/) · [分析图表](redbook_analysis/image_attachments/) |
| 查看 Python 脚本 | [分析与绘图代码](project_code/analysis_code/) · [漫画处理代码](project_code/comic_code/) |

# 目录结构

```text
.
├── .gitattributes
├── LICENSE
├── LICENSE-CODE
├── README.md
├── Comic_adaptation/
│   ├── Comic_images/
│   ├── 《高性价比人生指南》原版（2026-10-07）.pdf
│   ├── 《高性价比人生指南》漫画版.md
│   └── 《高性价比人生指南》漫画版.pdf
├── redbook_analysis/
│   ├── analysis_data/
│   ├── image_attachments/
│   ├── 基于《人生指南》对小红书用户兴趣的分析.md
│   └── 基于《人生指南》对小红书用户兴趣的分析.pdf
├── SDD/
│   ├── spec.md
│   ├── plan.md
│   ├── tasks.md
│   └── …（其他规格与过程文档）
└── project_code/
    ├── analysis_code/
    └── comic_code/
```

# 代码说明

| 模块 | 用途 |
| --- | --- |
| [`analysis_code/entirety_coed/`](project_code/analysis_code/entirety_coed/) | 整体分析与图表生成，可从 `overall_analysis.py` 查看处理流程。 |
| [`analysis_code/combinatory_code/`](project_code/analysis_code/combinatory_code/) | 按主题组合整理数据、生成图表，并开展组间对比。 |
| [`analysis_code/single_code/`](project_code/analysis_code/single_code/) | 处理单篇笔记数据，生成图表和分析描述。 |
| [`comic_code/`](project_code/comic_code/) | 漫画图片处理相关脚本。 |

仓库中的脚本按任务分开组织，目前没有统一的安装或一键运行入口。运行前请先查看对应脚本需要的依赖、输入表格和输出路径。部分脚本会调用模型 API；如需运行，请使用自己的凭据，并通过环境变量等方式配置，不要将有效密钥写入代码或提交到仓库。

# 来源与授权

- **分析报告与漫画改编：** 本项目有权授权的原创内容采用 [CC BY 4.0](LICENSE)，包括分析报告正文、漫画改编文字和原创漫画分镜（含 Markdown、PDF 和 `Comic_images/` 中的对应内容）。转载或改编时，请署名 **ZhishaBai-web**、链接本仓库及 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，并注明是否作过修改。
- **原作：** 漫画改编自刘宇航的[《高性价比人生指南》](https://github.com/eternity4719/HowToLiveBetter)，将原作内容改编为漫画分镜。原作作者在[上游许可说明](https://github.com/eternity4719/HowToLiveBetter#许可)中采用 CC BY 4.0 发布其正文。原版 PDF 和漫画中引用或改编的原作内容仍遵循上游许可；复用时请同时保留原作署名。
- **代码：** `project_code/` 下本项目有权授权的 Python 源代码采用 [MIT](LICENSE-CODE)。目录内的 Excel 数据及第三方内容不随代码一起适用 MIT。
- **其他材料：** 分析以本项目在小红书发布的笔记及其表现数据为样本。独立数据文件、第三方素材及其他未明确列入上述范围的文件，不由本声明另行授权。
