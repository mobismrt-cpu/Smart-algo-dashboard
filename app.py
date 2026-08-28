import streamlit as st
from dhanhq import dhanhq, DhanContext
import sqlite3
import pandas as pd
import numpy as np
import random
from datetime import datetime, time
import yfinance as yf
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from streamlit_autorefresh import st_autorefresh
import io
import time as time_module
from concurrent.futures import ThreadPoolExecutor

# =========================================================================
# 1. PAGE CONFIGURATION & THEME
# =========================================================================

st.set_page_config(
    page_title="Smart Algo Trading Dashboard - Enterprise Edition", 
    layout="wide", 
    page_icon="📈"
)

# =========================================================================
# 2. MASTER 500-STOCK UNIVERSE WITH COMPLETE REAL NAMES & AUTO-MAPPING
# =========================================================================

EXHAUSTIVE_NIFTY_500_TICKERS = [
    "RELIANCE.NS", "HDFCBANK.NS", "ICICIBANK.NS", "INFY.NS", "ITC.NS", "TCS.NS", "LT.NS", 
    "BHARTIARTL.NS", "BAJFINANCE.NS", "SBIN.NS", "HINDUNILVR.NS", "M&M.NS", "ASIANPAINT.NS",
    "TATAMOTORS.NS", "SUNPHARMA.NS", "HCLTECH.NS", "TITAN.NS", "MARUTI.NS", "BAJAJFINSV.NS", 
    "TATASTEEL.NS", "ULTRACEMCO.NS", "NTPC.NS", "KOTAKBANK.NS", "AXISBANK.NS", "ONGC.NS", 
    "POWERGRID.NS", "COALINDIA.NS", "ADANIENT.NS", "ADANIPORTS.NS", "BAJAJ-AUTO.NS", "GRASIM.NS", 
    "WIPRO.NS", "JSWSTEEL.NS", "HDFCLIFE.NS", "SBILIFE.NS", "TECHM.NS", "HINDALCO.NS", "DIVISLAB.NS", 
    "APOLLOHOSP.NS", "LTIM.NS", "EICHERMOT.NS", "DRREDDY.NS", "CIPLA.NS", "TATACONSUM.NS", 
    "BRITANNIA.NS", "NESTLEIND.NS", "INDUSINDBK.NS", "HEROMOTOCO.NS", "UPL.NS", "TRENT.NS", 
    "CHOLAFIN.NS", "BEL.NS", "HAL.NS", "ZOMATO.NS", "DMART.NS", "TVSMOTOR.NS", "PFC.NS", 
    "RECLTD.NS", "GAIL.NS", "AMBUJACEM.NS", "INDIGO.NS", "SIEMENS.NS", "SRF.NS", "DLF.NS", 
    "ABB.NS", "TORNTPHARM.NS", "IDFCFIRSTB.NS", "LUPIN.NS", "HINDPETRO.NS", "BPCL.NS", "IOC.NS", 
    "PIDILITIND.NS", "GODREJCP.NS", "TIINDIA.NS", "MAXHEALTH.NS", "CANBK.NS", "PNB.NS", 
    "BANKBARODA.NS", "UNIONBANK.NS", "NHPC.NS", "NMDC.NS", "SAIL.NS", "BHEL.NS", "VEDL.NS", 
    "POLYCAB.NS", "AUBANK.NS", "FEDERALBNK.NS", "TATACOMM.NS", "TATAPOWER.NS", "JSWENERGY.NS", 
    "ADANIGREEN.NS", "ADANIPOWER.NS", "CGPOWER.NS", "CUMMINSIND.NS", "DIXON.NS", "ESCORTS.NS", 
    "FLUOROCHEM.NS", "GMRINFRA.NS", "HDFCAMC.NS", "ICICIGI.NS", "ICICIPRULI.NS", "JINDALSTEL.NS", 
    "KALYANKJIL.NS", "KPITTECH.NS", "LODHA.NS", "MFSL.NS", "MPHASIS.NS", "MUTHOOTFIN.NS", 
    "OBEROIRLTY.NS", "OFSS.NS", "PAGEIND.NS", "PIIND.NS", "PRESTIGE.NS", "SONACOMS.NS", 
    "SUZLON.NS", "THERMAX.NS", "TORNTPOWER.NS", "TUBEINVEST.NS", "UBL.NS", "UNITDSPR.NS", 
    "VBL.NS", "VOLTAS.NS", "YESBANK.NS", "ZEEL.NS", "ZENSARTECH.NS", "AARTIIND.NS", "ABBOTINDIA.NS", 
    "ABCAPITAL.NS", "ABFRL.NS", "ACC.NS", "AJANTPHARM.NS", "ALKEM.NS", "AMBER.NS", "APARINDS.NS", 
    "APTUS.NS", "ASTRAL.NS", "ATUL.NS", "AUROPHARMA.NS", "BALKRISIND.NS", "BALRAMCHIN.NS", 
    "BANDHANBNK.NS", "BATAINDIA.NS", "BEML.NS", "BHARATFORG.NS", "BIOCON.NS", "BIRLACORPN.NS", 
    "BLUEDART.NS", "BSOFT.NS", "CANFINHOME.NS", "CARBORUNIV.NS", "CASTROLIND.NS", "CEATLTD.NS", 
    "CENTURYPLY.NS", "CENTURYTEX.NS", "CERA.NS", "CESC.NS", "CHAMBLFERT.NS", "CHEMPLASTS.NS", 
    "CHENNPETRO.NS", "CIEINDIA.NS", "CITYUNION.NS", "CLEAN.NS", "COCHINSHIP.NS", "COLPAL.NS", 
    "CONCOR.NS", "COROMANDEL.NS", "CRAFTSMAN.NS", "CRISIL.NS", "CROMPTON.NS", "CSBBANK.NS", 
    "CYIENT.NS", "DALBHARAT.NS", "DATAPATTNS.NS", "DEEPAKNTR.NS", "DELHIVERY.NS", "DEVYANI.NS", 
    "ECLERX.NS", "EIDPARRY.NS", "EIHOTEL.NS", "ELGIEQUIP.NS", "EMAMILTD.NS", "ENDURANCE.NS", 
    "ENGINERSIN.NS", "EQUITASBNK.NS", "ERIS.NS", "FACT.NS", "FINCABLES.NS", "FINEORG.NS", 
    "FINPIPE.NS", "FSL.NS", "GABRIEL.NS", "GALAXYSURF.NS", "GARFIBRES.NS", "GICRE.NS", 
    "GILLETTE.NS", "GLAXO.NS", "GLENMARK.NS", "GMDCLTD.NS", "GNFC.NS", "GODREJAGRO.NS", 
    "GODREJIND.NS", "GODREJPROP.NS", "GRANULES.NS", "GRAPHITE.NS", "GRINDWELL.NS", "GUJALKALI.NS", 
    "GUJGASLTD.NS", "GSFC.NS", "GSPL.NS", "HAPPSTMNDS.NS", "HATSUN.NS", "HAVELLS.NS", "HEG.NS", 
    "HEIDELBERG.NS", "HFCL.NS", "HIKAL.NS", "HINDCOPPER.NS", "HONAUT.NS", "HUDCO.NS", "ICIL.NS", 
    "IDBI.NS", "IDFC.NS", "IEX.NS", "IGL.NS", "IIFL.NS", "INDHOTEL.NS", "INDIACEM.NS", 
    "INDIAMART.NS", "INDIGOPNTS.NS", "INDOCO.NS", "INDRAPRAST.NS", "INFOEDGE.NS", "INOXWIND.NS", 
    "INTELLECT.NS", "IPCALAB.NS", "IRB.NS", "IRCON.NS", "IRCTC.NS", "IRFC.NS", "ISEC.NS", 
    "ITI.NS", "J&KBANK.NS", "JAMNAAUTO.NS", "JBCHEPHARM.NS", "JKLAKSHMI.NS", "JKPAPER.NS", 
    "JKTYRE.NS", "JMFINANCIL.NS", "JSL.NS", "JUBLFOOD.NS", "JUBLINGREA.NS", "JUBLPHARMA.NS", 
    "JUSTDIAL.NS", "JYOTHYLAB.NS", "KAJARIACER.NS", "KALPATPOWR.NS", "KANSAINER.NS", 
    "KARURVYSYA.NS", "KEC.NS", "KEI.NS", "KIRLOSENG.NS", "KNRCON.NS", "KPRMILL.NS", "KRBL.NS", 
    "KSB.NS", "L&TFH.NS", "LALPATHLAB.NS", "LAOPALA.NS", "LAURUSLABS.NS", "LAXMIMACH.NS", 
    "LEMONTREE.NS", "LICHSGFIN.NS", "LINDEINDIA.NS", "LTTS.NS", "LUXIND.NS", "M&MFIN.NS", 
    "MAHABANK.NS", "MAHLIFE.NS", "MAHLOG.NS", "MAHSCOOTER.NS", "MAITHANALL.NS", "MANAPPURAM.NS", 
    "MARICO.NS", "MARKSANS.NS", "MASFIN.NS", "MASTEK.NS", "MATRIMONY.NS", "MAZDOCK.NS", 
    "MCDOWELL-N.NS", "MCX.NS", "MEDPLUS.NS", "METROBRAND.NS", "METROPOLIS.NS", "MGL.NS", 
    "MINDACORP.NS", "MOIL.NS", "MOTILALOFS.NS", "MRF.NS", "MRPL.NS", "MSTCLTD.NS", "MTARTECH.NS", 
    "NATCOPHARM.NS", "NATIONALUM.NS", "NAUKRI.NS", "NAVINFLUOR.NS", "NBCC.NS", "NCC.NS", 
    "NEOGEN.NS", "NESCO.NS", "NH.NS", "NIACL.NS", "NLCINDIA.NS", "NOCIL.NS", "NUVASUPHARM.NS", 
    "OIL.NS", "OMAXE.NS", "ORIENTELEC.NS", "ORISSAAMINE.NS", "PCBL.NS", "PEL.NS", "PETRONET.NS", 
    "PFIZER.NS", "PGHL.NS", "PHOENIXLTD.NS", "PNBHOUSING.NS", "POONAWALLA.NS", "POWERINDIA.NS", 
    "PRAJIND.NS", "PRINCEPIPE.NS", "PVRINOX.NS", "RADICO.NS", "RAILTEL.NS", "RAIN.NS", "RAJESHEXPO.NS", 
    "RALLIS.NS", "RAMCOCEM.NS", "RAMCOSYS.NS", "RATNAMANI.NS", "RAYMOND.NS", "RBLBANK.NS", 
    "REDINGTON.NS", "RELAXO.NS", "RELIGARE.NS", "REPCOHOME.NS", "RITES.NS", "RKFORGE.NS", 
    "ROUTE.NS", "RSYSTEMS.NS", "RVNL.NS", "SAFARI.NS", "SAGCEM.NS", "SANOFI.NS", "SAPPHIRE.NS", 
    "SAREGAMA.NS", "SCHAEFFLER.NS", "SCI.NS", "SEAMEC.NS", "SFL.NS", "SHARDACROP.NS", 
    "SHILPAMED.NS", "SHREECEM.NS", "SHRIRAMFIN.NS", "SIS.NS", "SJVN.NS", "SKFINDIA.NS", 
    "SOBHA.NS", "SOLARINDS.NS", "SOMANYCERA.NS", "SOUTHBANK.NS", "SPANDANA.NS", "SPARC.NS", 
    "STAR.NS", "STARCEMENT.NS", "STARHEALTH.NS", "STLTECH.NS", "SUDARSCHEM.NS", "SUMICHEM.NS", 
    "SUNDARMFIN.NS", "SUNDRMFAST.NS", "SUNTECK.NS", "SUNTV.NS", "SUPRAJIT.NS", "SUPREMEIND.NS", 
    "SWANENERGY.NS", "SYMPHONY.NS", "SYNGENE.NS", "TATACHEM.NS", "TATAELXSI.NS", "TATAINVEST.NS", 
    "TCIEXP.NS", "TEAMLEASE.NS", "TEJASNET.NS", "THYROCARE.NS", "TIMKEN.NS", "TRIDENT.NS", 
    "TRITURBINE.NS", "TRIVENI.NS", "TTKPRESTIG.NS", "TVSSRICHAK.NS", "UCOBANK.NS", "UFLEX.NS", 
    "UJJIVANSFB.NS", "UNOINDA.NS", "UTIAMC.NS", "VAIBHAVGBL.NS", "VGUARD.NS", "VINATIORGA.NS", 
    "VIPIND.NS", "VMART.NS", "VRLLOG.NS", "VSTIND.NS", "VTL.NS", "WABAG.NS", "WELCORP.NS", 
    "WELSPUNIND.NS", "WHIRLPOOL.NS", "WOCKPHARMA.NS", "WONDERLA.NS", "ZENTEC.NS", "ZYDUSLIFE.NS"
]

