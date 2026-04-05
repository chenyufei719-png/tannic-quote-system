#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
坦尼克导摄团队 - Web报价系统（部署版）
使用 Streamlit 构建，支持PDF导出（修复中文字体）
"""

import streamlit as st
from datetime import datetime
import json
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os
import urllib.request
import ssl

# 页面配置
st.set_page_config(
    page_title="坦尼克导摄报价系统",
    page_icon="🎬",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# 下载思源黑体字体（使用备用源）
@st.cache_resource
def download_chinese_font():
    """下载思源黑体字体文件"""
    font_dir = os.path.expanduser("~/.fonts")
    font_path = os.path.join(font_dir, "SourceHanSansCN-Regular.otf")

    if os.path.exists(font_path):
        return font_path

    try:
        os.makedirs(font_dir, exist_ok=True)
        # 使用阿里云 CDN 的思源黑体（国内访问更快）
        urls = [
            "https://cdn.jsdelivr.net/npm/noto-sans-cjk-sc@1.0.0/fonts/NotoSansCJKsc-Regular.otf",
            "https://github.com/notofonts/noto-cjk/raw/main/Sans/OTF/SimplifiedChinese/NotoSansCJKsc-Regular.otf",
        ]

        for url in urls:
            try:
                # 禁用 SSL 验证（某些环境需要）
                ctx = ssl.create_default_context()
                ctx.check_hostname = False
                ctx.verify_mode = ssl.CERT_NONE

                with urllib.request.urlopen(url, context=ctx, timeout=30) as response:
                    with open(font_path, 'wb') as f:
                        f.write(response.read())
                return font_path
            except Exception as e:
                continue

        return None
    except Exception as e:
        st.error(f"字体下载失败: {e}")
        return None

# PDF生成函数
def generate_pdf(customer, event_date, location_type, distance, is_live, days, items, subtotal, discount, discounted_total):
    """生成PDF报价单（支持中文）"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm
    )

    # 尝试注册中文字体
    font_name = 'Chinese'
    font_loaded = False

    # 1. 首先尝试下载字体
    downloaded_font = download_chinese_font()
    if downloaded_font:
        try:
            pdfmetrics.registerFont(TTFont(font_name, downloaded_font))
            font_loaded = True
        except:
            pass

    # 2. 如果下载失败，尝试系统字体
    if not font_loaded:
        system_fonts = [
            '/System/Library/Fonts/PingFang.ttc',
            '/System/Library/Fonts/STHeiti Light.ttc',
            '/Library/Fonts/Arial Unicode.ttf',
            '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',
            '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
        ]
        for font_path in system_fonts:
            if os.path.exists(font_path):
                try:
                    pdfmetrics.registerFont(TTFont(font_name, font_path))
                    font_loaded = True
                    break
                except:
                    continue

    # 3. 如果都没有，使用 Helvetica（会乱码，但至少能生成）
    if not font_loaded:
        font_name = 'Helvetica-Bold'

    styles = getSampleStyleSheet()

    # 自定义样式
    styles.add(ParagraphStyle(
        name='CompanyTitle',
        fontName=font_name,
        fontSize=24,
        textColor=colors.HexColor('#F4C430'),
        alignment=TA_CENTER,
        spaceAfter=6,
        leading=30
    ))

    styles.add(ParagraphStyle(
        name='SubTitle',
        fontName=font_name,
        fontSize=14,
        textColor=colors.HexColor('#333333'),
        alignment=TA_CENTER,
        spaceAfter=16,
        leading=20
    ))

    styles.add(ParagraphStyle(
        name='SectionTitle',
        fontName=font_name,
        fontSize=12,
        textColor=colors.HexColor('#F4C430'),
        alignment=TA_LEFT,
        spaceBefore=10,
        spaceAfter=6,
        leading=16,
    ))

    styles.add(ParagraphStyle(
        name='NormalText',
        fontName=font_name,
        fontSize=10,
        textColor=colors.HexColor('#333333'),
        alignment=TA_LEFT,
    ))

    story = []

    # 标题
    story.append(Paragraph("坦尼克导摄团队", styles['CompanyTitle']))
    story.append(Paragraph("导摄直播服务报价单", styles['SubTitle']))
    story.append(Spacer(1, 0.5*cm))

    # 基本信息
    story.append(Paragraph("基本信息", styles['SectionTitle']))
    info_data = [
        ['客户名称', customer],
        ['活动日期', event_date.strftime('%Y年%m月%d日')],
        ['活动地点', location_type + (f'（距{distance}公里）' if distance > 0 else '')],
        ['服务类型', '直播' if is_live else '录播'],
        ['服务天数', f'{days} 天'],
    ]

    info_table = Table(info_data, colWidths=[4*cm, 13*cm])
    info_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), font_name),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#333333')),
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#F5F5F5')),
        ('ALIGN', (0, 0), (0, -1), 'CENTER'),
        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E0E0E0')),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 0.5*cm))

    # 报价明细
    story.append(Paragraph("报价明细", styles['SectionTitle']))

    table_data = [['项目', '规格', '单价', '小计']]
    for item in items:
        table_data.append([
            item['项目'],
            item['规格'],
            f"¥{item['单价']:,}",
            f"¥{item['小计']:,}"
        ])

    table_data.append(['', '', '合计', f"¥{subtotal:,}"])

    if discount < 1:
        discount_amount = subtotal - discounted_total
        table_data.append(['', '', f"折扣 ({discount * 10:.1f}折)", f"-¥{discount_amount:,}"])

    table_data.append(['', '', '最终报价', f"¥{discounted_total:,}"])

    items_table = Table(table_data, colWidths=[6*cm, 5*cm, 3*cm, 3*cm])
    items_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), font_name),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#333333')),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (2, 0), (-1, -1), 'RIGHT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4A4A4A')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('BACKGROUND', (0, -3), (-1, -3), colors.HexColor('#F5F5F5')),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#F4C430')),
        ('TEXTCOLOR', (0, -1), (-1, -1), colors.HexColor('#2C2C2C')),
        ('FONTNAME', (0, -1), (-1, -1), font_name),
        ('FONTSIZE', (0, -1), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E0E0E0')),
        ('LINEABOVE', (0, -1), (-1, -1), 2, colors.HexColor('#2C2C2C')),
    ]))
    story.append(items_table)
    story.append(Spacer(1, 0.5*cm))

    # 备注
    story.append(Paragraph("备注说明", styles['SectionTitle']))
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
        story.append(Paragraph(note, styles['NormalText']))

    story.append(Spacer(1, 1*cm))

    # 联系方式
    story.append(Paragraph("联系我们", styles['SectionTitle']))
    story.append(Paragraph("内蒙古坦尼克文化传媒有限公司", styles['NormalText']))
    story.append(Paragraph("联系人：陈宇飞", styles['NormalText']))
    story.append(Paragraph("电话：15848120854", styles['NormalText']))
    story.append(Paragraph("地址：呼和浩特市玉泉区锡林郭勒南路恩和大厦 16 楼", styles['NormalText']))

    doc.build(story)
    buffer.seek(0)
    return buffer


