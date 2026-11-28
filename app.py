import streamlit as st
import yfinance as yf
import numpy as np
from datetime import datetime

st.set_page_config(page_title="High-Potential Multi-Sector Command Center", layout="wide")

MARKETS = {
    "🇮🇳 Groww (India NSE)": {
        "sectors": {
            "📈 Capital Markets": [
                ("HDFCAMC.NS","LARGE","Net Profit +24% YoY | 75%+ Margin | Top mutual fund house, strong SIP inflows"),
                ("ICICIGI.NS","LARGE","Net Profit +20% YoY | ROE 19% | Leading private general insurer & market share gainer"),
                ("SBILIFE.NS","LARGE","Net Profit +18% YoY | VNB Margin 28% | Bancassurance distribution moat"),
                ("BAJFINANCE.NS","LARGE","Net Profit +19% YoY | AUM +26% YoY | Dominant consumer & MSME NBFC"),
                ("JIOFIN.NS","LARGE","Digital Lending + AMC | BlackRock JV | High-potential financial ecosystem"),
                ("BSE.NS","MID","Net Profit +75% YoY | Cash-Rich | Options market share & Star MF platform boom"),
                ("MOTILALOFS.NS","MID","Net Profit +40% YoY | ROE 24% | Capital markets, AMC & wealth compounder"),
                ("360ONE.NS","MID","Net Profit +25% YoY | Recurring ARR | India #1 ultra-HNI wealth manager"),
                ("NIPPONLIFE.NS","MID","Net Profit +29% YoY | ETF Leader | Fast-growing retail SIP & passive AUM"),
                ("KFINTECH.NS","MID","Net Profit +34% YoY | Global RTA | Mutual fund & international issuer solutions"),
                ("CDSL.NS","SMALL","Net Profit +35% YoY | 60%+ Margin | Monopoly demat depository riding retail boom"),
                ("MCX.NS","SMALL","Net Profit +65% YoY | FCF Strong | Monopoly commodity exchange options surge"),
                ("ANGELONE.NS","SMALL","Net Profit +28% YoY | ROE 32% | High-growth digital retail broking app"),
                ("CAMS.NS","SMALL","Net Profit +22% YoY | Duopoly Moat | Mutual fund registrar & KYC backbone"),
                ("ANANDRATHI.NS","SMALL","Net Profit +38% YoY | ROE 40% | High-growth private wealth management")
            ],
            "💊 Pharma & Healthcare": [
                ("SUNPHARMA.NS","LARGE","Net Profit +21% YoY | Specialty R&D | India #1 pharma & global specialty leader"),
                ("APOLLOHOSP.NS","LARGE","Net Profit +33% YoY | Occupancy 68% | Hospital bed expansion & Apollo 24/7"),
                ("DIVISLAB.NS","LARGE","Net Profit +26% YoY | Custom Synthesis | Global API & GLP-1 peptide CDMO play"),
                ("CIPLA.NS","LARGE","Net Profit +17% YoY | Net Cash Rs 8000Cr | Strong respiratory & US generics"),
                ("TORNTPHARM.NS","LARGE","Net Profit +22% YoY | Chronic Therapies | High-margin branded formulations"),
                ("MAXHEALTH.NS","MID","Net Profit +24% YoY | Highest ARPOB | Metro hospital chain margin leader"),
                ("LUPIN.NS","MID","Net Profit +45% YoY | Complex Generics | Respiratory & inhalation margin surge"),
                ("SYNGENE.NS","MID","Net Profit +16% YoY | Biologics CDMO | Global pharma R&D outsourcing partner"),
                ("MEDANTA.NS","MID","Net Profit +28% YoY | Super-Specialty | High-growth North India hospital expansion"),
                ("LAURUSLABS.NS","MID","CDMO Turnaround | Biologics & Oncology | High operating leverage recovery"),
                ("NEULANDLAB.NS","SMALL","Net Profit +42% YoY | Peptide CDMO | Custom drug manufacturing powerhouse"),
                ("KIMS.NS","SMALL","Net Profit +22% YoY | Regional Moat | High-ROCE South India hospital network"),
                ("LALPATHLAB.NS","SMALL","Net Profit +25% YoY | Net Cash | Diagnostic network & specialized test growth"),
                ("MARKSANS.NS","SMALL","Net Profit +26% YoY | Net Cash | US & UK OTC store-brand pharma expansion"),
                ("NARAYANA.NS","SMALL","Net Profit +21% YoY | Cayman + India | Cardiac & oncology hospital value leader")
            ],
            "🛢️ Oil & Energy": [
                ("RELIANCE.NS","LARGE","Net Profit +12% YoY | FCF Strong | Refining, Jio telecom & green energy giant"),
                ("NTPC.NS","LARGE","Net Profit +14% YoY | Green Energy | Power generation & renewable capacity boom"),
                ("ONGC.NS","LARGE","Net Profit +15% YoY | Dividend 4.5% | India #1 upstream oil & gas producer"),
                ("POWERGRID.NS","LARGE","Net Profit +9% YoY | Dividend 4.0% | Monopoly national power transmission grid"),
                ("ADANIGREEN.NS","LARGE","Capacity +35% YoY | Solar & Wind | India largest utility-scale renewable developer"),
                ("TATAPOWER.NS","MID","Net Profit +18% YoY | Solar & EV | Integrated renewable utility & rooftop solar"),
                ("GAIL.NS","MID","Net Profit +30% YoY | Gas Grid | Natural gas transmission & petrochemicals"),
                ("NHPC.NS","MID","Net Profit +16% YoY | Hydro + Solar | Clean baseload hydro & pumped storage"),
                ("PETRONET.NS","MID","Net Profit +16% YoY | High FCF | India largest LNG import terminal operator"),
                ("TORNTPOWER.NS","MID","Net Profit +24% YoY | Distribution + Green | High-ROCE private power utility"),
                ("KPIGREEN.NS","SMALL","Net Profit +55% YoY | Solar IPP | Fast-growing Gujarat renewable developer"),
                ("SUZLON.NS","SMALL","Net Profit +95% YoY | Net Cash | India #1 wind turbine manufacturer turnaround"),
                ("INOXWIND.NS","SMALL","Order Book Record | Wind EPC | High-growth wind energy equipment & O&M"),
                ("WAAREEENER.NS","SMALL","Net Profit +60% YoY | Solar Modules | India #1 solar PV module manufacturer"),
                ("PREMIERENE.NS","SMALL","Net Profit +70% YoY | Solar Cells | High-margin domestic solar cell & module maker")
            ],
            "🛒 FMCG & Consumer": [
                ("HINDUNILVR.NS","LARGE","Net Profit +8% YoY | FCF 100% | India #1 personal care & home staples"),
                ("ITC.NS","LARGE","Net Profit +11% YoY | Dividend 3.2% | High-cash FMCG, paperboards & agri business"),
                ("VBL.NS","LARGE","Net Profit +26% YoY | PepsiCo Bottler | High-growth beverages & Africa expansion"),
                ("NESTLEIND.NS","LARGE","Net Profit +14% YoY | ROE 100%+ | Packaged foods, coffee & nutrition leader"),
                ("TRENT.NS","LARGE","Net Profit +48% YoY | Zudio Boom | India fastest-growing fashion & retail chain"),
                ("TATACONSUM.NS","MID","Net Profit +19% YoY | Tea, Coffee & Food | Expanding packaged foods & Starbucks JV"),
                ("MARICO.NS","MID","Net Profit +15% YoY | Parachute & Foods | Hair oils & healthy foods margin gains"),
                ("GODREJCP.NS","MID","Net Profit +18% YoY | Household & Personal | Emerging market & India volume growth"),
                ("UBL.NS","MID","Net Profit +22% YoY | Kingfisher | Premium beer market leader, margin recovery"),
                ("DEVYANI.NS","MID","Store Expansion | KFC & Pizza Hut | High-potential QSR consumption compounder"),
                ("BIKAJI.NS","SMALL","Net Profit +29% YoY | Net Cash | Ethnic snacks distribution & margin expansion"),
                ("JYOTHYLAB.NS","SMALL","Net Profit +24% YoY | Zero Debt | Dishwash & household care market share gains"),
                ("HONASA.NS","SMALL","Rev Growth +20% YoY | Mamaearth & Derma | Digital-first beauty & personal care"),
                ("RADICO.NS","SMALL","Net Profit +25% YoY | Premium Spirits | Luxury alcobev brand premiumization"),
                ("CCL.NS","SMALL","Net Profit +21% YoY | Instant Coffee | Global B2B & Continental consumer coffee")
            ]
        }
    }
}
MARKETS["🇺🇸 IBKR (US & Global)"] = {
    "sectors": {
        "📈 Capital Markets": [
            ("GS","LARGE","Net Profit +28% YoY | ROE 13% | M&A advisory rebound & wealth fees"),
            ("BLK","LARGE","Net Profit +18% YoY | $11T+ AUM | World #1 asset manager & iShares ETFs"),
            ("ICE","LARGE","Net Profit +16% YoY | NYSE & Energy | High-margin exchange & mortgage data"),
            ("CME","LARGE","Net Profit +15% YoY | Derivatives | Global interest rate & commodity exchange"),
            ("KKR","LARGE","Net Profit +32% YoY | Private Credit | Alternative asset management powerhouse"),
            ("IBKR","MID","Net Profit +30% YoY | 70% Margin | Automated global brokerage account surge"),
            ("HOOD","MID","Net Profit +45% YoY | FCF +50% | Growing retail assets, options & crypto"),
            ("LPLA","MID","Net Profit +21% YoY | Wealth Tech | Fast-growing independent advisor platform"),
            ("CBOE","MID","Net Profit +19% YoY | VIX & Options | Index options volume compounder"),
            ("MKTX","MID","Fixed Income Tech | Electronic Bonds | Institutional bond trading platform"),
            ("STEP","SMALL","Net Profit +35% YoY | Private Markets | High-growth private wealth & institutional"),
            ("PJT","SMALL","Net Profit +38% YoY | Boutique M&A | Restructuring & strategic advisory leader"),
            ("VIRT","SMALL","Net Profit +35% YoY | Dividend 3.5% | Electronic market-making liquidity provider"),
            ("HLNE","SMALL","Net Profit +27% YoY | Private Equity | Private markets data & fund solutions"),
            ("FUTU","SMALL","Net Profit +34% YoY | Global Retail | High-growth Asia & US digital brokerage")
        ],
        "💊 Pharma & Healthcare": [
            ("LLY","LARGE","Net Profit +65% YoY | FCF +42% | GLP-1 metabolic franchise record margins"),
            ("ISRG","LARGE","Net Profit +21% YoY | FCF +26% | Robotic surgery procedure growth, zero debt"),
            ("VRTX","LARGE","Net Profit +18% YoY | FCF $4.1B | Cystic fibrosis monopoly & pain pipeline"),
            ("REGN","LARGE","Net Profit +16% YoY | Net Cash $15B | Dupixent & Eylea biotech powerhouse"),
            ("BSX","LARGE","Net Profit +24% YoY | MedTech Leader | Pulsed-field ablation & cardiac devices"),
            ("DXCM","MID","Net Profit +25% YoY | FCF +30% | Continuous glucose monitoring adoption"),
            ("PODD","MID","Net Profit +32% YoY | FCF Positive | Tubeless insulin pump recurring revenue"),
            ("VEEV","MID","Net Profit +22% YoY | Life Sciences Cloud | Monopoly pharma CRM & clinical software"),
            ("EXEL","MID","Net Profit +40% YoY | Oncology | Cabometyx cash flow & pipeline expansion"),
            ("ALNY","MID","Rev Growth +35% YoY | RNAi Therapeutics | Cardiomyopathy & rare disease leader"),
            ("TMDX","SMALL","Net Profit +80% YoY | Organ Transport | High-growth transplant aviation moat"),
            ("HALO","SMALL","Net Profit +28% YoY | FCF +33% | High-margin drug-delivery royalty platform"),
            ("INSP","SMALL","Net Profit +45% YoY | Sleep Apnea | Neurostimulation medical device growth"),
            ("CRNX","SMALL","Endocrinology | Oral Peptides | High-potential rare endocrine pipeline"),
            ("IRTC","SMALL","Rev Growth +20% YoY | Cardiac Monitoring | AI-enabled wearable ECG patch leader")
        ],
        "🛢️ Oil & Energy": [
            ("XOM","LARGE","Net Profit +11% YoY | FCF $34B | Low-cost Permian & Guyana assets"),
            ("CVX","LARGE","Net Profit +9% YoY | FCF $21B | Disciplined capex & shareholder buybacks"),
            ("CEG","LARGE","Net Profit +35% YoY | Nuclear AI Power | Largest US carbon-free nuclear fleet"),
            ("SLB","LARGE","Net Profit +16% YoY | FCF +22% | Offshore & international drilling tech"),
            ("COP","LARGE","Net Profit +14% YoY | FCF $11B | Low breakeven oil production & returns"),
            ("VST","MID","Net Profit +50% YoY | AI Data-Center Power | Nuclear & gas power generation surge"),
            ("GEV","MID","FCF Inflection | Grid & Wind Turbines | Electrification & gas turbine backlog"),
            ("FANG","MID","Net Profit +19% YoY | FCF Yield 9% | Pure-play Permian Basin low-cost operator"),
            ("TRGP","MID","Net Profit +26% YoY | FCF +24% | Fee-based Permian midstream pipeline cash"),
            ("EQT","MID","Net Profit +17% YoY | Natural Gas | Largest US gas producer for AI power"),
            ("NEXT","SMALL","LNG Export | Rio Grande LNG | High-upside US liquefied natural gas developer"),
            ("MTDR","SMALL","Net Profit +21% YoY | FCF +18% | Delaware Basin production & midstream"),
            ("CHRD","SMALL","Net Profit +18% YoY | Net Cash | Williston Basin FCF & dividend machine"),
            ("SM","SMALL","Net Profit +15% YoY | FCF Yield 11% | High-margin Texas & Utah oil/gas"),
            ("FLNC","SMALL","Rev Growth +35% YoY | Grid Batteries | Utility-scale energy storage leader")
        ],
        "🛒 FMCG & Consumer": [
            ("COST","LARGE","Net Profit +12% YoY | Renewal 93% | Membership warehouse retail compounder"),
            ("WMT","LARGE","Net Profit +14% YoY | E-Com +22% | Grocery dominance & high-margin ads"),
            ("PG","LARGE","Net Profit +9% YoY | Dividend King | Household & personal care pricing power"),
            ("KO","LARGE","Net Profit +10% YoY | Dividend 3.0% | Asset-light global beverage moat"),
            ("PEP","LARGE","Net Profit +9% YoY | Frito-Lay | Global snacks & beverage cash compounder"),
            ("SFM","MID","Net Profit +34% YoY | Organic Grocery | High-ROIC specialty grocery expansion"),
            ("ONON","MID","Net Profit +48% YoY | Gross Margin 60% | Fast-growing global athletic footwear"),
            ("CAVA","MID","Net Profit +90% YoY | Same-Store +18% | Fast-casual Mediterranean expansion"),
            ("DECK","MID","Net Profit +24% YoY | Hoka & UGG | High-margin footwear brand momentum"),
            ("CHD","MID","Net Profit +12% YoY | Arm & Hammer | Resilient household staples compounder"),
            ("CELH","SMALL","Net Profit +38% YoY | Debt-Free | Functional energy drink distribution growth"),
            ("ELF","SMALL","Net Profit +48% YoY | Mass Cosmetics | High-growth beauty & skincare disruptor"),
            ("VITL","SMALL","Net Profit +45% YoY | Ethical Foods | Pasture-raised eggs & butter growth"),
            ("BROS","SMALL","Net Profit +62% YoY | Drive-Thru Coffee | High-ROIC specialty coffee expansion"),
            ("ODD","SMALL","Net Profit +40% YoY | AI Beauty Tech | Direct-to-consumer beauty platform")
        ]
    }
}
MARKETS["🌐 eToro (Global & Gold)"] = {
    "sectors": {
        "🥇 Gold & Precious Metals": [
            ("GC=F","LARGE","Spot Gold Commodity (XAU/USD) | Central Bank Buying & Real Yield Hedge"),
            ("GLD","LARGE","SPDR Physical Gold ETF | Expense 0.40% | Direct 1:1 bullion tracking on eToro"),
            ("IAU","LARGE","iShares Gold Trust ETF | Expense 0.25% | Low-cost physical gold exposure"),
            ("NEM","LARGE","Net Profit +42% YoY | FCF $1.6B | World #1 gold miner, bullion leverage"),
            ("GOLD","LARGE","Net Profit +35% YoY | FCF +48% | Barrick Tier-1 gold & copper mines"),
            ("AEM","MID","Net Profit +55% YoY | Record FCF | Agnico Eagle low-cost mines"),
            ("KGC","MID","Net Profit +60% YoY | FCF Yield 9% | Kinross Gold margin expansion"),
            ("GDX","MID","VanEck Gold Miners ETF | Diversified | Broad exposure to global gold producers"),
            ("WPM","MID","Net Profit +28% YoY | 80% Margin | Wheaton Precious Metals royalty streaming"),
            ("SLV","LARGE","iShares Silver Trust ETF | Solar + Industrial | High-beta silver commodity play")
        ],
        "📈 Capital Markets & Fintech": [
            ("GS","LARGE","Net Profit +28% YoY | ROE 13% | Global investment banking & wealth"),
            ("BLK","LARGE","Net Profit +18% YoY | $11T+ AUM | Asset management & ETF giant"),
            ("COIN","MID","Net Profit +90% YoY | Institutional Custody | Regulated crypto & capital exchange"),
            ("HOOD","MID","Net Profit +45% YoY | FCF +50% | Retail trading & net interest surge"),
            ("IBKR","MID","Net Profit +30% YoY | 70% Margin | Global multi-asset electronic broker"),
            ("SOFI","MID","Net Profit Positive | Rev +26% YoY | Digital fintech & lending ecosystem"),
            ("NU","LARGE","Net Profit +85% YoY | 100M+ Customers | Latin America #1 digital bank")
        ],
        "💊 Pharma & Healthcare": [
            ("LLY","LARGE","Net Profit +65% YoY | FCF +42% | Weight-loss & diabetes blockbuster leader"),
            ("NVO","LARGE","Net Profit +28% YoY | Ozempic & Wegovy | Global GLP-1 pharma powerhouse"),
            ("ISRG","LARGE","Net Profit +21% YoY | FCF +26% | Robotic surgery global leader"),
            ("HIMS","SMALL","Net Profit +65% YoY | Telehealth | Personalized wellness & hair/weight care"),
            ("TMDX","SMALL","Net Profit +80% YoY | Organ Transport | High-growth medical technology moat")
        ],
        "🛢️ Oil & Energy": [
            ("CL=F","LARGE","WTI Crude Oil Commodity | Global Benchmark | Direct oil futures tracker"),
            ("XOM","LARGE","Net Profit +11% YoY | FCF $34B | Integrated global oil, gas & refining"),
            ("CEG","LARGE","Net Profit +35% YoY | Nuclear AI Power | Clean baseload nuclear power"),
            ("OXY","MID","Net Profit +15% YoY | Permian Basin | Buffett-backed US oil producer"),
            ("ENPH","MID","Solar Microinverters | Clean Energy | Residential solar & battery leader")
        ],
        "🛒 FMCG & Global Brands": [
            ("COST","LARGE","Net Profit +12% YoY | Warehouse Club | Global bulk retail & membership"),
            ("KO","LARGE","Net Profit +10% YoY | Global Beverages | 200+ countries distribution moat"),
            ("MDLZ","LARGE","Net Profit +13% YoY | Oreo & Cadbury | Global snacking compounder"),
            ("ELF","SMALL","Net Profit +48% YoY | Mass Cosmetics | High-growth beauty disruptor"),
            ("CELH","SMALL","Net Profit +38% YoY | Energy Drinks | Fast-growing functional beverage")
        ]
    }
}
MARKETS["🇮🇳 Groww (India NSE)"]["sectors"]["💻 IT & Digital Tech"] = [
    ("TCS.NS","LARGE","Net Profit +10% YoY | FCF Rs 42000Cr | Industry-leading IT margins & dividends"),
    ("INFY.NS","LARGE","Net Profit +11% YoY | FCF 95% | Global enterprise AI & cloud deals"),
    ("HCLTECH.NS","LARGE","Net Profit +14% YoY | Dividend 3.2% | Strong ER&D and software services momentum"),
    ("TECHM.NS","LARGE","Net Profit +25% YoY | Margin Turnaround | Telecom & enterprise margin recovery"),
    ("WIPRO.NS","LARGE","Net Profit +12% YoY | Buyback & Dividend | IT consulting & cloud modernization"),
    ("PERSISTENT.NS","MID","Net Profit +26% YoY | FCF +24% | High-growth product engineering & cloud IT"),
    ("COFORGE.NS","MID","Net Profit +22% YoY | Order Book +18% | BFSI & travel digital transformation"),
    ("TATAELXSI.NS","MID","Net Profit +12% YoY | Net Cash | Automotive design & healthcare ER&D"),
    ("KPITTECH.NS","SMALL","Net Profit +32% YoY | FCF +28% | Pure-play EV & autonomous mobility software"),
    ("NETWEB.NS","SMALL","Net Profit +52% YoY | AI Supercomputing | Sovereign AI & high-end server builder")
]
MARKETS["🇮🇳 Groww (India NSE)"]["sectors"]["🏦 Banking & Finance"] = [
    ("HDFCBANK.NS","LARGE","Net Profit +18% YoY | ROE 16% | India largest private bank, steady NIMs"),
    ("ICICIBANK.NS","LARGE","Net Profit +22% YoY | ROA 2.3% | Best-in-class retail & digital loan growth"),
    ("SBIN.NS","LARGE","Net Profit +24% YoY | ROE 18% | PSU banking leader, strong credit growth"),
    ("KOTAKBANK.NS","LARGE","Net Profit +16% YoY | CAR 22% | High-CASA private bank & wealth franchise"),
    ("AXISBANK.NS","LARGE","Net Profit +19% YoY | ROE 17% | Corporate & retail banking margin expansion"),
    ("CHOLAFIN.NS","MID","Net Profit +28% YoY | AUM +32% YoY | High-growth vehicle & home finance NBFC"),
    ("FEDERALBNK.NS","MID","Net Profit +21% YoY | GNPA 2.1% | Fast-growing mid-tier private bank"),
    ("SHRIRAMFIN.NS","MID","Net Profit +20% YoY | NIM 9.0% | Commercial vehicle & MSME lending leader"),
    ("IDFCFIRSTB.NS","MID","Retail Loans +25% YoY | Digital Bank | High-CASA retail banking turnaround"),
    ("UJJIVANSFB.NS","SMALL","Net Profit +17% YoY | ROA 2.4% | Microfinance & affordable housing recovery")
]
MARKETS["🇮🇳 Groww (India NSE)"]["sectors"]["🚗 Auto, EV & Defense"] = [
    ("M&M.NS","LARGE","Net Profit +23% YoY | SUV & Tractor Leader | Dominant EV & rural tractor cycle"),
    ("TATAMOTORS.NS","LARGE","Net Profit +32% YoY | Net Debt Zero | JLR cash flow + Indian EV leader"),
    ("MARUTI.NS","LARGE","Net Profit +19% YoY | Net Cash Rs 45000Cr | Hybrid & CNG volume expansion"),
    ("BAJAJ-AUTO.NS","LARGE","Net Profit +18% YoY | FCF Strong | Chetak EV + Triumph export scaling"),
    ("BEL.NS","LARGE","Net Profit +25% YoY | Zero Debt | Defense radar & electronics monopoly"),
    ("HAL.NS","MID","Net Profit +22% YoY | Net Cash Rs 26000Cr | Fighter jet & helicopter order book"),
    ("SONACOMS.NS","MID","Net Profit +26% YoY | EV Order Book 78% | Global EV differential & motor supplier"),
    ("MOTHERSON.NS","MID","Net Profit +38% YoY | Global Wiring | Auto component acquisition scale"),
    ("OLECTRA.NS","SMALL","Net Profit +34% YoY | 10000+ E-Bus Backlog | Electric bus manufacturing leader"),
    ("DATAPATTNS.NS","SMALL","Net Profit +28% YoY | 40%+ EBITDA Margin | Indigenous defense avionics & radar")
]
MARKETS["🇺🇸 IBKR (US & Global)"]["sectors"]["💻 Technology & AI"] = [
    ("NVDA","LARGE","Net Profit +58% YoY | FCF +62% | AI data-center leader, 55% net margin"),
    ("MSFT","LARGE","Net Profit +15% YoY | FCF +18% | Cloud & Copilot recurring cash engine"),
    ("AAPL","LARGE","Net Profit +11% YoY | FCF $108B | Services margin expansion, fortress balance sheet"),
    ("AVGO","LARGE","Net Profit +24% YoY | FCF +21% | Custom AI chips + VMware software"),
    ("CRWD","MID","Net Profit +34% YoY | FCF +31% | Cloud cybersecurity ARR growth"),
    ("PLTR","MID","Net Profit +85% YoY | US Commercial +54% | Enterprise AI platform adoption"),
    ("NET","MID","Net Profit +29% YoY | FCF +40% | Edge network & AI inference scaling"),
    ("IONQ","SMALL","Rev Growth +75% YoY | Cash Runway 3+ Yrs | Early-stage quantum computing leader")
]
MARKETS["🇺🇸 IBKR (US & Global)"]["sectors"]["🏦 Banking & Financials"] = [
    ("JPM","LARGE","Net Profit +16% YoY | ROE 17% | Fortress balance sheet, dominant US bank"),
    ("V","LARGE","Net Profit +14% YoY | FCF $19B | 50%+ net margins, global cross-border volume"),
    ("MA","LARGE","Net Profit +15% YoY | FCF $12B | Asset-light global payment network"),
    ("BAC","LARGE","Net Profit +12% YoY | Net Interest Income | Retail banking & wealth compounder"),
    ("SOFI","MID","Net Profit Positive | Rev +26% YoY | Digital banking & tech platform scaling"),
    ("ALLY","MID","Net Profit +14% YoY | Dividend 3.3% | Auto-lending stabilization as rates ease")
]
MARKETS["🇺🇸 IBKR (US & Global)"]["sectors"]["🚗 Auto, EV & Industrials"] = [
    ("TSLA","LARGE","Net Profit +17% YoY | Energy +52% | FSD AI, robotics & Megapack scaling"),
    ("CAT","LARGE","Net Profit +13% YoY | FCF $9.5B | Infrastructure & mining equipment backlog"),
    ("GE","LARGE","Net Profit +35% YoY | FCF +28% | Pure-play aerospace engines & service moat"),
    ("UBER","LARGE","Net Profit +42% YoY | FCF $5.2B | Mobility & delivery operating leverage"),
    ("AXON","MID","Net Profit +31% YoY | FCF +27% | Law-enforcement cloud software & ecosystem"),
    ("AVAV","SMALL","Net Profit +33% YoY | Rev +29% YoY | Loitering munitions & tactical UAS demand")
]
MARKETS["🌐 eToro (Global & Gold)"]["sectors"]["🔥 Top AI & Tech"] = [
    ("NVDA","LARGE","Net Profit +58% YoY | FCF +62% | AI GPU dominance, 55% net margin"),
    ("META","LARGE","Net Profit +35% YoY | FCF $52B | AI ad-targeting & Reels monetization"),
    ("AMZN","LARGE","Net Profit +55% YoY | FCF $48B | AWS cloud & retail margin expansion"),
    ("GOOGL","LARGE","Net Profit +31% YoY | FCF $60B | Search, YouTube & Cloud cash powerhouse"),
    ("AMD","MID","Net Profit +31% YoY | Data Center +122% | AI accelerator market share gains"),
    ("PLTR","MID","Net Profit +85% YoY | Enterprise AI | Commercial & defense AI adoption")
]
MARKETS["🌐 eToro (Global & Gold)"]["sectors"]["🚗 Auto, EV & Finance"] = [
    ("TSLA","LARGE","Net Profit +17% YoY | Energy +52% | Global EV, FSD AI & Megapack leader"),
    ("JPM","LARGE","Net Profit +16% YoY | ROE 17% | Global banking & wealth management leader"),
    ("V","LARGE","Net Profit +14% YoY | FCF $19B | Global digital payments network"),
    ("RACE","LARGE","Net Profit +21% YoY | 38% EBITDA Margin | Ferrari luxury pricing power moat"),
    ("RIVN","MID","EV Adventure Vehicles | VW Software JV | Cost reduction & R2 platform catalyst")
]
if "custom_watchlist" not in st.session_state:
    st.session_state.custom_watchlist = ["TCS.NS", "INFY.NS", "CDSL.NS", "TRENT.NS", "GC=F", "NVDA", "LLY"]

