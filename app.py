"""
小米全屋智能自动报价系统
基于 Streamlit，支持电脑和手机访问
"""

import streamlit as st
import pandas as pd
from datetime import datetime
from products import PRODUCTS, MODULE_ROOM_RULES
from templates import AREA_OPTIONS, get_rooms_by_area, estimate_installation

st.set_page_config(
    page_title="小米全屋智能报价系统",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ============== CSS 样式 ==============
st.markdown("""
<style>
.main-title { text-align: center; color: #FF6900; font-size: 2.2rem; font-weight: bold; margin-bottom: 0.3rem; }
.sub-title { text-align: center; color: #666; font-size: 0.95rem; margin-bottom: 1.5rem; }
.card { background: #f8f9fa; border-radius: 12px; padding: 16px; margin-bottom: 12px; border-left: 4px solid #FF6900; }
.price-big { color: #FF6900; font-size: 2rem; font-weight: bold; }
.module-header { color: #333; font-size: 1.1rem; font-weight: 600; margin-bottom: 8px; }
.footer { text-align: center; color: #999; font-size: 0.8rem; margin-top: 2rem; }
table { font-size: 0.9rem !important; }
@media (max-width: 768px) {
    .main-title { font-size: 1.5rem; }
    .price-big { font-size: 1.5rem; }
}
</style>
""", unsafe_allow_html=True)

# ============== 初始化 Session State ==============
if "quote_items" not in st.session_state:
    st.session_state.quote_items = []
if "customer_name" not in st.session_state:
    st.session_state.customer_name = ""
if "customer_phone" not in st.session_state:
    st.session_state.customer_phone = ""
if "customer_address" not in st.session_state:
    st.session_state.customer_address = ""

# ============== 工具函数 ==============
def calculate_module_cost(module_name, level, room_config):
    """计算单个模块在某个档位的成本"""
    installations = estimate_installation(room_config, module_name, MODULE_ROOM_RULES)
    products = PRODUCTS.get(module_name, {}).get(level, [])

    if not products or not installations:
        return [], 0

    items = []
    total = 0

    # 根据 product_type 匹配产品
    for inst in installations:
        ptype = inst["product_type"]
        qty = inst["quantity"]

        # 找到匹配的产品
        matched = None
        for p in products:
            if ptype in p["name"] or (
                ptype == "开关" and "开关" in p["name"]
            ) or (
                ptype == "灯具" and ("灯" in p["name"] or "灯泡" in p["name"])
            ) or (
                ptype == "电机" and "电机" in p["name"]
            ) or (
                ptype == "轨道" and "轨道" in p["name"]
            ) or (
                ptype == "门锁" and "门锁" in p["name"]
            ) or (
                ptype == "摄像机" and "摄像机" in p["name"]
            ) or (
                ptype == "人体传感器" and "人体" in p["name"]
            ) or (
                ptype == "门窗传感器" and "门窗" in p["name"]
            ) or (
                ptype == "烟感" and "烟感" in p["name"]
            ) or (
                ptype == "水浸" and "水浸" in p["name"]
            ) or (
                ptype == "空调伴侣" and "空调伴侣" in p["name"]
            ) or (
                ptype == "温湿度" and "温湿度" in p["name"]
            ) or (
                ptype == "音箱" and "音箱" in p["name"]
            ) or (
                ptype == "智能插座" and "智能插座" in p["name"]
            ):
                matched = p
                break

        # 如果没精确匹配，取第一个可用的
        if matched is None:
            # 按类型模糊匹配
            for p in products:
                if ptype in p["name"]:
                    matched = p
                    break
            if matched is None:
                matched = products[0]  # 兜底

        subtotal = matched["price"] * qty
        items.append({
            "module": module_name,
            "level": level,
            "room": inst["room_type"],
            "product": matched["name"],
            "unit_price": matched["price"],
            "unit": matched["unit"],
            "quantity": qty,
            "subtotal": subtotal,
        })
        total += subtotal

    return items, total


def generate_pdf_content():
    """生成报价单 HTML 内容（用于打印/PDF）"""
    if not st.session_state.quote_items:
        return "<p>暂无报价内容</p>"

    df = pd.DataFrame(st.session_state.quote_items)
    grand_total = df["subtotal"].sum()

    rows = ""
    for _, row in df.iterrows():
        rows += f"""
        <tr>
            <td style="border:1px solid #ddd;padding:8px;">{row['module']}</td>
            <td style="border:1px solid #ddd;padding:8px;">{row['level']}</td>
            <td style="border:1px solid #ddd;padding:8px;">{row['room']}</td>
            <td style="border:1px solid #ddd;padding:8px;">{row['product']}</td>
            <td style="border:1px solid #ddd;padding:8px;text-align:right;">{row['unit_price']}</td>
            <td style="border:1px solid #ddd;padding:8px;text-align:center;">{row['quantity']}</td>
            <td style="border:1px solid #ddd;padding:8px;text-align:right;">{row['subtotal']}</td>
        </tr>
        """

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>报价单</title>
        <style>
            body {{ font-family: 'Microsoft YaHei', 'SimHei', sans-serif; margin: 40px; color: #333; }}
            .header {{ text-align: center; border-bottom: 3px solid #FF6900; padding-bottom: 20px; margin-bottom: 30px; }}
            .header h1 {{ color: #FF6900; margin: 0; }}
            .info {{ margin-bottom: 20px; line-height: 1.8; }}
            .info label {{ font-weight: bold; display: inline-block; width: 80px; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 20px; font-size: 14px; }}
            th {{ background: #FF6900; color: white; padding: 10px; text-align: left; }}
            td {{ border: 1px solid #ddd; padding: 8px; }}
            tr:nth-child(even) {{ background: #f9f9f9; }}
            .total {{ text-align: right; font-size: 18px; font-weight: bold; color: #FF6900; margin-top: 20px; }}
            .footer {{ text-align: center; color: #999; margin-top: 40px; font-size: 12px; }}
            .note {{ background: #fff3e0; border-left: 4px solid #FF6900; padding: 12px; margin-top: 20px; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>🏠 小米全屋智能报价单</h1>
            <p>专业智能家居解决方案</p>
        </div>
        <div class="info">
            <p><label>客户姓名：</label>{st.session_state.customer_name or '—'}</p>
            <p><label>联系电话：</label>{st.session_state.customer_phone or '—'}</p>
            <p><label>项目地址：</label>{st.session_state.customer_address or '—'}</p>
            <p><label>报价日期：</label>{datetime.now().strftime('%Y年%m月%d日')}</p>
            <p><label>报价编号：</label>{datetime.now().strftime('%Y%m%d%H%M%S')}</p>
        </div>
        <table>
            <thead>
                <tr>
                    <th>功能模块</th>
                    <th>产品档位</th>
                    <th>安装位置</th>
                    <th>产品名称</th>
                    <th style="text-align:right;">单价(元)</th>
                    <th style="text-align:center;">数量</th>
                    <th style="text-align:right;">小计(元)</th>
                </tr>
            </thead>
            <tbody>
                {rows}
            </tbody>
        </table>
        <div class="total">合计：¥ {grand_total:,.0f} 元</div>
        <div class="note">
            <strong>备注说明：</strong><br>
            1. 以上报价含产品费用，不含安装调试费（安装费一般为产品总价的15%-20%）；<br>
            2. 窗帘轨道按标准长度计算，超长部分按实际测量另行计费；<br>
            3. 具体方案以现场勘测后为准，本报价仅供参考；<br>
            4. 产品享受小米/米家官方质保。
        </div>
        <div class="footer">
            本报价单由小米全屋智能报价系统自动生成<br>
            {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        </div>
    </body>
    </html>
    """
    return html


# ============== 页面标题 ==============
st.markdown('<div class="main-title">🏠 小米全屋智能报价系统</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">智能选型 · 自动计算 · 一键出单</div>', unsafe_allow_html=True)

# ============== 客户信息 ==============
with st.expander("📋 客户信息", expanded=True):
    col1, col2, col3 = st.columns(3)
    with col1:
        st.session_state.customer_name = st.text_input("客户姓名", value=st.session_state.customer_name)
    with col2:
        st.session_state.customer_phone = st.text_input("联系电话", value=st.session_state.customer_phone)
    with col3:
        st.session_state.customer_address = st.text_input("项目地址", value=st.session_state.customer_address)

# ============== 房屋信息 ==============
with st.expander("🏠 房屋信息", expanded=True):
    col_area, col_custom = st.columns([1, 1])

    with col_area:
        area_option = st.selectbox(
            "选择房屋面积",
            AREA_OPTIONS,
            index=3,
            help="根据面积自动估算房间数量",
        )

    room_config = get_rooms_by_area(area_option)

    with col_custom:
        st.markdown("**房间数量确认**（可手动调整）")
        custom_rooms = {}
        room_cols = st.columns(4)
        room_types = list(room_config.keys())
        for i, rt in enumerate(room_types):
            with room_cols[i % 4]:
                custom_rooms[rt] = st.number_input(
                    rt, min_value=0, max_value=10,
                    value=room_config[rt], key=f"room_{rt}"
                )

# ============== 功能模块选择 ==============
with st.expander("⚙️ 功能模块配置", expanded=True):
    st.markdown("选择需要的功能模块和对应档位")

    module_selections = {}
    cols = st.columns(3)
    for i, module_name in enumerate(PRODUCTS.keys()):
        with cols[i % 3]:
            st.markdown(f"<div class='module-header'>{module_name}</div>", unsafe_allow_html=True)

            enabled = st.checkbox(f"启用{module_name}", value=True, key=f"enable_{module_name}")

            if enabled:
                level = st.radio(
                    f"{module_name}档位",
                    ["基础版", "标准版", "旗舰版"],
                    index=1,
                    key=f"level_{module_name}",
                    horizontal=True,
                )
                module_selections[module_name] = level
            else:
                module_selections[module_name] = None

# ============== 计算按钮 ==============
col_calc, col_clear = st.columns([1, 1])
with col_calc:
    if st.button("🧮 生成报价", type="primary", use_container_width=True):
        all_items = []
        for module_name, level in module_selections.items():
            if level:
                items, cost = calculate_module_cost(module_name, level, custom_rooms)
                all_items.extend(items)

        st.session_state.quote_items = all_items

        if all_items:
            st.success(f"报价生成成功！共 {len(all_items)} 项产品")
        else:
            st.warning("未选择任何功能模块，请至少启用一个模块")

with col_clear:
    if st.button("🗑️ 清空报价", use_container_width=True):
        st.session_state.quote_items = []
        st.rerun()

st.divider()

# ============== 报价结果展示 ==============
if st.session_state.quote_items:
    df = pd.DataFrame(st.session_state.quote_items)
    grand_total = df["subtotal"].sum()

    # 统计信息
    st.markdown(f"""
    <div style="text-align:center;padding:20px;background:linear-gradient(135deg,#FF690022,#FF690011);border-radius:12px;margin-bottom:20px;">
        <div style="font-size:1rem;color:#666;">报价总额</div>
        <div class="price-big">¥ {grand_total:,.0f}</div>
        <div style="font-size:0.85rem;color:#999;">共 {len(df)} 项产品 · 不含安装费</div>
    </div>
    """, unsafe_allow_html=True)

    # 模块汇总
    module_summary = df.groupby(["module", "level"]).agg({
        "subtotal": "sum",
        "quantity": "sum",
    }).reset_index()
    module_summary.columns = ["功能模块", "档位", "小计(元)", "数量"]

    col_left, col_right = st.columns([1, 1])
    with col_left:
        st.markdown("**📊 按模块汇总**")
        st.dataframe(module_summary, use_container_width=True, hide_index=True)

    with col_right:
        st.markdown("**📈 模块占比**")
        pie_data = module_summary.groupby("功能模块")["小计(元)"].sum().reset_index()
        import plotly.express as px
        fig = px.pie(pie_data, values="小计(元)", names="功能模块", hole=0.4,
                     color_discrete_sequence=px.colors.sequential.Oranges_r)
        fig.update_layout(showlegend=True, margin=dict(t=0, b=0, l=0, r=0),
                          height=280)
        st.plotly_chart(fig, use_container_width=True)

    # 详细清单
    st.markdown("**📋 产品详细清单**")
    display_df = df[["module", "level", "room", "product", "unit_price", "unit", "quantity", "subtotal"]].copy()
    display_df.columns = ["功能模块", "档位", "位置", "产品名称", "单价", "单位", "数量", "小计"]
    st.dataframe(display_df, use_container_width=True, hide_index=True)

    # 安装费估算
    install_rate = st.slider("安装调试费率", min_value=0.0, max_value=0.3, value=0.15, step=0.05,
                              format="%.0f%%", help="一般为产品总价的15%-20%")
    install_fee = grand_total * install_rate
    total_with_install = grand_total + install_fee

    st.markdown(f"""
    <div style="display:flex;justify-content:space-between;align-items:center;padding:15px;background:#f0f8ff;border-radius:8px;margin-top:10px;">
        <div>
            <div>产品费用：<strong>¥ {grand_total:,.0f}</strong></div>
            <div>安装调试费（{install_rate*100:.0f}%）：<strong>¥ {install_fee:,.0f}</strong></div>
        </div>
        <div style="text-align:right;">
            <div style="font-size:0.85rem;color:#666;">含安装总价</div>
            <div style="font-size:1.8rem;color:#FF6900;font-weight:bold;">¥ {total_with_install:,.0f}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # PDF 导出
    st.divider()
    st.markdown("**📄 导出报价单**")

    html_content = generate_pdf_content()

    col_pdf, col_html = st.columns(2)
    with col_pdf:
        try:
            import weasyprint
            pdf_bytes = weasyprint.HTML(string=html_content).write_pdf()
            st.download_button(
                label="⬇️ 下载 PDF 报价单",
                data=pdf_bytes,
                file_name=f"小米智能报价_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        except Exception:
            st.info("PDF 导出需要安装额外依赖，可使用下方 HTML 方式")

    with col_html:
        st.download_button(
            label="⬇️ 下载 HTML 报价单",
            data=html_content.encode("utf-8"),
            file_name=f"小米智能报价_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html",
            mime="text/html",
            use_container_width=True,
        )

    # 打印按钮
    st.markdown("""
    <button onclick="window.print()" style="
        width:100%;padding:10px 20px;background:#FF6900;color:white;
        border:none;border-radius:6px;cursor:pointer;font-size:1rem;margin-top:8px;
    ">🖨️ 打印报价单</button>
    """, unsafe_allow_html=True)

else:
    st.info("👆 配置好房屋信息和功能模块后，点击「生成报价」查看结果")

# ============== 页脚 ==============
st.markdown('<div class="footer">小米全屋智能报价系统 · 专为智能集成商设计</div>', unsafe_allow_html=True)
