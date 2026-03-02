
---

#### 文件 4: `main.py`
将你提供的代码保存为 `main.py`。
*(我对代码做了微小的格式调整，确保没有语法错误，并添加了必要的注释头)*

```python
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from datetime import datetime, timedelta
import requests
import json
import pandas as pd
import os
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import numpy as np
import warnings
from adjustText import adjust_text
import threading
from io import BytesIO
from PIL import Image, ImageTk
import tempfile
import webbrowser
import subprocess
import sys

# 忽略警告
warnings.filterwarnings('ignore')

# 设置中文字体
def set_chinese_font():
    """设置中文字体，支持Windows、macOS、Linux"""
    font_candidates = [
        'Microsoft YaHei',  # Windows
        'SimHei',           # Windows
        'STHeiti',          # macOS
        'WenQuanYi Micro Hei',  # Linux
        'Arial Unicode MS', # 通用
        'DejaVu Sans'       # 备用
    ]
    
    for font_name in font_candidates:
        try:
            plt.rcParams['font.sans-serif'] = [font_name]
            plt.rcParams['axes.unicode_minus'] = False
            test_font = fm.FontProperties(family=font_name)
            # 简单验证字体是否可用
            if test_font.get_name(): 
                return font_name
        except:
            continue
    return None

# 初始化中文字体
chinese_font = set_chinese_font()

# 城市到缩写映射字典
city_to_code = {
    "北京": "BJP", "上海": "SHH", "天津": "TJP", "重庆": "CQW",
    "长沙": "CSQ", "长春": "CCT", "成都": "CDW", "福州": "FZS",
    "广州": "GZQ", "贵阳": "GIW", "哈尔滨": "HBB", "合肥": "HFH",
    "杭州": "HZH", "海口": "VUQ", "济南": "JNK", "昆明": "KMM",
    "拉萨": "LSO", "兰州": "LZJ", "南宁": "NNZ", "南京": "NJH",
    "南昌": "NCG", "沈阳": "SYT", "石家庄": "SJP", "太原": "TYV",
    "武汉": "WHN", "西宁": "XNO", "西安": "XAY", "银川": "YIJ",
    "郑州": "ZZF", "深圳": "SZQ", "厦门": "XMS", "呼和浩特": "HHC",
    "乌鲁木齐南": "WMR"
}

class TravelQueryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("交通查询系统 - 12306火车票信息")
        self.root.geometry("1200x600")
        self.root.resizable(True, True)
        
        # 省份列表
        self.provinces = list(city_to_code.keys())
        
        # 当前查询结果
        self.current_data = None
        self.current_plot_path = None
        self.current_csv_path = None
        
        # 设置UI
        self.setup_ui()
        
        # 初始化图像显示区域
        self.image_label = None
        
    def setup_ui(self):
        # 创建主框架
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # 创建查询区域
        query_frame = tk.LabelFrame(main_frame, text="查询条件", font=('微软雅黑', 11, 'bold'))
        query_frame.pack(fill='x', pady=(0, 10))
        
        # 查询条件区域内部框架
        condition_frame = tk.Frame(query_frame)
        condition_frame.pack(padx=10, pady=10)
        
        # 出发地选择
        tk.Label(condition_frame, text="出发地:", 
                font=('微软雅黑', 11)).grid(row=0, column=0, padx=5, pady=5, sticky='e')
        
        self.from_var = tk.StringVar()
        self.from_combo = ttk.Combobox(condition_frame, textvariable=self.from_var, 
                                       values=self.provinces, state="readonly", 
                                       width=15, font=('微软雅黑', 10))
        self.from_combo.grid(row=0, column=1, padx=5, pady=5, sticky='w')
        self.from_combo.bind('<<ComboboxSelected>>', self.check_same_city)
        
        # 到达地选择
        tk.Label(condition_frame, text="到达地:", 
                font=('微软雅黑', 11)).grid(row=0, column=2, padx=(20,5), pady=5, sticky='e')
        
        self.to_var = tk.StringVar()
        self.to_combo = ttk.Combobox(condition_frame, textvariable=self.to_var, 
                                     values=self.provinces, state="readonly", 
                                     width=15, font=('微软雅黑', 10))
        self.to_combo.grid(row=0, column=3, padx=5, pady=5, sticky='w')
        self.to_combo.bind('<<ComboboxSelected>>', self.check_same_city)
        
        # 出发时间
        tk.Label(condition_frame, text="出发时间:", 
                font=('微软雅黑', 11)).grid(row=0, column=4, padx=(20,5), pady=5, sticky='e')
        
        self.date_var = tk.StringVar()
        self.date_entry = tk.Entry(condition_frame, textvariable=self.date_var, 
                                   width=15, font=('微软雅黑', 10))
        self.date_entry.grid(row=0, column=5, padx=5, pady=5, sticky='w')
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        # 查询按钮
        self.query_btn = tk.Button(condition_frame, text="查询车次", 
                                   command=self.query_info, 
                                   font=('微软雅黑', 11), bg='#4CAF50', 
                                   fg='white', width=10, height=1)
        self.query_btn.grid(row=0, column=6, padx=(20,5), pady=5)
        
        # 生成图表按钮
        self.plot_btn = tk.Button(condition_frame, text="生成图表", 
                                 command=self.generate_plot, 
                                 font=('微软雅黑', 11), bg='#2196F3', 
                                 fg='white', width=10, height=1, state='disabled')
        self.plot_btn.grid(row=0, column=7, padx=5, pady=5)
        
        # 保存数据按钮
        self.save_btn = tk.Button(condition_frame, text="保存数据", 
                                 command=self.save_data, 
                                 font=('微软雅黑', 11), bg='#FF9800', 
                                 fg='white', width=10, height=1, state='disabled')
        self.save_btn.grid(row=0, column=8, padx=5, pady=5)
        
        # 状态标签
        self.status_label = tk.Label(query_frame, text="请选择出发地和到达地", 
                                    font=('微软雅黑', 10), fg='#666666')
        self.status_label.pack(pady=(0, 5))
        
        # 创建左右分割框架
        split_frame = tk.Frame(main_frame)
        split_frame.pack(fill='both', expand=True)
        
        # 左侧信息显示区域
        left_frame = tk.Frame(split_frame)
        left_frame.pack(side='left', fill='both', expand=True, padx=(0, 5))
        
        # 创建滚动文本框用于显示数据
        text_frame = tk.LabelFrame(left_frame, text="查询结果数据", font=('微软雅黑', 11, 'bold'))
        text_frame.pack(fill='both', expand=True)
        
        self.info_text = scrolledtext.ScrolledText(text_frame, wrap=tk.WORD, 
                                                  font=('Consolas', 9), height=15)
        self.info_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        # 右侧图表显示区域
        right_frame = tk.Frame(split_frame, width=400)
        right_frame.pack(side='right', fill='both', expand=False, padx=(5, 0))
        
        plot_frame = tk.LabelFrame(right_frame, text="可视化图表", font=('微软雅黑', 11, 'bold'))
        plot_frame.pack(fill='both', expand=True)
        
        # 创建画布用于显示图像
        self.canvas = tk.Canvas(plot_frame, bg='white')
        self.canvas.pack(fill='both', expand=True, padx=5, pady=5)
        
        # 添加点击查看原图的功能
        self.canvas.bind('<Button-1>', self.show_original_image)
        
        # 在画布上添加提示文字
        self.canvas.create_text(200, 100, text="点击此处查看原图", 
                               font=('微软雅黑', 10), fill='#666666')
        self.canvas.create_text(200, 120, text="(查询并生成图表后可用)", 
                               font=('微软雅黑', 8), fill='#999999')
        
        # 添加一些初始提示
        self.display_message("12306火车票查询系统\n")
        self.display_message("-" * 60 + "\n")
        self.display_message("请选择出发地、到达地和出发日期，然后点击'查询车次'\n")
        self.display_message("查询到数据后，可以点击'生成图表'进行可视化分析\n")
        self.display_message("也可以点击'保存数据'将数据保存为CSV文件\n")
        
    def check_same_city(self, event=None):
        """检查出发地和到达地是否相同"""
        from_city = self.from_var.get()
        to_city = self.to_var.get()
        
        if from_city and to_city and from_city == to_city:
            self.status_label.config(text="错误：出发地和到达地不能相同！", fg='red')
            self.query_btn.config(state='disabled')
        else:
            self.status_label.config(text="请选择出发地和到达地", fg='#666666')
            self.query_btn.config(state='normal')
    
    def get_train_info(self, from_station, to_station, train_date):
        """
        获取火车票信息
        """
        url = "https://kyfw.12306.cn/otn/leftTicketPrice/queryAllPublicPrice"
        params = {
            'leftTicketDTO.train_date': train_date,
            'leftTicketDTO.from_station': from_station,
            'leftTicketDTO.to_station': to_station,
            'purpose_codes': 'ADULT'
        }
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Referer": "https://kyfw.12306.cn/otn/leftTicket/init"
        }
        
        try:
            self.display_message(f"正在查询 {from_station}({self.from_var.get()}) → {to_station}({self.to_var.get()})...\n")
            
            response = requests.get(url, params=params, headers=headers, timeout=15)
            response.raise_for_status()
            
            mydict = json.loads(response.text)
            
            if mydict.get("status") != True or "data" not in mydict:
                error_msg = mydict.get('messages', ['查询失败'])[0]
                self.display_message(f"查询失败：{error_msg}\n")
                return None
            
            if not mydict["data"]:
                self.display_message("没有查询到车次信息\n")
                return None
                
            data_list = [item["queryLeftNewDTO"] for item in mydict["data"]]
            df = pd.DataFrame(data_list)
            
            self.display_message(f"查询成功，共找到 {len(df)} 个车次\n")
            return df
            
        except requests.exceptions.RequestException as e:
            self.display_message(f"网络请求错误：{e}\n")
        except json.JSONDecodeError as e:
            self.display_message(f"JSON解析错误：{e}\n")
        except Exception as e:
            self.display_message(f"错误：{e}\n")
        
        return None
    
    def clean_price_data(self, df):
        """
        清洗价格数据：将原始价格除以10，转换为正确的价格
        """
        price_columns = ['zy_price', 'ze_price', 'swz_price', 'yw_price', 
                         'yz_price', 'rw_price', 'rz_price', 'qt_price', 'wz_price']
        
        for col in price_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce') / 10
        
        return df
    
    def convert_lishi_to_hours(self, lishi_str):
        """
        将历时字符串转换为小时数
        """
        if pd.isna(lishi_str) or lishi_str == '':
            return None
        
        try:
            parts = lishi_str.split(':')
            if len(parts) >= 2:
                hours = int(parts[0])
                minutes = int(parts[1])
                return hours + minutes / 60.0
            return None
        except:
            return None
    
    def create_optimized_labels_with_lines(self, ax, x_data, y_data, labels):
        """
        为每个数据点添加车次标签和连接线，使用简单算法避免标签重叠
        """
        texts = []
        occupied_positions = []
        label_positions = {}  # 记录标签位置，用于绘制连接线
        
        # 首先对数据点按 Y 坐标排序（从高到低），优先放置高处的标签
        sorted_indices = np.argsort(-y_data)  # 降序排序
        
        for idx in sorted_indices:
            x = x_data[idx]
            y = y_data[idx]
            label = labels[idx]
            
            # 尝试多个候选位置
            candidate_positions = []
            
            # 8个方向的位置（类似罗盘方向）
            offsets = [
                (0.4, 0.4, 'left', 'bottom'),    # 右上
                (0.4, -0.4, 'left', 'top'),      # 右下
                (-0.4, 0.4, 'right', 'bottom'),  # 左上
                (-0.4, -0.4, 'right', 'top'),    # 左下
                (0.6, 0, 'left', 'center'),      # 正右
                (-0.6, 0, 'right', 'center'),    # 正左
                (0, 0.6, 'center', 'bottom'),    # 正上
                (0, -0.6, 'center', 'top'),      # 正下
            ]
            
            # 根据数据点位置调整偏移量
            xlim = ax.get_xlim()
            ylim = ax.get_ylim()
            x_range = xlim[1] - xlim[0]
            y_range = ylim[1] - ylim[0]
            
            # 转换为图形坐标范围的比例
            offset_x_base = x_range * 0.08
            offset_y_base = y_range * 0.08
            
            for dx_mult, dy_mult, ha, va in offsets:
                candidate_x = x + dx_mult * offset_x_base
                candidate_y = y + dy_mult * offset_y_base
                
                # 检查是否在图形范围内
                if (xlim[0] + 0.04*x_range <= candidate_x <= xlim[1] - 0.04*x_range and
                    ylim[0] + 0.04*y_range <= candidate_y <= ylim[1] - 0.04*y_range):
                    candidate_positions.append((candidate_x, candidate_y, ha, va))
            
            # 选择距离其他标签最远的位置
            best_position = None
            best_distance = -1
            
            for candidate_x, candidate_y, ha, va in candidate_positions:
                # 计算与所有已放置标签的最小距离
                min_distance = float('inf')
                for occ_x, occ_y in occupied_positions:
                    distance = np.sqrt((candidate_x - occ_x)**2 + (candidate_y - occ_y)**2)
                    min_distance = min(min_distance, distance)
                
                # 如果没有已放置的标签，距离为无穷大
                if not occupied_positions:
                    min_distance = float('inf')
                
                if min_distance > best_distance:
                    best_distance = min_distance
                    best_position = (candidate_x, candidate_y, ha, va)
            
            if best_position:
                label_x, label_y, ha, va = best_position
                
                # 添加标签
                text = ax.text(label_x, label_y, label,
                              fontsize=9,
                              fontweight='bold',
                              color='#2c3e50',
                              ha=ha,
                              va=va,
                              bbox=dict(boxstyle='round,pad=0.3',
                                       facecolor='white',
                                       edgecolor='#BDC3C7',
                                       linewidth=1.0,
                                       alpha=0.95),
                              zorder=2)
                texts.append(text)
                
                # 记录这个标签的位置和数据点的对应关系
                label_positions[idx] = (x, y, label_x, label_y)
                
                # 记录这个标签的位置
                occupied_positions.append((label_x, label_y))
        
        # 在所有标签都放置好后，绘制连接线
        for idx, (data_x, data_y, label_x, label_y) in label_positions.items():
            # 绘制浅灰色细线连接散点和标签
            ax.plot([data_x, label_x], [data_y, label_y],
                    color="#AEAEAE",
                    alpha=0.8,
                    linewidth=0.8,
                    linestyle='--',
                    zorder=1)
        
        return texts
    
    def create_train_scatter_plot(self, df, clean_data=False):
        """
        创建火车票信息的散点图，每个数据点都有车次标签和连接线
        """
        if df is None or df.empty:
            self.display_message("错误：没有数据可以绘图\n")
            return None
        
        # 复制数据避免修改原数据
        plot_df = df.copy()
        
        # 只有在需要时才清洗数据
        if clean_data:
            plot_df = self.clean_price_data(plot_df)
        
        # 转换历时为小时
        if 'lishi' in plot_df.columns:
            plot_df['lishi_hours'] = plot_df['lishi'].apply(self.convert_lishi_to_hours)
        
        # 过滤掉没有历时或价格的数据
        available_price_cols = []
        for col in ['zy_price', 'ze_price', 'swz_price']:
            if col in plot_df.columns:
                available_price_cols.append(col)
        
        if not available_price_cols or 'lishi_hours' not in plot_df.columns:
            self.display_message("错误：没有足够的数据进行绘图\n")
            return None
        
        # 过滤掉历时或价格为NaN的数据
        required_cols = ['lishi_hours'] + available_price_cols + ['station_train_code']
        plot_df = plot_df.dropna(subset=required_cols)
        
        if plot_df.empty:
            self.display_message("错误：没有足够的数据进行绘图\n")
            return None
        
        # 创建图形 - 根据数据点数量调整图形大小
        n_cols = len(available_price_cols)
        n_points = len(plot_df)
        
        # 动态调整图形大小
        if n_points <= 10:
            fig_width = 7 * n_cols
            fig_height = 7
        elif n_points <= 20:
            fig_width = 8 * n_cols
            fig_height = 8
        elif n_points <= 30:
            fig_width = 10 * n_cols
            fig_height = 10
        else:
            fig_width = 12 * n_cols
            fig_height = 12
        
        fig, axes = plt.subplots(1, n_cols, figsize=(fig_width, fig_height), dpi=100)
        
        # 如果只有一个座位类型，axes不是数组，需要转换为数组
        if n_cols == 1:
            axes = [axes]
        
        # 座位类型配置
        seat_configs = [
            {'column': 'zy_price', 'title': '一等座价格分析', 'color': '#E74C3C', 'marker': 'o'},
            {'column': 'ze_price', 'title': '二等座价格分析', 'color': '#3498DB', 'marker': 's'},
            {'column': 'swz_price', 'title': '商务座价格分析', 'color': '#2ECC71', 'marker': '^'},
        ]
        
        # 只保留实际存在的座位类型配置
        seat_configs = [config for config in seat_configs if config['column'] in available_price_cols]
        
        # 为每个座位类型创建子图
        for idx, config in enumerate(seat_configs):
            ax = axes[idx]
            seat_col = config['column']
            
            # 过滤掉该座位类型价格为NaN的数据
            seat_df = plot_df.dropna(subset=[seat_col, 'lishi_hours', 'station_train_code'])
            
            if seat_df.empty:
                ax.text(0.5, 0.5, f"没有{config['title']}数据", 
                       ha='center', va='center', fontsize=12)
                ax.set_title(config['title'], fontsize=14, pad=20)
                continue
            
            # 确保数据按历时排序
            seat_df = seat_df.sort_values('lishi_hours')
            
            # 创建散点图
            ax.scatter(seat_df['lishi_hours'], seat_df[seat_col],
                       c=config['color'], alpha=0.8, s=80,
                       marker=config['marker'], edgecolors='black', linewidth=0.8,
                       zorder=3)
            
            # 为每个数据点添加车次标签和连接线，自动调整避免重叠
            self.display_message(f"为 {config['title']} 的 {len(seat_df)} 个数据点添加标签...\n")
            
            # 使用自动调整的标签添加函数
            texts = self.create_optimized_labels_with_lines(
                ax,
                seat_df['lishi_hours'].values,
                seat_df[seat_col].values,
                seat_df['station_train_code'].values
            )
            
            # 设置坐标轴
            ax.set_xlabel('历时 (小时)', fontsize=11)
            ax.set_ylabel('价格 (元)', fontsize=11)
            ax.set_title(f"{config['title']}\n共{len(seat_df)}个车次", fontsize=14, pad=15)
            
            # 设置坐标轴范围，留出更多空间给标签
            x_min = seat_df['lishi_hours'].min()
            x_max = seat_df['lishi_hours'].max()
            x_range = x_max - x_min
            y_min = seat_df[seat_col].min()
            y_max = seat_df[seat_col].max()
            y_range = y_max - y_min
            
            # 为标签留出更多空间
            ax.set_xlim(x_min - x_range * 0.15, x_max + x_range * 0.15)
            ax.set_ylim(y_min - y_range * 0.20, y_max + y_range * 0.20)
            
            # 添加浅色网格
            ax.grid(True, alpha=0.1, linestyle='-', linewidth=0.5, zorder=0)
            
            # 设置背景色
            ax.set_facecolor('#f8f9fa')
            
            # 在右上角添加统计信息
            stats_text = f"车次数量：{len(seat_df)}\n"
            stats_text += f"历时范围：{seat_df['lishi_hours'].min():.1f}-{seat_df['lishi_hours'].max():.1f}小时\n"
            stats_text += f"价格范围：¥{seat_df[seat_col].min():.0f}-¥{seat_df[seat_col].max():.0f}"
            
            ax.text(0.98, 0.98, stats_text,
                    transform=ax.transAxes,
                    fontsize=8,
                    verticalalignment='top',
                    horizontalalignment='right',
                    bbox=dict(boxstyle='round', facecolor='white', alpha=0.9, 
                             edgecolor='#DDDDDD', linewidth=0.5),
                    zorder=10)
        
        # 设置总标题
        route_info = f"{self.from_var.get()} → {self.to_var.get()}"
        title_text = f'火车票价格与历时关系分析 - {route_info}'
        
        plt.suptitle(title_text, fontsize=16, y=1.02, fontweight='bold')
        
        # 调整子图间距
        plt.tight_layout(rect=[0, 0.05, 1, 0.97])
        
        # 保存到临时文件
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.png')
        plt.savefig(temp_file.name, dpi=100, bbox_inches='tight', facecolor='white')
        plt.close()
        
        self.display_message(f"图表已生成并保存到临时文件\n")
        return temp_file.name
    
    def query_info_threaded(self):
        """在新线程中执行查询，避免界面卡顿"""
        from_city = self.from_var.get()
        to_city = self.to_var.get()
        date_str = self.date_var.get()
        
        # 获取城市代码
        from_code = city_to_code.get(from_city)
        to_code = city_to_code.get(to_city)
        
        if not from_code or not to_code:
            messagebox.showerror("错误", f"不支持的城市：{from_city if not from_code else to_city}")
            return
        
        # 显示查询开始信息
        self.display_message("\n" + "=" * 60)
        self.display_message(f"开始查询：\n")
        self.display_message(f"  出发地：{from_city} ({from_code})\n")
        self.display_message(f"  到达地：{to_city} ({to_code})\n")
        self.display_message(f"  出发时间：{date_str}\n")
        self.display_message(f"  查询时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        self.display_message("=" * 60 + "\n")
        
        # 执行查询
        df_raw = self.get_train_info(from_code, to_code, date_str)
        
        if df_raw is not None:
            # 清洗数据
            df_cleaned = self.clean_price_data(df_raw.copy())
            self.current_data = df_cleaned
            
            # 显示数据
            self.display_data(df_cleaned)
            
            # 启用生成图表按钮和保存数据按钮
            self.plot_btn.config(state='normal')
            self.save_btn.config(state='normal')
            
            # 显示成功消息
            self.display_message(f"\n查询完成！共找到 {len(df_cleaned)} 个车次。\n")
            self.display_message("现在可以点击'生成图表'按钮进行可视化分析。\n")
        else:
            self.display_message("\n查询失败，请检查网络连接或稍后重试。\n")
        
        # 恢复按钮状态
        self.query_btn.config(state='normal', text="查询车次")
        self.status_label.config(text="查询完成", fg='green')
    
    def query_info(self):
        """处理查询按钮点击事件"""
        from_city = self.from_var.get()
        to_city = self.to_var.get()
        date_str = self.date_var.get()
        
        # 验证输入
        if not from_city or not to_city:
            messagebox.showerror("错误", "请选择出发地和到达地！")
            return
        
        if from_city == to_city:
            messagebox.showerror("错误", "出发地和到达地不能相同！")
            return
        
        # 验证日期格式
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("错误", "日期格式不正确，请使用YYYY-MM-DD格式！")
            return
        
        # 禁用查询按钮，避免重复查询
        self.query_btn.config(state='disabled', text="查询中...")
        self.status_label.config(text="正在查询，请稍候...", fg='blue')
        
        # 在新线程中执行查询
        thread = threading.Thread(target=self.query_info_threaded, daemon=True)
        thread.start()
    
    def generate_plot(self):
        """生成可视化图表"""
        if self.current_data is None or self.current_data.empty:
            messagebox.showwarning("警告", "没有数据可以生成图表，请先查询车次信息。")
            return
        
        # 禁用按钮，避免重复点击
        self.plot_btn.config(state='disabled', text="生成中...")
        self.status_label.config(text="正在生成图表，请稍候...", fg='blue')
        
        # 在新线程中生成图表
        thread = threading.Thread(target=self.generate_plot_threaded, daemon=True)
        thread.start()
    
    def generate_plot_threaded(self):
        """在新线程中生成图表"""
        try:
            self.display_message("\n" + "=" * 60 + "\n")
            self.display_message("开始生成可视化图表...\n")
            
            # 生成图表
            plot_path = self.create_train_scatter_plot(self.current_data, clean_data=False)
            
            if plot_path:
                self.current_plot_path = plot_path
                
                # 在主线程中更新UI显示图表
                self.root.after(0, self.display_plot, plot_path)
                
                self.display_message("图表生成完成！\n")
                self.display_message("注意：点击右侧图表区域可以查看原图\n")
                self.display_message("=" * 60 + "\n")
            else:
                self.display_message("图表生成失败！\n")
        
        except Exception as e:
            self.display_message(f"生成图表时出错：{e}\n")
        
        # 恢复按钮状态
        self.root.after(0, lambda: self.plot_btn.config(state='normal', text="生成图表"))
        self.root.after(0, lambda: self.status_label.config(text="图表生成完成", fg='green'))
    
    def display_plot(self, plot_path):
        """在界面中显示图表"""
        try:
            # 打开图像文件
            img = Image.open(plot_path)
            
            # 调整图像大小以适应画布
            canvas_width = self.canvas.winfo_width()
            canvas_height = self.canvas.winfo_height()
            
            if canvas_width > 1 and canvas_height > 1:
                # 计算缩放比例，保持宽高比
                img_ratio = img.width / img.height
                canvas_ratio = canvas_width / canvas_height
                
                if img_ratio > canvas_ratio:
                    # 图像更宽，按宽度缩放
                    new_width = canvas_width - 20
                    new_height = int(new_width / img_ratio)
                else:
                    # 图像更高，按高度缩放
                    new_height = canvas_height - 20
                    new_width = int(new_height * img_ratio)
                
                img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # 转换为PhotoImage
            photo = ImageTk.PhotoImage(img)
            
            # 清除画布上的旧图像
            self.canvas.delete("all")
            
            # 在画布中央显示图像
            x = (self.canvas.winfo_width() - img.width) // 2
            y = (self.canvas.winfo_height() - img.height) // 2
            
            self.canvas.create_image(x, y, anchor='nw', image=photo)
            self.canvas.image = photo  # 保持引用，避免被垃圾回收
            
            # 添加边框
            self.canvas.create_rectangle(x-2, y-2, x+img.width+2, y+img.height+2, 
                                        outline='#cccccc', width=2)
            
            # 在图像下方添加提示文字
            self.canvas.create_text(self.canvas.winfo_width() // 2, 
                                   y + img.height + 15,
                                   text="点击图片查看原图", 
                                   font=('微软雅黑', 9), fill='#2196F3')
            
        except Exception as e:
            messagebox.showerror("错误", f"显示图表时出错：{e}")
    
    def show_original_image(self, event):
        """点击图表时查看原图"""
        if self.current_plot_path and os.path.exists(self.current_plot_path):
            try:
                # 使用系统默认程序打开图片
                if os.name == 'nt':  # Windows
                    os.startfile(self.current_plot_path)
                elif os.name == 'posix':  # macOS, Linux
                    if sys.platform == 'darwin':  # macOS
                        subprocess.call(['open', self.current_plot_path])
                    else:  # Linux
                        subprocess.call(['xdg-open', self.current_plot_path])
                else:
                    # 如果以上都不行，尝试使用PIL打开
                    img = Image.open(self.current_plot_path)
                    img.show()
                
                self.display_message(f"已打开原图：{self.current_plot_path}\n")
            except Exception as e:
                messagebox.showerror("错误", f"无法打开原图：{e}")
        else:
            messagebox.showinfo("提示", "请先生成图表")
    
    def save_data(self):
        """保存数据到CSV文件"""
        if self.current_data is None or self.current_data.empty:
            messagebox.showwarning("警告", "没有数据可以保存，请先查询车次信息。")
            return
        
        try:
            # 创建保存目录
            save_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saved_data")
            os.makedirs(save_dir, exist_ok=True)
            
            # 生成文件名
            from_city = self.from_var.get()
            to_city = self.to_var.get()
            date_str = self.date_var.get()
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            filename = f"train_{from_city}_to_{to_city}_{date_str}_{timestamp}.csv"
            file_path = os.path.join(save_dir, filename)
            
            # 准备要保存的数据（只保存需要的列）
            columns_to_save = ['station_train_code', 'from_station_name', 'to_station_name',
                             'start_time', 'arrive_time', 'lishi', 'zy_price', 
                             'ze_price', 'swz_price']
            
            # 只保存实际存在的列
            existing_columns = [col for col in columns_to_save if col in self.current_data.columns]
            df_to_save = self.current_data[existing_columns].copy()
            
            # 重命名列名为中文
            column_mapping = {
                'station_train_code': '车次',
                'from_station_name': '出发站',
                'to_station_name': '到达站',
                'start_time': '出发时间',
                'arrive_time': '到达时间',
                'lishi': '历时',
                'zy_price': '一等座价格',
                'ze_price': '二等座价格',
                'swz_price': '商务座价格'
            }
            
            # 只重命名实际存在的列
            rename_dict = {k: v for k, v in column_mapping.items() if k in df_to_save.columns}
            df_to_save.rename(columns=rename_dict, inplace=True)
            
            # 保存到CSV
            df_to_save.to_csv(file_path, index=False, encoding='utf-8-sig')
            
            self.current_csv_path = file_path
            
            # 显示成功消息
            self.display_message(f"\n数据已保存到：{file_path}\n")
            self.display_message(f"共保存 {len(df_to_save)} 行数据\n")
            
            # 询问是否要打开文件
            if messagebox.askyesno("保存成功", f"数据已保存到:\n{file_path}\n\n是否要打开文件？"):
                self.open_csv_file(file_path)
            
            return file_path
            
        except Exception as e:
            messagebox.showerror("错误", f"保存数据时出错：{e}")
            return None
    
    def open_csv_file(self, file_path):
        """打开CSV文件"""
        try:
            if os.name == 'nt':  # Windows
                os.startfile(file_path)
            elif os.name == 'posix':  # macOS, Linux
                if sys.platform == 'darwin':  # macOS
                    subprocess.call(['open', file_path])
                else:  # Linux
                    subprocess.call(['xdg-open', file_path])
            else:
                # 如果以上都不行，尝试使用默认程序
                webbrowser.open(file_path)
        except Exception as e:
            messagebox.showerror("错误", f"无法打开文件：{e}")
    
    def display_data(self, df):
        """在文本框中显示数据"""
        self.info_text.delete(1.0, tk.END)
        
        # 显示基本信息
        self.display_message(f"查询结果：共 {len(df)} 个车次\n")
        self.display_message("-" * 95 + "\n")
        
        # 定义要显示的列和对应的中文名称（调整宽度以确保对齐）
        columns_config = [
            ('station_train_code', '车次', 8),
            ('from_station_name', '出发站', 12),
            ('to_station_name', '到达站', 12),
            ('start_time', '出发时间', 10),
            ('arrive_time', '到达时间', 10),
            ('lishi', '  历时', 8),
            ('zy_price', ' 一等座', 8),
            ('ze_price', ' 二等座', 8),
            ('swz_price', ' 商务座', 8)
        ]
        
        # 只显示实际存在的列
        display_columns = []
        for col_name, chinese_name, width in columns_config:
            if col_name in df.columns:
                display_columns.append((col_name, chinese_name, width))
        
        # 辅助函数：计算字符串的显示宽度（中文字符算2个宽度，英文字符算1个宽度）
        def get_display_width(text):
            width = 0
            for char in str(text):
                # 中文字符、全角符号等占用2个宽度
                if '\u4e00' <= char <= '\u9fff' or char in '¥（）【】《》「」～':
                    width += 2
                else:
                    width += 1
            return width
        
        # 显示表头（居中对齐）
        header_line = ""
        for _, chinese_name, width in display_columns:
            # 计算表头的显示宽度
            header_width = get_display_width(chinese_name)
            padding = width - header_width
            left_pad = (padding) // 2
            right_pad = padding - left_pad
            header_line += " " * left_pad + chinese_name + " " * right_pad
        self.display_message(header_line + "\n")
        
        # 显示分隔线
        separator_length = sum(width for _, _, width in display_columns)
        self.display_message("-" * separator_length + "\n")
        
        # 显示数据行（最多显示50行）
        max_rows = min(50, len(df))
        for i in range(max_rows):
            row = df.iloc[i]
            row_line = ""
            for col_name, _, width in display_columns:
                if col_name in row:
                    value = row[col_name]
                    
                    # 处理空值
                    if pd.isna(value):
                        display_value = "-"
                    # 处理价格列
                    elif col_name in ['zy_price', 'ze_price', 'swz_price']:
                        if value == 0 or value == 0.0:
                            display_value = "-"
                        else:
                            # 显示为整数价格
                            display_value = f"¥{int(value)}"
                    # 处理其他列
                    else:
                        display_value