# 严毓焕 · 数字人文作品集

> **古文字数据工程与评测** —— 把甲骨文、金文、简牍、小篆的字形，连同释文、音韵、训诂，做成可训练、可评测、可交付的语料与评测集。

[GitHub](https://github.com/Ivan666jjj) ｜ [一个字的一生](https://han-dh.github.io/yigezi/) ｜ [圆明园数字复原](https://ivan666jjj.github.io/yuanmingyuan-restoration/) ｜ [一页纸作品集 PDF](profile.pdf) ｜ [个人简介](profile.md)

## 三项证据

- **语料与评测**：10,249 小篆 · 1,425 甲骨文 · 9,815 条《说文》 · 93,644 汉简字形；《说文》字形表义性 Benchmark 四任务（MIT + CC BY 4.0）
- **旗舰应用**：一个字的一生（152★ / 29 fork）；圆明园数字复原 108 景体系 99/108（含 8 处补充景共 107 景，余 9 景待修复，146★ / 8 fork）
- **论文级方法**：面向简牍残字的候选检索（按简切分 / 排除同简 / 超参冻结）；DH2027 投稿短论文 1 篇 + 海报 3 张

> 组织说明：`yigezi`、`jiandu-han`、`shijing-guyin`、`mingqing-women-authors` 已迁至 [han-dh](https://github.com/han-dh) 组织，站点由 `han-dh.github.io` 提供；本站保留为个人作品集门户。

## 按读者进入

- **For AI / 模型团队** → [语料与评测](#语料与评测)：字形四维对齐数据、Benchmark、leaderboard
- **For 研究者** → [面向简牍残字的候选检索](https://github.com/han-dh/jiandu-glyph-retrieval)：评估协议、论文与复现
- **For 合作 / 媒体** → [profile.md](profile.md) 与 [一页纸作品集 PDF](profile.pdf)：个人简介、技术栈、可合作事项

## 语料与评测

| 项目 | 说明 | 数据规模 |
|---|---|---|
| [一个字的一生](https://han-dh.github.io/yigezi/) | 甲骨文 / 小篆 / 繁体 / 简体 + 形音义族 | 10,249 小篆 / 1,425 甲骨 / 9,815 说文 |
| [秦汉简牍字形检索 · 汉简卷](https://han-dh.github.io/jiandu-han/) | DeepJiandu 汉简字形检索 | 93,644 件字形 / 2,241 字 / 7,398 简 |
| [字形表义性 Benchmark](https://github.com/han-dh/shuowen-glyph-benchmark) | 造字 / 释字 / 可学性 / 结构四任务 | 104 概念 / 468 部首 / 100 释字 |
| [面向简牍残字的候选检索](https://github.com/han-dh/jiandu-glyph-retrieval) | 残字候选初筛 + 三条评估协议 | 汉简 7,416 图 / 99,852 标注 |

## 旗舰应用

| 项目 | 说明 | 状态 |
|---|---|---|
| [一个字的一生](https://han-dh.github.io/yigezi/) | 汉字的形 · 音 · 义 · 族 | 152★ / 29 fork |
| [圆明园数字复原计划](https://ivan666jjj.github.io/yuanmingyuan-restoration/) | AI 考据复原 + 公有领域图像 + 3D | 108 景 99/108（合计 107/116 已复原）；146★ / 8 fork |
| [诗经古音](https://han-dh.github.io/shijing-guyin/) | 《广韵》音系、拟音与朗读 | 322 篇 + 唐宋诗 |
| [明清女性著作数据库](https://han-dh.github.io/mingqing-women-authors/) | 作者—家族—地理可视化 | 4,663 作者 / 4,271 部著作 |

<details>
<summary><strong>工具箱与实验（展开）</strong></summary>

- [古籍 OCR 工具集](https://github.com/Ivan666jjj/guji-tools) · [古典中文 AI Skills](https://github.com/han-dh/classical-chinese-skills)
- [字鉴](https://github.com/Ivan666jjj/zijian) · [小篆输入法](https://github.com/Ivan666jjj/xiaozhuan-ime) · [字源镜](https://github.com/Ivan666jjj/ziyuanjing)
- [篆书 / 甲骨文创作玩具](https://ivan666jjj.github.io/zhuanshu-tools/) · [古文字表情包](https://ivan666jjj.github.io/zhuanshu-tools/%E5%8F%A4%E6%96%87%E5%AD%97%E8%A1%A8%E6%83%85%E5%8C%85.html)
- [小焕的创意游乐场](https://ivan666jjj.github.io/xiaohuan-playground/) · [开放 AI 电影计划](https://ivan666jjj.github.io/open-ai-film/)

</details>

## 设计

- 纸色 / 墨色 / 朱砂，与各子站共用同一套材质语言。
- 大字号标题、留白与单层信息结构；桌面与 390px 手机适配。
- 无外部字体、无框架，纯静态 HTML/CSS/JS。

## 本地运行

```bash
python3 -m http.server 8000
# http://127.0.0.1:8000/
```

## 数据与许可

- 门户代码：MIT。
- 各项目截图：来自本人项目，仅作项目展示；各子站的数据与许可以其自身说明为准。
- 只公开可再分发数据：汉简卷只含 DeepJiandu（CC BY 4.0）；课程内部字形谱与悬泉框选材料不在公开范围。
