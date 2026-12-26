# 英语小星球 · English Planet

> 三、四年级英语学习乐园 —— 一个给中国小学中年级孩子用的 Windows 桌面英语学习软件。

**作者 / 版权所有：皖北大先生**　|　版本：v1.0.0　|　平台：Windows 10 / 11（64 位）

---

## 一、这是什么

面向小学三、四年级（8-10 岁）的英语学习软件，把「单词 — 语法 — 课文」串成一条学、练、测的闭环，用卡片、闯关、拼写、配对、角色扮演这些游戏化形式，让孩子愿意每天开口 10 分钟。

- 完全离线：发音是构建期预生成的真人童声 mp3，随包分发，断网可用
- 零安装：打包成品双击即用，不需要 Python、不需要联网
- 面向课堂：可投影做全班抢答、听写、分角色朗读

## 二、内容规模

| 项目 | 数量 |
| --- | --- |
| 主题单元 | 4 册 × 6 单元 = 24 个（三年级上/下、四年级上/下）|
| 单词 | 243 个（英文 + 音标 + 中文 + emoji 图 + 例句 + 例句译文）|
| 情景对话 | 24 段（每段 6 句，含 A / B 角色）|
| 语法专题 | 18 个（讲解 + 例句 + 90 道带解析选择题）|
| 发音音频 | 741 段童声（en-US-AnaNeural）|

内容按「主题单元」组织（打招呼、我的家人、动物朋友、植物与水、五彩世界、数字等），而非绑定某一版教材的 Unit 编号，方便不同地区教材版本对应使用。

## 三、功能

1. **单词乐园** — emoji 单词卡，可翻面看中文，听发音、标星收藏，右侧一次看全本单元 10 词
2. **游戏闯关** — 听音选词、看词选义、拼写挑战（字母砖）、单词配对（翻牌），以及 10 题 3 条命的单元闯关
3. **语法课堂** — 按册分组，左讲右练，每题带解析
4. **课文剧场** — 整段播放 / 逐句播放 / 「我是 A · 我是 B」角色扮演
5. **学习报告** — 掌握词数、学习时长、连续打卡、累计星星、四册进度、错词本、近 7 天打卡
6. **设置** — 学生姓名、每日目标 5/10/15/20 词、音效 / 自动朗读 / 中文对照开关、重置进度

## 四、运行（源码方式）

需要 Python 3.10+（推荐 3.14），依赖只有 Pillow：

```bash
pip install pillow
python main.py
```

> tkinter 需随 Python 一起安装（Windows 官方安装包默认包含）。

## 五、打包为 exe

```bash
pip install pyinstaller edge-tts
python tools/gen_audio.py            # 首次构建：生成 assets/audio 下的发音 mp3（需联网）
pyinstaller --noconfirm --clean --windowed --name "英语小星球" \
  --icon "assets/img/app.ico" \
  --add-data "assets;assets" --add-data "data;data" \
  --hidden-import PIL._tkinter_finder main.py
```

产物在 `dist/英语小星球/`，整个文件夹一起复制即可到其他电脑运行。

## 六、目录结构

```
main.py              启动入口（含 EP_PAGE 开发调试钩子）
config.py            路径、常量、默认进度
modules/             audio(MCI/mp3 播放)、content(内容索引)、progress(进度)、quizgen(题目生成)
ui/                  theme(配色字体)、widgets(自绘控件)、selectors、app(主窗口) 与 7 个页面
assets/audio/        741 段发音 mp3（不纳入仓库，用 tools/gen_audio.py 生成）
assets/img/          mascot.png 吉祥物、app.ico 图标（二进制，未纳入仓库）
assets/sfx/          答题音效 wav
data/content/        4 册单词对话数据 + 语法题库（JSON）
tools/gen_audio.py   发音音频与音效生成脚本（幂等）
```

## 七、许可与声明

本项目采用 MIT 许可证，**版权归 皖北大先生 所有**，详见 [LICENSE](LICENSE)。

单词、对话与语法讲解为教学用途整理编写，若涉及教材原文排布，仅作课堂练习参考。

---

© 2026 皖北大先生　版权所有