# 自定义样式 - 坦尼克黄黑配色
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

    customer = st.text_input("客户名称", placeholder="请输入客户公司名称")
    event_date = st.date_input("活动日期", datetime.now())
    days = st.number_input("活动天数", min_value=1, max_value=30, value=1)

    st.markdown('<div class="section-title">📍 活动地点</div>', unsafe_allow_html=True)
    location_type = st.radio("", ["呼和浩特市内", "外地"], horizontal=True)

    distance = 0
    if location_type == "外地":
        distance = st.number_input("距离呼和浩特多少公里（单程）", min_value=1, value=100)

    st.markdown('<div class="section-title">🎥 录制类型</div>', unsafe_allow_html=True)
    record_type = st.radio("", ["直播（含推流）", "录播（不含推流）"], horizontal=True)
    is_live = (record_type == "直播（含推流）")

with col_right:
    st.markdown('<div class="section-title">📹 机位配置</div>', unsafe_allow_html=True)

    camera_type = st.radio(
        "主力机型",
        ["Z280", "FX6", "混合使用"],
        horizontal=True
    )

    z280_count = 0
    fx6_count = 0

    if camera_type == "Z280":
        z280_count = st.number_input("Z280 机位数量", min_value=0, max_value=20, value=3)
    elif camera_type == "FX6":
        fx6_count = st.number_input("FX6 机位数量", min_value=0, max_value=20, value=0)
    else:
        col_a, col_b = st.columns(2)
        with col_a:
            z280_count = st.number_input("Z280 机位", min_value=0, max_value=20, value=2)
        with col_b:
            fx6_count = st.number_input("FX6 机位", min_value=0, max_value=20, value=1)

    摇臂_count = st.number_input("摇臂机位数量", min_value=0, max_value=5, value=0)
    稳定器_count = st.number_input("稳定器游机数量", min_value=0, max_value=5, value=0)

    st.markdown('<div class="section-title">✨ 附加服务</div>', unsafe_allow_html=True)

    照片直播_count = st.number_input("照片直播场次", min_value=0, max_value=10, value=0)

    花絮_option = st.selectbox(
        "活动花絮",
        ["不需要", "单机位", "双机位"]
    )
    花絮单机_count = 1 if 花絮_option == "单机位" else 0
    花絮双机_count = 1 if 花絮_option == "双机位" else 0

    has_director = st.checkbox("需要导播", value=True)

    st.markdown('<div class="section-title">💰 折扣</div>', unsafe_allow_html=True)
    discount = st.slider("折扣", min_value=0.5, max_value=1.0, value=1.0, step=0.05, format="%.0f%%")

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
                '项目': PRICING['Z280']['name'],
                '规格': f'{z280_count} 机位 × {days} 天',
                '单价': PRICING['Z280']['price'],
                '小计': price
            })
            total += price

        if fx6_count > 0:
            price = PRICING['FX6']['price'] * fx6_count * days
            items.append({
                '项目': PRICING['FX6']['name'],
                '规格': f'{fx6_count} 机位 × {days} 天',
                '单价': PRICING['FX6']['price'],
                '小计': price
            })
            total += price

        if 摇臂_count > 0:
            price = PRICING['摇臂']['price'] * 摇臂_count * days
            items.append({
                '项目': PRICING['摇臂']['name'],
                '规格': f'{摇臂_count} 套 × {days} 天',
                '单价': PRICING['摇臂']['price'],
                '小计': price
            })
            total += price

        if 稳定器_count > 0:
            price = PRICING['稳定器']['price'] * 稳定器_count * days
            items.append({
                '项目': PRICING['稳定器']['name'],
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
                '项目': f"{PRICING['导播']['name']}{note}",
                '规格': f'{days} 天',
                '单价': PRICING['导播']['price'],
                '小计': price
            })
            total += price

        # 推流（直播才有）
        if is_live:
            price = PRICING['推流']['price'] * days
            items.append({
                '项目': PRICING['推流']['name'],
                '规格': f'{days} 天',
                '单价': PRICING['推流']['price'],
                '小计': price
            })
            total += price

        # 附加服务
        if 照片直播_count > 0:
            price = PRICING['照片直播']['price'] * 照片直播_count
            items.append({
                '项目': PRICING['照片直播']['name'],
                '规格': f'{照片直播_count} 场',
                '单价': PRICING['照片直播']['price'],
                '小计': price
            })
            total += price

        if 花絮单机_count > 0:
            price = PRICING['花絮单机']['price'] * 花絮单机_count
            items.append({
                '项目': PRICING['花絮单机']['name'],
                '规格': f'{花絮单机_count} 场',
                '单价': PRICING['花絮单机']['price'],
                '小计': price
            })
            total += price

        if 花絮双机_count > 0:
            price = PRICING['花絮双机']['price'] * 花絮双机_count
            items.append({
                '项目': PRICING['花絮双机']['name'],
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
                st.markdown(f"<div style='text-align:right; color:#F4C430; font-size:1.5rem; font-weight:bold;'>¥{discounted_total:,}</div>", unsafe_allow_html=True)
            else:
                st.markdown(f"<div class='price-tag'>¥{discounted_total:,}</div>", unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

        # 报价明细表
        st.markdown('<div class="section-title">📋 报价明细</div>', unsafe_allow_html=True)

        import pandas as pd
        df = pd.DataFrame(items)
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
            # PDF导出
            try:
                pdf_buffer = generate_pdf(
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
                    label="📄 导出 PDF",
                    data=pdf_buffer,
                    file_name=f"坦尼克报价单_{customer}_{datetime.now().strftime('%Y%m%d')}.pdf",
                    mime="application/pdf"
                )
            except Exception as e:
                st.error(f"PDF生成失败: {e}")
                st.info("请尝试使用 JSON 导出或截图保存报价")

# 页脚
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("<div style='text-align:center; color:#999; font-size:0.8rem;'>© 2026 坦尼克导摄团队 | 专业导摄直播服务</div>", unsafe_allow_html=True)