CUSTOM_NAME_MAP = {
    "BSOFT.NS": "Birlasoft Ltd", "BIRLACORPN.NS": "Birla Corporation Ltd", "ABCAPITAL.NS": "Aditya Birla Capital Ltd",
    "ABFRL.NS": "Aditya Birla Fashion & Retail", "RELIANCE.NS": "Reliance Industries Ltd", "HDFCBANK.NS": "HDFC Bank Ltd",
    "ICICIBANK.NS": "ICICI Bank Ltd", "SBIN.NS": "State Bank of India", "INFY.NS": "Infosys Ltd",
    "TCS.NS": "Tata Consultancy Services Ltd", "ITC.NS": "ITC Ltd", "LT.NS": "Larsen & Toubro Ltd",
    "BHARTIARTL.NS": "Bharti Airtel Ltd", "BAJFINANCE.NS": "Bajaj Finance Ltd", "AXISBANK.NS": "Axis Bank Ltd",
    "KOTAKBANK.NS": "Kotak Mahindra Bank Ltd", "TATAMOTORS.NS": "Tata Motors Ltd", "TATASTEEL.NS": "Tata Steel Ltd",
    "JSWSTEEL.NS": "JSW Steel Ltd", "HINDALCO.NS": "Hindalco Industries Ltd", "VEDL.NS": "Vedanta Ltd",
    "COALINDIA.NS": "Coal India Ltd", "NATIONALUM.NS": "National Aluminium Co Ltd", "TATAPOWER.NS": "Tata Power Company Ltd",
    "NTPC.NS": "NTPC Ltd", "POWERGRID.NS": "Power Grid Corp of India", "ADANIPOWER.NS": "Adani Power Ltd",
    "ADANIGREEN.NS": "Adani Green Energy Ltd", "ADANIENT.NS": "Adani Enterprises Ltd", "ADANIPORTS.NS": "Adani Ports & SEZ Ltd",
    "HCLTECH.NS": "HCL Technologies Ltd", "WIPRO.NS": "Wipro Ltd", "TECHM.NS": "Tech Mahindra Ltd",
    "LTIM.NS": "LTIMindtree Ltd", "PERSISTENT.NS": "Persistent Systems Ltd", "COFORGE.NS": "Coforge Ltd",
    "MPHASIS.NS": "Mphasis Ltd", "KPITTECH.NS": "KPIT Technologies Ltd", "BAJAJFINSV.NS": "Bajaj Finserv Ltd",
    "CHOLAFIN.NS": "Cholamandalam Investment", "SBILIFE.NS": "SBI Life Insurance Ltd", "HDFCLIFE.NS": "HDFC Life Insurance Ltd",
    "ICICIGI.NS": "ICICI Lombard General Ins", "SBICARD.NS": "SBI Cards & Payment", "MUTHOOTFIN.NS": "Muthoot Finance Ltd",
    "SRF.NS": "SRF Ltd", "ABB.NS": "ABB India Ltd", "SIEMENS.NS": "Siemens Ltd", "BEL.NS": "Bharat Electronics Ltd",
    "HAL.NS": "Hindustan Aeronautics Ltd", "MAZDOCK.NS": "Mazagon Dock Shipbuilders", "COCHINSHIP.NS": "Cochin Shipyard Ltd",
    "BHEL.NS": "Bharat Heavy Electricals Ltd", "HINDUNILVR.NS": "Hindustan Unilever Ltd", "NESTLEIND.NS": "Nestle India Ltd",
    "BRITANNIA.NS": "Britannia Industries Ltd", "DABUR.NS": "Dabur India Ltd", "GODREJCP.NS": "Godrej Consumer Products",
    "MARICO.NS": "Marico Ltd", "COLPAL.NS": "Colgate-Palmolive India", "UNITDSPR.NS": "United Spirits Ltd",
    "VBL.NS": "Varun Beverages Ltd", "TATACONSUM.NS": "Tata Consumer Products", "ASIANPAINT.NS": "Asian Paints Ltd",
    "BERGERPAINT.NS": "Berger Paints India Ltd", "PIDILITIND.NS": "Pidilite Industries Ltd", "MARUTI.NS": "Maruti Suzuki India Ltd",
    "M&M.NS": "Mahindra & Mahindra Ltd", "BAJAJ-AUTO.NS": "Bajaj Auto Ltd", "TVSMOTOR.NS": "TVS Motor Company Ltd",
    "HEROMOTOCO.NS": "Hero MotoCorp Ltd", "EICHERMOT.NS": "Eicher Motors Ltd", "ASHOKLEY.NS": "Ashok Leyland Ltd",
    "BALKRISIND.NS": "Balkrishna Industries Ltd", "MOTHERSON.NS": "Samvardhana Motherson Ltd", "EXIDEIND.NS": "Exide Industries Ltd",
    "SUNPHARMA.NS": "Sun Pharma Industries Ltd", "DRREDDY.NS": "Dr. Reddy's Laboratories", "CIPLA.NS": "Cipla Ltd",
    "DIVISLAB.NS": "Divi's Laboratories Ltd", "LUPIN.NS": "Lupin Ltd", "AUROPHARMA.NS": "Aurobindo Pharma Ltd",
    "TORNTPHARM.NS": "Torrent Pharmaceuticals", "ALKEM.NS": "Alkem Laboratories Ltd", "BIOCON.NS": "Biocon Ltd",
    "GLENMARK.NS": "Glenmark Pharmaceuticals", "ZYDUSLIFE.NS": "Zydus Lifesciences Ltd", "MANKIND.NS": "Mankind Pharma Ltd",
    "TITAN.NS": "Titan Company Ltd", "TRENT.NS": "Trent Ltd", "DMART.NS": "Avenue Supermarts (DMart)",
    "ZOMATO.NS": "Zomato Ltd", "PAYTM.NS": "One97 Communications (Paytm)", "NYKAA.NS": "FSN E-Commerce (Nykaa)",
    "DELHIVERY.NS": "Delhivery Ltd", "POLICYBZR.NS": "PB Fintech (Policybazaar)", "IDEA.NS": "Vodafone Idea Ltd",
    "INDUSTOWER.NS": "Indus Towers Ltd", "JIOFIN.NS": "Jio Financial Services Ltd", "ULTRACEMCO.NS": "UltraTech Cement Ltd",
    "GRASIM.NS": "Grasim Industries Ltd", "AMBUJACEM.NS": "Ambuja Cements Ltd", "SHREECEM.NS": "Shree Cement Ltd",
    "ACC.NS": "ACC Ltd", "DALBHARAT.NS": "Dalmia Bharat Ltd", "DLF.NS": "DLF Ltd", "GODREJPROP.NS": "Godrej Properties Ltd",
    "LODHA.NS": "Macrotech Developers (Lodha)", "OBEROIRLTY.NS": "Oberoi Realty Ltd", "PRESTIGE.NS": "Prestige Estates Projects",
    "PHOENIXLTD.NS": "The Phoenix Mills Ltd", "ONGC.NS": "Oil & Natural Gas Corp", "IOC.NS": "Indian Oil Corporation",
    "BPCL.NS": "Bharat Petroleum Corp", "HPCL.NS": "Hindustan Petroleum Corp", "GAIL.NS": "GAIL (India) Ltd",
    "PETRONET.NS": "Petronet LNG Ltd", "APOLLOHOSP.NS": "Apollo Hospitals Enterprise", "MAXHEALTH.NS": "Max Healthcare Institute",
    "FORTIS.NS": "Fortis Healthcare Ltd", "PVRINOX.NS": "PVR INOX Ltd", "JUBLFOOD.NS": "Jubilant FoodWorks Ltd",
    "INDIGO.NS": "InterGlobe Aviation (IndiGo)", "IRCTC.NS": "IRCTC Ltd", "CONCOR.NS": "Container Corp of India",
    "WOCKPHARMA.NS": "Wockhardt Pharma Ltd", "WELCORP.NS": "Welspun Corp Ltd", "WELSPUNIND.NS": "Welspun Living Ltd",
    "SUZLON.NS": "Suzlon Energy Ltd", "IRFC.NS": "Indian Railway Finance Corp", "RVNL.NS": "Rail Vikas Nigam Ltd",
    "YESBANK.NS": "Yes Bank Ltd", "BATAINDIA.NS": "Bata India Ltd", "CANBK.NS": "Canara Bank", "PNB.NS": "Punjab National Bank",
    "BANKBARODA.NS": "Bank of Baroda", "FEDERALBNK.NS": "Federal Bank Ltd", "IDFCFIRSTB.NS": "IDFC First Bank Ltd",
    "AUBANK.NS": "AU Small Finance Bank", "VOLTAS.NS": "Voltas Ltd", "HAVELLS.NS": "Havells India Ltd",
    "POLYCAB.NS": "Polycab India Ltd", "DIXON.NS": "Dixon Technologies Ltd", "DEEPAKNTR.NS": "Deepak Nitrite Ltd",
    "TATACHEM.NS": "Tata Chemicals Ltd", "TATAELXSI.NS": "Tata Elxsi Ltd", "^NSEI": "Nifty 50 Index", "^NSEBANK": "Bank Nifty Index"
}

TICKER_TO_NAME = {}
for ticker in EXHAUSTIVE_NIFTY_500_TICKERS:
    if ticker in CUSTOM_NAME_MAP:
        TICKER_TO_NAME[ticker] = CUSTOM_NAME_MAP[ticker]
    else:
        clean_name = ticker.replace(".NS", "") + " Ltd"
        TICKER_TO_NAME[ticker] = clean_name

TICKER_TO_NAME["^NSEI"] = "Nifty 50 Index"
TICKER_TO_NAME["^NSEBANK"] = "Bank Nifty Index"

GLOBAL_STOCK_DIRECTORY = {name: ticker for ticker, name in TICKER_TO_NAME.items()}
NIFTY_500_TICKERS = [t for t in TICKER_TO_NAME.keys() if not t.startswith("^")]
TOP_100_UNIVERSE = NIFTY_500_TICKERS[:100]

SCAN_SYMBOLS = [
    ("Reliance Industries Ltd", "RELIANCE.NS"), ("HDFC Bank Ltd", "HDFCBANK.NS"), 
    ("ICICI Bank Ltd", "ICICIBANK.NS"), ("Infosys Ltd", "INFY.NS"), 
    ("Tata Consultancy Services Ltd", "TCS.NS"), ("ITC Ltd", "ITC.NS"), 
    ("State Bank of India", "SBIN.NS"), ("Bharti Airtel Ltd", "BHARTIARTL.NS"), 
    ("Tata Motors Ltd", "TATAMOTORS.NS"), ("Tata Steel Ltd", "TATASTEEL.NS"), 
    ("Axis Bank Ltd", "AXISBANK.NS"), ("Kotak Mahindra Bank Ltd", "KOTAKBANK.NS"), 
    ("Bajaj Finance Ltd", "BAJFINANCE.NS"), ("Larsen & Toubro Ltd", "LT.NS"), 
    ("Asian Paints Ltd", "ASIANPAINT.NS"), ("Maruti Suzuki India Ltd", "MARUTI.NS"), 
    ("Ambuja Cements Ltd", "AMBUJACEM.NS")
]

# =========================================================================
# 3. HIGH-SPEED ENGINES, AUTO BUY/SELL RECOMMENDATION & PARALLEL SCANNER
# =========================================================================

def _fetch_single_overview_stock(symbol):
    try:
        t = yf.Ticker(symbol)
        df = t.history(period="2d")
        if len(df) >= 2:
            curr = float(df['Close'].iloc[-1])
            prev = float(df['Close'].iloc[-2])
            chg = curr - prev
            pct = round((chg / prev) * 100, 2)
            name = TICKER_TO_NAME.get(symbol, symbol.replace(".NS", ""))
            return {
                "name": name,
                "symbol": symbol.replace(".NS", ""),
                "price": round(curr, 2),
                "chg": round(chg, 2),
                "pct": pct
            }
    except Exception:
        pass
    return None

def get_random_top100_overview(sample_count=8, seed=None):
    if seed is not None:
        random.seed(seed)
    selected_sample = random.sample(TOP_100_UNIVERSE, min(sample_count, len(TOP_100_UNIVERSE)))
    with ThreadPoolExecutor(max_workers=8) as executor:
        results = list(executor.map(_fetch_single_overview_stock, selected_sample))
    return [r for r in results if r is not None]

@st.cache_data(ttl=600, show_spinner=False)
def fetch_stock_live_news(symbol):
    try:
        t = yf.Ticker(symbol)
        raw_news = t.news
        if not raw_news:
            return []
        formatted_news = []
        for n in raw_news[:5]:
            title = n.get("title", "Market Update")
            publisher = n.get("publisher", "Financial News")
            link = n.get("link", "#")
            pub_time = n.get("providerPublishTime", None)
            time_str = datetime.fromtimestamp(pub_time).strftime("%d %b, %I:%M %p") if pub_time else "Recent"
            formatted_news.append({
                "title": title,
                "publisher": publisher,
                "link": link,
                "time": time_str
            })
        return formatted_news
    except Exception:
        return []

