#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
坦尼克导摄团队 - Web报价系统
使用 Streamlit 构建
"""

import streamlit as st
from datetime import datetime
import json
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
import os
import urllib.request

# 页面配置
st.set_page_config(
    page_title="坦尼克导摄报价系统",
    page_icon="🎬",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# 自定义样式 - 坦尼克黄黑配色
# 图片生成函数
def generate_quote_image(customer, event_date, location_type, distance, is_live, days, items, subtotal, discount, discounted_total):
    """生成报价单图片"""

    # 尝试加载系统字体
    font_paths = [
        '/System/Library/Fonts/PingFang.ttc',  # macOS
        '/System/Library/Fonts/STHeiti Light.ttc',
        'C:/Windows/Fonts/msyh.ttc',  # Windows
        'C:/Windows/Fonts/simhei.ttf',
        '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',  # Linux
    ]

    font = None
    font_bold = None
    for fp in font_paths:
        if os.path.exists(fp):
            try:
                font = ImageFont.truetype(fp, 24)
                font_bold = ImageFont.truetype(fp, 32)
                font_small = ImageFont.truetype(fp, 18)
                font_title = ImageFont.truetype(fp, 48)
                break
            except:
                continue

    if font is None:
        # 使用默认字体
        font = ImageFont.load_default()
        font_bold = font
        font_small = font
        font_title = font

    # 计算图片尺寸
    width = 900
    header_height = 160
    info_height = 180
    row_height = 50
    footer_height = 280

    item_count = len(items)
    table_height = (item_count + 3) * row_height + 60  # 项目 + 合计 + 折扣(可选) + 最终报价

    height = header_height + info_height + table_height + footer_height + 100

    # 创建图片
    img = Image.new('RGB', (width, height), color='white')
    draw = ImageDraw.Draw(img)

    # 绘制渐变背景（顶部装饰条）
    for i in range(10):
        draw.rectangle([(0, i*8), (width, (i+1)*8)], fill=(244, 196, 48))  # 坦尼克黄

    # 标题
    draw.text((width//2, 60), "🎬 坦尼克导摄团队", font=font_title, fill=(244, 196, 48), anchor='mm')
    draw.text((width//2, 115), "导摄直播服务报价单", font=font_bold, fill=(100, 100, 100), anchor='mm')

    y = header_height + 20

    # 绘制信息区域背景
    draw.rectangle([(40, y), (width-40, y+info_height-20)], fill=(248, 249, 250), outline=(224, 224, 224), width=1)

    # 基本信息
    info_y = y + 20
    line_height = 32

    draw.text((60, info_y), "客户名称", font=font_small, fill=(100, 100, 100))
    draw.text((160, info_y), customer, font=font, fill=(0, 0, 0))
    info_y += line_height

    draw.text((60, info_y), "活动日期", font=font_small, fill=(100, 100, 100))
    draw.text((160, info_y), event_date.strftime('%Y年%m月%d日'), font=font, fill=(0, 0, 0))
    info_y += line_height

    draw.text((60, info_y), "活动地点", font=font_small, fill=(100, 100, 100))
    location_text = location_type + (f'（距{distance}公里）' if distance > 0 else '')
    draw.text((160, info_y), location_text, font=font, fill=(0, 0, 0))
    info_y += line_height

    draw.text((60, info_y), "服务类型", font=font_small, fill=(100, 100, 100))
    draw.text((160, info_y), '直播' if is_live else '录播', font=font, fill=(0, 0, 0))
    info_y += line_height

    draw.text((60, info_y), "服务天数", font=font_small, fill=(100, 100, 100))
    draw.text((160, info_y), f"{days} 天", font=font, fill=(0, 0, 0))

    y = y + info_height + 20

    # 绘制表格
    col_widths = [280, 200, 150, 150]
    col_x = [40, 320, 520, 670]

    # 表头
    draw.rectangle([(40, y), (width-40, y+row_height)], fill=(44, 44, 44))  # 深灰背景
    headers = ['项目', '规格', '单价', '小计']
    for i, header in enumerate(headers):
        draw.text((col_x[i] + col_widths[i]//2, y + row_height//2), header,
                 font=font, fill=(244, 196, 48), anchor='mm')  # 黄色文字

    y += row_height

    # 数据行
    for idx, item in enumerate(items):
        if idx % 2 == 1:
            draw.rectangle([(40, y), (width-40, y+row_height)], fill=(248, 249, 250))  # 交替行背景

        draw.text((col_x[0] + 10, y + row_height//2), item['项目'], font=font, fill=(0, 0, 0), anchor='lm')
        draw.text((col_x[1] + 10, y + row_height//2), item['规格'], font=font, fill=(0, 0, 0), anchor='lm')
        draw.text((col_x[2] + col_widths[2] - 10, y + row_height//2), f"¥{item['单价']:,}",
                 font=font, fill=(0, 0, 0), anchor='rm')
        draw.text((col_x[3] + col_widths[3] - 10, y + row_height//2), f"¥{item['小计']:,}",
                 font=font, fill=(0, 0, 0), anchor='rm')

        # 行分隔线
        draw.line([(40, y+row_height), (width-40, y+row_height)], fill=(224, 224, 224), width=1)
        y += row_height

    # 合计行
    draw.rectangle([(40, y), (width-40, y+row_height)], fill=(240, 240, 240))
    draw.text((col_x[2] + col_widths[2] - 10, y + row_height//2), "合计",
             font=font_bold, fill=(0, 0, 0), anchor='rm')
    draw.text((col_x[3] + col_widths[3] - 10, y + row_height//2), f"¥{subtotal:,}",
             font=font_bold, fill=(0, 0, 0), anchor='rm')
    y += row_height

    # 折扣行
    if discount < 1:
        discount_amount = subtotal - discounted_total
        draw.text((col_x[2] + col_widths[2] - 10, y + row_height//2), f"折扣 ({discount*10:.1f}折)",
                 font=font, fill=(231, 76, 60), anchor='rm')
        draw.text((col_x[3] + col_widths[3] - 10, y + row_height//2), f"-¥{discount_amount:,}",
                 font=font, fill=(231, 76, 60), anchor='rm')
        y += row_height

    # 最终报价
    draw.rectangle([(40, y), (width-40, y+row_height+10)], fill=(244, 196, 48))  # 黄色背景
    draw.text((col_x[2] + col_widths[2] - 10, y + row_height//2 + 5), "最终报价",
             font=font_bold, fill=(44, 44, 44), anchor='rm')
    draw.text((col_x[3] + col_widths[3] - 10, y + row_height//2 + 5), f"¥{discounted_total:,}",
             font=font_title, fill=(44, 44, 44), anchor='rm')
    y += row_height + 30

    # 备注说明
    notes_y = y + 10
    draw.text((60, notes_y), "备注说明：", font=font_bold, fill=(0, 0, 0))
    notes_y += 35

    notes = [
        "1. 以上报价为含税价格",
        "2. 呼和浩特市内导播服务含转播车使用",
        "3. 外地服务运费按往返里程计算（3元/公里），不含过路费",
        "4. 所有设备均为专业级影视设备（Sony Z280/FX6）",
        "5. 活动花絮包含成片 60 秒和 30 秒两个版本",
        "6. 照片直播含摄影师拍摄及直播平台使用",
        "7. 报价有效期：30天",
    ]

    for note in notes:
        draw.text((60, notes_y), note, font=font_small, fill=(100, 100, 100))
        notes_y += 26

    # 底部装饰线
    footer_y = height - 120
    draw.line([(40, footer_y), (width-40, footer_y)], fill=(224, 224, 224), width=2)

    # 联系方式
    contact_y = footer_y + 30
    draw.text((width//2, contact_y), "内蒙古坦尼克文化传媒有限公司",
             font=font_bold, fill=(0, 0, 0), anchor='mm')
    contact_y += 35
    draw.text((width//2, contact_y), "联系人：陈宇飞    电话：15848120854",
             font=font, fill=(100, 100, 100), anchor='mm')
    contact_y += 30
    draw.text((width//2, contact_y), "地址：呼和浩特市玉泉区锡林郭勒南路恩和大厦 16 楼",
             font=font_small, fill=(100, 100, 100), anchor='mm')

    # 保存到内存
    buffer = BytesIO()
    img.save(buffer, format='PNG', quality=95)
    buffer.seek(0)
    return buffer


st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #F4C430;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .section-title {
        font-size: 1.3rem;
        font-weight: bold;
        color: #F4C430;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid #F4C430;
    }
    .price-tag {
        font-size: 2rem;
        font-weight: bold;
        color: #F4C430;
        text-align: center;
        padding: 1rem;
        background: #2C2C2C;
        border-radius: 10px;
        margin: 1rem 0;
    }
    .result-box {
        background: #FFF4D6;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 5px solid #F4C430;
        margin: 1rem 0;
    }
    .stButton>button {
        background-color: #F4C430;
        color: #2C2C2C;
        font-weight: bold;
        border: none;
        padding: 0.75rem 2rem;
        border-radius: 8px;
        width: 100%;
    }
    .stButton>button:hover {
        background-color: #E5B520;
    }
    .info-text {
        font-size: 0.85rem;
        color: #666;
        margin-top: 0.3rem;
    }
    /* 截图模式样式 */
    .screenshot-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 40px;
        border-radius: 20px;
        box-shadow: 0 20px 60px rgba(0,0,0,0.3);
    }
    .screenshot-box {
        background: white;
        padding: 40px;
        border-radius: 15px;
        box-shadow: 0 10px 40px rgba(0,0,0,0.1);
    }
    .screenshot-header {
        text-align: center;
        border-bottom: 3px solid #F4C430;
        padding-bottom: 20px;
        margin-bottom: 30px;
    }
    .screenshot-company {
        font-size: 2.2rem;
        font-weight: bold;
        color: #F4C430;
        margin-bottom: 8px;
    }
    .screenshot-title {
        font-size: 1.3rem;
        color: #666;
    }
    .screenshot-info {
        background: #f8f9fa;
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 25px;
    }
    .screenshot-table {
        width: 100%;
        border-collapse: collapse;
        margin: 20px 0;
    }
    .screenshot-table th {
        background: #2C2C2C;
        color: #F4C430;
        padding: 15px 12px;
        text-align: left;
        font-weight: bold;
    }
    .screenshot-table td {
        padding: 12px;
        border-bottom: 1px solid #eee;
    }
    .screenshot-table tr:nth-child(even) {
        background: #f8f9fa;
    }
    .screenshot-total {
        background: #F4C430;
        color: #2C2C2C;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
        margin-top: 20px;
    }
    .screenshot-footer {
        text-align: center;
        margin-top: 30px;
        padding-top: 20px;
        border-top: 2px solid #eee;
        color: #666;
    }
    .screenshot-tip {
        background: #e8f4fd;
        border-left: 4px solid #2196F3;
        padding: 15px;
        margin-top: 20px;
        border-radius: 5px;
        color: #1976D2;
    }
</style>
""", unsafe_allow_html=True)

