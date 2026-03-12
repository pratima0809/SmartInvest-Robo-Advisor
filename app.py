import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns

# ── Page Config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SmartInvest Robo Advisors — Case Study 133",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Global Styling ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;800&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    .main { background: linear-gradient(135deg, #0f0c29, #302b63, #24243e); }
    .stApp { background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%); }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d1b2a 0%, #1b263b 100%) !important;
        border-right: 1px solid rgba(255,255,255,0.08);
    }
    [data-testid="stSidebar"] * { color: #e0e6f0 !important; }

    /* Metric cards */
    [data-testid="stMetric"] {
        background: rgba(255,255,255,0.06);
        border: 1px solid rgba(255,255,255,0.12);
        border-radius: 16px;
        padding: 1rem 1.2rem;
        backdrop-filter: blur(12px);
    }
    [data-testid="stMetric"] label { color: #a0b4cc !important; font-size: 0.82rem; }
    [data-testid="stMetric"] [data-testid="stMetricValue"] { color: #ffffff !important; font-size: 1.7rem; font-weight: 700; }
    [data-testid="stMetric"] [data-testid="stMetricDelta"] { font-size: 0.78rem; }

    /* Cards */
    .glass-card {
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.10);
        border-radius: 20px;
        padding: 1.5rem 2rem;
        backdrop-filter: blur(16px);
        margin-bottom: 1rem;
    }
    .hero-title {
        font-size: 2.6rem; font-weight: 800;
        background: linear-gradient(90deg, #00d2ff, #7b2ff7);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        text-align: center; margin-bottom: 0.3rem;
    }
    .hero-sub {
        font-size: 1.05rem; color: #8eafcc; text-align: center; margin-bottom: 2rem;
    }
    .section-header {
        font-size: 1.5rem; font-weight: 700; color: #e0f0ff;
        border-left: 4px solid #00d2ff; padding-left: 12px; margin: 1.5rem 0 1rem 0;
    }
    .tag {
        display: inline-block; padding: 3px 12px; border-radius: 20px;
        font-size: 0.78rem; font-weight: 600; margin: 2px;
    }
    .tag-blue  { background: rgba(52,152,219,0.25); color: #74b9ff; border: 1px solid rgba(52,152,219,0.4); }
    .tag-green { background: rgba(46,204,113,0.25); color: #55efc4; border: 1px solid rgba(46,204,113,0.4); }
    .tag-red   { background: rgba(231,76,60,0.25);  color: #ff7675; border: 1px solid rgba(231,76,60,0.4); }
    .tag-gold  { background: rgba(241,196,15,0.25); color: #fdcb6e; border: 1px solid rgba(241,196,15,0.4); }

    h1, h2, h3, h4 { color: #e8f4fd !important; }
    p, li { color: #c8dff0; line-height: 1.7; }
    .stMarkdown { color: #c8dff0; }
    .stButton > button {
        background: linear-gradient(135deg, #00d2ff, #7b2ff7);
        color: white; border: none; border-radius: 10px;
        font-weight: 600; padding: 0.5rem 1.5rem; width: 100%;
    }
    .stSlider [data-baseweb="slider"] { color: #00d2ff; }
    .stSelectbox > div > div { background: rgba(255,255,255,0.06); border-radius: 10px; }
    .stDataFrame { border-radius: 12px; }
    .stTabs [data-baseweb="tab-list"] { background: rgba(255,255,255,0.04); border-radius: 12px 12px 0 0; }
    .stTabs [data-baseweb="tab"] { color: #8eafcc !important; font-weight: 600; }
    .stTabs [aria-selected="true"] { color: #00d2ff !important; border-bottom: 2px solid #00d2ff; }
</style>
""", unsafe_allow_html=True)

# ── Sidebar Navigation ─────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏦 SmartInvest")
    st.markdown("**Robo-Advisory Platform**")
    st.markdown("---")
    page = st.radio(
        "Navigate",
        ["🏠 Overview", "💰 Financial Calculator", "🔬 Data Explorer",
         "📊 Visualizations", "🤝 CRM Analysis", "✅ Recommendation"],
        label_visibility="collapsed"
    )
    st.markdown("---")
    st.markdown("**Case Study 133**")
    st.caption("Business Studies Exam")
    st.markdown("---")
    st.markdown("**Quick Stats**")
    st.metric("AUM", "₹150 Cr")
    st.metric("Year 1 Revenue", "₹1.5 Cr")
    st.metric("Break-Even", "Year 2")


# ── Data Generation (cached) ───────────────────────────────────────────────────
@st.cache_data
def generate_data(n=30000):
    np.random.seed(42)
    risk_levels = np.random.choice(['Conservative', 'Moderate', 'Aggressive'], n, p=[0.30, 0.50, 0.20])
    income_levels = np.random.choice(['<3L', '3-6L', '6-12L', '>12L'], n, p=[0.20, 0.35, 0.30, 0.15])
    income_bounds = {'<3L': (10000, 50000), '3-6L': (50000, 100000),
                     '6-12L': (100000, 175000), '>12L': (175000, 500000)}
    investment_amounts = np.array([np.random.randint(*income_bounds[i]) for i in income_levels])
    return_map = {'Conservative': (6, 3), 'Moderate': (12, 4), 'Aggressive': (18, 6)}
    expected_returns = np.array([np.random.normal(*return_map[r]) for r in risk_levels]).round(2)
    portfolio_map = {
        'Conservative': ['Debt', 'PPF', 'FD'],
        'Moderate':     ['Balanced', 'ELSS', 'Hybrid MF'],
        'Aggressive':   ['Equity', 'Small Cap', 'Sectoral MF']
    }
    portfolios = [np.random.choice(portfolio_map[r]) for r in risk_levels]
    return pd.DataFrame({
        'user_id': range(1, n + 1),
        'age': np.random.randint(22, 65, n),
        'income_bracket': income_levels,
        'investment_amount': investment_amounts,
        'risk_tolerance': risk_levels,
        'duration_years': np.random.randint(1, 21, n),
        'portfolio_type': portfolios,
        'expected_return_%': np.clip(expected_returns, 2, 35),
        'satisfaction_score': np.random.randint(1, 11, n),
        'monthly_logins': np.random.randint(0, 31, n),
        'churn_risk': np.where(np.random.rand(n) < 0.15, 'High', 'Low')
    })

df = generate_data()

def dark_fig(*args, **kwargs):
    fig, ax = plt.subplots(*args, **kwargs)
    fig.patch.set_facecolor('#0d1b2a')
    if isinstance(ax, np.ndarray):
        for a in ax.flat: a.set_facecolor('#1b263b'); a.tick_params(colors='#8eafcc'); a.xaxis.label.set_color('#8eafcc'); a.yaxis.label.set_color('#8eafcc'); a.title.set_color('#e0f0ff')
    else:
        ax.set_facecolor('#1b263b'); ax.tick_params(colors='#8eafcc'); ax.xaxis.label.set_color('#8eafcc'); ax.yaxis.label.set_color('#8eafcc'); ax.title.set_color('#e0f0ff')
    return fig, ax

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1: OVERVIEW
# ══════════════════════════════════════════════════════════════════════════════
if page == "🏠 Overview":
    st.markdown('<div class="hero-title">🏦 SmartInvest Robo Advisors</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-sub">AI-Powered Investment Advisory Platform · Case Study 133 · Business Exam</div>', unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("💼 Total AUM", "₹150 Crores", "30,000 users × ₹50,000")
    c2.metric("📈 Advisory Revenue", "₹1.5 Crores", "1% of ₹150 Cr AUM")
    c3.metric("💸 Year 1 Net Loss", "₹2.7 Crores", "Amortising ₹3 Cr investment")
    c4.metric("🏁 Break-Even Year", "Year 2", "With 75% annual growth")

    st.markdown('<div class="section-header">📋 Business Overview</div>', unsafe_allow_html=True)
    col1, col2 = st.columns([3, 2])
    with col1:
        st.markdown("""
        <div class="glass-card">
        <h4>About SmartInvest Robo Advisors Pvt. Ltd.</h4>
        <p>A Gurugram-based fintech startup building an <strong>AI-powered robo-advisory platform</strong>
        that recommends personalized investment portfolios based on user income, financial goals,
        risk tolerance, and investment duration.</p>
        <br/>
        <p><strong>Why robo-advisory?</strong> Traditional financial advisory services are expensive
        and complex, leaving millions of retail investors underserved. SmartInvest democratises
        wealth management through automation and AI.</p>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class="glass-card">
        <h4>Key Investment Parameters</h4>
        <table style="width:100%; color:#c8dff0;">
        <tr><td>🏗️ Platform Dev</td><td><strong>₹3 Crores</strong></td></tr>
        <tr><td>⚙️ Annual Op. Cost</td><td><strong>₹1.2 Cr/yr</strong></td></tr>
        <tr><td>👥 Target Users</td><td><strong>30,000 (Yr 1)</strong></td></tr>
        <tr><td>💰 Avg Investment</td><td><strong>₹50,000/user</strong></td></tr>
        <tr><td>📊 Advisory Fee</td><td><strong>1% of AUM</strong></td></tr>
        </table>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="section-header">🎯 Exam Questions Covered</div>', unsafe_allow_html=True)
    q_cols = st.columns(3)
    questions = [
        ("Q1 & Q2", "Financial Feasibility", "Calculate AUM and Net Benefit using given parameters.", "tag-blue"),
        ("Q3 & Q4", "Technical Data Analysis", "Key investment variables and synthetic data generation with Python.", "tag-green"),
        ("Q5", "CRM & Business Impact", "How performance, security, and personalization drive growth.", "tag-gold"),
    ]
    for col, (qnum, qtitle, qdesc, qtag) in zip(q_cols, questions):
        col.markdown(f"""
        <div class="glass-card" style="text-align:center;">
        <span class="tag {qtag}">{qnum}</span>
        <h4>{qtitle}</h4>
        <p style="font-size:0.9rem;">{qdesc}</p>
        </div>
        """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2: FINANCIAL CALCULATOR
# ══════════════════════════════════════════════════════════════════════════════
elif page == "💰 Financial Calculator":
    st.markdown('<div class="hero-title">💰 Financial Calculator</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-sub">Interactive calculator for AUM & Net Benefit (Q1 & Q2)</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-header">⚙️ Adjust Parameters</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        num_users_inp = st.slider("Number of Users", 10000, 100000, 30000, 5000)
        avg_invest = st.slider("Average Investment per User (₹)", 10000, 200000, 50000, 5000)
        fee_rate = st.slider("Advisory Fee Rate (%)", 0.5, 3.0, 1.0, 0.1)
    with c2:
        init_inv = st.number_input("Initial Investment (₹ Crores)", 1.0, 10.0, 3.0, 0.5)
        op_cost = st.number_input("Annual Operational Cost (₹ Crores)", 0.5, 5.0, 1.2, 0.1)

    aum = num_users_inp * avg_invest
    revenue = (fee_rate / 100) * aum
    net_benefit = revenue - (op_cost * 1e7) - (init_inv * 1e7)

    st.markdown("---")
    st.markdown('<div class="section-header">📊 Results</div>', unsafe_allow_html=True)
    r1, r2, r3, r4 = st.columns(4)
    r1.metric("Total AUM", f"₹{aum/1e7:.1f} Cr", f"{num_users_inp:,} users")
    r2.metric("Advisory Revenue", f"₹{revenue/1e7:.2f} Cr", f"{fee_rate}% of AUM")
    r3.metric("Total Costs", f"₹{(init_inv + op_cost):.1f} Cr", "Init + Operational")
    color = "normal" if net_benefit >= 0 else "inverse"
    r4.metric("Net Benefit", f"₹{net_benefit/1e7:.2f} Cr",
              "PROFIT ✅" if net_benefit >= 0 else "LOSS ❌", delta_color=color)

    with st.expander("📐 View Calculation Breakdown"):
        st.code(f"""
AUM = Users × Avg Investment
    = {num_users_inp:,} × ₹{avg_invest:,}
    = ₹{aum:,.0f}  (₹{aum/1e7:.2f} Crores)

Advisory Fee Revenue = {fee_rate}% × AUM
                     = {fee_rate/100} × ₹{aum:,.0f}
                     = ₹{revenue:,.0f}  (₹{revenue/1e7:.3f} Crores)

Net Benefit = Revenue – Operational Cost – Initial Investment
            = ₹{revenue/1e7:.3f}Cr – ₹{op_cost:.1f}Cr – ₹{init_inv:.1f}Cr
            = ₹{net_benefit/1e7:.3f} Crores  {'✅ PROFIT' if net_benefit >= 0 else '❌ LOSS'}
        """, language="text")

    # 5-Year projection chart
    st.markdown('<div class="section-header">📅 5-Year Projection</div>', unsafe_allow_html=True)
    years = list(range(1, 6))
    u, profits = num_users_inp, []
    for yr in years:
        rev = (fee_rate / 100) * u * avg_invest
        p = rev - op_cost * 1e7 - (init_inv * 1e7 if yr == 1 else 0)
        profits.append(p / 1e7)
        u = int(u * 1.75)

    fig, ax = dark_fig(figsize=(10, 4))
    bar_colors = ['#e74c3c' if p < 0 else '#2ecc71' for p in profits]
    ax.bar([f'Year {y}' for y in years], profits, color=bar_colors, edgecolor='#ffffff1a')
    ax.axhline(0, color='white', linewidth=1, linestyle='--', alpha=0.5)
    ax.plot([f'Year {y}' for y in years], profits, 'o-', color='white', linewidth=2, markersize=7)
    ax.set_title('5-Year Net Profit / Loss Projection (₹ Crores)', fontsize=13)
    ax.set_ylabel('₹ Crores')
    for i, p in enumerate(profits):
        ax.text(i, p + (0.1 if p >= 0 else -0.4), f'₹{p:.2f}',
                ha='center', fontsize=9, fontweight='bold', color='white')
    st.pyplot(fig)
    plt.close()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3: DATA EXPLORER
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🔬 Data Explorer":
    st.markdown('<div class="hero-title">🔬 Data Explorer</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-sub">Synthetic user dataset (Q3 & Q4) – 30,000 simulated investors</div>', unsafe_allow_html=True)

    st.markdown("""
    <div class="glass-card">
    <h4>Why Synthetic Data? (Q4 Answer)</h4>
    <p>Since real investment data involves private financial information, <strong>Python-generated synthetic data</strong>
    is used to train and validate the AI model. It simulates diverse user profiles covering all risk levels,
    income brackets, and investment behaviours — without any privacy risks.</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        risk_filter = st.multiselect("Risk Tolerance", ['Conservative', 'Moderate', 'Aggressive'],
                                      default=['Conservative', 'Moderate', 'Aggressive'])
    with col2:
        income_filter = st.multiselect("Income Bracket", ['<3L', '3-6L', '6-12L', '>12L'],
                                        default=['<3L', '3-6L', '6-12L', '>12L'])
    with col3:
        churn_filter = st.selectbox("Churn Risk", ['All', 'Low', 'High'])

    filtered = df[df['risk_tolerance'].isin(risk_filter) & df['income_bracket'].isin(income_filter)]
    if churn_filter != 'All':
        filtered = filtered[filtered['churn_risk'] == churn_filter]

    st.metric("Filtered Users", f"{len(filtered):,}", f"out of {len(df):,}")
    st.markdown("**Variable Importance (Q3):**")
    st.markdown("""
    <span class="tag tag-blue">Risk Tolerance</span>
    <span class="tag tag-green">Income Level</span>
    <span class="tag tag-gold">Investment Amount</span>
    <span class="tag tag-red">Duration</span>
    <span class="tag tag-blue">Expected Returns</span>
    <span class="tag tag-green">Portfolio Type</span>
    <span class="tag tag-gold">Age</span>
    <span class="tag tag-red">Satisfaction Score</span>
    """, unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["📋 Data Table", "📊 Summary Stats"])
    with tab1:
        st.dataframe(filtered.head(200), use_container_width=True, height=400)
    with tab2:
        st.dataframe(filtered[['age', 'investment_amount', 'expected_return_%',
                                'duration_years', 'satisfaction_score', 'monthly_logins']
                               ].describe().round(2), use_container_width=True)

    st.markdown('<div class="section-header">🐍 Python Code Used to Generate This Data</div>', unsafe_allow_html=True)
    with st.expander("View Python Synthetic Data Generation Code"):
        st.code("""
import numpy as np
import pandas as pd

np.random.seed(42)
N = 30_000

risk_levels = np.random.choice(['Conservative', 'Moderate', 'Aggressive'], N, p=[0.30, 0.50, 0.20])
income_levels = np.random.choice(['<3L', '3-6L', '6-12L', '>12L'], N, p=[0.20, 0.35, 0.30, 0.15])

income_map = {'<3L': (10000, 50000), '3-6L': (50000, 100000),
              '6-12L': (100000, 175000), '>12L': (175000, 500000)}
investment_amounts = [np.random.randint(*income_map[i]) for i in income_levels]

return_map = {'Conservative': (6, 3), 'Moderate': (12, 4), 'Aggressive': (18, 6)}
expected_returns = [np.random.normal(*return_map[r]) for r in risk_levels]

df = pd.DataFrame({
    'user_id': range(1, N+1),
    'age': np.random.randint(22, 65, N),
    'income_bracket': income_levels,
    'investment_amount': investment_amounts,
    'risk_tolerance': risk_levels,
    'duration_years': np.random.randint(1, 21, N),
    'expected_return_%': np.clip(expected_returns, 2, 35),
    'satisfaction_score': np.random.randint(1, 11, N),
    'monthly_logins': np.random.randint(0, 31, N),
    'churn_risk': np.where(np.random.rand(N) < 0.15, 'High', 'Low')
})
        """, language="python")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 4: VISUALIZATIONS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📊 Visualizations":
    st.markdown('<div class="hero-title">📊 Visual Analysis</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-sub">All charts for SmartInvest Business & Data Analysis</div>', unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs(["📈 Financial", "👥 User Profiles", "💼 Portfolio", "🔥 Heatmap"])

    # ─ Tab 1: Financial Charts ─
    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            fig, ax = dark_fig(figsize=(7, 5))
            categories = ['Advisory Revenue', 'Op. Cost', 'Initial Investment']
            values = [1.5, 1.2, 3.0]
            bars = ax.bar(categories, values, color=['#2ecc71', '#e74c3c', '#e67e22'],
                          edgecolor='#ffffff1a', width=0.5)
            for bar, val in zip(bars, values):
                ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05,
                        f'₹{val}Cr', ha='center', fontweight='bold', color='white', fontsize=10)
            ax.set_title('Year 1: Revenue vs Costs (₹ Crores)', fontsize=12)
            ax.set_ylabel('₹ Crores', color='#8eafcc')
            ax.tick_params(axis='x', rotation=10)
            st.pyplot(fig); plt.close()

        with col2:
            years_l = ['Yr1', 'Yr2', 'Yr3', 'Yr4', 'Yr5']
            aum_l = [150, 262.5, 459.4, 803.9, 1406.9]
            fig, ax = dark_fig(figsize=(7, 5))
            ax.fill_between(years_l, aum_l, alpha=0.3, color='#00d2ff')
            ax.plot(years_l, aum_l, 'o-', color='#00d2ff', linewidth=2.5, markersize=8)
            for i, (y, v) in enumerate(zip(years_l, aum_l)):
                ax.text(i, v + 15, f'₹{v:.0f}Cr', ha='center', fontsize=9, color='white', fontweight='bold')
            ax.set_title('AUM Growth Over 5 Years (₹ Crores)', fontsize=12)
            ax.set_ylabel('AUM (₹ Crores)', color='#8eafcc')
            st.pyplot(fig); plt.close()

        # Net profit bar
        profits = [-2.7, 1.43, 4.60, 8.82, 15.87]
        fig, ax = dark_fig(figsize=(12, 4))
        bar_colors = ['#e74c3c' if p < 0 else '#2ecc71' for p in profits]
        ax.bar(years_l, profits, color=bar_colors, edgecolor='#ffffff1a')
        ax.axhline(0, color='white', linewidth=1.5, linestyle='--', alpha=0.6)
        ax.plot(years_l, profits, 'o-', color='white', linewidth=2, markersize=8)
        for i, p in enumerate(profits):
            ax.text(i, p + (0.2 if p >= 0 else -1.0), f'₹{p:.2f}Cr',
                    ha='center', fontsize=10, fontweight='bold', color='white')
        ax.set_title('5-Year Net Profit / Loss Trend', fontsize=13)
        ax.set_ylabel('₹ Crores', color='#8eafcc')
        st.pyplot(fig); plt.close()

    # ─ Tab 2: User Profile Charts ─
    with tab2:
        col1, col2 = st.columns(2)
        with col1:
            fig, ax = dark_fig(figsize=(6, 6))
            fig.patch.set_facecolor('#0d1b2a')
            risk_counts = df['risk_tolerance'].value_counts()
            wedges, texts, autotexts = ax.pie(
                risk_counts.values, labels=risk_counts.index,
                autopct='%1.1f%%', colors=['#3498db', '#f39c12', '#e74c3c'],
                startangle=140, wedgeprops={'edgecolor': '#1b263b', 'linewidth': 2}
            )
            for t in texts: t.set_color('#c8dff0')
            for at in autotexts: at.set_color('white'); at.set_fontsize(11); at.set_fontweight('bold')
            ax.set_title('Risk Tolerance Distribution', fontsize=12, color='#e0f0ff')
            st.pyplot(fig); plt.close()

        with col2:
            fig, ax = dark_fig(figsize=(6, 6))
            income_counts = df['income_bracket'].value_counts().reindex(['<3L', '3-6L', '6-12L', '>12L'])
            ax.barh(income_counts.index, income_counts.values,
                    color=['#1abc9c', '#3498db', '#9b59b6', '#e67e22'], edgecolor='#ffffff1a')
            for i, v in enumerate(income_counts.values):
                ax.text(v + 100, i, f'{v:,}', va='center', color='white', fontsize=9, fontweight='bold')
            ax.set_title('Income Bracket Distribution', fontsize=12)
            ax.set_xlabel('No. of Users', color='#8eafcc')
            st.pyplot(fig); plt.close()

        # Age distribution
        fig, ax = dark_fig(figsize=(12, 4))
        ax.hist(df['age'], bins=40, color='#7b2ff7', edgecolor='#ffffff1a', alpha=0.85)
        ax.axvline(df['age'].mean(), color='#00d2ff', linestyle='--', linewidth=2,
                   label=f"Mean Age: {df['age'].mean():.1f}")
        ax.set_title('Age Distribution of Users', fontsize=13)
        ax.set_xlabel('Age', color='#8eafcc'); ax.set_ylabel('Users', color='#8eafcc')
        ax.legend(labelcolor='white'); st.pyplot(fig); plt.close()

    # ─ Tab 3: Portfolio Charts ─
    with tab3:
        col1, col2 = st.columns(2)
        with col1:
            fig, ax = dark_fig(figsize=(6, 5))
            for risk, color in [('Conservative', '#3498db'), ('Moderate', '#f39c12'), ('Aggressive', '#e74c3c')]:
                subset = df[df['risk_tolerance'] == risk]['expected_return_%']
                ax.hist(subset, bins=35, alpha=0.65, color=color,
                        label=f'{risk} (μ={subset.mean():.1f}%)', edgecolor='none')
            ax.set_title('Portfolio Returns by Risk Level', fontsize=12)
            ax.set_xlabel('Expected Return (%)', color='#8eafcc')
            ax.set_ylabel('Users', color='#8eafcc')
            ax.legend(labelcolor='#c8dff0', facecolor='#0d1b2a')
            st.pyplot(fig); plt.close()

        with col2:
            fig, ax = dark_fig(figsize=(6, 5))
            port_counts = df['portfolio_type'].value_counts()
            palette = sns.color_palette("husl", len(port_counts))
            ax.barh(port_counts.index, port_counts.values, color=palette, edgecolor='#ffffff14')
            for i, v in enumerate(port_counts.values):
                ax.text(v + 50, i, f'{v:,}', va='center', color='white', fontsize=9, fontweight='bold')
            ax.set_title('Portfolio Type Popularity', fontsize=12)
            ax.set_xlabel('Number of Users', color='#8eafcc')
            st.pyplot(fig); plt.close()

    # ─ Tab 4: Heatmap ─
    with tab4:
        fig, ax = dark_fig(figsize=(10, 7))
        numeric_cols = ['age', 'investment_amount', 'duration_years',
                        'expected_return_%', 'satisfaction_score', 'monthly_logins']
        corr = df[numeric_cols].corr()
        mask = np.triu(np.ones_like(corr, dtype=bool))
        sns.heatmap(corr, annot=True, fmt='.2f', cmap='coolwarm', center=0,
                    mask=mask, ax=ax, annot_kws={'fontsize': 11, 'color': 'white'},
                    linewidths=0.5, linecolor='#1b263b', cbar_kws={'shrink': 0.8})
        ax.set_title('Feature Correlation Heatmap', fontsize=14, color='#e0f0ff')
        plt.xticks(color='#c8dff0', fontsize=10)
        plt.yticks(color='#c8dff0', fontsize=10)
        st.pyplot(fig); plt.close()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 5: CRM ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🤝 CRM Analysis":
    st.markdown('<div class="hero-title">🤝 CRM & Business Impact</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-sub">Question 5: How performance, security & personalization drive growth</div>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    col1.metric("Avg Satisfaction", f"{df['satisfaction_score'].mean():.1f}/10")
    col2.metric("Low Churn Users", f"{(df['churn_risk']=='Low').sum():,}", "85% retention")
    col3.metric("5-Yr Total CLV", "₹7.5 Crores", "30,000 users × ₹2,500")

    tab1, tab2, tab3 = st.tabs(["😊 Satisfaction", "⚠️ Churn Risk", "💎 CLV Analysis"])

    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            fig, ax = dark_fig(figsize=(7, 5))
            sat_counts = df['satisfaction_score'].value_counts().sort_index()
            colors_sat = sns.color_palette('RdYlGn', 10)
            ax.bar(sat_counts.index, sat_counts.values, color=colors_sat, edgecolor='#ffffff1a')
            ax.axvline(df['satisfaction_score'].mean(), color='white', linestyle='--', linewidth=2,
                       label=f"Mean: {df['satisfaction_score'].mean():.1f}")
            ax.set_title('Satisfaction Score Distribution', fontsize=12)
            ax.set_xlabel('Score (1-10)', color='#8eafcc')
            ax.set_ylabel('Users', color='#8eafcc')
            ax.legend(labelcolor='white', facecolor='#0d1b2a')
            st.pyplot(fig); plt.close()

        with col2:
            fig, ax = dark_fig(figsize=(7, 5))
            sat_by_risk = df.groupby('risk_tolerance')['satisfaction_score'].mean().sort_values()
            bars = ax.barh(sat_by_risk.index, sat_by_risk.values,
                           color=['#3498db', '#f39c12', '#e74c3c'], edgecolor='#ffffff14')
            for i, v in enumerate(sat_by_risk.values):
                ax.text(v + 0.05, i, f'{v:.2f}', va='center', color='white', fontsize=11, fontweight='bold')
            ax.set_title('Avg Satisfaction by Risk Profile', fontsize=12)
            ax.set_xlabel('Average Score', color='#8eafcc')
            ax.set_xlim(0, 12)
            st.pyplot(fig); plt.close()

    with tab2:
        col1, col2 = st.columns(2)
        with col1:
            fig, ax = dark_fig(figsize=(7, 5))
            churn_data = df.groupby(['risk_tolerance', 'churn_risk']).size().unstack(fill_value=0)
            x = np.arange(len(churn_data)); width = 0.35
            ax.bar(x - width/2, churn_data.get('Low', [0]*3), width, label='Low Risk', color='#2ecc71', alpha=0.85)
            ax.bar(x + width/2, churn_data.get('High', [0]*3), width, label='High Risk', color='#e74c3c', alpha=0.85)
            ax.set_xticks(x); ax.set_xticklabels(churn_data.index, color='#c8dff0')
            ax.legend(labelcolor='white', facecolor='#0d1b2a')
            ax.set_title('Churn Risk by Risk Tolerance', fontsize=12)
            ax.set_ylabel('Users', color='#8eafcc')
            st.pyplot(fig); plt.close()

        with col2:
            fig, ax = dark_fig(figsize=(7, 5))
            login_data = df.groupby('portfolio_type')['monthly_logins'].mean().sort_values()
            ax.barh(login_data.index, login_data.values,
                    color=sns.color_palette('Blues_d', len(login_data)), edgecolor='#ffffff14')
            for i, v in enumerate(login_data.values):
                ax.text(v + 0.1, i, f'{v:.1f}', va='center', color='white', fontsize=9, fontweight='bold')
            ax.set_title('Avg Monthly Logins (Engagement)', fontsize=12)
            ax.set_xlabel('Avg Logins/Month', color='#8eafcc')
            st.pyplot(fig); plt.close()

    with tab3:
        st.markdown("""
        <div class="glass-card">
        <h4>Customer Lifetime Value Formula</h4>
        <code style="font-size:1.1rem; color:#00d2ff;">CLV = Annual Revenue per User × Avg Customer Lifetime</code><br/><br/>
        <p>= (₹50,000 × 1%) × 5 years = ₹500 × 5 = <strong>₹2,500 per user</strong></p>
        <p>Total CLV (30,000 users) = ₹2,500 × 30,000 = <strong>₹7.5 Crores</strong></p>
        </div>
        """, unsafe_allow_html=True)

        years_l = ['Yr1', 'Yr2', 'Yr3', 'Yr4', 'Yr5']
        retention_data = {
            'Conservative (88%)': [500 * (0.88 ** y) for y in range(1, 6)],
            'Moderate (82%)': [500 * (0.82 ** y) for y in range(1, 6)],
            'Aggressive (75%)': [500 * (0.75 ** y) for y in range(1, 6)],
        }
        fig, ax = dark_fig(figsize=(12, 5))
        for (label, vals), color in zip(retention_data.items(), ['#3498db', '#f39c12', '#e74c3c']):
            ax.plot(years_l, vals, 'o-', label=label, color=color, linewidth=2.5, markersize=8)
        ax.set_title('CLV Decay by Risk Profile (Retention Rate Impact)', fontsize=13)
        ax.set_ylabel('CLV per User (₹)', color='#8eafcc')
        ax.legend(labelcolor='white', facecolor='#0d1b2a')
        ax.fill_between(years_l, retention_data['Aggressive (75%)'],
                        retention_data['Conservative (88%)'], alpha=0.1, color='#7b2ff7')
        st.pyplot(fig); plt.close()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 6: RECOMMENDATION
# ══════════════════════════════════════════════════════════════════════════════
elif page == "✅ Recommendation":
    st.markdown('<div class="hero-title">✅ Final Recommendation</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-sub">Should SmartInvest Launch the Robo-Advisory Platform?</div>', unsafe_allow_html=True)

    st.markdown("""
    <div class="glass-card" style="border: 2px solid #2ecc71; text-align:center;">
    <h2 style="color:#2ecc71!important; font-size:2rem;">🚀 YES — LAUNCH THE PLATFORM</h2>
    <p style="font-size:1.1rem;">Despite a Year 1 net loss of ₹2.7 Crores, long-term financial viability,
    a large addressable market, and strong CLV make this a strategically sound investment.</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="section-header" style="color:#2ecc71;">✅ Reasons to Launch</div>', unsafe_allow_html=True)
        reasons = [
            ("📊 Large Market", "400M+ mobile internet users; fintech CAGR of 22%"),
            ("💹 Break-Even by Year 2", "Revenue covers costs once initial investment is amortized"),
            ("📉 Low Marginal Cost", "AI scales at near-zero cost per additional user"),
            ("🏆 First-Mover Advantage", "Robo-advisory is nascent in India"),
            ("💎 High CLV", "₹7.5 Crores from initial user cohort alone"),
            ("📜 Regulatory Momentum", "SEBI increasingly supportive of digital platforms"),
        ]
        for title, desc in reasons:
            st.markdown(f"""
            <div class="glass-card" style="padding:0.9rem 1.2rem; border-left: 3px solid #2ecc71;">
            <strong style="color:#55efc4;">{title}</strong><br/>
            <span style="font-size:0.88rem;">{desc}</span>
            </div>
            """, unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="section-header" style="color:#e74c3c;">⚠️ Risks to Mitigate</div>', unsafe_allow_html=True)
        risks = [
            ("💸 Year 1 Loss", "₹2.7 Cr loss requires adequate capital reserve"),
            ("🤖 AI Accuracy", "Recommendation accuracy must be ≥85%"),
            ("🔐 Cybersecurity", "Mandatory end-to-end encryption & MFA"),
            ("📋 Regulatory", "Must register as SEBI Investment Adviser"),
            ("📣 User Acquisition", "CAC must stay below ₹500/user"),
        ]
        for title, desc in risks:
            st.markdown(f"""
            <div class="glass-card" style="padding:0.9rem 1.2rem; border-left: 3px solid #e74c3c;">
            <strong style="color:#ff7675;">{title}</strong><br/>
            <span style="font-size:0.88rem;">{desc}</span>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('<div class="section-header">📅 Phased Launch Strategy</div>', unsafe_allow_html=True)
    p1, p2, p3 = st.columns(3)
    phases = [
        ("🔵 Phase 1", "Month 1–6", "Beta with 5,000 users. Validate AI model. Collect feedback.", "#3498db"),
        ("🟡 Phase 2", "Month 7–12", "Full launch targeting 30,000 users. Marketing push.", "#f39c12"),
        ("🟢 Phase 3", "Year 2+", "B2B expansion via bank/NBFC partnerships. ₹ profitable.", "#2ecc71"),
    ]
    for col, (title, period, desc, color) in zip([p1, p2, p3], phases):
        col.markdown(f"""
        <div class="glass-card" style="text-align:center; border-top: 3px solid {color};">
        <h4>{title}</h4>
        <span class="tag" style="background:rgba(255,255,255,0.1); color:{color};">{period}</span>
        <p style="margin-top:0.7rem; font-size:0.88rem;">{desc}</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div class="glass-card" style="margin-top:1.5rem; background: rgba(46,204,113,0.08); border: 1px solid rgba(46,204,113,0.3);">
    <h4 style="color:#2ecc71!important;">📝 Exam Answer Summary</h4>
    <p><strong>Q1:</strong> AUM = 30,000 × ₹50,000 = <strong>₹150 Crores</strong></p>
    <p><strong>Q2:</strong> Net Benefit = ₹1.5Cr – ₹1.2Cr – ₹3Cr = <strong>–₹2.7 Crores (Year 1 Loss)</strong></p>
    <p><strong>Q3:</strong> Key variables: risk tolerance, income, investment amount, duration, returns, goals, age, tax bracket</p>
    <p><strong>Q4:</strong> Python (NumPy + Pandas) can generate synthetic datasets simulating diverse investor profiles</p>
    <p><strong>Q5:</strong> Investment performance → trust & CLV | Security → NPS | Personalization → retention & engagement</p>
    <p><strong>Recommendation:</strong> ✅ <strong>LAUNCH</strong> — break-even by Year 2, strong CLV, regulatory tailwinds</p>
    </div>
    """, unsafe_allow_html=True)
