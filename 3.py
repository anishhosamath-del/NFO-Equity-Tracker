import streamlit as st
import pandas as pd
import yfinance as yf
import time
from datetime import datetime, timedelta, timezone

st.set_page_config(
    page_title="NFO Equity Tracker",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="collapsed"
)


DATA_REFRESH_INTERVAL = 10  
UI_REFRESH_INTERVAL = 1     


FNO_SYMBOLS = [
    'AARTIIND.NS', 'ABB.NS', 'ABBOTINDIA.NS', 'ABCAPITAL.NS', 'ABFRL.NS', 'ACC.NS', 'ADANIENSOL.NS', 
    'ADANIENT.NS', 'ADANIGREEN.NS', 'ADANIPORTS.NS', 'ALKEM.NS', 'AMBUJACEM.NS', 'APOLLOHOSP.NS', 
    'APOLLOTYRE.NS', 'ASHOKLEY.NS', 'ASIANPAINT.NS', 'ASTRAL.NS', 'ATGL.NS', 'AUBANK.NS', 
    'AUROPHARMA.NS', 'AXISBANK.NS', 'BAJAJ-AUTO.NS', 'BAJAJFINSV.NS', 'BAJFINANCE.NS', 'BALKRISIND.NS', 
    'BALRAMCHIN.NS', 'BANDHANBNK.NS', 'BANKBARODA.NS', 'BANKINDIA.NS', 'BATAINDIA.NS', 'BEL.NS', 
    'BERGEPAINT.NS', 'BHARATFORG.NS', 'BHARTIARTL.NS', 'BHEL.NS', 'BIOCON.NS', 'BOSCHLTD.NS', 
    'BPCL.NS', 'BRITANNIA.NS', 'BSOFT.NS', 'CANBK.NS', 'CANFINHOME.NS', 'CHAMBLFERT.NS', 'CHOLAFIN.NS', 
    'CIPLA.NS', 'COALINDIA.NS', 'COFORGE.NS', 'COLPAL.NS', 'CONCOR.NS', 'COROMANDEL.NS', 
    'CROMPTON.NS', 'CUB.NS', 'CUMMINSIND.NS', 'DABUR.NS', 'DALBHARAT.NS', 'DEEPAKNTR.NS', 
    'DELTACORP.NS', 'DIVISLAB.NS', 'DIXON.NS', 'DLF.NS', 'DRREDDY.NS', 'EICHERMOT.NS', 
    'ESCORTS.NS', 'EXIDEIND.NS', 'FEDERALBNK.NS', 'GAIL.NS', 'GLENMARK.NS', 'GMRINFRA.NS', 
    'GNFC.NS', 'GODREJCP.NS', 'GODREJPROP.NS', 'GRANULES.NS', 'GRASIM.NS', 'GUJGASLTD.NS', 
    'HAL.NS', 'HAVELLS.NS', 'HCLTECH.NS', 'HDFCAMC.NS', 'HDFCBANK.NS', 'HDFCLIFE.NS', 
    'HEROMOTOCO.NS', 'HINDALCO.NS', 'HINDCOPPER.NS', 'HINDPETRO.NS', 'HINDUNILVR.NS', 
    'ICICIBANK.NS', 'ICICIGI.NS', 'ICICIPRULI.NS', 'IDEA.NS', 'IDFC.NS', 'IDFCFIRSTB.NS', 
    'IEX.NS', 'IGL.NS', 'INDHOTEL.NS', 'INDIACEM.NS', 'INDIAMART.NS', 'INDIGO.NS', 
    'INDUSINDBK.NS', 'INDUSTOWER.NS', 'INFY.NS', 'IOC.NS', 'IPCALAB.NS', 'IRCTC.NS', 
    'ITC.NS', 'JINDALSTEL.NS', 'JKCEMENT.NS', 'JSWSTEEL.NS', 'JUBLFOOD.NS', 'KOTAKBANK.NS', 
    'LALPATHLAB.NS', 'LAURUSLABS.NS', 'LICHSGFIN.NS', 'LTIM.NS', 'LT.NS', 'LTF.NS', 
    'LUPIN.NS', 'M&M.NS', 'M&MFIN.NS', 'MANAPPURAM.NS', 'MARICO.NS', 'MARUTI.NS', 
    'MCDOWELL-N.NS', 'MCX.NS', 'METROPOLIS.NS', 'MFSL.NS', 'MGL.NS', 'MOTHERSON.NS', 
    'MPHASIS.NS', 'MRF.NS', 'MUTHOOTFIN.NS', 'NATIONALUM.NS', 'NAUKRI.NS', 'NAVINFLUOR.NS', 
    'NESTLEIND.NS', 'NMDC.NS', 'NTPC.NS', 'OBEROIRLTY.NS', 'OFSS.NS', 'ONGC.NS', 
    'PAGEIND.NS', 'PEL.NS', 'PERSISTENT.NS', 'PETRONET.NS', 'PFC.NS', 'PIDILITIND.NS', 
    'PIIND.NS', 'PNB.NS', 'POLYCAB.NS', 'POWERGRID.NS', 'PVRINOX.NS', 'RAMCOCEM.NS', 
    'RBLBANK.NS', 'RECLTD.NS', 'RELIANCE.NS', 'SAIL.NS', 'SBICARD.NS', 'SBILIFE.NS', 
    'SBIN.NS', 'SHREECEM.NS', 'SHRIRAMFIN.NS', 'SIEMENS.NS', 'SRF.NS', 'SUNPHARMA.NS', 
    'SUNTV.NS', 'SYNGENE.NS', 'TATACHEM.NS', 'TATACOMM.NS', 'TATACONSUM.NS', 'TATAMOTORS.NS', 
    'TATAPOWER.NS', 'TATASTEEL.NS', 'TCS.NS', 'TECHM.NS', 'TITAN.NS', 'TORNTPHARM.NS', 
    'TRENT.NS', 'TVSMOTOR.NS', 'UBL.NS', 'ULTRACEMCO.NS', 'UPL.NS', 'VEDL.NS', 
    'VOLTAS.NS', 'WIPRO.NS', 'ZEEL.NS', 'ZYDUSLIFE.NS'
]