# 价格表
PRICING = {
    'Z280': {'name': 'Sony Z280 摄像', 'price': 1500, 'unit': '元/天'},
    'FX6': {'name': 'Sony FX6 摄像', 'price': 1800, 'unit': '元/天'},
    '摇臂': {'name': '摇臂摄像（含设备）', 'price': 2000, 'unit': '元/天'},
    '稳定器': {'name': '稳定器游机（含设备）', 'price': 1500, 'unit': '元/天'},
    '导播': {'name': '导播（含转播车）', 'price': 2500, 'unit': '元/天'},
    '推流': {'name': '直播推流', 'price': 1000, 'unit': '元/天'},
    '照片直播': {'name': '照片直播（含摄影师+平台）', 'price': 1500, 'unit': '元/场'},
    '花絮单机': {'name': '活动花絮-单机位（成片60s+30s）', 'price': 1500, 'unit': '元/场'},
    '花絮双机': {'name': '活动花絮-双机位（成片60s+30s）', 'price': 3000, 'unit': '元/场'},
}

# 头部
col1, col2, col3 = st.columns([1, 3, 1])
with col2:
    st.markdown('<div class="main-header">🎬 坦尼克导摄团队</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">专业导摄直播报价系统</div>', unsafe_allow_html=True)

# 创建两列布局
col_left, col_right = st.columns([1, 1])

