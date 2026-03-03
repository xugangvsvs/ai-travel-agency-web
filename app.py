import streamlit as st
import asyncio
from ai_travel_agency import planner, cfo, tour_guide

st.set_page_config(page_title="AI 联合旅行社", page_icon="🌴")

st.title("✈️ AI 智能旅行规划助手")
st.caption("由规划师、财务总监和金牌导游为您服务")

# 侧边栏配置
with st.sidebar:
    st.header("⚙️ 偏好设置")

    # 1. 增加 Key 输入框
    user_key = st.text_input("🔑 输入 GitHub Token (可选)", type="password", help="如果不填，将使用系统默认额度")
    
    # 2. 如果用户填了 Key，动态更新全局的 Agent 客户端
    if user_key:
        openai_chat_client.api_key = user_key
        st.success("已切换为您的个人 Token")
        
    budget = st.slider("机票预算上限 ($)", 300, 2000, 1000)
    st.info("调低预算可以测试财务总监的严格程度哦！")

# 主界面输入
user_wish = st.text_input("你想去什么样的地方？", placeholder="例如：我想去好吃的很多的地方、或者想看海...")

if st.button("🌟 生成我的专属方案", use_container_width=True):
    async def run_ui_with_retry():
        max_attempts = 3  # 最多尝试 3 次，防止额度瞬间耗尽
        attempt = 0
        approved = False
        
        with st.status("AI 团队正在磋商方案...", expanded=True) as status:
            while not approved and attempt < max_attempts:
                attempt += 1
                st.write(f"🔄 **第 {attempt} 轮尝试...**")
                
                # 1. 规划师
                p_res = await planner.run(f"用户愿望：{user_wish}。请推荐目的地。")
                st.chat_message("assistant", avatar="🕵️").write(f"**规划师推荐：** {p_res.text}")
                
                # 2. 财务审核
                c_res = await cfo.run(f"预算上限 ${budget}。审核: {p_res.text}")
                
                if "APPROVED" in c_res.text.upper():
                    approved = True
                    st.chat_message("assistant", avatar="💰").write(f"✅ **财务总监：** 方案通过！")
                    
                    # 3. 导游
                    st.write("🚩 正在准备攻略...")
                    g_res = await tour_guide.run(f"目的地 {p_res.text} 已批准，请查天气并写攻略。")
                    
                    status.update(label="🎉 定制完成！", state="complete")
                    st.divider()
                    st.balloons()
                    st.markdown(g_res.text)
                else:
                    st.chat_message("assistant", avatar="💰").write(f"❌ **财务总监：** 太贵了，驳回！")
                    if attempt == max_attempts:
                        status.update(label="😔 方案全部失败", state="error")
                        st.error(f"经过 {max_attempts} 次尝试，仍未找到符合预算的方案。")

    asyncio.run(run_ui_with_retry())

st.toast("您的旅行顾问已就绪！", icon="🎉")