IST = timezone(timedelta(hours=5, minutes=30))

def get_ist_time():
    return datetime.now(IST).strftime("%H:%M:%S IST")

def fetch_market_data():
    try:
        tickers = " ".join(FNO_SYMBOLS)
        df = yf.download(tickers, period="5d", group_by='ticker', threads=True, progress=False, auto_adjust=True)
        live_data = {}
        
        for symbol in FNO_SYMBOLS:
            try:
                if symbol not in df.columns.levels[0]: continue
                
                stock_df = df[symbol].dropna(how='all')
                if stock_df.empty: continue

                latest = stock_df.iloc[-1]
                
                if 'Close' not in latest: continue
                
                current_price = float(latest['Close'])
                volume = int(latest['Volume']) if 'Volume' in latest and not pd.isna(latest['Volume']) else 0

                if len(stock_df) >= 2:
                    prev_close = float(stock_df.iloc[-2]['Close'])
                elif 'Open' in latest:
                    prev_close = float(latest['Open'])
                else:
                    prev_close = current_price

                live_data[symbol] = {
                    'price': current_price,
                    'prev_close': prev_close,
                    'volume': volume
                }
            except Exception:
                continue
        return live_data
    except Exception:
        return {}

def color_change(val):
    if isinstance(val, (float, int)):
        if val > 0:
            return 'color: #0f5132; background-color: #d1e7dd' 
        elif val < 0:
            return 'color: #842029; background-color: #f8d7da' 
    return ''


if 'market_data' not in st.session_state:
    st.session_state.market_data = {}
if 'baseline' not in st.session_state:
    st.session_state.baseline = {}
    st.session_state.baseline_time = "Not Set"
if 'last_fetch_time' not in st.session_state:
    st.session_state.last_fetch_time = 0
if 'last_updated_str' not in st.session_state:
    st.session_state.last_updated_str = "Waiting for first sync..."


col_title, col_status, col_timer = st.columns([2, 1, 1])

with col_title:
    st.title("NFO Equity Tracker")

with col_status:
    status_container = st.empty() 
    
    active_count = len(st.session_state.market_data)
    total_count = len(FNO_SYMBOLS)
    
    
    status_container.info(
        f"**Status:**\n"
        f"Active Stocks: **{active_count}/{total_count}**\n"
        f"Last Update: {st.session_state.last_updated_str}"
    )

with col_timer:
    st.markdown(
        f"""
        <div style="text-align: right; font-size: 24px; font-weight: bold; color: #555;">
            🕒 {datetime.now(IST).strftime("%H:%M:%S")}
        </div>
        """, 
        unsafe_allow_html=True
    )

st.divider()


c1, c2, c3 = st.columns([1, 1.5, 1.5])

with c1:
    if st.button("📸 Set Snapshot", type="primary", use_container_width=True):
        if st.session_state.market_data:
            snapshot = {}
            for symbol, data in st.session_state.market_data.items():
                snapshot[symbol] = {
                    'price': data['price'],
                    'volume': data['volume']
                }
            st.session_state.baseline = snapshot
            st.session_state.baseline_time = get_ist_time()
            st.rerun()
        else:
            st.error("Waiting for data...")