def _fetch_single_ticker_advanced(symbol):
    try:
        t = yf.Ticker(symbol)
        df_m = t.history(period="1mo")
        if len(df_m) >= 5:
            curr = float(df_m['Close'].iloc[-1].item() if hasattr(df_m['Close'].iloc[-1], 'item') else df_m['Close'].iloc[-1])
            prev = float(df_m['Close'].iloc[-2].item() if hasattr(df_m['Close'].iloc[-2], 'item') else df_m['Close'].iloc[-2])
            chg = curr - prev
            pct_chg = round((chg / prev) * 100, 2)
            vol = int(df_m['Volume'].iloc[-1].item() if hasattr(df_m['Volume'].iloc[-1], 'item') else df_m['Volume'].iloc[-1])
            avg_vol = df_m['Volume'].iloc[:-1].mean()
            high_low_range = round(((df_m['High'].iloc[-1] - df_m['Low'].iloc[-1]) / prev) * 100, 2)

            res_level = float(df_m['High'].max())
            sup_level = float(df_m['Low'].min())
            
            res_tests = sum(df_m['High'] >= res_level * 0.985)
            sup_tests = sum(df_m['Low'] <= sup_level * 1.015)
            
            res_strength = min(95, 50 + (res_tests * 10))
            sup_strength = min(95, 50 + (sup_tests * 10))
            vol_ratio = (vol / avg_vol) if avg_vol > 0 else 1.0

            today_low = float(df_m['Low'].iloc[-1])
            yesterday_low = float(df_m['Low'].iloc[-2]) if len(df_m) >= 2 else today_low
            tested_support = (today_low <= sup_level * 1.015) or (yesterday_low <= sup_level * 1.015)
            bouncing_up = (curr >= sup_level * 1.005) and (pct_chg > 0.3)

            # Auto Recommendation Logic
            if curr > res_level and vol_ratio >= 1.2:
                status = "🚀 Breakout Done"
                auto_signal = "🟢 AUTO BUY"
            elif curr >= res_level * 0.985 and curr <= res_level:
                status = "⚡ Breakout Upcoming"
                auto_signal = "⚡ BUY WATCH"
            elif tested_support and bouncing_up and vol_ratio >= 1.3:
                status = "⚡ Support Bounce (Smart Money)"
                auto_signal = "🟢 AUTO BUY"
            elif tested_support and bouncing_up and vol_ratio < 1.0:
                status = "⚠️ Fake Retail Bounce (Low Volume)"
                auto_signal = "⚠️ AVOID / TRAP"
            elif curr < sup_level and vol_ratio >= 1.2:
                status = "🩸 Breakdown Done"
                auto_signal = "🔴 AUTO SELL"
            elif curr <= sup_level * 1.015 and curr >= sup_level:
                status = "⚠️ Breakdown Upcoming"
                auto_signal = "🔴 SELL WATCH"
            elif high_low_range >= 2.5 or vol_ratio >= 2.0:
                status = "💥 High Volatility"
                auto_signal = "🟢 AUTO BUY" if pct_chg > 1.0 else "🔴 AUTO SELL" if pct_chg < -1.0 else "⚖️ HOLD"
            else:
                status = "⚖️ Normal Range"
                auto_signal = "⚖️ HOLD"

            full_real_name = TICKER_TO_NAME.get(symbol, symbol.replace(".NS", "") + " Ltd")

            return {
                "FullName": full_real_name, 
                "Symbol": symbol.replace(".NS", ""), 
                "RawTicker": symbol,
                "LTP": round(curr, 2),
                "Change (%)": pct_chg, 
                "Range (%)": high_low_range, 
                "Volume": vol,
                "Vol_Ratio": round(vol_ratio, 2),
                "Resistance": round(res_level, 2),
                "Support": round(sup_level, 2),
                "Res_Strength": res_strength,
                "Sup_Strength": sup_strength,
                "Status": status,
                "Auto_Signal": auto_signal
            }
    except Exception:
        pass
    return None

def _scan_smart_money_single_stock(symbol):
    try:
        t = yf.Ticker(symbol)
        df = t.history(period="1y", interval="1d")
        if len(df) >= 30:
            if isinstance(df.columns, pd.MultiIndex): df.columns = df.columns.get_level_values(0)
            df = df.dropna(subset=['Close', 'Volume'])
            curr = float(df['Close'].iloc[-1].item() if hasattr(df['Close'].iloc[-1], 'item') else df['Close'].iloc[-1])
            prev = float(df['Close'].iloc[-2].item() if hasattr(df['Close'].iloc[-2], 'item') else df['Close'].iloc[-2])
            pct_chg = round(((curr - prev) / prev) * 100, 2)
            
            df['Vol_MA20'] = df['Volume'].rolling(window=20).mean()
            df['Price_Change'] = df['Close'].diff()

            up_volume_total = df[df['Price_Change'] > 0]['Volume'].sum()
            down_volume_total = df[df['Price_Change'] < 0]['Volume'].sum()
            vai = round(up_volume_total / down_volume_total, 2) if down_volume_total > 0 else 1.0

            pullback_days = df[df['Price_Change'] < 0]
            dry_volume_pullbacks = pullback_days[pullback_days['Volume'] < pullback_days['Vol_MA20']]
            absorption_ratio = round((len(dry_volume_pullbacks) / len(pullback_days) * 100), 1) if len(pullback_days) > 0 else 50.0

            recent_df = df.tail(30)
            resistance_level = float(recent_df['High'].max())
            support_level = float(recent_df['Low'].min())

            q_lows = [df['Low'].iloc[i:i+60].min() for i in range(0, len(df)-30, 60)]
            is_higher_lows = len(q_lows) >= 2 and q_lows[-1] > q_lows[0]

            if vai >= 1.35 and is_higher_lows:
                phase = "🟢 Re-Accumulation"
                smart_action = "🟢 ACCUMULATE / BUY"
            elif vai <= 0.85:
                phase = "🔴 Distribution"
                smart_action = "🔴 EXIT / SHORT"
            elif vai >= 1.15:
                phase = "⚡ Early Accumulation"
                smart_action = "⚡ ACCUMULATE DIP"
            else:
                phase = "⚖️ Neutral Base"
                smart_action = "⚖️ HOLD / WAIT"

            dominance_pct = int(min(95, max(5, (vai / (vai + 1.0)) * 100)))
            full_real_name = TICKER_TO_NAME.get(symbol, symbol.replace(".NS", "") + " Ltd")

            return {
                "Company Name": full_real_name,
                "Symbol": symbol.replace(".NS", ""),
                "RawTicker": symbol,
                "LTP (₹)": round(curr, 2),
                "Change (%)": pct_chg,
                "Auto Action": smart_action,
                "VAI (Volume Asymmetry)": vai,
                "Dip Absorption (%)": absorption_ratio,
                "Institutional Phase": phase,
                "Buying Dominance (%)": dominance_pct,
                "30D Support (₹)": round(support_level, 2),
                "30D Resistance (₹)": round(resistance_level, 2)
            }
    except Exception:
        pass
    return None

@st.cache_data(ttl=900, show_spinner=False)
def fetch_nifty_500_pro_scan():
    with ThreadPoolExecutor(max_workers=14) as executor:
        scan_results = list(executor.map(_fetch_single_ticker_advanced, NIFTY_500_TICKERS))
    return [res for res in scan_results if res is not None]

@st.cache_data(ttl=1200, show_spinner=False)
def fetch_nifty_500_smart_money_scan():
    with ThreadPoolExecutor(max_workers=14) as executor:
        scan_results = list(executor.map(_scan_smart_money_single_stock, NIFTY_500_TICKERS))
    return [res for res in scan_results if res is not None]

@st.cache_data(ttl=300, show_spinner=False)
def fetch_scanner_accurate():
    scan_data = []
    for name, sym in SCAN_SYMBOLS:
        try:
            df_scan = yf.Ticker(sym).history(period="6d") 
            if len(df_scan) >= 2:
                today_vol = df_scan['Volume'].iloc[-1]
                avg_vol = df_scan['Volume'].iloc[:-1].mean()
                curr_price = df_scan['Close'].iloc[-1]
                prev_price = df_scan['Close'].iloc[-2]
                pct_change = ((curr_price - prev_price) / prev_price) * 100
                vol_spike = (today_vol / avg_vol) * 100 if avg_vol > 0 else 0
                alert = "🚀 BREAKOUT" if vol_spike > 150 and abs(pct_change) > 1.5 else "Normal"
                auto_rec = "🟢 BUY" if pct_change > 1.0 else "🔴 SELL" if pct_change < -1.0 else "⚖️ HOLD"
                
                scan_data.append({
                    "FullName": name, 
                    "Symbol": sym.replace(".NS", ""), 
                    "LTP": round(float(curr_price), 2),
                    "Change": round(float(pct_change), 2), 
                    "Volume": int(today_vol), 
                    "Alert": alert,
                    "Recommendation": auto_rec
                })
        except Exception:
            pass
    return scan_data

# =========================================================================
# 4. SECURE BROKER AUTHENTICATION
# =========================================================================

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
# 5. DASHBOARD HEADER & LIVE MARKET STATUS
# =========================================================================

st.title("📈 Smart Algo Trading Dashboard")

def check_market_status():
    now = datetime.now()
    if now.weekday() >= 5: 
        return True, "WEEKEND (Market Closed)"
    
    nse_holidays_2026 = [
        "2026-01-26", "2026-03-03", "2026-03-26", "2026-03-31", "2026-04-03", "2026-04-14", 
        "2026-05-01", "2026-05-28", "2026-06-26", "2026-09-14", "2026-10-02", "2026-10-20",
        "2026-11-10", "2026-11-24", "2026-12-25"
    ]
    if now.strftime("%Y-%m-%d") in nse_holidays_2026: 
        return True, "NSE TRADING HOLIDAY (Market Closed)"
    
    current_time = now.time()
    if current_time < time(9, 15): 
        return True, "MARKET CLOSED (Opens at 9:15 AM)"
    elif current_time > time(15, 30): 
        return True, "MARKET CLOSED (Closed at 3:30 PM)"
        
    return False, "MARKET OPEN LIVE"

is_market_closed, closed_reason = check_market_status()

if is_market_closed:
    st.markdown(f"""
    <div style="background-color: #ff3b3b; color: white; padding: 16px; border-radius: 8px; text-align: center; font-size: 24px; font-weight: 900; margin-bottom: 20px; box-shadow: 0px 4px 12px rgba(0,0,0,0.3);">
        🔴 MARKET CLOSED — {closed_reason} (Showing Previous Close / Historical Data)
    </div>
    """, unsafe_allow_html=True)
else:
    st.markdown(f"""
    <div style="background-color: #00b33c; color: white; padding: 10px; border-radius: 8px; text-align: center; font-size: 18px; font-weight: 700; margin-bottom: 20px;">
        🟢 MARKET OPEN LIVE
    </div>
    """, unsafe_allow_html=True)

# =========================================================================
# 6. DATABASE SETUP, FAVORITES & RISK ENFORCEMENT
# =========================================================================

