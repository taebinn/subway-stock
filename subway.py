import requests
import json
import os
import streamlit as st

API_KEY = "4a4474595674616538327179797661" 
SAVE_FILE = "subway_stock_data.json"

st.set_page_config(page_title="지하철 주식 거래소", page_icon="🚇", layout="wide")
st.title("🚇 실시간 지하철 주식 거래소 (멀티플레이)")

# 1. 통합 데이터 불러오기
if os.path.exists(SAVE_FILE):
    with open(SAVE_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)
else:
    data = {"price": 10000, "users": {}}

subway_1_price = data.get("price", 10000)
users = data.get("users", {})

# ==========================================
# 🔑 2. 사이드바: 로그인 시스템
# ==========================================
st.sidebar.header("🔑 플레이어 접속")
username = st.sidebar.text_input("닉네임을 입력하세요 (없으면 자동 가입)")

if username:
    # 처음 온 유저면 100만 원 지급!
    if username not in users:
        users[username] = {"cash": 1000000, "stocks": 0}
        data["users"] = users
        with open(SAVE_FILE, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)
        st.sidebar.success(f"🎉 환영합니다! {username}님, 초기 지원금 100만 원이 지급되었습니다.")
    else:
        st.sidebar.success(f"👋 {username}님, 어서 오세요!")

    my_cash = users[username]["cash"]
    my_stocks = users[username]["stocks"]
    total_assets = my_cash + (my_stocks * subway_1_price)

    # 3. 내 계좌 전광판
    st.markdown(f"### 💎 {username}님의 계좌")
    col1, col2, col3 = st.columns(3)
    col1.metric("📉 1호선 현재가", f"{subway_1_price:,} 원")
    col2.metric("💵 보유 현금", f"{my_cash:,} 원")
    col3.metric("🎫 보유 주식", f"{my_stocks:,} 주")
    st.info(f"**총 자산 가치:** {total_assets:,} 원")
    st.markdown("---")

    # 4. 거래 시스템 (내 지갑에서만 돈이 빠져나감)
    trade_type = st.radio("거래 종류", ["매수 (사기)", "매도 (팔기)"], horizontal=True)
    if trade_type == "매수 (사기)":
        max_buy = my_cash // subway_1_price
        buy_amount = st.number_input("매수 수량", min_value=0, max_value=int(max_buy), step=1)
        if st.button("🔥 매수 주문"):
            if buy_amount > 0:
                users[username]["cash"] -= buy_amount * subway_1_price
                users[username]["stocks"] += buy_amount
                data["users"] = users
                with open(SAVE_FILE, "w", encoding="utf-8") as file:
                    json.dump(data, file, ensure_ascii=False, indent=4)
                st.rerun()

    elif trade_type == "매도 (팔기)":
        sell_amount = st.number_input("매도 수량", min_value=0, max_value=int(my_stocks), step=1)
        if st.button("💸 매도 주문"):
            if sell_amount > 0:
                users[username]["cash"] += sell_amount * subway_1_price
                users[username]["stocks"] -= sell_amount
                data["users"] = users
                with open(SAVE_FILE, "w", encoding="utf-8") as file:
                    json.dump(data, file, ensure_ascii=False, indent=4)
                st.rerun()
else:
    st.warning("👈 왼쪽 사이드바에서 닉네임을 입력해야 거래소에 입장할 수 있습니다!")

# ==========================================
# 🏆 5. 실시간 랭킹 보드
# ==========================================
st.markdown("---")
st.subheader("🏆 서버 실시간 자산 랭킹")
if users:
    ranking_data = []
    for name, info in users.items():
        user_total = info["cash"] + (info["stocks"] * subway_1_price)
        ranking_data.append({"닉네임": name, "보유 현금": f"{info['cash']:,}원", "보유 주식": f"{info['stocks']}주", "총 자산": user_total})
    
    # 자산이 많은 순서대로 정렬
    ranking_data = sorted(ranking_data, key=lambda x: x["총 자산"], reverse=True)
    
    # 표로 출력 (총 자산도 콤마 찍어서 예쁘게)
    for rank_info in ranking_data:
        rank_info["총 자산"] = f"{rank_info['총 자산']:,}원"
        
    st.dataframe(ranking_data, use_container_width=True)
else:
    st.write("아직 등록된 플레이어가 없습니다.")