with c2:
    if st.session_state.baseline_time != "Not Set":
        st.info(f"Comparing vs Snapshot: **{st.session_state.baseline_time}**")
    else:
        st.warning("No snapshot active.")

with c3:
    search_query = st.text_input(
        "🔍 Highlight Stock", 
        placeholder="e.g. INFY, RELIANCE", 
        key="search_box"
    ).upper().strip()


table_rows = []
found_search_row = None

if st.session_state.market_data:
    for symbol, data in st.session_state.market_data.items():
        current_price = data['price']
        prev_close = data['prev_close']
        current_vol = data['volume']
        
       
        if prev_close > 0:
            day_change_pct = ((current_price - prev_close) / prev_close) * 100
        else:
            day_change_pct = 0.0

        if symbol in st.session_state.baseline:
            base_price = st.session_state.baseline[symbol]['price']
            base_vol = st.session_state.baseline[symbol]['volume']
            
            if base_price > 0:
                ctrl_change_pct = ((current_price - base_price) / base_price) * 100
            else:
                ctrl_change_pct = 0.0
            ctrl_vol = current_vol - base_vol
        else:
            ctrl_change_pct = 0.0
            ctrl_vol = 0
            
        display_symbol = symbol.replace('.NS', '')

        if search_query and display_symbol == search_query:
            found_search_row = {
                'Symbol': display_symbol,
                'Price': current_price,
                'Day Change %': day_change_pct,
                'Since Snapshot %': ctrl_change_pct
            }

        table_rows.append({
            'Symbol': display_symbol,
            'Price': current_price,
            'Day Change %': day_change_pct,
            'Day Volume': current_vol,
            'Since Snapshot %': ctrl_change_pct,
            'Vol Since Snapshot': ctrl_vol
        })


if found_search_row:
    st.markdown(
        f"""
        <div style="padding: 10px; background-color: #ffeb3b; border-radius: 5px; border: 1px solid #c6a700; color: black; margin-bottom: 10px;">
            <strong>🎯 Found {found_search_row['Symbol']}:</strong> 
            &nbsp;&nbsp; Price: ₹{found_search_row['Price']:,.2f} 
            &nbsp;&nbsp; | &nbsp;&nbsp; Day Change: {found_search_row['Day Change %']:+.2f}% 
            &nbsp;&nbsp; | &nbsp;&nbsp; Since Snapshot: {found_search_row['Since Snapshot %']:+.2f}%
        </div>
        """,
        unsafe_allow_html=True
    )

df = pd.DataFrame(table_rows)

if not df.empty:
    df_sorted = df.sort_values(by='Since Snapshot %', ascending=False)
    
    def highlight_row(row):
        if search_query and row['Symbol'] == search_query:
            return ['background-color: #ffeb3b; color: black; font-weight: bold'] * len(row)
        return [''] * len(row)

    styled_df = df_sorted.style.map(
        color_change, 
        subset=['Day Change %', 'Since Snapshot %']
    ).apply(highlight_row, axis=1).format({
        'Price': "₹{:,.2f}",
        'Day Change %': "{:+.2f}%",
        'Day Volume': "{:,.0f}",
        'Since Snapshot %': "{:+.2f}%",
        'Vol Since Snapshot': "{:,.0f}"
    })

    st.dataframe(
        styled_df,
        column_config={
            "Symbol": st.column_config.TextColumn("Symbol"),
            "Price": st.column_config.NumberColumn("Price"),
            "Day Change %": st.column_config.NumberColumn("Day Change %"),
            "Day Volume": st.column_config.NumberColumn("Day Volume"),
            "Since Snapshot %": st.column_config.NumberColumn("Since Snapshot %"),
            "Vol Since Snapshot": st.column_config.NumberColumn("Vol Since Snapshot"),
        },
        use_container_width=True,
        height=800,
        hide_index=True 
    )


current_time = time.time()
time_since_fetch = current_time - st.session_state.last_fetch_time

if time_since_fetch >= DATA_REFRESH_INTERVAL:
    status_container.warning("🔄 Refreshing prices...", icon="⏳")
    
    new_data = fetch_market_data()
    
    if new_data:
        st.session_state.market_data.update(new_data)
        st.session_state.last_fetch_time = current_time
        st.session_state.last_updated_str = get_ist_time()
        st.toast("Prices Updated!", icon="✅")
        st.rerun()


time.sleep(UI_REFRESH_INTERVAL)
st.rerun()