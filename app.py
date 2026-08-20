import streamlit as st
from dhanhq import dhanhq, DhanContext
import sqlite3
import pandas as pd
from datetime import datetime
import yfinance as yf
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from streamlit_autorefresh import st_autorefresh
import io

st.set_page_config(page_title="My Algo Trading", layout="wide", page_icon="📈")

# --- 1. SECURE LOGIN SYSTEM ---
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

if not st.session_state['logged_in']:
    st.title("🔐 Smart Algo Trading - Login")
    st.markdown("Kripya apne Dhan broker ki API details enter karein.")
    
    with st.container():
        st.markdown("---")
        client_id = st.text_input("Dhan Client ID", placeholder="Eg: 1000XXXXXX")
        access_token = st.text_input("API Access Token", type="password", placeholder="Paste your long API token here")
        
        if st.button("🚀 Secure Login"):
            if client_id and access_token:
                st.session_state['client_id'] = client_id
                st.session_state['access_token'] = access_token
                st.session_state['logged_in'] = True
                st.rerun() 
            else:
                st.warning("⚠️ Kripya Client ID aur Access Token dono enter karein.")
    
    st.stop() 

# =========================================================================
# YAHAN SE MAIN DASHBOARD START HOTA HAI 
# =========================================================================

st.title("📈 Smart Algo Trading Dashboard")

