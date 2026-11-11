# 12306-Query-Tool

基于 Python Tkinter 的 12306 火车票查询与可视化工具，支持车次查询、票价/历时散点图分析与 CSV 导出。

## 功能特性

- 选择出发/到达城市与乘车日期，查询 12306 车次信息
- 清洗票价与历时数据，按一等座、二等座、商务座生成「历时 vs 票价」散点图
- 点击右侧图表区域可查看原图
- 将查询结果以 CSV（UTF-8 BOM）导出到 `saved_data/` 目录
- 单文件 Tkinter 桌面程序，界面与绘图逻辑集中在 `main.py`

## 技术栈与依赖

- Python 3、Tkinter（图形界面）、requests（HTTP 请求）、pandas / numpy（数据清洗与处理）、matplotlib（绘图）、Pillow（图像处理）、adjustText（图表标签避让）
- `requirements.txt` 列出：requests、pandas、matplotlib、numpy、Pillow、adjustText
- **tkinter 随 Python 自带，不能也不需要 pip 安装**（`requirements.txt` 已移除 tkinter 行）

## 目录结构

```text
12306-Query-Tool/
├── main.py            # 程序入口：Tkinter 界面、车次查询、绘图与 CSV 导出
├── requirements.txt   # Python 第三方依赖
├── .gitignore         # 忽略规则（含 saved_data/、*.png）
├── LICENSE            # MIT 许可证
└── README.md          # 本说明
```

## 快速开始

```bash
git clone https://github.com/RockyproJiang/12306-Query-Tool.git
cd 12306-Query-Tool
pip install -r requirements.txt
python main.py
```

## 配置与安全说明

- 本项目为单文件 Tkinter 桌面程序，无需额外配置，入口为 `python main.py`。
- `main.py` 早期上传时是从聊天记录复制的被截断片段（带 Markdown 头、末尾代码不全、缺少 `display_message` 方法与启动块），现已补全为完整可运行的程序（`py_compile` 通过）。
- 查询数据来自 12306 公开查询接口，**无需 API Key、无密钥**；接口可能随官方调整而失效。
- 导出的 CSV 保存在 `saved_data/`，该目录及 `*.png` 已被 `.gitignore` 忽略，不会进入版本库。
- 本项目仅用于学习与演示，请勿用于生产环境或高频请求。

## 许可证

本项目采用 MIT 许可证，详见 LICENSE。
