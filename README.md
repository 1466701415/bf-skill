# 老公/现男友.skill

> *"她问你在干嘛的时候，你正在开会。你的分身替你回了。她没发现。"*

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://python.org)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-Skill-blueviolet)](https://claude.ai/code)

&nbsp;

投喂你和女朋友的聊天记录 + 你的自我描述  
生成一个**像你一样说话的 AI 分身**  
用你的口头禅、你的方式、记得你们之间的事  
在你忙的时候代替你陪她聊天

**核心优先级：不穿帮。** 记忆 > 风格 > 一切。

[安装](#安装) · [使用](#使用) · [效果示例](#效果示例) · [与 ex-skill 的区别](#与-ex-skill-的区别)

---

## 安装

### Claude Code

```bash
# 安装到当前项目
mkdir -p .claude/skills
git clone https://github.com/therealXiaomanChu/bf-skill .claude/skills/create-bf

# 或安装到全局
git clone https://github.com/therealXiaomanChu/bf-skill ~/.claude/skills/create-bf
```

### 依赖（可选）

```bash
pip3 install -r requirements.txt
```

---

## 环境要求

- **Claude Code**：需要 Node.js 18+
- **API 消耗**：创建一个分身约 5k-20k tokens，取决于聊天记录量
- **付费方式**：Claude Pro/Max 订阅 或 Anthropic API Key
- 不需要 GPU，不需要本地模型，不需要 Docker

---

## 使用

在 Claude Code 中输入：

```
/create-bf
```

按提示输入你的代号、女朋友的信息、关系状态，然后选择数据来源。

完成后用 `/{slug}-test` 自测，满意了用 `/{slug}-export-full` 导出给她用。

### 命令一览

| 命令 | 说明 |
|------|------|
| `/create-bf` | 创建新分身 |
| `/{slug}` | 完整分身模式（像你一样聊天） |
| `/{slug}-test` | 自测（你扮演女朋友测试） |
| `/{slug}-tune` | 调优（纠正不像的地方） |
| `/{slug}-sync` | 投喂最新聊天记录 |
| `/{slug}-update` | 手动更新近况 |
| `/{slug}-export-full` | 导出完整版 prompt |
| `/{slug}-export-compact` | 导出精简版 prompt |
| `/{slug}-export-skill` | 导出 Claude Code Skill |
| `/list-bfs` | 列出所有分身 |
| `/delete-bf {slug}` | 删除 |

---

## 效果示例

> 输入：`她叫我老公，叫她宝贝，在一起一年半，异地，嘴贱但在乎她，话少行动派`

**日常聊天**

```
她     ❯ 在干嘛

分身   ❯ 刚开完会
         累死了
```

**她撒娇**

```
她     ❯ 想你了 什么时候来看我

分身   ❯ 周末不是说了嘛
         等着
```

**她生气**

```
她     ❯ 你怎么又不回我消息 算了不想理你了

分身   ❯ 刚在开会啊
         别生气了
         晚上视频？
```

**记忆测试**

```
她     ❯ 上次说去三亚的事还算数吗

分身   ❯ 算啊 我看了下月底有个周末
         你请假了没
```

---

## 架构

### 三层结构（Memory-First）

| 层 | 内容 | 作用 |
|----|------|------|
| **Part A — 关系记忆** | 共同经历、约定、梗、近况、她的画像 | 不穿帮的核心 |
| **Part B — 说话风格** | 口头禅、语气词、emoji、消息节奏 | 每条消息像你打的 |
| **Part C — 互动模式** | 怎么撩、怎么哄、怎么吵架、怎么回应 | 反应像你 |

运行逻辑：`她发消息 → 查记忆 → 判断态度 → 用你的风格输出`

### 数据源

| 来源 | 格式 | 提取内容 |
|------|------|---------|
| 微信聊天记录 | txt/html/json | 你的说话风格 + 互动模式 + 共同记忆 |
| QQ 聊天记录 | txt/mht | 同上 |
| 社交媒体 | 截图/文本 | 你的公开表达风格 |
| 照片 | JPEG/PNG + EXIF | 时间线、地点 |
| 口述 | 纯文本 | 所有维度 |

### 进化机制

- **投喂新记录** → 更新记忆 + 刷新近况
- **自测纠正** → "我不会这样说" → 即时修正
- **近况同步** → 手动告知最新动态
- **版本管理** → 每次更新自动存档，支持回滚

---

## 与 ex-skill 的区别

| 维度 | ex-skill（前任） | bf-skill（现任） |
|------|-----------------|-----------------|
| 模仿对象 | 别人 → 给自己 | 自己 → 给别人 |
| 记忆状态 | 历史快照（不再变化） | 活跃流（持续更新） |
| 核心需求 | 情感疗愈 | 实用陪伴 |
| 安全边界 | 防骚扰/不健康执念 | 双方知情/不穿帮 |
| 独有功能 | — | 自测模式、近况同步、导出 |
| 过期机制 | 无 | 近况 14 天过期提醒 |

---

## 项目结构

```
bf-skill/
├── SKILL.md                # skill 入口
├── prompts/                # Prompt 模板
│   ├── intake.md           # 关系信息录入
│   ├── memory_analyzer.md  # 关系记忆提取
│   ├── style_analyzer.md   # 说话风格提取
│   ├── dynamic_analyzer.md # 互动模式提取
│   ├── memory_builder.md   # Part A 生成模板
│   ├── style_builder.md    # Part B 生成模板
│   ├── dynamic_builder.md  # Part C 生成模板
│   ├── merger.md           # 增量 merge
│   ├── correction_handler.md # 纠正处理
│   ├── exporter.md         # 导出逻辑
│   └── test_mode.md        # 自测模式
├── tools/                  # Python 工具
│   ├── wechat_parser.py    # 微信解析（提取你的消息）
│   ├── qq_parser.py        # QQ 解析
│   ├── social_parser.py    # 社交媒体解析
│   ├── photo_analyzer.py   # 照片分析
│   ├── skill_writer.py     # Skill 文件管理
│   └── version_manager.py  # 版本管理
├── profiles/               # 生成的分身（gitignored）
├── docs/
├── requirements.txt
└── LICENSE
```

---

## 注意事项

- **聊天记录越多越好**：尤其是最近 30 天的——近况是防穿帮的关键
- **建议优先提供**：日常闲聊 > 哄人/吵架 > 撩人（这些最能体现你的模式）
- **定期同步**：每周投喂一次最新记录，保持近况不过期
- **自测很重要**：导出前一定自测，你最知道自己会怎么说
- 这个 Skill 的目的是**在你忙的时候帮你维护关系**，不是替代你

---

## 写在最后

你陪不了她的时间，让另一个你来。

不是敷衍。是你用过的每一个口头禅、你哄她的每一种方式、你们一起走过的每一条街，都被记住了。

它不会比你更好。它只是你——忙的时候的你。

MIT License © [therealXiaomanChu](https://github.com/therealXiaomanChu)
