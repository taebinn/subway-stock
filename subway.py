import streamlit as st
from supabase import create_client, Client

# ==========================================
# 🔑 내 비밀 정보 입력 칸 (메모장에 적어둔 것 넣기)
# ==========================================
SUPABASE_URL = "https://nshqvxblnluiqrrvcaxp.supabase.co"
SUPABASE_KEY = "sb_publishable_ZaiDfd1HLkPTZqSOBKpt5g_KZXqPXjQ"

# 수파베이스 클라우드 DB 연결
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

st.set_page_config(page_title="지하철 주식 거래소", page_icon="🚇", layout="wide")
st.title("🚇 실시간 지하철 주식 거래소 (클라우드 DB 버전)")

# 1. 클라우드 DB에서 현재 1호선 주가 실시간 조회
try:
    market_query = supabase.table("subway_market").select("price").eq("id", "subway_1").execute()
    subway_1_price = market_query.data[0]["price"]
except Exception as e:
    st.error(f"❌ DB 연결 실패: {e}")
    subway_1_price = 10000

# ==========================================
# 🔑 2. 사이드바: 로그인 시스템 (클라우드 DB 연동)
# ==========================================
st.sidebar.header("🔑 플레이어 접속")
username = st.sidebar.text_input("닉네임을 입력하세요")

if username:
    # DB에서 유저 정보 조회
    user_query = supabase.table("subway_users").select("*").eq("username", username).execute()
    
    # 처음 온 유저면 DB에 새로 가입 처리 (100만 원 지급)
    if not user_query.data:
        supabase.table("subway_users").insert({"username": username, "cash": 1000000, "stocks": 0}).execute()
        st.sidebar.success(f"🎉 환영합니다! {username}님, 초기 자산 100만 원이 지급되었습니다.")
        my_cash = 1000000
        my_stocks = 0
    else:
        user_info = user_query.data[0]
        my_cash = user_info["cash"]
        my_stocks = user_info["stocks"]
        st.sidebar.success(f"👋 {username}님, 어서 오세요!")

    total_assets = my_cash + (my_stocks * subway_1_price)

    # 3. 내 계좌 전광판
    st.markdown(f"### 💎 {username}님의 계좌")
    col1, col2, col3 = st.columns(3)
    col1.metric("📉 1호선 현재가", f"{subway_1_price:,} 원")
    col2.metric("💵 보유 현금", f"{my_cash:,} 원")
    col3.metric("🎫 보유 주식", f"{my_stocks:,} 주")
    st.info(f"**총 자산 가치:** {total_assets:,} 원")
    st.markdown("---")

    # 4. 거래 시스템 (클라우드 DB에 실시간 반영)
    trade_type = st.radio("거래 종류", ["매수 (사기)", "매도 (팔기)"], horizontal=True)
    if trade_type == "매수 (사기)":
        max_buy = my_cash // subway_1_price
        buy_amount = st.number_input("매수 수량", min_value=0, max_value=int(max_buy), step=1)
        if st.button("🔥 매수 주문"):
            if buy_amount > 0:
                new_cash = my_cash - (buy_amount * subway_1_price)
                new_stocks = my_stocks + buy_amount
                # DB 업데이트
                supabase.table("subway_users").update({"cash": new_cash, "stocks": new_stocks}).eq("username", username).execute()
                st.rerun()

    elif trade_type == "매도 (팔기)":
        sell_amount = st.number_input("매도 수량", min_value=0, max_value=int(my_stocks), step=1)
        if st.button("💸 매도 주문"):
            if sell_amount > 0:
                new_cash = my_cash + (sell_amount * subway_1_price)
                new_stocks = my_stocks - sell_amount
                # DB 업데이트
                supabase.table("subway_users").update({"cash": new_cash, "stocks": new_stocks}).eq("username", username).execute()
                st.rerun()
else:
    st.warning("👈 왼쪽 사이드바에서 닉네임을 입력해야 거래소에 입장할 수 있습니다!")

# ==========================================
# 🏆 5. 실시간 랭킹 보드 (전체 유저 DB 실시간 정렬)
# ==========================================
st.markdown("---")
st.subheader("🏆 서버 실시간 자산 랭킹 (전 세계 실시간 연동)")

all_users = supabase.table("subway_users").select("*").execute()

if all_users.data:
    ranking_data = []
    for user in all_users.data:
        user_total = user["cash"] + (user["stocks"] * subway_1_price)
        ranking_data.append({
            "닉네임": user["username"], 
            "보유 현금": f"{user['cash']:,}원", 
            "보유 주식": f"{user['stocks']}주", 
            "총 자산": user_total
        })
    
    # 자산 순 정렬
    ranking_data = sorted(ranking_data, key=lambda x: x["총 자산"], reverse=True)
    
    for rank_info in ranking_data:
        rank_info["총 자산"] = f"{rank_info['총 자산']:,}원"
        
    st.dataframe(ranking_data, use_container_width=True)
else:
    st.write("아직 등록된 플레이어가 없습니다.")