@st.cache_data(ttl=120, show_spinner=False)
def fetch_sector_bulk(tickers):
    out = {}
    try:
        raw = yf.download(tickers, period="3mo", interval="1d", group_by="ticker", progress=False, threads=True)
        for sym in tickers:
            try:
                df = raw[sym].dropna() if len(tickers) > 1 else raw.dropna()
                if df is None or df.empty or len(df) < 10:
                    continue
                p = round(float(df["Close"].iloc[-1]), 2)
                sup = round(float(df["Low"].tail(20).min()), 2)
                res = round(float(df["High"].tail(35).max()), 2)
                if res <= p: res = round(p * 1.07, 2)
                delta = df["Close"].diff()
                gain = (delta.where(delta > 0, 0)).rolling(14).mean()
                loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
                rs = gain / loss.replace(0, np.nan)
                rsi_val = 100 - (100 / (1 + rs.iloc[-1]))
                rsi = int(rsi_val) if not np.isnan(rsi_val) else 50
                out[sym] = (p, sup, res, rsi)
            except Exception:
                continue
    except Exception:
        pass
    return out

with st.sidebar:
    st.title("🌐 Platform Switcher")
    selected_platform = st.radio("Select Brokerage Universe:", list(MARKETS.keys()), index=0)
    st.divider()
    st.subheader("🔍 Quick Scan Any Ticker")
    new_sym = st.text_input("Add Groww (.NS), IBKR, or eToro Symbol:", placeholder="e.g. BSE.NS or CEG")
    if st.button("Add & Scan Ticker", use_container_width=True) and new_sym.strip():
        clean = new_sym.strip().upper()
        if clean not in st.session_state.custom_watchlist:
            st.session_state.custom_watchlist.insert(0, clean)