with col_left:
    st.markdown('<div class="section-title">📋 基本信息</div>', unsafe_allow_html=True)

    # 客户信息
    customer = st.text_input("客户名称", placeholder="请输入客户公司名称")
    event_date = st.date_input("活动日期", datetime.now())
    days = st.number_input("活动天数", min_value=1, max_value=30, value=1)

    # 地点选择
    st.markdown('<div class="section-title">📍 活动地点</div>', unsafe_allow_html=True)
    location_type = st.radio("", ["呼和浩特市内", "外地"], horizontal=True)

    distance = 0
    if location_type == "外地":
        distance = st.number_input("距离呼和浩特多少公里（单程）", min_value=1, value=100)

    # 录制类型
    st.markdown('<div class="section-title">🎥 录制类型</div>', unsafe_allow_html=True)
    record_type = st.radio("", ["直播（含推流）", "录播（不含推流）"], horizontal=True)
    is_live = (record_type == "直播（含推流）")

    # 截图模式开关
    st.markdown('<div class="section-title">📸 截图模式</div>', unsafe_allow_html=True)
    screenshot_mode = st.checkbox("启用截图模式（隐藏表单，显示整洁报价）", value=False)

with col_right:
    st.markdown('<div class="section-title">📹 机位配置</div>', unsafe_allow_html=True)

    # 主力机型选择
    camera_type = st.radio(
        "主力机型",
        ["Z280（1500元/天）", "FX6（1800元/天）", "混合使用"],
        horizontal=True
    )

    # 根据选择显示不同的输入
    z280_count = 0
    fx6_count = 0

    if camera_type == "Z280（1500元/天）":
        z280_count = st.number_input("Z280 机位数量", min_value=0, max_value=20, value=3)
    elif camera_type == "FX6（1800元/天）":
        fx6_count = st.number_input("FX6 机位数量", min_value=0, max_value=20, value=0)
    else:  # 混合使用
        col_a, col_b = st.columns(2)
        with col_a:
            z280_count = st.number_input("Z280 机位", min_value=0, max_value=20, value=2)
        with col_b:
            fx6_count = st.number_input("FX6 机位", min_value=0, max_value=20, value=1)

    # 特殊机位
    摇臂_count = st.number_input("摇臂机位数量（2000元/天）", min_value=0, max_value=5, value=0)
    稳定器_count = st.number_input("稳定器游机数量（1500元/天）", min_value=0, max_value=5, value=0)

    # 附加服务
    st.markdown('<div class="section-title">✨ 附加服务</div>', unsafe_allow_html=True)

    照片直播_count = st.number_input("照片直播场次（1500元/场）", min_value=0, max_value=10, value=0)

    花絮_option = st.selectbox(
        "活动花絮",
        ["不需要", "单机位（1500元/场）", "双机位（3000元/场）"]
    )
    花絮单机_count = 1 if 花絮_option == "单机位（1500元/场）" else 0
    花絮双机_count = 1 if 花絮_option == "双机位（3000元/场）" else 0

    # 导播
    has_director = st.checkbox("需要导播（2500元/天）", value=True)

    # 折扣
    st.markdown('<div class="section-title">💰 折扣</div>', unsafe_allow_html=True)
    discount = st.slider("折扣", min_value=0.5, max_value=1.0, value=1.0, step=0.05, format="%.0f%%")
    discount = discount  # 已经是小数形式

