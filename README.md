# 汉字 · 数字人文

> 汉字与数字人文项目索引：从简牍字形、字源演变、篆书创作，到古音、文献地图与园林复原。

**在线访问**：<https://ivan666jjj.github.io/digital-humanities/>

[![汉字 · 数字人文](og.jpg)](https://ivan666jjj.github.io/digital-humanities/)

## 这是什么

这是一个**门户**，不是又一个单点工具。它把 12 个独立项目收进同一张知识地图：每个项目保留自己的仓库、数据与许可，门户只负责指路和统一视觉。

做它的原因很简单：这些项目分散在不同的 GitHub Pages 和仓库里，单独看是工具，放在一起才看得出“汉字在数字环境里可以怎么被研究、被观看、被重新使用”。

## 12 个项目

| 方向 | 项目 | 说明 |
|---|---|---|
| 字形 | [秦汉简牍字形检索 · 汉简卷](https://ivan666jjj.github.io/jiandu-han/) | 93,644 件 DeepJiandu 汉简字形，逐条回到原简 |
| 字形 | [一个字的一生](https://ivan666jjj.github.io/yigezi/) | 甲骨文 / 小篆 / 繁体 / 简体四维对照 |
| 创作 | [篆书 / 甲骨文创作玩具](https://ivan666jjj.github.io/zhuanshu-tools/) | 篆书卡片、抽象画与古文字表情包 |
| 创作 | [古文字表情包](https://ivan666jjj.github.io/zhuanshu-tools/%E5%8F%A4%E6%96%87%E5%AD%97%E8%A1%A8%E6%83%85%E5%8C%85.html) | 用甲骨文和小篆拼表情包 |
| 工具 | [字鉴](https://github.com/Ivan666jjj/zijian) | 甲骨 / 金文 / 简帛 / 小篆 / 隶书 / 楷书速查 |
| 工具 | [小篆输入法](https://github.com/Ivan666jjj/xiaozhuan-ime) | 拼音输入，候选窗显示小篆，覆盖 10,135 字 |
| 工具 | [字源镜](https://github.com/Ivan666jjj/ziyuanjing) | 输入一字，看历代字形 |
| 声音 | [诗经古音](https://ivan666jjj.github.io/shijing-guyin/) | 诗经 / 楚辞 / 唐宋诗的古音朗读与拟音 |
| 文献 | [明清女性著作数据库](https://ivan666jjj.github.io/mingqing-women-authors/) | 4,663 位作者、4,271 部著作的关系可视化 |
| 空间 | [圆明园数字复原计划](https://ivan666jjj.github.io/yuanmingyuan-restoration/) | 77 景全部复原完成（2026），带三维模型与三园穿越沙盘 |
| 实验 | [小焕的创意游乐场](https://ivan666jjj.github.io/xiaohuan-playground/) | 光、汉字与小物件的实验展厅 |
| 影像 | [开放 AI 电影计划](https://ivan666jjj.github.io/open-ai-film/) | 开源协作的 AI 电影：剧本 / 分镜 / 静帧 / 声音公开，全球认领镜头 |

更多：古籍 OCR 工具集、字形表义性 Benchmark、古典中文 AI Skills。

## 设计

- 纸色 / 墨色 / 朱砂，与各子站共用同一套材质语言。
- 大字号标题、留白与单层信息结构，参考 Apple 产品页的节奏。
- 深色 featured 区与冷色光晕，参考 Qwen 官网的卡片气质。
- 无外部字体、无框架，纯静态 HTML/CSS/JS；桌面与 390px 手机适配。

## 本地运行

```bash
python3 -m http.server 8000
# http://127.0.0.1:8000/
```

## 数据与许可

- 门户代码：MIT。
- 各项目截图：来自本人项目，仅作项目展示；各子站的数据与许可以其自身说明为准。
- 汉简卷只公开 DeepJiandu 的 CC BY 4.0 汉简数据；课程内部字形谱与悬泉框选材料不在公开范围。