conn = sqlite3.connect('paper_trades.db', check_same_thread=False)
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS trades 
             (date TEXT, segment TEXT, entry_price REAL, stop_loss REAL, qty INTEGER, total_risk REAL, status TEXT)''')
try: c.execute("ALTER TABLE trades ADD COLUMN exit_price REAL")
except: pass
try: c.execute("ALTER TABLE trades ADD COLUMN pnl REAL")
except: pass
try: c.execute("ALTER TABLE trades ADD COLUMN mode TEXT")
except: pass

c.execute('''CREATE TABLE IF NOT EXISTS favorites (symbol TEXT UNIQUE, name TEXT)''')
conn.commit()

c.execute("SELECT COUNT(*) FROM favorites")
if c.fetchone()[0] == 0:
    default_favs = [
        ("RELIANCE.NS", "Reliance Industries Ltd"),
        ("HDFCBANK.NS", "HDFC Bank Ltd"),
        ("BSOFT.NS", "Birlasoft Ltd"),
        ("BHEL.NS", "Bharat Heavy Electricals Ltd"),
        ("TATAMOTORS.NS", "Tata Motors Ltd")
    ]
    c.executemany("INSERT OR IGNORE INTO favorites VALUES (?, ?)", default_favs)
    conn.commit()

def check_daily_limits(total_capital=50000):
    today_str = datetime.now().strftime("%Y-%m-%d")
    df_today = pd.read_sql("SELECT status, pnl FROM trades WHERE date LIKE ?", conn, params=(f"{today_str}%",))
    total_today_pnl = df_today[df_today['status'] == 'CLOSED']['pnl'].sum() if not df_today.empty else 0.0
    return total_today_pnl <= -(total_capital * 0.10), len(df_today) >= 4, total_today_pnl, len(df_today)

is_circuit_open, is_max_trades_reached, current_daily_pnl, today_count = check_daily_limits()

if is_circuit_open:
    st.markdown(f"""<div style="background-color: #990000; color: white; padding: 14px; border-radius: 8px; text-align: center; font-size: 20px; font-weight: 900; margin-bottom: 20px;">🚨 DAILY CIRCUIT BREAKER TRIGGERED! (Today P&L: ₹{current_daily_pnl}) — Trading Halted.</div>""", unsafe_allow_html=True)
if is_max_trades_reached:
    st.warning(f"⚠️ **Max Daily Limit Reached:** Aaj ke 4 trades poore ho chuke hain (Total Trades: {today_count}/4).")

@st.cache_resource
def connect_dhan(client_id, token):
    try: return dhanhq(DhanContext(client_id, token))
    except Exception: return None

dhan_session = connect_dhan(st.session_state['client_id'], st.session_state['access_token'])

# =========================================================================
# 7. STATE-SAFE NAVIGATION & INITIALIZATION
# =========================================================================

segments_list = [
    "Home / Index Tracker", 
    "⭐ Favorite Stocks Watchlist & Auto S/R",
    "Live Market Scanner", 
    "🔥 Broad Market 500 Screener",
    "Stock & Index Analysis (Chart)", 
    "⚡ Intraday Sniper & Volume Brain",
    "🎯 Smart Money & Breakout Tracker", 
    "Bank Nifty Options", 
    "Trading Terminal (Order Book)"
]

if 'nav_target' in st.session_state and st.session_state['nav_target']:
    st.session_state['sidebar_nav'] = st.session_state['nav_target']
    st.session_state['nav_target'] = None

if 'sidebar_nav' not in st.session_state:
    st.session_state['sidebar_nav'] = "Home / Index Tracker"

if 'target_stock' not in st.session_state or st.session_state['target_stock'] not in GLOBAL_STOCK_DIRECTORY: 
    st.session_state['target_stock'] = "Reliance Industries Ltd"

if 'inspected_stock_data' not in st.session_state: 
    st.session_state['inspected_stock_data'] = None

if 'top100_seed' not in st.session_state:
    st.session_state['top100_seed'] = random.randint(1, 10000)

st.sidebar.header("🕹️ Master Trading Mode")
trading_mode = st.sidebar.radio("Select Mode:", ["📝 Paper Trading", "⚡ Live Trading (Real Money)"])

st.sidebar.markdown("---")
st.sidebar.subheader("🚨 Emergency Risk Control")
if st.sidebar.button("🚨 EMERGENCY KILL SWITCH", type="primary"):
    c.execute("UPDATE trades SET status='CLOSED', pnl=0.0 WHERE status='OPEN'")
    conn.commit()
    st.sidebar.error("🚨 KILL SWITCH ACTIVATED! All open positions force-closed.")
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.header("📊 Market Segments")

segment = st.sidebar.radio("Segment Select Karein:", segments_list, key="sidebar_nav")

st.sidebar.markdown("---")
st.sidebar.subheader("⚙️ System Status")
st_autorefresh(interval=5000, key="global_refresh_pulse")
st.sidebar.success("🟢 Live Fast Auto-Sync (5s)")

if st.sidebar.button("🚪 Logout"):
    st.session_state['logged_in'] = False
    st.rerun()

# =========================================================================
# 8. CORE MODULES & ROUTING
# =========================================================================

if dhan_session:
    if trading_mode == "⚡ Live Trading (Real Money)":
        st.markdown("""<style>.floating-badge {position: fixed; top: 60px; right: 20px; background-color: #ff0000; color: white; padding: 12px 24px; font-size: 22px; font-weight: 900; border: 2px solid white; z-index: 99999; box-shadow: 0px 4px 10px rgba(0,0,0,0.5);}</style><div class="floating-badge">🔴 LIVE MODE</div>""", unsafe_allow_html=True)
    else:
        st.markdown("""<style>.floating-badge {position: fixed; top: 60px; right: 20px; background-color: #009900; color: white; padding: 12px 24px; font-size: 22px; font-weight: 900; border: 2px solid white; z-index: 99999; box-shadow: 0px 4px 10px rgba(0,0,0,0.5);}</style><div class="floating-badge">🟢 VIRTUAL MODE</div>""", unsafe_allow_html=True)
        
    # --- MODULE 1: DYNAMIC TOP 100 BROAD MARKET OVERVIEW ---
    if segment == "Home / Index Tracker":
        st.subheader("🌐 Broad Market Overview")
        try:
            def get_calc(df):
                if len(df) >= 2:
                    prev = df['Close'].iloc[-2]
                    curr = df['Close'].iloc[-1]
                    chg = curr - prev
                    return round(curr, 2), round(chg, 2), round((chg / prev) * 100, 2)
                return 0.0, 0.0, 0.0

            n_p, n_c, n_pct = get_calc(yf.Ticker("^NSEI").history(period="2d"))
            bn_p, bn_c, bn_pct = get_calc(yf.Ticker("^NSEBANK").history(period="2d"))
            v_p, v_c, v_pct = get_calc(yf.Ticker("^INDIAVIX").history(period="2d"))

            col1, col2, col3 = st.columns(3)
            col1.metric("📌 Nifty 50", f"₹ {n_p}", f"{n_c} ({n_pct}%)")
            col2.metric("📌 Bank Nifty", f"₹ {bn_p}", f"{bn_c} ({bn_pct}%)")
            col3.metric("📉 India VIX (Volatility)", f"{v_p}", f"{v_c} ({v_pct}%)", delta_color="inverse")
            
            st.markdown("---")
            
            hc_top1, hc_top2 = st.columns([3, 1])
            with hc_top1:
                st.subheader("🎲 Dynamic Top 100 Stocks (Random Live Stream)")
            with hc_top2:
                if st.button("🔄 🎲 Shuffle / Next Random Batch", use_container_width=True):
                    st.session_state['top100_seed'] = random.randint(1, 100000)
                    st.rerun()

            display_batch_size = st.selectbox("Kitne Random Stocks Dikhayein:", [4, 8, 12], index=1)

            with st.spinner("⏳ Fetching live prices for random Top 100 stocks..."):
                sampled_stocks = get_random_top100_overview(sample_count=display_batch_size, seed=st.session_state['top100_seed'])

            if sampled_stocks:
                for r_start in range(0, len(sampled_stocks), 4):
                    row_items = sampled_stocks[r_start:r_start+4]
                    grid_cols = st.columns(4)
                    for i, item in enumerate(row_items):
                        with grid_cols[i]:
                            st.metric(
                                label=item['name'][:24],
                                value=f"₹ {item['price']}",
                                delta=f"{item['chg']} ({item['pct']}%)"
                            )
                            if st.button(f"📊 Chart", key=f"home_chart_{item['symbol']}"):
                                st.session_state['target_stock'] = item['name']
                                st.session_state['chart_stock_dropdown'] = item['name']
                                st.session_state['nav_target'] = "Stock & Index Analysis (Chart)"
                                st.rerun()
            else:
                st.info("Top 100 stocks data load ho raha hai...")
        except Exception as e:
            st.error(f"Error loading overview: {e}")

    # --- MODULE 2: FAVORITE STOCKS WATCHLIST & AUTO S/R PLOTTER ---
    elif segment == "⭐ Favorite Stocks Watchlist & Auto S/R":
        st.subheader("⭐ Shortlisted Favorite Stocks & Instant Auto S/R Plotter")
        st.markdown("Apne favorite stocks ko shortlist karein — unka **Live Support, Resistance, Recommendation aur S/R Chart** automatically display hoga.")

        fav_col1, fav_col2 = st.columns([3, 1])
        with fav_col1:
            all_stock_names = sorted(list(GLOBAL_STOCK_DIRECTORY.keys()))
            stock_to_add = st.selectbox("🔍 Stock Shortlist / Add Karein:", all_stock_names, key="add_fav_select")
        with fav_col2:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("➕ Add to Favorites", use_container_width=True):
                sym_add = GLOBAL_STOCK_DIRECTORY[stock_to_add]
                c.execute("INSERT OR IGNORE INTO favorites VALUES (?, ?)", (sym_add, stock_to_add))
                conn.commit()
                st.success(f"✅ '{stock_to_add}' added to favorites!")
                st.rerun()

        fav_df = pd.read_sql("SELECT symbol, name FROM favorites", conn)
        fav_symbols = fav_df['symbol'].tolist() if not fav_df.empty else []

        if fav_symbols:
            with st.spinner("⏳ Scanning Auto S/R & Signals for all favorite stocks..."):
                with ThreadPoolExecutor(max_workers=8) as executor:
                    fav_scan_results = list(executor.map(_fetch_single_ticker_advanced, fav_symbols))
                fav_scan_results = [r for r in fav_scan_results if r is not None]

            if fav_scan_results:
                df_fav_table = pd.DataFrame(fav_scan_results)

                st.markdown("---")
                st.markdown("### 📊 Watchlist Auto S/R & Suggestions Overview")
                
                th = st.columns([2.2, 1, 1, 1.2, 1.2, 1.2, 1.2, 1.0])
                th[0].markdown("**Company Name**")
                th[1].markdown("**LTP (₹)**")
                th[2].markdown("**Change (%)**")
                th[3].markdown("**🔴 Resistance**")
                th[4].markdown("**🟢 Support**")
                th[5].markdown("**Status**")
                th[6].markdown("**🤖 Auto Signal**")
                th[7].markdown("**Action**")
                st.markdown("---")

                for idx, row in df_fav_table.iterrows():
                    rc = st.columns([2.2, 1, 1, 1.2, 1.2, 1.2, 1.2, 1.0])
                    rc[0].write(f"**{row['FullName']}**")
                    rc[1].write(f"₹{row['LTP']}")
                    if row['Change (%)'] > 0:
                        rc[2].markdown(f"<span style='color:green; font-weight:bold;'>+{row['Change (%)']}%</span>", unsafe_allow_html=True)
                    else:
                        rc[2].markdown(f"<span style='color:red; font-weight:bold;'>{row['Change (%)']}%</span>", unsafe_allow_html=True)
                    
                    rc[3].markdown(f"₹{row['Resistance']} <span style='font-size:11px; color:#f87171;'>({row['Res_Strength']}%)</span>", unsafe_allow_html=True)
                    rc[4].markdown(f"₹{row['Support']} <span style='font-size:11px; color:#4ade80;'>({row['Sup_Strength']}%)</span>", unsafe_allow_html=True)
                    rc[5].write(row['Status'])

                    # Auto Signal Badge
                    if "BUY" in row['Auto_Signal']:
                        rc[6].markdown(f"<span style='background-color:#14532d; color:#4ade80; padding:3px 8px; border-radius:4px; font-weight:bold;'>{row['Auto_Signal']}</span>", unsafe_allow_html=True)
                    elif "SELL" in row['Auto_Signal']:
                        rc[6].markdown(f"<span style='background-color:#7f1d1d; color:#f87171; padding:3px 8px; border-radius:4px; font-weight:bold;'>{row['Auto_Signal']}</span>", unsafe_allow_html=True)
                    else:
                        rc[6].markdown(f"<span style='background-color:#27272a; color:#a1a1aa; padding:3px 8px; border-radius:4px;'>{row['Auto_Signal']}</span>", unsafe_allow_html=True)

                    btn_c1, btn_c2 = rc[7].columns(2)
                    if btn_c1.button("📈", key=f"fav_view_{row['Symbol']}", help="View Auto S/R Chart Below"):
                        st.session_state['selected_fav_plot'] = row['FullName']
                        st.rerun()
                    if btn_c2.button("🗑️", key=f"fav_del_{row['Symbol']}", help="Remove from Watchlist"):
                        c.execute("DELETE FROM favorites WHERE symbol=?", (row['RawTicker'],))
                        conn.commit()
                        st.rerun()

                st.markdown("---")
                if 'selected_fav_plot' not in st.session_state or st.session_state['selected_fav_plot'] not in [r['FullName'] for r in fav_scan_results]:
                    st.session_state['selected_fav_plot'] = fav_scan_results[0]['FullName']

                active_fav_name = st.session_state['selected_fav_plot']
                active_fav_ticker = GLOBAL_STOCK_DIRECTORY[active_fav_name]

                st.subheader(f"📈 Auto S/R Plotted Chart: **{active_fav_name}**")
                
                try:
                    df_fav_chart = yf.download(active_fav_ticker, period="1mo", interval="1d", progress=False)
                    if not df_fav_chart.empty:
                        if isinstance(df_fav_chart.columns, pd.MultiIndex): df_fav_chart.columns = df_fav_chart.columns.get_level_values(0)
                        df_fav_chart = df_fav_chart.dropna(subset=['Close', 'Volume'])
                        if df_fav_chart.index.tzinfo is not None: df_fav_chart.index = df_fav_chart.index.tz_convert('Asia/Kolkata')
                        
                        f_curr = float(df_fav_chart['Close'].iloc[-1])
                        f_res = float(df_fav_chart['High'].max())
                        f_sup = float(df_fav_chart['Low'].min())
                        f_target = round(f_curr + abs(f_curr - f_sup) * 2.0, 2)

                        fig_fav = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.03, row_width=[0.2, 0.7])
                        fig_fav.add_trace(go.Candlestick(x=df_fav_chart.index, open=df_fav_chart['Open'], high=df_fav_chart['High'], low=df_fav_chart['Low'], close=df_fav_chart['Close'], name="Price"), row=1, col=1)

                        fig_fav.add_hline(y=f_res, line_dash="dash", line_color="#ef4444", line_width=2.5, annotation_text=f"🔴 Resistance: ₹{f_res:.2f}", annotation_position="top right", row=1, col=1)
                        fig_fav.add_hline(y=f_sup, line_dash="dash", line_color="#22c55e", line_width=2.5, annotation_text=f"🟢 Support: ₹{f_sup:.2f}", annotation_position="bottom right", row=1, col=1)
                        fig_fav.add_hline(y=f_target, line_dash="dot", line_color="#38bdf8", line_width=1.5, annotation_text=f"🎯 Target (1:2 R:R): ₹{f_target:.2f}", annotation_position="top left", row=1, col=1)

                        colors = ['green' if close >= open_pr else 'red' for close, open_pr in zip(df_fav_chart['Close'], df_fav_chart['Open'])]
                        fig_fav.add_trace(go.Bar(x=df_fav_chart.index, y=df_fav_chart['Volume'], name='Volume', marker_color=colors), row=2, col=1)
                        fig_fav.update_layout(xaxis_rangeslider_visible=False, height=520, template="plotly_white", showlegend=False)
                        st.plotly_chart(fig_fav, use_container_width=True)

                        col_act1, col_act2 = st.columns([2, 1])
                        with col_act1:
                            st.info(f"💡 **Setup Summary:** Live Price: **₹{f_curr:.2f}** | Resistance: **₹{f_res:.2f}** | Support: **₹{f_sup:.2f}**")
                        with col_act2:
                            if st.button("🚀 Trade & Open Detailed Executor", type="primary", use_container_width=True):
                                st.session_state['target_stock'] = active_fav_name
                                st.session_state['chart_stock_dropdown'] = active_fav_name
                                st.session_state['nav_target'] = "Stock & Index Analysis (Chart)"
                                st.rerun()
                except Exception as e:
                    st.error(f"Error loading favorite chart: {e}")
        else:
            st.warning("⚠️ Aapki watchlist abhi khali hai. Upar se apne favorite stocks add karein.")

    # --- MODULE 3: LIVE MARKET SCANNER ---
    elif segment == "Live Market Scanner":
        st.subheader("📡 Live Volume & Breakout Scanner")
        c1, c2 = st.columns([3, 1])
        with c1: filter_type = st.radio("🔍 Scanning Filter Choose Karein:", ["🔥 High Volume", "🚀 Sudden Breakout"], horizontal=True)
        with c2: 
            if st.button("🔄 Force Refresh Data"):
                fetch_scanner_accurate.clear()
                st.rerun()

        scan_data = fetch_scanner_accurate()
        if scan_data:
            df_results = pd.DataFrame(scan_data)
            df_results = df_results.sort_values(by="Volume" if "🔥 High Volume" in filter_type else "Change", ascending=False).reset_index(drop=True)
            st.markdown("---")
            h_cols = st.columns([2, 1, 1, 1, 1, 1, 1])
            h_cols[0].markdown("**Stock Name**")
            h_cols[1].markdown("**LTP (₹)**")
            h_cols[2].markdown("**Change (%)**")
            h_cols[3].markdown("**Volume**")
            h_cols[4].markdown("**Alert**")
            h_cols[5].markdown("**Suggestion**")
            h_cols[6].markdown("**Action**")
            st.markdown("---")

            for idx, row in df_results.iterrows():
                r_cols = st.columns([2, 1, 1, 1, 1, 1, 1])
                r_cols[0].write(f"**{row['FullName']}**")
                r_cols[1].write(f"₹{row['LTP']}")
                r_cols[2].write(f"{row['Change']}%")
                r_cols[3].write(f"{row['Volume']}")
                r_cols[4].write(row['Alert'])
                
                if "BUY" in row['Recommendation']:
                    r_cols[5].markdown("<span style='color:#4ade80; font-weight:bold;'>🟢 BUY</span>", unsafe_allow_html=True)
                elif "SELL" in row['Recommendation']:
                    r_cols[5].markdown("<span style='color:#f87171; font-weight:bold;'>🔴 SELL</span>", unsafe_allow_html=True)
                else:
                    r_cols[5].write("⚖️ HOLD")

                if r_cols[6].button("📊 Open Chart", key=f"scan_btn_{row['Symbol']}"):
                    st.session_state['target_stock'] = row['FullName']
                    st.session_state['chart_stock_dropdown'] = row['FullName']
                    st.session_state['nav_target'] = "Stock & Index Analysis (Chart)"
                    st.rerun()

    # --- MODULE 4: PRO BROAD MARKET 500 SCREENER ---
    elif segment == "🔥 Broad Market 500 Screener":
        st.subheader("🔥 Broad Market 500 Screener — Breakout, Breakdown, Bounce & News Catalysts")
        
        f_col1, f_col2, f_col3, f_col4 = st.columns([3.0, 2, 1.3, 1])
        with f_col1:
            category_filter = st.selectbox(
                "🎯 Status Filter Choose Karein:", 
                [
                    "🔥 Sabhi Stocks (All)",
                    "⚡ Support Bounce (Smart Money Absorption)",
                    "🚀 Breakout Done (Resistance Broken)",
                    "⚡ Breakout Upcoming (Near Resistance)",
                    "🩸 Breakdown Done (Support Broken - Going Down)",
                    "⚠️ Breakdown Upcoming (Near Support)",
                    "⚠️ Fake Retail Bounce (Low Volume Trap)",
                    "💥 High Volatility",
                    "⚖️ Normal Range",
                    "📈 Top Gainers",
                    "📉 Top Losers"
                ]
            )
        with f_col2:
            sort_metric = st.selectbox(
                "📊 Sort By (Primary Order):",
                ["Highest % Change", "Lowest % Change", "Highest Range / Volatility", "Highest Volume Spike"]
            )
        with f_col3:
            display_count = st.selectbox(
                "🔢 Stock Count Limit:",
                ["Top 5", "Top 10", "Top 50", "Top 100", "Top 250", "All 500"],
                index=2
            )
            count_map = {"Top 5": 5, "Top 10": 10, "Top 50": 50, "Top 100": 100, "Top 250": 250, "All 500": 500}
            limit_n = count_map[display_count]
        with f_col4:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("🔄 Force Re-Scan"):
                fetch_nifty_500_pro_scan.clear()
                st.rerun()

        with st.spinner("⏳ Scanning all 500 Stocks via Parallel Engine..."):
            mover_data = fetch_nifty_500_pro_scan()

        if mover_data:
            df_movers = pd.DataFrame(mover_data)

            if "Support Bounce" in category_filter:
                df_filtered = df_movers[df_movers['Status'] == "⚡ Support Bounce (Smart Money)"]
            elif "Fake Retail Bounce" in category_filter:
                df_filtered = df_movers[df_movers['Status'] == "⚠️ Fake Retail Bounce (Low Volume)"]
            elif "Breakout Done" in category_filter:
                df_filtered = df_movers[df_movers['Status'] == "🚀 Breakout Done"]
            elif "Breakout Upcoming" in category_filter:
                df_filtered = df_movers[df_movers['Status'] == "⚡ Breakout Upcoming"]
            elif "Breakdown Done" in category_filter:
                df_filtered = df_movers[df_movers['Status'] == "🩸 Breakdown Done"]
            elif "Breakdown Upcoming" in category_filter:
                df_filtered = df_movers[df_movers['Status'] == "⚠️ Breakdown Upcoming"]
            elif "High Volatility" in category_filter:
                df_filtered = df_movers[df_movers['Status'] == "💥 High Volatility"]
            elif "Normal Range" in category_filter:
                df_filtered = df_movers[df_movers['Status'] == "⚖️ Normal Range"]
            elif "Top Gainers" in category_filter:
                df_filtered = df_movers[df_movers['Change (%)'] > 0]
            elif "Top Losers" in category_filter:
                df_filtered = df_movers[df_movers['Change (%)'] < 0]
            else:
                df_filtered = df_movers.copy()

            if sort_metric == "Highest % Change":
                df_filtered = df_filtered.sort_values(by="Change (%)", ascending=False)
            elif sort_metric == "Lowest % Change":
                df_filtered = df_filtered.sort_values(by="Change (%)", ascending=True)
            elif sort_metric == "Highest Range / Volatility":
                df_filtered = df_filtered.sort_values(by="Range (%)", ascending=False)
            elif sort_metric == "Highest Volume Spike":
                df_filtered = df_filtered.sort_values(by="Vol_Ratio", ascending=False)

            if df_filtered.empty:
                st.warning(f"⚠️ Is category ({category_filter}) mein abhi koi stock match nahi hua. Sabhi stocks dikhaye ja rahe hain.")
                df_filtered = df_movers.head(limit_n)

            if st.session_state['inspected_stock_data'] is None and not df_filtered.empty:
                st.session_state['inspected_stock_data'] = df_filtered.iloc[0].to_dict()

            col_table, col_inspector = st.columns([1.6, 1.0])

            with col_table:
                st.markdown(f"**Filter: `{category_filter}` | Sorted By: `{sort_metric}` (Total: {len(df_filtered)} stocks):**")
                
                th = st.columns([2.0, 1, 1, 1, 1.2, 1.2, 1.1])
                th[0].markdown("**Company Name**")
                th[1].markdown("**LTP (₹)**")
                th[2].markdown("**Change (%)**")
                th[3].markdown("**Range (%)**")
                th[4].markdown("**Status**")
                th[5].markdown("**🤖 Suggestion**")
                th[6].markdown("**Actions**")
                st.markdown("---")

                for idx, row in df_filtered.head(limit_n).iterrows():
                    rc = st.columns([2.0, 1, 1, 1, 1.2, 1.2, 1.1])
                    rc[0].write(f"**{row['FullName']}**")
                    rc[1].write(f"₹{row['LTP']}")
                    
                    if row['Change (%)'] > 0: 
                        rc[2].markdown(f"<span style='color:green; font-weight:bold;'>+{row['Change (%)']}%</span>", unsafe_allow_html=True)
                    elif row['Change (%)'] < 0: 
                        rc[2].markdown(f"<span style='color:red; font-weight:bold;'>{row['Change (%)']}%</span>", unsafe_allow_html=True)
                    else: 
                        rc[2].write(f"{row['Change (%)']}%")

                    rc[3].write(f"{row['Range (%)']}%")
                    rc[4].write(row['Status'])

                    # Suggestion badge
                    if "BUY" in row['Auto_Signal']:
                        rc[5].markdown(f"<span style='color:#4ade80; font-weight:bold;'>{row['Auto_Signal']}</span>", unsafe_allow_html=True)
                    elif "SELL" in row['Auto_Signal']:
                        rc[5].markdown(f"<span style='color:#f87171; font-weight:bold;'>{row['Auto_Signal']}</span>", unsafe_allow_html=True)
                    else:
                        rc[5].write(f"{row['Auto_Signal']}")

                    btn_c1, btn_c2 = rc[6].columns(2)
                    if btn_c1.button("🔍 S/R", key=f"insp_btn_{row['Symbol']}"):
                        st.session_state['inspected_stock_data'] = row.to_dict()
                        st.rerun()

                    if btn_c2.button("📊 Chart", key=f"chart_btn_{row['Symbol']}"):
                        st.session_state['target_stock'] = row['FullName']
                        st.session_state['chart_stock_dropdown'] = row['FullName']
                        st.session_state['nav_target'] = "Stock & Index Analysis (Chart)"
                        st.rerun()

            with col_inspector:
                st.markdown("### 🎛️ Movement & Catalyst Box")
                insp = st.session_state['inspected_stock_data']
                if insp:
                    st.markdown(f"""
                    <div style="background-color: #1e1e2f; border: 2px solid #4f46e5; border-radius: 10px; padding: 16px; margin-bottom: 12px;">
                        <h3 style="color: #ffffff; margin-top: 0; margin-bottom: 4px;">🏢 {insp.get('FullName', 'Stock')}</h3>
                        <p style="font-size: 15px; color: #a1a1aa; margin-bottom: 4px;">LTP: <b style="color: white; font-size: 18px;">₹{insp.get('LTP', 0.0)}</b> ({insp.get('Change (%)', 0.0)}%) | Vol Ratio: <b>{insp.get('Vol_Ratio', 1.0)}x</b></p>
                        <p style="font-size: 13px; color: #38bdf8; margin: 0;">Status: <b>{insp.get('Status', 'Normal')}</b> | Suggestion: <b>{insp.get('Auto_Signal', 'HOLD')}</b></p>
                    </div>
                    """, unsafe_allow_html=True)

                    status_val = insp.get('Status', '')
                    if status_val == "⚡ Support Bounce (Smart Money)":
                        reason_color = "#22c55e"
                        reason_heading = "⚡ Institutional Support Bounce (Bouncing Ball)"
                        reason_desc = f"Stock ne Support (₹{insp.get('Support', 0.0)}) ko test kiya aur {insp.get('Vol_Ratio', 1.0)}x high volume ke sath sharp bounce liya hai. Smart Money absorption confirmed."
                    elif status_val == "⚠️ Fake Retail Bounce (Low Volume)":
                        reason_color = "#f97316"
                        reason_heading = "⚠️ Fake Retail Bounce Warning"
                        reason_desc = f"Stock support se bounce to kar raha hai lekin volume dry ({insp.get('Vol_Ratio', 1.0)}x) hai. Big players active nahi hain, fake trap hone ki sambhavna hai."
                    elif status_val == "🚀 Breakout Done":
                        reason_color = "#22c55e"
                        reason_heading = "🚀 Confirmed Breakout"
                        reason_desc = f"Stock Resistance (₹{insp.get('Resistance', 0.0)}) ke upar nikal chuka hai aur high volume momentum se trade kar raha hai."
                    elif status_val == "⚡ Breakout Upcoming":
                        reason_color = "#38bdf8"
                        reason_heading = "⚡ Breakout Upcoming (Near Resistance)"
                        reason_desc = f"Stock Resistance (₹{insp.get('Resistance', 0.0)}) ke behad paas (1.5% range) consolidate ho raha hai. Resistance todne par breakout trigger hoga."
                    elif status_val == "🩸 Breakdown Done":
                        reason_color = "#ef4444"
                        reason_heading = "🩸 Confirmed Breakdown (Going Down)"
                        reason_desc = f"Stock Support (₹{insp.get('Support', 0.0)}) tod chuka hai aur selling distribution active hai."
                    elif status_val == "⚠️ Breakdown Upcoming":
                        reason_color = "#f97316"
                        reason_heading = "⚠️ Breakdown Upcoming (Near Support)"
                        reason_desc = f"Stock Support (₹{insp.get('Support', 0.0)}) ke bilkul paas hai. Support break hone par sharp fall aa sakta hai."
                    elif status_val == "💥 High Volatility":
                        reason_color = "#eab308"
                        reason_heading = "💥 High Volatility / Halchal"
                        reason_desc = f"Stock mein intraday wide range swings aur volume spikes chal rahe hain."
                    else:
                        reason_color = "#9ca3af"
                        reason_heading = "⚖️ Normal Range-Bound"
                        reason_desc = f"Stock Support (₹{insp.get('Support', 0.0)}) aur Resistance (₹{insp.get('Resistance', 0.0)}) ke theek beech sideways trade kar raha hai."

                    st.markdown(f"""
                    <div style="background-color: #181924; border-left: 5px solid {reason_color}; border-radius: 6px; padding: 12px; margin-bottom: 12px;">
                        <b style="color: {reason_color}; font-size: 14px;">{reason_heading}</b><br>
                        <span style="font-size: 12px; color: #d4d4d8;">{reason_desc}</span>
                    </div>
                    """, unsafe_allow_html=True)

                    st.markdown(f"""
                    <div style="background-color: #261b23; border-left: 5px solid #ef4444; border-radius: 6px; padding: 10px; margin-bottom: 6px;">
                        <b style="color: #f87171; font-size: 13px;">🔴 Resistance: ₹{insp.get('Resistance', 0.0)}</b> (Strength: <b>{insp.get('Res_Strength', 50)}%</b>)
                    </div>
                    """, unsafe_allow_html=True)
                    st.progress(insp.get('Res_Strength', 50) / 100)

                    st.markdown(f"""
                    <div style="background-color: #182822; border-left: 5px solid #22c55e; border-radius: 6px; padding: 10px; margin-top: 8px; margin-bottom: 6px;">
                        <b style="color: #4ade80; font-size: 13px;">🟢 Support: ₹{insp.get('Support', 0.0)}</b> (Strength: <b>{insp.get('Sup_Strength', 50)}%</b>)
                    </div>
                    """, unsafe_allow_html=True)
                    st.progress(insp.get('Sup_Strength', 50) / 100)

                    st.markdown("---")
                    st.markdown("#### 📰 Live Catalyst & News Headlines")
                    stock_news = fetch_stock_live_news(insp.get('RawTicker', ''))
                    if stock_news:
                        for n in stock_news[:3]:
                            st.markdown(f"• **[{n['title']}]({n['link']})**<br><span style='font-size: 11px; color: #9ca3af;'>Source: {n['publisher']} | {n['time']}</span>", unsafe_allow_html=True)
                    else:
                        st.caption("ℹ️ No breaking headlines found in last 24h. Movement is strictly technical.")

                    st.markdown("<br>", unsafe_allow_html=True)
                    if st.button("🚀 Load Setup into Chart & Trade", type="primary", use_container_width=True):
                        st.session_state['target_stock'] = insp['FullName']
                        st.session_state['chart_stock_dropdown'] = insp['FullName']
                        st.session_state['nav_target'] = "Stock & Index Analysis (Chart)"
                        st.rerun()

    # --- MODULE 5: TECHNICAL ANALYSIS & FULL AUTO TRADE SUGGESTION EXECUTOR ---
    elif segment == "Stock & Index Analysis (Chart)":
        st.subheader("📊 Technical Analysis & Auto-Suggested Order Execution")
        stock_keys = list(GLOBAL_STOCK_DIRECTORY.keys())

        if 'chart_stock_dropdown' not in st.session_state or st.session_state['chart_stock_dropdown'] not in stock_keys:
            st.session_state['chart_stock_dropdown'] = st.session_state.get('target_stock', stock_keys[0])

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            selected_stock_name = st.selectbox(
                "🔍 Stock Name Type Karein", 
                stock_keys, 
                key="chart_stock_dropdown"
            )
            symbol = GLOBAL_STOCK_DIRECTORY[selected_stock_name]
            st.session_state['target_stock'] = selected_stock_name

        with col2:
            interval_map = {"1 Min": "1m", "3 Min": "3m", "5 Min": "5m", "15 Min": "15m", "30 Min": "30m", "1 Hour": "1h"}
            interval = interval_map[st.selectbox("Candle Size", list(interval_map.keys()), index=2)]
        with col3:
            period = st.selectbox("Total Duration", ["1d", "5d", "1mo", "3mo"])
        with col4:
            show_ema = st.checkbox("Show EMA Signals (9 & 15)", value=True)
            
        try:
            df_chart = yf.download(symbol, period=period, interval=interval, progress=False)
            if not df_chart.empty:
                if isinstance(df_chart.columns, pd.MultiIndex): df_chart.columns = df_chart.columns.get_level_values(0)
                df_chart = df_chart.dropna(subset=['Close', 'Volume'])
                if df_chart.index.tzinfo is not None: df_chart.index = df_chart.index.tz_convert('Asia/Kolkata')
                
                current_live_price = float(df_chart['Close'].iloc[-1].item() if hasattr(df_chart['Close'].iloc[-1], 'item') else df_chart['Close'].iloc[-1])
                current_live_volume = int(df_chart['Volume'].iloc[-1].item() if hasattr(df_chart['Volume'].iloc[-1], 'item') else df_chart['Volume'].iloc[-1])

                close_prices = df_chart['Close'].squeeze()
                ema_9 = close_prices.ewm(span=9, adjust=False).mean().iloc[-1]
                ema_15 = close_prices.ewm(span=15, adjust=False).mean().iloc[-1]

                # --- 🤖 PURE AUTO SUGGESTION ENGINE ---
                is_bullish_growth = (current_live_price >= ema_9) and (ema_9 >= ema_15)
                is_bearish_fall = (current_live_price < ema_9) and (ema_9 <= ema_15)
                
                if is_bullish_growth:
                    auto_recommended_side = "🟢 BUY (Long)"
                    auto_reason = "🚀 Growth Detected: Price EMA 9 aur EMA 15 ke upar sustained rally me hai."
                    auto_badge_color = "#22c55e"
                elif is_bearish_fall:
                    auto_recommended_side = "🔴 SELL (Short)"
                    auto_reason = "🩸 Breakdown / Drop Detected: Price EMAs ke niche slip ho chuka hai (Short Selling Opportunity)."
                    auto_badge_color = "#ef4444"
                else:
                    auto_recommended_side = "🟢 BUY (Long)" if current_live_price >= ema_9 else "🔴 SELL (Short)"
                    auto_reason = "⚖️ Neutral Pullback: Price trend consolidation me hai."
                    auto_badge_color = "#f59e0b"

                # Check if stock changed to reset defaults automatically
                if st.session_state.get('last_loaded_stock') != selected_stock_name:
                    st.session_state['chart_exec_price'] = round(current_live_price, 2)
                    st.session_state['exec_order_side'] = auto_recommended_side
                    st.session_state['last_loaded_stock'] = selected_stock_name
                    st.session_state.pop('last_side_tracker', None)

                chart_col, order_col = st.columns([1.6, 1.0])

                with order_col:
                    st.markdown(f"### ⚙️ Trade Executor")
                    st.markdown(f"**{selected_stock_name}**<br>📊 Live LTP: **₹{current_live_price:.2f}** | Vol: **{current_live_volume:,}**", unsafe_allow_html=True)
                    
                    # Auto Recommendation Banner
                    st.markdown(f"""
                    <div style="background-color: #1a1a24; border-left: 5px solid {auto_badge_color}; border-radius: 6px; padding: 10px; margin-top: 5px; margin-bottom: 12px;">
                        <b style="color: {auto_badge_color}; font-size: 14px;">🤖 System Auto-Suggestion: {auto_recommended_side}</b><br>
                        <span style="font-size: 12px; color: #d4d4d8;">{auto_reason}</span>
                    </div>
                    """, unsafe_allow_html=True)

                    execution_price = st.number_input("Execution / Entry Price (₹)", step=0.5, key="chart_exec_price")

                    order_side = st.radio("Selected Trade Action:", ["🟢 BUY (Long)", "🔴 SELL (Short)"], horizontal=True, key="exec_order_side")
                    is_buy_side = "BUY" in order_side
                    
                    oc1, oc2 = st.columns(2)
                    with oc1: capital = st.number_input("Capital (₹)", value=50000, step=1000, key="chart_cap")
                    with oc2: risk_pct = st.slider("Risk (%)", min_value=0.5, max_value=5.0, value=2.0, step=0.5, key="chart_risk_pct")

                    # Direction-aware SL Sync
                    current_tracker_key = f"{selected_stock_name}_{order_side}_{execution_price}_{risk_pct}"
                    if st.session_state.get('last_side_tracker') != current_tracker_key:
                        if is_buy_side:
                            st.session_state['chart_sl'] = round(execution_price * (1.0 - (risk_pct / 100.0)), 2)
                        else:
                            st.session_state['chart_sl'] = round(execution_price * (1.0 + (risk_pct / 100.0)), 2)
                        st.session_state['last_side_tracker'] = current_tracker_key

                    stop_loss = st.number_input("Stop Loss (₹)", step=0.5, key="chart_sl")
                    
                    if is_buy_side:
                        points_at_risk = execution_price - stop_loss
                        target_price = round(execution_price + (points_at_risk * 2.0), 2)
                        is_valid_direction = points_at_risk > 0
                    else:
                        points_at_risk = stop_loss - execution_price
                        target_price = round(execution_price - (points_at_risk * 2.0), 2)
                        is_valid_direction = points_at_risk > 0

                    st.markdown(f"""
                    <div style="background-color: #132d20; border: 1px solid #22c55e; padding: 10px; border-radius: 6px; margin-top: 5px; margin-bottom: 10px;">
                        🎯 <b>Auto-Target (1:2 R:R):</b> <span style="color: #4ade80; font-size: 18px; font-weight: bold;">₹{target_price:.2f}</span>
                        <span style="font-size: 11px; color: #86efac; margin-left: 8px;">(Plotted on Chart 📈)</span>
                    </div>
                    """, unsafe_allow_html=True)

                    if is_valid_direction:
                        risk_based_qty = int((capital * (risk_pct / 100)) / points_at_risk) if points_at_risk > 0 else 1
                        max_affordable_qty = int(capital / execution_price) if execution_price > 0 else 1
                        auto_qty = max(1, min(risk_based_qty, max_affordable_qty))
                        
                        st.session_state['final_exec_qty'] = auto_qty
                        total_risk_calculated = round(auto_qty * points_at_risk, 2)
                        st.markdown(f"""<div style="background-color: #262730; padding: 10px; border-radius: 6px; border-left: 4px solid #4ade80; margin-bottom: 10px;">💡 <b>Recommended Qty:</b> <span style="color: #4ade80; font-size: 18px; font-weight: bold;">{auto_qty} shares</span><br><span style="font-size: 12px; color: #9ca3af;">Estimated Trade Risk: ₹{total_risk_calculated:,.2f}</span></div>""", unsafe_allow_html=True)
                        
                        final_qty = st.number_input("Final Qty to Execute", min_value=1, step=1, key="final_exec_qty")
                        total_capital_required = round(final_qty * execution_price, 2)
                        st.markdown(f"💰 **Total Capital Required:** `₹{total_capital_required:,.2f}` (Available: `₹{capital:,.2f}`)")

                        if st.button(f"💥 EXECUTE {order_side} ({final_qty} Qty @ ₹{execution_price:.2f})", key="exec_trade_btn", use_container_width=True):
                            if is_circuit_open: st.error("🚫 Daily Circuit Breaker active!")
                            elif is_max_trades_reached: st.error("🚫 Max 4 trades limit reached!")
                            elif total_capital_required > capital: st.error(f"🚫 Insufficient Capital! Required: ₹{total_capital_required:,.2f}.")
                            else:
                                current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                                if trading_mode == "⚡ Live Trading (Real Money)": st.error("⚠️ Live order execution triggered via Dhan API.")
                                else:
                                    display_segment_name = selected_stock_name + " [BUY]" if is_buy_side else selected_stock_name + " [SELL]"
                                    c.execute("INSERT INTO trades (date, segment, entry_price, stop_loss, qty, total_risk, status, exit_price, pnl, mode) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", (current_time, display_segment_name, execution_price, stop_loss, final_qty, round(final_qty * points_at_risk, 2), "OPEN", 0.0, 0.0, "PAPER"))
                                    conn.commit()
                                    st.success(f"✅ Executed Successfully at ₹{execution_price:.2f}!")
                                    st.rerun()
                    else:
                        if is_buy_side:
                            st.warning(f"⚠️ BUY ke liye Stop Loss hamesha Entry Price (₹{execution_price:.2f}) se **NEECHE** hona chahiye.")
                        else:
                            st.warning(f"⚠️ SELL ke liye Stop Loss hamesha Entry Price (₹{execution_price:.2f}) se **UPAR** hona chahiye.")

                    st.markdown("---")
                    st.markdown(f"### 📂 Active Positions")
                    df_stock_open = pd.read_sql("SELECT rowid as id, date, segment, qty, entry_price, stop_loss, mode FROM trades WHERE status='OPEN' AND segment LIKE ?", conn, params=(f"{selected_stock_name}%",))
                    if not df_stock_open.empty:
                        for idx, row in df_stock_open.iterrows():
                            unrealized_pnl = round((execution_price - row['entry_price']) * row['qty'], 2) if "BUY" in row['segment'] else round((row['entry_price'] - execution_price) * row['qty'], 2)
                            position_type = "BUY" if "BUY" in row['segment'] else "SELL"
                            st.write(f"Type: **{position_type}** | Qty: {row['qty']} | Entry: ₹{row['entry_price']}")
                            st.metric("Live P&L", f"₹{unrealized_pnl}", delta=unrealized_pnl)
                            if st.button("🔒 Close Position", key=f"btn_cls_{row['id']}", use_container_width=True):
                                c.execute("UPDATE trades SET status='CLOSED', exit_price=?, pnl=? WHERE rowid=?", (execution_price, unrealized_pnl, row['id']))
                                conn.commit()
                                st.rerun()
                    else:
                        st.info("No active open positions for this stock.")

                with chart_col:
                    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.03, row_width=[0.2, 0.7])
                    fig.add_trace(go.Candlestick(x=df_chart.index, open=df_chart['Open'].squeeze(), high=df_chart['High'].squeeze(), low=df_chart['Low'].squeeze(), close=df_chart['Close'].squeeze(), name="Price"), row=1, col=1)

                    if show_ema:
                        df_chart['EMA_9'] = close_prices.ewm(span=9, adjust=False).mean()
                        df_chart['EMA_15'] = close_prices.ewm(span=15, adjust=False).mean()
                        fig.add_trace(go.Scatter(x=df_chart.index, y=df_chart['EMA_9'], line=dict(color='blue', width=1.5), name='EMA 9'), row=1, col=1)
                        fig.add_trace(go.Scatter(x=df_chart.index, y=df_chart['EMA_15'], line=dict(color='orange', width=1.5), name='EMA 15'), row=1, col=1)

                    fig.add_hline(
                        y=target_price, 
                        line_dash="dash", 
                        line_color="#22c55e", 
                        line_width=2,
                        annotation_text=f"🎯 Target ({order_side.split()[0]}): ₹{target_price:.2f}",
                        annotation_position="top right" if is_buy_side else "bottom right",
                        annotation_font=dict(color="#22c55e", size=11),
                        row=1, col=1
                    )
                    fig.add_hline(
                        y=execution_price, 
                        line_dash="dot", 
                        line_color="#3b82f6", 
                        line_width=1.5,
                        annotation_text=f"🔵 Entry: ₹{execution_price:.2f}",
                        annotation_position="bottom right" if is_buy_side else "top right",
                        annotation_font=dict(color="#3b82f6", size=11),
                        row=1, col=1
                    )
                    fig.add_hline(
                        y=stop_loss, 
                        line_dash="dash", 
                        line_color="#ef4444", 
                        line_width=2,
                        annotation_text=f"🛑 SL ({order_side.split()[0]}): ₹{stop_loss:.2f}",
                        annotation_position="bottom right" if is_buy_side else "top right",
                        annotation_font=dict(color="#ef4444", size=11),
                        row=1, col=1
                    )

                    colors = ['green' if close >= open_pr else 'red' for close, open_pr in zip(df_chart['Close'].squeeze(), df_chart['Open'].squeeze())]
                    fig.add_trace(go.Bar(x=df_chart.index, y=df_chart['Volume'].squeeze(), name='Volume', marker_color=colors, text=df_chart['Volume'].squeeze(), texttemplate='%{text:.2s}', textposition='outside', textfont=dict(size=9, color='gray'), hoverinfo='x+y'), row=2, col=1)
                    fig.update_layout(xaxis_rangeslider_visible=False, height=580, template="plotly_white", showlegend=False, xaxis=dict(rangebreaks=[dict(bounds=["15:30", "09:15"], pattern="hour"), dict(bounds=["sat", "mon"])]))
                    st.plotly_chart(fig, use_container_width=True)

                st.markdown("---")
                st.markdown(f"### 📰 Live Company News & Movement Catalysts: **{selected_stock_name}**")
                chart_news = fetch_stock_live_news(symbol)
                if chart_news:
                    n_cols = st.columns(min(3, len(chart_news)))
                    for i, item in enumerate(chart_news[:3]):
                        with n_cols[i]:
                            st.markdown(f"""
                            <div style="background-color: #1e1e2f; border-left: 4px solid #38bdf8; padding: 12px; border-radius: 6px; height: 130px;">
                                <a href="{item['link']}" target="_blank" style="text-decoration: none; color: #ffffff; font-weight: bold; font-size: 13px;">{item['title'][:70]}...</a><br><br>
                                <span style="font-size: 11px; color: #9ca3af;">{item['publisher']} • {item['time']}</span>
                            </div>
                            """, unsafe_allow_html=True)
                else:
                    st.info("ℹ️ Is stock ke liye koi fresh headline available nahi hai. Price movement technical S/R aur volume momentum par based hai.")
        except Exception as e:
            st.error(f"Chart error: {e}")

    # --- MODULE 6: INTRADAY SNIPER & VOLUME NODE BRAIN ---
    elif segment == "⚡ Intraday Sniper & Volume Brain":
        st.subheader("⚡ Intraday Sniper: Highest Volume Node & Auto-Signal Engine")
        col_i1, col_i2 = st.columns([2, 1])
        with col_i1:
            intraday_stock = st.selectbox("🔍 Intraday Stock Select Karein:", list(GLOBAL_STOCK_DIRECTORY.keys()), key="intra_stock_sel")
            intraday_sym = GLOBAL_STOCK_DIRECTORY[intraday_stock]
        with col_i2:
            st.markdown("<br>", unsafe_allow_html=True)
            run_intraday_scan = st.button("⚡ Run Intraday Volume Scan")

        if 'intraday_cache' not in st.session_state: st.session_state['intraday_cache'] = {}

        if run_intraday_scan:
            with st.spinner("⏳ Scanning Intraday 5-Min Volume Nodes..."):
                try:
                    df_intra = yf.Ticker(intraday_sym).history(period="5d", interval="5m", auto_adjust=True)
                    if not df_intra.empty:
                        if isinstance(df_intra.columns, pd.MultiIndex): df_intra.columns = df_intra.columns.get_level_values(0)
                        df_intra = df_intra.dropna(subset=['Close', 'Volume'])
                        if df_intra.index.tzinfo is not None: df_intra.index = df_intra.index.tz_convert('Asia/Kolkata')

                        last_date = df_intra.index[-1].date()
                        df_today = df_intra[df_intra.index.date == last_date]
                        if len(df_today) < 5: df_today = df_intra.tail(75)

                        max_vol_idx = df_today['Volume'].idxmax()
                        poc_candle = df_today.loc[max_vol_idx]
                        poc_price = float(poc_candle['Close'])
                        current_ltp = float(df_today['Close'].iloc[-1])
                        day_high = float(df_today['High'].max())
                        day_low = float(df_today['Low'].min())

                        if current_ltp > poc_price and current_ltp >= day_high * 0.995:
                            intra_signal, intra_color, entry_p, sl_p = "🟢 INTRADAY BUY (Breakout above High Volume Node)", "green", current_ltp, round(float(poc_candle['Low']), 2)
                        elif current_ltp < poc_price and current_ltp <= day_low * 1.005:
                            intra_signal, intra_color, entry_p, sl_p = "🔴 INTRADAY SELL / SHORT (Breakdown below High Volume Node)", "red", current_ltp, round(float(poc_candle['High']), 2)
                        else:
                            intra_signal, intra_color, entry_p, sl_p = "⚖️ RANGE BOUND (Wait for Volume Node Test)", "orange", current_ltp, round(poc_price * 0.99, 2)

                        target_p = round(entry_p + (entry_p - sl_p) * 2.0, 2) if "BUY" in intra_signal else round(entry_p - (sl_p - entry_p) * 2.0, 2)
                        st.session_state['intraday_cache'][intraday_stock] = {
                            "current_ltp": current_ltp, "poc_price": poc_price, "poc_volume": int(poc_candle['Volume']), 
                            "poc_time": max_vol_idx.strftime('%H:%M'), "sl_p": sl_p, "target_p": target_p, 
                            "intra_signal": intra_signal, "intra_color": intra_color, "last_date": str(last_date)
                        }
                except Exception as e:
                    st.error(f"Intraday Scan Error: {e}")

        if intraday_stock in st.session_state['intraday_cache']:
            res = st.session_state['intraday_cache'][intraday_stock]
            st.success(f"✅ Intraday Scan Complete for **{intraday_stock}** | Date: {res.get('last_date', '')}")
            st.markdown(f"""<div style="background-color: #1e1e1e; color: white; padding: 16px; border-radius: 8px; border-left: 6px solid {res.get('intra_color', '#38bdf8')}; margin-bottom: 20px;"><h3 style="margin: 0; color: {res.get('intra_color', '#38bdf8')};">{res.get('intra_signal', 'Analysis')}</h3></div>""", unsafe_allow_html=True)
            mc1, mc2, mc3, mc4 = st.columns(4)
            mc1.metric("Current LTP", f"₹{res.get('current_ltp', 0.0):.2f}")
            mc2.metric("Highest Vol Node (POC)", f"₹{res.get('poc_price', 0.0):.2f}", f"Vol: {res.get('poc_volume', 0):,} @ {res.get('poc_time', '')}")
            mc3.metric("Suggested Stop Loss (SL)", f"₹{res.get('sl_p', 0.0):.2f}")
            mc4.metric("Suggested Target (1:2 R:R)", f"₹{res.get('target_p', 0.0):.2f}")
            if st.button("🚀 Load Setup into Trade Executor & Open Chart", type="primary", use_container_width=True):
                st.session_state.update({'target_stock': intraday_stock, 'chart_stock_dropdown': intraday_stock, 'prefill_stock': intraday_stock, 'prefill_side': res.get('intra_signal', ''), 'prefill_sl': res.get('sl_p', 0.0), 'chart_sl': res.get('sl_p', 0.0), 'chart_exec_price': res.get('current_ltp', 0.0)})
                st.session_state['nav_target'] = "Stock & Index Analysis (Chart)"
                st.rerun()

    # --- MODULE 7: ADVANCED 500-STOCK SMART MONEY BATCH SCANNER & CSV EXPORT ---
    elif segment == "🎯 Smart Money & Breakout Tracker":
        st.subheader("🎯 Institutional Smart Money 500 Scanner & Multi-Month Footprint Report")
        st.markdown("Yeh engine poore 500 stocks ke 1-year Wyckoff Waves, Volume Asymmetry ($VAI$), aur Dip Absorption ko analyze karta hai.")

        view_mode = st.radio("🛠️ View Mode Choose Karein:", ["📋 500 Stocks Smart Money Table & Download (CSV)", "🔍 Single Stock Deep Dive"], horizontal=True)

        if "500 Stocks Smart Money Table" in view_mode:
            c1, c2, c3 = st.columns([2.5, 1.5, 1.5])
            with c1:
                phase_filter = st.selectbox("🎯 Filter By Institutional Phase:", [
                    "🔥 Sabhi Phases (All 500)",
                    "🟢 Re-Accumulation (Institutional Buying)",
                    "⚡ Early Accumulation (Silent Base)",
                    "🔴 Distribution (Smart Money Exit)",
                    "⚖️ Neutral Base"
                ])
            with c2:
                sm_sort = st.selectbox("📊 Sort By:", ["Highest VAI (Bullish)", "Lowest VAI (Bearish)", "Highest Dip Absorption %", "Highest Buying Dominance %"])
            with c3:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("🔄 Force Re-Scan All 500 Stocks"):
                    fetch_nifty_500_smart_money_scan.clear()
                    st.rerun()

            with st.spinner("⏳ Scanning 500 Stocks for Multi-Month Smart Money Footprints..."):
                sm_500_data = fetch_nifty_500_smart_money_scan()

            if sm_500_data:
                df_sm = pd.DataFrame(sm_500_data)

                if "Re-Accumulation" in phase_filter:
                    df_sm_filtered = df_sm[df_sm['Institutional Phase'] == "🟢 Re-Accumulation"]
                elif "Early Accumulation" in phase_filter:
                    df_sm_filtered = df_sm[df_sm['Institutional Phase'] == "⚡ Early Accumulation"]
                elif "Distribution" in phase_filter:
                    df_sm_filtered = df_sm[df_sm['Institutional Phase'] == "🔴 Distribution"]
                elif "Neutral Base" in phase_filter:
                    df_sm_filtered = df_sm[df_sm['Institutional Phase'] == "⚖️ Neutral Base"]
                else:
                    df_sm_filtered = df_sm.copy()

                if sm_sort == "Highest VAI (Bullish)":
                    df_sm_filtered = df_sm_filtered.sort_values(by="VAI (Volume Asymmetry)", ascending=False)
                elif sm_sort == "Lowest VAI (Bearish)":
                    df_sm_filtered = df_sm_filtered.sort_values(by="VAI (Volume Asymmetry)", ascending=True)
                elif sm_sort == "Highest Dip Absorption %":
                    df_sm_filtered = df_sm_filtered.sort_values(by="Dip Absorption (%)", ascending=False)
                elif sm_sort == "Highest Buying Dominance %":
                    df_sm_filtered = df_sm_filtered.sort_values(by="Buying Dominance (%)", ascending=False)

                csv_buffer = io.StringIO()
                df_sm_filtered.to_csv(csv_buffer, index=False)
                csv_data = csv_buffer.getvalue()

                st.download_button(
                    label="📥 Download Smart Money 500 Report (CSV)",
                    data=csv_data,
                    file_name=f"Smart_Money_500_Report_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                    mime="text/csv",
                    use_container_width=True
                )

                st.markdown(f"**Showing {len(df_sm_filtered)} stocks matching criteria:**")
                st.dataframe(df_sm_filtered.drop(columns=['RawTicker'], errors='ignore'), use_container_width=True)

        else:
            col_s1, col_s2 = st.columns([2, 1])
            with col_s1:
                tracker_stock = st.selectbox("🔍 Stock Select Karein Multi-Month Analysis ke liye:", list(GLOBAL_STOCK_DIRECTORY.keys()), key="smart_tracker_sel")
                tracker_sym = GLOBAL_STOCK_DIRECTORY[tracker_stock]
            with col_s2:
                st.markdown("<br>", unsafe_allow_html=True)
                run_analysis = st.button("🚀 Run Single Stock 1-Year Scan")

            if 'analysis_cache' not in st.session_state: st.session_state['analysis_cache'] = {}

            if run_analysis:
                with st.spinner(f"⏳ Scanning 1-Year Multi-Wave Structure for {tracker_stock}..."):
                    try:
                        df_1y = yf.download(tracker_sym, period="1y", interval="1d", progress=False, auto_adjust=True)
                        if not df_1y.empty:
                            if isinstance(df_1y.columns, pd.MultiIndex): df_1y.columns = df_1y.columns.get_level_values(0)
                            df_1y = df_1y.dropna(subset=['Close', 'Volume'])
                            current_p = float(df_1y['Close'].iloc[-1].item() if hasattr(df_1y['Close'].iloc[-1], 'item') else df_1y['Close'].iloc[-1])
                            
                            df_1y['Vol_MA20'] = df_1y['Volume'].rolling(window=20).mean()
                            df_1y['Price_Change'] = df_1y['Close'].diff()
                            df_1y['Price_Change_Pct'] = df_1y['Close'].pct_change() * 100

                            up_volume_total = df_1y[df_1y['Price_Change'] > 0]['Volume'].sum()
                            down_volume_total = df_1y[df_1y['Price_Change'] < 0]['Volume'].sum()
                            vai = round(up_volume_total / down_volume_total, 2) if down_volume_total > 0 else 1.0

                            pullback_days = df_1y[df_1y['Price_Change'] < 0]
                            dry_volume_pullbacks = pullback_days[pullback_days['Volume'] < pullback_days['Vol_MA20']]
                            absorption_ratio = round((len(dry_volume_pullbacks) / len(pullback_days) * 100), 1) if len(pullback_days) > 0 else 50.0

                            q_lows = [df_1y['Low'].iloc[i:i+60].min() for i in range(0, len(df_1y)-30, 60)]
                            q_highs = [df_1y['High'].iloc[i:i+60].max() for i in range(0, len(df_1y)-30, 60)]
                            is_higher_lows = len(q_lows) >= 2 and q_lows[-1] > q_lows[0]
                            is_lower_highs = len(q_highs) >= 2 and q_highs[-1] < q_highs[0]

                            recent_df = df_1y.tail(30)
                            resistance_level = float(recent_df['High'].max())
                            support_level = float(recent_df['Low'].min())

                            if vai >= 1.35 and is_higher_lows:
                                phase_title = "🟢 INSTITUTIONAL RE-ACCUMULATION (Markup Phase)"
                                phase_color = "#22c55e"
                                phase_desc = f"Smart Money pichle 6-12 mahine se dips par quantity absorb kar raha hai. Positive wave volume ({vai}x) negative wave se kaafi zyada hai aur dips par volume dry-up ({absorption_ratio}%) ho raha hai."
                            elif vai <= 0.85 and is_lower_highs:
                                phase_title = "🔴 INSTITUTIONAL DISTRIBUTION (Exit / Mark-Down Phase)"
                                phase_color = "#ef4444"
                                phase_desc = f"Big players rallies par quantity unload kar rahe hain. Downward waves par selling volume ({round(1/vai, 2)}x) kaafi heavy hai aur rallies weak volume ke sath reject ho rahi hain."
                            elif vai >= 1.15:
                                phase_title = "⚡ EARLY ACCUMULATION (Silent Absorption on Dips)"
                                phase_color = "#38bdf8"
                                phase_desc = f"Big players quietly baseline build kar rahe hain. Dips par low volume absorption chal rahi hai, base breakout par momentum trigger ho sakta hai."
                            else:
                                phase_title = "⚖️ RANGE-BOUND EQUILIBRIUM (Sideways Base)"
                                phase_color = "#f59e0b"
                                phase_desc = f"Buying aur Selling waves ka volume lagbhag balance (VAI: {vai}x) hai. Big players clear directional move initiate karne ka wait kar rahe hain."

                            top_footprint_days = df_1y[df_1y['Volume'] > 2.0 * df_1y['Vol_MA20']].tail(10)

                            st.session_state['analysis_cache'][tracker_stock] = {
                                "current_p": current_p, "vai": vai, "absorption_ratio": absorption_ratio,
                                "resistance_level": resistance_level, "support_level": support_level,
                                "phase_title": phase_title, "phase_color": phase_color, "phase_desc": phase_desc,
                                "top_footprint_days": top_footprint_days, "is_higher_lows": is_higher_lows
                            }
                    except Exception as e:
                        st.error(f"Analysis Error: {e}")

            if tracker_stock in st.session_state['analysis_cache']:
                res = st.session_state['analysis_cache'][tracker_stock]
                st.success(f"✅ Multi-Month Wyckoff Analysis Complete for **{tracker_stock}**")
                
                sig_color = res.get('phase_color', '#38bdf8')
                sig_title = res.get('phase_title', 'Analysis Ready')
                sig_desc = res.get('phase_desc', '')
                
                st.markdown(f"""
                <div style="background-color: #1e1e2f; color: white; padding: 18px; border-radius: 8px; border-left: 6px solid {sig_color}; margin-bottom: 20px;">
                    <h3 style="margin: 0; color: {sig_color};">{sig_title}</h3>
                    <p style="margin: 8px 0 0 0; font-size: 14px; color: #d4d4d8; line-height: 1.5;">{sig_desc}</p>
                </div>
                """, unsafe_allow_html=True)
                
                col_m1, col_m2, col_m3, col_m4 = st.columns(4)
                col_m1.metric("Volume Asymmetry (VAI)", f"{res.get('vai', 1.0)}x", "Bullish Bias" if res.get('vai', 1.0) > 1.2 else "Bearish Bias" if res.get('vai', 1.0) < 0.85 else "Neutral")
                col_m2.metric("Dip Absorption Ratio", f"{res.get('absorption_ratio', 50.0)}%", "Dry Volume on Pullbacks")
                col_m3.metric("Multi-Month Structure", "Step Higher-Lows 📈" if res.get('is_higher_lows') else "Lower Highs / Base 📉")
                col_m4.metric("Current LTP", f"₹{res.get('current_p', 0.0):.2f}")

                st.markdown("---")
                st.markdown("#### ⚖️ Institutional Buying Dominance vs Selling Pressure (1-Year Cycle)")
                dominance_pct = int(min(95, max(5, (res.get('vai', 1.0) / (res.get('vai', 1.0) + 1.0)) * 100)))
                st.progress(dominance_pct / 100)
                c_left, c_right = st.columns(2)
                c_left.markdown(f"🟢 **Buying / Accumulation Power:** `{dominance_pct}%`")
                c_right.markdown(f"🔴 **Selling / Distribution Pressure:** `{100 - dominance_pct}%`")

                st.markdown("---")
                st.subheader("🏢 Key Institutional Zones (Support / Resistance)")
                sr1, sr2 = st.columns(2)
                sr1.markdown(f"""
                <div style="background-color: #182822; border-left: 5px solid #22c55e; padding: 12px; border-radius: 6px;">
                    <b style="color: #4ade80; font-size: 15px;">🟢 Institutional Absorption & Entry Zone (Support): ₹{res.get('support_level', 0.0):.2f}</b><br>
                    <span style="font-size: 12px; color: #a1a1aa;">Big players is level ke kareeb aakar dry volume par fresh orders add karte hain.</span>
                </div>
                """, unsafe_allow_html=True)
                
                sr2.markdown(f"""
                <div style="background-color: #261b23; border-left: 5px solid #ef4444; padding: 12px; border-radius: 6px;">
                    <b style="color: #f87171; font-size: 15px;">🔴 Institutional Profit Booking Zone (Resistance): ₹{res.get('resistance_level', 0.0):.2f}</b><br>
                    <span style="font-size: 12px; color: #a1a1aa;">Is level par smart money partial profits book karta hai ya breakout rally generate hoti hai.</span>
                </div>
                """, unsafe_allow_html=True)

                st.markdown("---")
                bp_days = res.get('top_footprint_days', pd.DataFrame())
                if isinstance(bp_days, pd.DataFrame) and not bp_days.empty:
                    st.subheader("🚨 Major Multi-Month Institutional Footprint Days (>2.0x Average Volume)")
                    st.dataframe(pd.DataFrame([{"Date": d.strftime('%Y-%m-%d'), "Close Price (₹)": round(row['Close'], 2), "Day Change (%)": round(row['Price_Change_Pct'], 2), "Volume Traded": int(row['Volume']), "Institutional Intent": "🟢 Big Player Buying Wave" if row['Price_Change_Pct'] > 0 else "🔴 Institutional Sell / Dump"} for d, row in bp_days.iterrows()]), use_container_width=True)

    # --- MODULE 8: BANK NIFTY OPTIONS CHAIN ---
    elif segment == "Bank Nifty Options":
        st.subheader("📊 Live Bank Nifty Option Chain & Greeks")
        try:
            option_chain = dhan_session.get_option_chain(symbol='BANKNIFTY', expiry='2026-08-27', exchange_segment=dhan_session.NSE)
            if option_chain and 'data' in option_chain:
                df_oc = pd.DataFrame(option_chain['data'])
                spot_price = 52000
                df_oc = df_oc[(df_oc['strike_price'] > spot_price - 1000) & (df_oc['strike_price'] < spot_price + 1000)]
                st.dataframe(pd.DataFrame({"Call LTP": df_oc[df_oc['option_type'] == 'CALL'].reset_index(drop=True)['ltp'], "Strike": df_oc[df_oc['option_type'] == 'CALL'].reset_index(drop=True)['strike_price'], "Put LTP": df_oc[df_oc['option_type'] == 'PUT'].reset_index(drop=True)['ltp']}), use_container_width=True)
            else:
                st.info("Market hours ke dauran live option chain yahan load hogi.")
        except Exception:
            st.info("Market hours mein option chain data available hoga.")
    
    # --- MODULE 9: ORDER BOOK & TRADE LEDGER ---
    elif segment == "Trading Terminal (Order Book)":
        st.subheader("📒 Complete Order Ledger & History")
        df_all = pd.read_sql("SELECT date, segment, qty, entry_price, exit_price, pnl, status, mode FROM trades ORDER BY date DESC", conn)
        def color_ledger(val): return '' if pd.isna(val) or val == 0 else ('color: green; font-weight: bold;' if val > 0 else 'color: red; font-weight: bold;')
        if not df_all.empty: st.dataframe(df_all.style.map(color_ledger, subset=['pnl']), use_container_width=True)
        else: st.info("No trades found.")

else:
    st.error("API Connection Failed!")