sectors_dict = MARKETS[selected_platform]["sectors"]
c1, c2 = st.columns(2)
c1.title(f"{selected_platform} — High-Potential Screener")
c1.caption(f"Last Refresh: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | 15 Stocks per Sector")
if c2.button("🔄 Refresh Intraday Data", use_container_width=True):
    st.cache_data.clear()
    st.rerun()

sec_tabs = ["🔍 Custom Watchlist"] + list(sectors_dict.keys())
sec = st.radio("Select Sector:", sec_tabs, horizontal=True)
f1, f2 = st.columns(2)
st_filt = f1.radio("Setup Status:", ["All Stocks", "READY TO INVEST", "WAITING LIST"], horizontal=True)
cap_filt = f2.multiselect("Market Cap Tier:", ["LARGE", "MID", "SMALL", "CUSTOM"], default=["LARGE", "MID", "SMALL", "CUSTOM"])
st.divider()

rows_to_scan = [(s, "CUSTOM", "Live Yahoo Finance Public Market Feed") for s in st.session_state.custom_watchlist] if sec == "🔍 Custom Watchlist" else [r for r in sectors_dict[sec] if r[1] in cap_filt]
items = []
with st.spinner("Scanning live market prices..."):
    live_map = fetch_sector_bulk([r[0] for r in rows_to_scan])
    for sym, cap, fin in rows_to_scan:
        if sym not in live_map: continue
        p, sup, res, rsi = live_map[sym]
        c_sym = "Rs " if sym.endswith(".NS") else "$"
        eh = round(sup * 1.04, 2)
        rr = round(max(res - p, 0) / max(p - sup * 0.98, 0.1), 1)
        if p <= eh and rsi < 65 and rr >= 1.5:
            status, why = "READY TO INVEST", f"Inside {c_sym}{sup:.2f}-{c_sym}{eh:.2f} buy zone (RSI {rsi}) with 1:{rr} Risk-to-Reward to {c_sym}{res:.2f}."
        elif rsi >= 65:
            status, why = "WAITING LIST", f"Overbought (RSI {rsi}) near {c_sym}{res:.2f} resistance; wait for pullback to {c_sym}{sup:.2f}-{c_sym}{eh:.2f}."
        else:
            status, why = "WAITING LIST", f"Mid-range between {c_sym}{sup:.2f} support and {c_sym}{res:.2f} resistance (RSI {rsi}); watch {c_sym}{eh:.2f}."
        if st_filt == "All Stocks" or status == st_filt:
            items.append({"t": sym, "cap": cap, "cur": c_sym, "p": p, "sup": sup, "eh": eh, "res": res, "status": status, "fin": fin, "why": why})

st.markdown(f"**🟢 Live Yahoo Finance Feed: {len(items)} High-Potential Stocks Loaded** in **{selected_platform} → {sec}**")
for item in items:
    badge = "🟢 READY TO INVEST" if item["status"] == "READY TO INVEST" else "🟠 WAITING LIST"
    with st.container(border=True):
        disp_t = "GOLD (Spot XAU/USD)" if item["t"] == "GC=F" else item["t"]; st.markdown(f"**{disp_t}** `{item['cap']}` — **{badge}** &nbsp;|&nbsp; Price: **{item['cur']}{item['p']:.2f}** | Support: `{item['cur']}{item['sup']:.2f}` | Entry: `{item['cur']}{item['sup']:.2f}-{item['cur']}{item['eh']:.2f}` | Resistance: `{item['cur']}{item['res']:.2f}`")
        st.caption(f"**FIN:** {item['fin']}")
        st.caption(f"**WHY:** {item['why']}")