# --- DATABASE SETUP ---
conn = sqlite3.connect('paper_trades.db', check_same_thread=False)
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS trades
             (date TEXT, segment TEXT, entry_price REAL, stop_loss REAL, qty INTEGER, total_risk REAL, status TEXT)''')
try:
    c.execute("ALTER TABLE trades ADD COLUMN exit_price REAL")
    c.execute("ALTER TABLE trades ADD COLUMN pnl REAL")
except:
    pass 
conn.commit()

@st.cache_resource
def connect_dhan(client_id, token):
    try:
        dhan_ctx = DhanContext(client_id, token)
        return dhanhq(dhan_ctx)
    except Exception as e:
        return None

dhan_session = connect_dhan(st.session_state['client_id'], st.session_state['access_token'])

# --- SIDEBAR & ALWAYS-ON AUTO REFRESH ---
st.sidebar.header("📊 Market Segments")
segment = st.sidebar.radio("Segment Select Karein:", [
    "Home / Index Tracker", 
    "Live Market Scanner",  # <--- NAYA TAB ADD HUA HAI
    "Stock & Index Analysis (Chart)", 
    "Bank Nifty Options", 
    "Paper Trading (Risk Calculator)"
])

st.sidebar.markdown("---")
st.sidebar.subheader("⚙️ System Status")

st_autorefresh(interval=5000, key="data_refresh")
st.sidebar.success("🟢 Live Auto-Sync Active (5s)")
    
if st.sidebar.button("🚪 Logout"):
    st.session_state['logged_in'] = False
    st.rerun()

if dhan_session:
    st.header(f"Mode: {segment}")
    st.markdown("---") 
    
    # ---------------------------------------------------------
    # TAB 1: INDEX TRACKER 
    # ---------------------------------------------------------
    if segment == "Home / Index Tracker":
        st.subheader("🌐 Broad Market Overview")
        try:
            def get_calc(df):
                if len(df) >= 2:
                    prev = df['Close'].iloc[-2]
                    curr = df['Close'].iloc[-1]
                    chg = curr - prev
                    pct = (chg / prev) * 100
                    return round(curr, 2), round(chg, 2), round(pct, 2)
                elif len(df) == 1:
                    return round(df['Close'].iloc[-1], 2), 0.0, 0.0
                return 0.0, 0.0, 0.0

            nifty_data = yf.Ticker("^NSEI").history(period="2d")
            bn_data = yf.Ticker("^NSEBANK").history(period="2d")
            vix_data = yf.Ticker("^INDIAVIX").history(period="2d")
            
            n_p, n_c, n_pct = get_calc(nifty_data)
            bn_p, bn_c, bn_pct = get_calc(bn_data)
            v_p, v_c, v_pct = get_calc(vix_data)

            col1, col2, col3 = st.columns(3)
            col1.metric("📌 Nifty 50", f"₹ {n_p}", f"{n_c} ({n_pct}%)")
            col2.metric("📌 Bank Nifty", f"₹ {bn_p}", f"{bn_c} ({bn_pct}%)")
            col3.metric("📉 India VIX (Volatility)", f"{v_p}", f"{v_c} ({v_pct}%)", delta_color="inverse")
            
            st.markdown("---")
            st.subheader("🏢 Market Heavyweights (Live)")
            
            hw_cols = st.columns(4)
            hw_symbols = [("Reliance", "RELIANCE.NS"), ("HDFC Bank", "HDFCBANK.NS"), ("ICICI Bank", "ICICIBANK.NS"), ("SBI", "SBIN.NS")]
            
            for i, (name, sym) in enumerate(hw_symbols):
                df_hw = yf.Ticker(sym).history(period="2d")
                p, c, pct = get_calc(df_hw)
                hw_cols[i].metric(name, f"₹ {p}", f"{c} ({pct}%)")
            
            st.markdown("---")
            st.subheader("📈 Today's Bank Nifty Trend")
            
            bn_intra = yf.Ticker("^NSEBANK").history(period="1d", interval="5m")
            if not bn_intra.empty:
                if bn_intra.index.tzinfo is not None:
                    bn_intra.index = bn_intra.index.tz_convert('Asia/Kolkata')
                fig_mini = go.Figure(go.Scatter(
                    x=bn_intra.index, y=bn_intra['Close'], 
                    mode='lines', fill='tozeroy', 
                    line=dict(color='#0078D7', width=2),
                    fillcolor='rgba(0, 120, 215, 0.2)'
                ))
                fig_mini.update_layout(
                    height=250, margin=dict(l=0, r=0, t=0, b=0), 
                    xaxis_visible=False, template="plotly_white"
                )
                st.plotly_chart(fig_mini, use_container_width=True)

        except Exception as e:
            st.error(f"Error loading data: {e}")

    # ---------------------------------------------------------
    # TAB 2: LIVE MARKET SCANNER (NAYA TAB - VOLUME & BREAKOUT)
    # ---------------------------------------------------------
    elif segment == "Live Market Scanner":
        st.subheader("📡 Live Volume & Breakout Scanner")
        st.markdown("Yeh scanner Nifty ke Top 20 stocks ko live track karta hai aur unme abnormal activity detect karta hai.")
        
        filter_type = st.radio("🔍 Scanning Filter Choose Karein:", 
                               ["🔥 High Volume (Jisme sabse zyada trade ho raha hai)", 
                                "🚀 Sudden Breakout (Pehle shant tha, aaj achanak volume aur price badha)"], horizontal=True)
        
        # Top 20 Nifty Stocks (Faster scanning ke liye)
        scan_symbols = ["RELIANCE.NS", "HDFCBANK.NS", "ICICIBANK.NS", "INFY.NS", "TCS.NS",
                        "ITC.NS", "SBIN.NS", "BHARTIARTL.NS", "LT.NS", "BAJFINANCE.NS",
                        "TATASTEEL.NS", "TATAMOTORS.NS", "M&M.NS", "MARUTI.NS", "ASIANPAINT.NS",
                        "AXISBANK.NS", "KOTAKBANK.NS", "SUNPHARMA.NS", "ULTRACEMCO.NS", "WIPRO.NS"]

        with st.spinner("⏳ Live Market Data Scan ho raha hai..."):
            scan_data = []
            for sym in scan_symbols:
                try:
                    # 6 din ka data (1 din aaj ka + pichle 5 din average ke liye)
                    df_scan = yf.Ticker(sym).history(period="6d") 
                    if len(df_scan) >= 2:
                        today_vol = df_scan['Volume'].iloc[-1]
                        avg_vol = df_scan['Volume'].iloc[:-1].mean() # Pichle dino ka average volume
                        
                        curr_price = df_scan['Close'].iloc[-1]
                        prev_price = df_scan['Close'].iloc[-2]
                        pct_change = ((curr_price - prev_price) / prev_price) * 100
                        
                        # Volume Spike calculation
                        vol_spike = (today_vol / avg_vol) * 100 if avg_vol > 0 else 0
                        
                        # Breakout logic: Agar volume average se 150% zyada hai aur price 1.5% se upar gaya hai
                        alert = "🚀 BREAKOUT DETECTED" if vol_spike > 150 and abs(pct_change) > 1.5 else "-"
                        
                        scan_data.append({
                            "Symbol": sym.replace(".NS", ""),
                            "LTP (₹)": round(curr_price, 2),
                            "Change (%)": round(pct_change, 2),
                            "Live Volume": int(today_vol),
                            "5-Day Avg Volume": int(avg_vol),
                            "Volume Spike (%)": round(vol_spike, 1),
                            "Alert": alert
                        })
                except:
                    pass

            if scan_data:
                df_results = pd.DataFrame(scan_data)
                
                # Filtering Logic
                if "🔥 High Volume" in filter_type:
                    df_results = df_results.sort_values(by="Live Volume", ascending=False).reset_index(drop=True)
                else:
                    df_results = df_results.sort_values(by="Volume Spike (%)", ascending=False).reset_index(drop=True)
                    
                # Color formatting for visual appeal
                def color_positive_negative(val):
                    if type(val) in [int, float]:
                        color = 'green' if val > 0 else 'red' if val < 0 else 'grey'
                        return f'color: {color}; font-weight: bold'
                    return ''
                
                st.dataframe(df_results.style.map(color_positive_negative, subset=['Change (%)']), use_container_width=True)
            
    # ---------------------------------------------------------
    # TAB 3: ANALYSIS, CHARTS & ALGO MARKERS
    # ---------------------------------------------------------
    elif segment == "Stock & Index Analysis (Chart)":
        st.subheader("📊 Technical Analysis & Algo Signals")
        
        popular_stocks = {
            "Bank Nifty Index": "^NSEBANK",
            "Nifty 50 Index": "^NSEI",
            "HDFC Bank": "HDFCBANK.NS",
            "ICICI Bank": "ICICIBANK.NS",
            "State Bank of India (SBI)": "SBIN.NS",
            "Axis Bank": "AXISBANK.NS",
            "Reliance Industries": "RELIANCE.NS",
            "Custom Symbol (Type Karein)": "CUSTOM"
        }

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            selected_name = st.selectbox("🔍 Search Stock / Index", list(popular_stocks.keys()))
            if selected_name == "Custom Symbol (Type Karein)":
                symbol = st.text_input("Enter Symbol (Eg: ZOMATO.NS)", value="ZOMATO.NS")
            else:
                symbol = popular_stocks[selected_name]

        with col2:
            interval = st.selectbox("Candle Size", ["5m", "15m", "30m", "1h", "1d"])
        with col3:
            if interval in ["5m", "15m", "30m", "1h"]:
                period = st.selectbox("Total Duration", ["1d", "5d", "1mo"])
            else:
                period = st.selectbox("Total Duration", ["1mo", "3mo", "6mo"])
        with col4:
            show_ema = st.checkbox("Show EMA & Signals", value=True)
            
        try:
            df_chart = yf.download(symbol, period=period, interval=interval, progress=False)
            if not df_chart.empty:
                if df_chart.index.tzinfo is not None:
                    df_chart.index = df_chart.index.tz_convert('Asia/Kolkata')
                
                fig = make_subplots(rows=2, cols=1, shared_xaxes=True, 
                                    vertical_spacing=0.03, subplot_titles=(f'{selected_name} - Price & Signals', 'Volume'), 
                                    row_width=[0.2, 0.7])

                fig.add_trace(go.Candlestick(
                    x=df_chart.index, open=df_chart['Open'].squeeze(), high=df_chart['High'].squeeze(),
                    low=df_chart['Low'].squeeze(), close=df_chart['Close'].squeeze(), name="Price"
                ), row=1, col=1)

                if show_ema:
                    close_prices = df_chart['Close'].squeeze()
                    df_chart['EMA_9'] = close_prices.ewm(span=9, adjust=False).mean()
                    df_chart['EMA_15'] = close_prices.ewm(span=15, adjust=False).mean()
                    
                    fig.add_trace(go.Scatter(x=df_chart.index, y=df_chart['EMA_9'], line=dict(color='blue', width=1.5), name='EMA 9'), row=1, col=1)
                    fig.add_trace(go.Scatter(x=df_chart.index, y=df_chart['EMA_15'], line=dict(color='orange', width=1.5), name='EMA 15'), row=1, col=1)

                    buy_signals = (df_chart['EMA_9'] > df_chart['EMA_15']) & (df_chart['EMA_9'].shift(1) <= df_chart['EMA_15'].shift(1))
                    sell_signals = (df_chart['EMA_9'] < df_chart['EMA_15']) & (df_chart['EMA_9'].shift(1) >= df_chart['EMA_15'].shift(1))

                    fig.add_trace(go.Scatter(
                        x=df_chart.index[buy_signals], y=df_chart['EMA_9'][buy_signals] * 0.9995,
                        mode='markers', marker=dict(symbol='triangle-up', color='green', size=16, line=dict(width=2, color='DarkGreen')), name='BUY Signal'
                    ), row=1, col=1)

                    fig.add_trace(go.Scatter(
                        x=df_chart.index[sell_signals], y=df_chart['EMA_9'][sell_signals] * 1.0005,
                        mode='markers', marker=dict(symbol='triangle-down', color='red', size=16, line=dict(width=2, color='DarkRed')), name='SELL Signal'
                    ), row=1, col=1)

                    st.markdown("### 🤖 Live Algo Signal (EMA Crossover)")
                    if len(df_chart) >= 2:
                        curr_ema9 = df_chart['EMA_9'].iloc[-1]
                        curr_ema15 = df_chart['EMA_15'].iloc[-1]
                        current_price = close_prices.iloc[-1]
                        
                        if buy_signals.iloc[-1]: st.success(f"🚀 **BUY SIGNAL GENERATED!** (EMA 9 crossed ABOVE EMA 15) | Live Rate: ₹{current_price:.2f}")
                        elif sell_signals.iloc[-1]: st.error(f"⚠️ **SELL SIGNAL GENERATED!** (EMA 9 crossed BELOW EMA 15) | Live Rate: ₹{current_price:.2f}")
                        else:
                            if curr_ema9 > curr_ema15: st.info(f"🟢 Current Trend: **UP (Bullish)**. (Waiting for new signal...) | Live Rate: ₹{current_price:.2f}")
                            else: st.warning(f"🔴 Current Trend: **DOWN (Bearish)**. (Waiting for new signal...) | Live Rate: ₹{current_price:.2f}")

                colors = ['green' if close >= open_pr else 'red' for close, open_pr in zip(df_chart['Close'].squeeze(), df_chart['Open'].squeeze())]
                fig.add_trace(go.Bar(x=df_chart.index, y=df_chart['Volume'].squeeze(), name='Volume', marker_color=colors), row=2, col=1)

                fig.update_layout(xaxis_rangeslider_visible=False, height=750, template="plotly_white", showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.warning("Data nahi mila.")
        except Exception as e:
            st.error(f"Chart error: {e}")

    # ---------------------------------------------------------
    # TAB 4: OPTIONS 
    # ---------------------------------------------------------
    elif segment == "Bank Nifty Options":
        try:
            bn_data = yf.Ticker("^NSEBANK").history(period="1d", interval="1m")
            if not bn_data.empty:
                bn_live = round(bn_data['Close'].iloc[-1], 2)
                st.subheader(f"🏦 Live Bank Nifty: ₹ {bn_live}")
                
                atm_strike = int(round(bn_live / 100) * 100)
                st.success(f"🎯 Software Selected ATM Strike: **{atm_strike}**")
                st.markdown("---")
                
                st.markdown("### 📊 Smart Option Chain (Estimated Premiums)")
                
                strikes = [atm_strike - 200, atm_strike - 100, atm_strike, atm_strike + 100, atm_strike + 200]
                col1, col2, col3, col4, col5 = st.columns(5)
                with col1: st.markdown("#### CE PRICE (₹)")
                with col2: st.markdown("#### CALL (CE)")
                with col3: st.markdown("#### STRIKE")
                with col4: st.markdown("#### PUT (PE)")
                with col5: st.markdown("#### PE PRICE (₹)")
                
                for strike in strikes:
                    c1, c2, c3, c4, c5 = st.columns(5)
                    if strike < atm_strike: call_type = "🟢 ITM"
                    elif strike == atm_strike: call_type = "🎯 ATM"
                    else: call_type = "🔴 OTM"
                        
                    if strike > atm_strike: put_type = "🟢 ITM"
                    elif strike == atm_strike: put_type = "🎯 ATM"
                    else: put_type = "🔴 OTM"
                    
                    time_value = max(0, 150 - abs(bn_live - strike) * 0.3) 
                    ce_price = round(max(0, bn_live - strike) + time_value, 2)
                    pe_price = round(max(0, strike - bn_live) + time_value, 2)
                        
                    with c1: st.success(f"₹ {ce_price}")
                    with c2: st.info(f"{call_type} Call")
                    with c3: 
                        if strike == atm_strike: st.warning(f"**{strike}**")
                        else: st.write(f"**{strike}**")
                    with c4: st.error(f"{put_type} Put")
                    with c5: st.success(f"₹ {pe_price}")
        except Exception as e:
            pass
    
    # ---------------------------------------------------------
    # TAB 5: PAPER TRADING & PNL
    # ---------------------------------------------------------
    elif segment == "Paper Trading (Risk Calculator)":
        
        st.subheader("📊 Performance Analytics")
        df_all = pd.read_sql("SELECT * FROM trades ORDER BY date DESC", conn)
        
        if not df_all.empty:
            df_closed = df_all[df_all['status'] == 'CLOSED']
            if not df_closed.empty:
                total_trades = len(df_closed)
                winning_trades = len(df_closed[df_closed['pnl'] > 0])
                total_pnl = df_closed['pnl'].sum()
                win_rate = (winning_trades / total_trades) * 100
                
                a1, a2, a3, a4 = st.columns(4)
                a1.metric("Total Closed Trades", total_trades)
                a2.metric("Winning Trades", winning_trades)
                a3.metric("Win Rate (%)", f"{win_rate:.1f}%")
                a4.metric("Net P&L (₹)", f"₹{total_pnl:.2f}", delta=total_pnl)
            else:
                st.info("Analytics generate karne ke liye trades close karein.")
        
        st.markdown("---")
        
        st.subheader("⚖️ Smart Position Sizer & Trade Entry")
        symbol_map = {
            "Bank Nifty (Spot)": "^NSEBANK",
            "Nifty 50 (Spot)": "^NSEI",
            "HDFC Bank (Stock)": "HDFCBANK.NS",
            "Reliance (Stock)": "RELIANCE.NS",
            "SBI (Stock)": "SBIN.NS"
        }
        trade_segment = st.selectbox("Kya trade kar rahe hain?", list(symbol_map.keys()))
        live_symbol = symbol_map[trade_segment]
        
        try:
            live_data = yf.Ticker(live_symbol).history(period="1d", interval="1m")
            live_price = round(live_data['Close'].iloc[-1], 2) if not live_data.empty else 0.0
        except:
            live_price = 0.0

        col1, col2 = st.columns(2)
        with col1:
            capital = st.number_input("Total Trading Capital (₹)", value=50000, step=1000)
            risk_pct = st.slider("Max Risk per Trade (%)", min_value=0.5, max_value=5.0, value=2.0, step=0.5)
        with col2:
            st.info(f"⚡ Live Market Price: **₹ {live_price}**")
            entry_price = st.number_input("Entry Price (₹)", value=float(live_price), step=1.0)
            default_sl = round(live_price * 0.99, 1) 
            stop_loss = st.number_input("Stop Loss Price (₹)", value=float(default_sl), step=1.0)
            
            if "Bank Nifty" in trade_segment: lot_size = 15
            elif "Nifty 50" in trade_segment: lot_size = 25
            else: lot_size = 1
        
        risk_amount = capital * (risk_pct / 100)
        points_at_risk = entry_price - stop_loss
        
        if points_at_risk > 0:
            max_qty = int(risk_amount / points_at_risk)
            recommended_lots = max_qty // lot_size
            actual_qty = recommended_lots * lot_size
            total_risk_calculated = actual_qty * points_at_risk
            
            if recommended_lots > 0 or ("Stock" in trade_segment and actual_qty > 0):
                st.success(f"✅ **Trade Allowed!** Aap maximum {actual_qty} Quantity le sakte hain. Total Risk: ₹{total_risk_calculated}")
                if st.button("📈 Execute Trade (Buy)"):
                    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    c.execute("INSERT INTO trades (date, segment, entry_price, stop_loss, qty, total_risk, status, exit_price, pnl) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", 
                             (current_time, trade_segment, entry_price, stop_loss, actual_qty, total_risk_calculated, "OPEN", 0.0, 0.0))
                    conn.commit()
                    st.success("Trade Successfully Database mein Save ho gaya!")
                    st.rerun() 
            else:
                st.error(f"❌ **Trade Rejected!** Risk aapke limit se bahar hai.")
        else:
            st.warning("Stop Loss hamesha Entry Price se kam hona chahiye.")
        
        st.markdown("---")
        st.subheader("🔓 Manage Open Positions")
        
        df_open = df_all[df_all['status'] == 'OPEN'] if not df_all.empty else pd.DataFrame()
        
        if not df_open.empty:
            st.dataframe(df_open[['date', 'segment', 'qty', 'entry_price', 'stop_loss', 'total_risk']], use_container_width=True)
            st.markdown("#### Close a Trade")
            close_col1, close_col2, close_col3 = st.columns(3)
            with close_col1:
                trade_to_close = st.selectbox("Select Trade to Close (By Date)", df_open['date'].tolist())
            try:
                selected_segment = df_open[df_open['date'] == trade_to_close]['segment'].iloc[0]
                exit_symbol = symbol_map.get(selected_segment, "^NSEBANK")
                exit_data = yf.Ticker(exit_symbol).history(period="1d", interval="1m")
                exit_live_price = round(exit_data['Close'].iloc[-1], 2)
            except:
                exit_live_price = entry_price

            with close_col2:
                exit_price_input = st.number_input("Current Live / Exit Price (₹)", value=float(exit_live_price), step=1.0)
            with close_col3:
                st.write("") 
                st.write("")
                if st.button("🔒 Close Position"):
                    selected_trade = df_open[df_open['date'] == trade_to_close].iloc[0]
                    trade_qty = selected_trade['qty']
                    trade_entry = selected_trade['entry_price']
                    realized_pnl = round((exit_price_input - trade_entry) * trade_qty, 2)
                    
                    c.execute("UPDATE trades SET status='CLOSED', exit_price=?, pnl=? WHERE date=?", (exit_price_input, realized_pnl, trade_to_close))
                    conn.commit()
                    st.rerun()
        else:
            st.info("No Open Positions currently.")

        st.markdown("---")
        col1, col2 = st.columns([0.8, 0.2])
        with col1:
            st.subheader("📒 Trade History (Passbook)")
        with col2:
            if not df_all.empty:
                csv = df_all.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="📥 Download CSV",
                    data=csv,
                    file_name=f"Trade_History_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv",
                )
        
        def color_pnl(val):
            if pd.isna(val) or val == 0: return ''
            color = 'green' if val > 0 else 'red'
            return f'color: {color}; font-weight: bold'

        if not df_all.empty:
            st.dataframe(df_all[['date', 'segment', 'qty', 'entry_price', 'exit_price', 'pnl', 'status']].style.map(color_pnl, subset=['pnl']), use_container_width=True)

else:
    st.error("API Connection Failed! Kripya credentials check karein.")