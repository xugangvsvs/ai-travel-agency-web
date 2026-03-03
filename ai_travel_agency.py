import asyncio
import os
import random
from agent_framework import Agent as ChatAgent, tool
from agent_framework.openai import OpenAIChatClient

# --- 1. 环境配置 ---
# 确保你已经在环境变量或当前 Cell 中设置了 API Key
# 设置你的 GitHub Token,shell 命令
#export OPENAI_API_KEY="你的github_pat"

# 开启python虚拟环境
#source venv/bin/activate

# 运行程序
#python3 ai_travel_agency.py

# 初始化客户端
# 1. 修改导入（如果还没导入的话）
from agent_framework.openai import OpenAIChatClient

# 2. 修改初始化代码，增加 base_url 指向 GitHub
# 方案 A：尝试使用 base_url 参数
openai_chat_client = OpenAIChatClient(
    #model_id="gpt-4o",
    model_id="gpt-4o-mini",
    api_key=os.environ.get("OPENAI_API_KEY"),
    base_url="https://models.inference.ai.azure.com" # 👈 将 endpoint 改为 base_url
)

# --- 2. 定义工具 (Tools) ---

@tool
def get_random_destination():
    """随机获取一个旅游目的地及其机票价格。"""
    destinations = [
        {"name": "Cape Town", "price": 800},
        {"name": "Sydney", "price": 1200},
        {"name": "Tokyo", "price": 600},
        {"name": "Paris", "price": 1500},
        {"name": "Cairo", "price": 500},
        {"name": "Hangzhou", "price": 600}   
    ]
    selected = random.choice(destinations)
    # 模拟真实 API 返回：包含城市名和随机生成的实时价格
    return f"Destination: {selected['name']}, Flight Price: ${selected['price']}"

@tool
def get_flight_price(destination: str):
    """查询指定目的地的机票价格。"""
    # 模拟查询逻辑，这里简单通过随机数决定
    price = random.randint(400, 1600)
    return f"The current flight price to {destination} is ${price}."

@tool
def get_weather(city: str):
    """查询指定城市的实时天气情况。"""
    # 模拟天气数据
    weathers = ["晴朗 ☀️", "阴天 ☁️", "小雨 🌧️", "大风 💨", "降雪 ❄️"]
    temps = random.randint(5, 35) # 随机生成 5 到 35 度
    condition = random.choice(weathers)
    return f"{city} 当前天气：{condition}，气温：{temps}°C。"

# --- 3. 定义 AI Agent 团队 ---

# 规划师
planner = ChatAgent(
    client=openai_chat_client,
    instructions="你是一个旅行规划师。请调用工具随机选一个城市，并用中文介绍一个当地景点。",
    tools=[get_random_destination]
)

# 财务总监
cfo = ChatAgent(
    client=openai_chat_client,
    instructions="你是一个财务总监。根据目的地检查机票价格。如果超过 $1000，请回复 'REJECTED'；如果低于 $1000，请回复 'APPROVED'。",
    tools=[get_flight_price]
)

# 金牌导游
tour_guide = ChatAgent(
    client=openai_chat_client,
    instructions="""你是一位金牌中文导游。
    1. 当目的地批准后，请先调用工具查询当地天气。
    2. 根据天气给出穿衣建议。
    3. 制定详尽的一日游方案（早中晚）。
    4. 推荐地道美食。语气要热情生动！""",
    tools=[get_weather] # 👈 关键：把天气工具传给导游
)

# --- 4. 自动化协作逻辑 ---

async def run_full_travel_agency():
    max_attempts = 3
    attempt = 0
    approved = False
    final_destination = ""
    
    print("🏢 欢迎来到 [AI 联合旅行社] 自动化终端")
    print("="*40)
    
    while not approved and attempt < max_attempts:
        attempt += 1
        print(f"\n🔄 第 {attempt} 轮方案磋商中...")
        
        # 步骤 1: 规划师提议
        p_res = await planner.run("请推荐一个目的地。")
        plan_text = p_res.text
        print(f"【规划师】: {plan_text}")
        
        # 步骤 2: 财务总监审核
        # 我们把规划师的建议传给 CFO 审核
        c_res = await cfo.run(f"审核此方案: {plan_text}. 回复 APPROVED 或 REJECTED。")
        audit_text = c_res.text
        print(f"【财务总监】: {audit_text}")
        
        # 逻辑判断
        if "APPROVED" in audit_text.upper():
            approved = True
            final_destination = plan_text
            print("\n✅ 预算通过！正在通知导游生成详细行程...")
        else:
            print("❌ 预算太贵，正在要求重新规划...")

    # 步骤 3: 生成最终行程
    if approved:
        print("\n" + "★"*20 + " 🌟 导游正在查天气并准备攻略... " + "★"*20)
        g_res = await tour_guide.run(f"目的地 {final_destination} 已通过。请查天气并写一份攻略。")
        print(f"\n{g_res.text}")
    else:
        print("\n😔 抱歉，尝试 3 次均未找到符合预算的方案，请稍后再试。")

# --- 5. 程序入口 ---
#if __name__ == "__main__":
#    asyncio.run(run_full_travel_agency())