# 计算报价按钮
st.markdown("<br>", unsafe_allow_html=True)
if st.button("🚀 生成报价", type="primary"):
    if not customer:
        st.error("请输入客户名称")
    else:
        # 计算价格
        items = []
        total = 0

        # 机位费用
        if z280_count > 0:
            price = PRICING['Z280']['price'] * z280_count * days
            items.append({
                '项目': f'Sony Z280 摄像',
                '规格': f'{z280_count} 机位 × {days} 天',
                '单价': PRICING['Z280']['price'],
                '小计': price
            })
            total += price

        if fx6_count > 0:
            price = PRICING['FX6']['price'] * fx6_count * days
            items.append({
                '项目': f'Sony FX6 摄像',
                '规格': f'{fx6_count} 机位 × {days} 天',
                '单价': PRICING['FX6']['price'],
                '小计': price
            })
            total += price

        if 摇臂_count > 0:
            price = PRICING['摇臂']['price'] * 摇臂_count * days
            items.append({
                '项目': '摇臂摄像（含设备）',
                '规格': f'{摇臂_count} 套 × {days} 天',
                '单价': PRICING['摇臂']['price'],
                '小计': price
            })
            total += price

        if 稳定器_count > 0:
            price = PRICING['稳定器']['price'] * 稳定器_count * days
            items.append({
                '项目': '稳定器游机（含设备）',
                '规格': f'{稳定器_count} 套 × {days} 天',
                '单价': PRICING['稳定器']['price'],
                '小计': price
            })
            total += price

        # 导播
        if has_director:
            price = PRICING['导播']['price'] * days
            note = '（含转播车）' if location_type == "呼和浩特市内" else '（外地运费另计）'
            items.append({
                '项目': f'导播{note}',
                '规格': f'{days} 天',
                '单价': PRICING['导播']['price'],
                '小计': price
            })
            total += price

        # 推流（直播才有）
        if is_live:
            price = PRICING['推流']['price'] * days
            items.append({
                '项目': '直播推流',
                '规格': f'{days} 天',
                '单价': PRICING['推流']['price'],
                '小计': price
            })
            total += price

        # 附加服务
        if 照片直播_count > 0:
            price = PRICING['照片直播']['price'] * 照片直播_count
            items.append({
                '项目': '照片直播（含摄影师+平台）',
                '规格': f'{照片直播_count} 场',
                '单价': PRICING['照片直播']['price'],
                '小计': price
            })
            total += price

        if 花絮单机_count > 0:
            price = PRICING['花絮单机']['price'] * 花絮单机_count
            items.append({
                '项目': '活动花絮-单机位（成片60s+30s）',
                '规格': f'{花絮单机_count} 场',
                '单价': PRICING['花絮单机']['price'],
                '小计': price
            })
            total += price

        if 花絮双机_count > 0:
            price = PRICING['花絮双机']['price'] * 花絮双机_count
            items.append({
                '项目': '活动花絮-双机位（成片60s+30s）',
                '规格': f'{花絮双机_count} 场',
                '单价': PRICING['花絮双机']['price'],
                '小计': price
            })
            total += price

        # 外地运费（往返）
        if distance > 0:
            transport_fee = distance * 3 * 2
            items.append({
                '项目': '外地运费（往返）',
                '规格': f'{distance} 公里 × 2',
                '单价': 3,
                '小计': transport_fee
            })
            total += transport_fee

        # 折扣
        subtotal = total
        if discount < 1:
            discounted_total = int(total * discount)
            discount_amount = total - discounted_total
        else:
            discounted_total = total
            discount_amount = 0

        # 显示结果
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="result-box">', unsafe_allow_html=True)

        col_r1, col_r2 = st.columns([2, 1])
        with col_r1:
            st.markdown(f"**客户：** {customer}")
            st.markdown(f"**日期：** {event_date.strftime('%Y年%m月%d日')}")
            st.markdown(f"**地点：** {location_type}{f'（距{distance}公里）' if distance > 0 else ''}")
            st.markdown(f"**类型：** {'直播' if is_live else '录播'} | **天数：** {days} 天")

        with col_r2:
            if discount < 1:
                st.markdown(f"<div style='text-align:right; color:#999; text-decoration:line-through;'>合计：¥{subtotal:,}</div>", unsafe_allow_html=True)
                st.markdown(f"<div style='text-align:right; color:#F4C430; font-size:1.2rem; font-weight:bold;'>¥{discounted_total:,}</div>", unsafe_allow_html=True)
            else:
                st.markdown(f"<div class='price-tag'>¥{discounted_total:,}</div>", unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

        # 报价明细表
        st.markdown('<div class="section-title">📋 报价明细</div>', unsafe_allow_html=True)

        import pandas as pd
        df = pd.DataFrame(items)
        df['单价'] = df['单价'].apply(lambda x: f"¥{x:,}")
        df['小计'] = df['小计'].apply(lambda x: f"¥{x:,}")
        st.table(df)

        # 备注
        st.markdown('<div class="section-title">📝 备注说明</div>', unsafe_allow_html=True)
        st.markdown("""
        - 以上报价为含税价格
        - 呼和浩特市内导播服务含转播车使用
        - 外地服务运费按往返里程计算（3元/公里），不含过路费
        - 所有设备均为专业级影视设备（Sony Z280/FX6）
        - 活动花絮包含成片 60 秒和 30 秒两个版本
        - 照片直播含摄影师拍摄及直播平台使用
        - 报价有效期：30天
        """)

        # 联系方式
        st.markdown('<div class="section-title">📞 联系我们</div>', unsafe_allow_html=True)
        st.markdown("""
        **内蒙古坦尼克文化传媒有限公司**
        - 联系人：陈宇飞
        - 电话：15848120854
        - 地址：呼和浩特市玉泉区锡林郭勒南路恩和大厦 16 楼
        """)

        # 导出按钮区域
        st.markdown('<div class="section-title">📤 导出报价</div>', unsafe_allow_html=True)
        col_export1, col_export2 = st.columns(2)

        with col_export1:
            # JSON导出
            quote_data = {
                'customer': customer,
                'date': event_date.strftime('%Y-%m-%d'),
                'total': discounted_total,
                'items': items
            }
            st.download_button(
                label="📥 导出 JSON",
                data=json.dumps(quote_data, ensure_ascii=False, indent=2),
                file_name=f"坦尼克报价_{customer}_{datetime.now().strftime('%Y%m%d')}.json",
                mime="application/json"
            )

        with col_export2:
            # 图片导出
            img_buffer = generate_quote_image(
                customer=customer,
                event_date=event_date,
                location_type=location_type,
                distance=distance,
                is_live=is_live,
                days=days,
                items=items,
                subtotal=subtotal,
                discount=discount,
                discounted_total=discounted_total
            )
            st.download_button(
                label="🖼️ 导出图片",
                data=img_buffer,
                file_name=f"坦尼克报价单_{customer}_{datetime.now().strftime('%Y%m%d')}.png",
                mime="image/png"
            )

        # 截图模式专用视图
        if screenshot_mode:
            import streamlit.components.v1 as components

            # 构建表格行 HTML
            table_rows = ""
            for item in items:
                table_rows += f"""
                    <tr>
                        <td>{item['项目']}</td>
                        <td>{item['规格']}</td>
                        <td style="text-align:right">¥{item['单价']:,}</td>
                        <td style="text-align:right">¥{item['小计']:,}</td>
                    </tr>
                """

            # 合计行
            table_rows += f"""
                <tr style="background:#f0f0f0;font-weight:bold">
                    <td colspan="3" style="text-align:right">合计</td>
                    <td style="text-align:right">¥{subtotal:,}</td>
                </tr>
            """

            # 折扣行
            discount_row = ""
            if discount < 1:
                discount_row = f"""
                    <tr style="color:#e74c3c">
                        <td colspan="3" style="text-align:right">折扣 ({discount*10:.1f}折)</td>
                        <td style="text-align:right">-¥{discount_amount:,}</td>
                    </tr>
                """

            # 完整 HTML
            screenshot_html = f"""
            <!DOCTYPE html>
            <html>
            <head>
            <meta charset="utf-8">
            <style>
                body {{ margin: 0; padding: 20px; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', sans-serif; }}
                .screenshot-container {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    padding: 40px;
                    border-radius: 20px;
                    box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                    max-width: 800px;
                    margin: 0 auto;
                }}
                .screenshot-box {{
                    background: white;
                    padding: 40px;
                    border-radius: 15px;
                    box-shadow: 0 10px 40px rgba(0,0,0,0.1);
                }}
                .screenshot-header {{
                    text-align: center;
                    border-bottom: 3px solid #F4C430;
                    padding-bottom: 20px;
                    margin-bottom: 30px;
                }}
                .screenshot-company {{
                    font-size: 2.2rem;
                    font-weight: bold;
                    color: #F4C430;
                    margin-bottom: 8px;
                }}
                .screenshot-title {{
                    font-size: 1.3rem;
                    color: #666;
                }}
                .screenshot-info {{
                    background: #f8f9fa;
                    padding: 20px;
                    border-radius: 10px;
                    margin-bottom: 25px;
                }}
                .screenshot-info table {{ width: 100%; border-collapse: collapse; }}
                .screenshot-info td {{ padding: 8px 0; border-bottom: 1px solid #eee; }}
                .screenshot-info tr:last-child td {{ border-bottom: none; }}
                .screenshot-table {{
                    width: 100%;
                    border-collapse: collapse;
                    margin: 20px 0;
                }}
                .screenshot-table th {{
                    background: #2C2C2C;
                    color: #F4C430;
                    padding: 15px 12px;
                    text-align: left;
                    font-weight: bold;
                }}
                .screenshot-table td {{
                    padding: 12px;
                    border-bottom: 1px solid #eee;
                }}
                .screenshot-table tr:nth-child(even) {{
                    background: #f8f9fa;
                }}
                .screenshot-total {{
                    background: #F4C430;
                    color: #2C2C2C;
                    padding: 20px;
                    border-radius: 10px;
                    text-align: center;
                    margin-top: 20px;
                }}
                .screenshot-total-label {{ font-size: 1.1rem; margin-bottom: 5px; }}
                .screenshot-total-amount {{ font-size: 2.5rem; font-weight: bold; }}
                .screenshot-footer {{
                    text-align: center;
                    margin-top: 30px;
                    padding-top: 20px;
                    border-top: 2px solid #eee;
                    color: #666;
                }}
                .screenshot-notes {{
                    margin-top: 25px;
                    padding: 15px;
                    background: #fff9e6;
                    border-radius: 8px;
                    font-size: 0.9rem;
                    color: #666;
                    line-height: 1.8;
                }}
            </style>
            </head>
            <body>
            <div class="screenshot-container">
                <div class="screenshot-box">
                    <div class="screenshot-header">
                        <div class="screenshot-company">🎬 坦尼克导摄团队</div>
                        <div class="screenshot-title">导摄直播服务报价单</div>
                    </div>

                    <div class="screenshot-info">
                        <table>
                            <tr><td style="color:#666;width:100px">客户名称</td><td style="font-weight:bold">{customer}</td></tr>
                            <tr><td style="color:#666">活动日期</td><td>{event_date.strftime('%Y年%m月%d日')}</td></tr>
                            <tr><td style="color:#666">活动地点</td><td>{location_type + ('（距' + str(distance) + '公里）' if distance > 0 else '')}</td></tr>
                            <tr><td style="color:#666">服务类型</td><td>{'直播' if is_live else '录播'}</td></tr>
                            <tr><td style="color:#666">服务天数</td><td>{days} 天</td></tr>
                        </table>
                    </div>

                    <table class="screenshot-table">
                        <tr>
                            <th>项目</th>
                            <th>规格</th>
                            <th style="text-align:right">单价</th>
                            <th style="text-align:right">小计</th>
                        </tr>
                        {table_rows}
                        {discount_row}
                    </table>

                    <div class="screenshot-total">
                        <div class="screenshot-total-label">最终报价</div>
                        <div class="screenshot-total-amount">¥{discounted_total:,}</div>
                    </div>

                    <div class="screenshot-notes">
                        <strong>备注说明：</strong><br>
                        1. 以上报价为含税价格<br>
                        2. 呼和浩特市内导播服务含转播车使用<br>
                        3. 外地服务运费按往返里程计算（3元/公里），不含过路费<br>
                        4. 所有设备均为专业级影视设备（Sony Z280/FX6）<br>
                        5. 活动花絮包含成片 60 秒和 30 秒两个版本<br>
                        6. 照片直播含摄影师拍摄及直播平台使用<br>
                        7. 报价有效期：30天
                    </div>

                    <div class="screenshot-footer">
                        <div style="font-size:1.1rem;font-weight:bold;margin-bottom:10px">内蒙古坦尼克文化传媒有限公司</div>
                        <div>联系人：陈宇飞 | 电话：15848120854</div>
                        <div style="font-size:0.85rem;margin-top:5px">地址：呼和浩特市玉泉区锡林郭勒南路恩和大厦 16 楼</div>
                    </div>
                </div>
            </div>
            </body>
            </html>
            """

            st.markdown("<br><br>", unsafe_allow_html=True)
            st.info("💡 截图提示：请使用截图工具截取下方报价单，建议截取完整区域")
            # 设置足够大的高度确保所有内容显示
            components.html(screenshot_html, height=1200, scrolling=True)

# 页脚
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("<div style='text-align:center; color:#999; font-size:0.8rem;'>© 2026 坦尼克导摄团队 | 专业导摄直播服务</div>", unsafe_allow_html=True)
