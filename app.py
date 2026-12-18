import streamlit as st
import pandas as pd
import plotly.express as px
from io import BytesIO
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)

# =========================================================
# PAGE CONFIG
# =========================================================
st.set_page_config(
    page_title="Evil Twin Detection | Security Lab",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# PROFESSIONAL DARK UI
# =========================================================
st.markdown("""
<style>
:root {
    --bg: #0b1220;
    --panel: #111c2e;
    --panel2: #16243a;
    --border: #263750;
    --text: #e8eef8;
    --muted: #9aabc2;
    --cyan: #38bdf8;
}
.stApp {
    background: radial-gradient(circle at top right, #142a45 0%, #0b1220 45%);
    color: var(--text);
}
.block-container {padding-top: 1.6rem; padding-bottom: 2rem;}
h1, h2, h3 {color: #eaf4ff !important;}
p, label, .stMarkdown {color: #d4deec;}
[data-testid="stMetric"] {
    background: linear-gradient(145deg, #16243a, #101b2c);
    border: 1px solid #263750;
    padding: 17px 18px;
    border-radius: 14px;
}
[data-testid="stMetricLabel"] {color: #9aabc2 !important;}
[data-testid="stMetricValue"] {color: #f2f7ff !important;}
div[data-testid="stDataFrame"] {
    border: 1px solid #263750;
    border-radius: 12px;
    overflow: hidden;
}
section[data-testid="stSidebar"] {
    background: #0d1727;
    border-right: 1px solid #263750;
}
.stButton > button, .stDownloadButton > button {
    border-radius: 10px;
    border: 1px solid #2d5877;
    background: #12324a;
    color: #eaf7ff;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    border-color: #38bdf8;
    color: white;
}
div[data-testid="stProgressBar"] > div > div {
    background: linear-gradient(90deg, #22c55e, #f59e0b, #ef4444);
}
.hero {
    padding: 24px 26px;
    border: 1px solid #29415e;
    border-radius: 18px;
    background: linear-gradient(110deg, rgba(19,49,76,.96), rgba(17,28,46,.96));
    margin-bottom: 18px;
}
.hero small {color: #9fc5df; letter-spacing: 1.5px; text-transform: uppercase;}
.hero h1 {margin: 5px 0 4px 0; font-size: 2.1rem;}
.hero p {color: #b8c9dc; margin: 0;}
.note {
    border-left: 4px solid #38bdf8;
    background: rgba(56,189,248,.08);
    padding: 12px 15px;
    border-radius: 8px;
    color: #c8d8e8;
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# HEADER
# =========================================================
st.markdown("""
<div class="hero">
    <small>Educational Wi-Fi Security Analysis Lab</small>
    <h1>📡 Evil Twin Attack Detection System</h1>
    <p>Analyze fictional access-point records, review risk indicators, and generate security reports.</p>
</div>
""", unsafe_allow_html=True)

# =========================================================
# FICTIONAL SIMULATION DATA
# =========================================================
networks = [
    {
        "SSID": "University_WiFi",
        "BSSID": "AA:BB:CC:11:22:33",
        "Security": "WPA2",
        "Signal": 80,
        "Channel": 6,
        "Reference": True,
        "Vendor": "Example Vendor A"
    },
    {
        "SSID": "University_WiFi",
        "BSSID": "DD:EE:FF:44:55:66",
        "Security": "Open",
        "Signal": 95,
        "Channel": 11,
        "Reference": False,
        "Vendor": "Example Vendor B"
    },
    {
        "SSID": "Campus_Guest",
        "BSSID": "12:34:56:78:9A:BC",
        "Security": "WPA3",
        "Signal": 62,
        "Channel": 1,
        "Reference": True,
        "Vendor": "Example Vendor C"
    },
    {
        "SSID": "Free_WiFi",
        "BSSID": "98:76:54:32:10:FE",
        "Security": "WEP",
        "Signal": 88,
        "Channel": 3,
        "Reference": False,
        "Vendor": "Example Vendor D"
    },
    {
        "SSID": "Library_Network",
        "BSSID": "10:20:30:40:50:60",
        "Security": "WPA2",
        "Signal": 55,
        "Channel": 9,
        "Reference": True,
        "Vendor": "Example Vendor E"
    }
]
df = pd.DataFrame(networks)

# =========================================================
# RISK ENGINE (ILLUSTRATIVE ONLY)
# =========================================================
def calculate_risk(network):
    risk = 0
    security = str(network.get("Security", "Unknown"))

    if security == "Open":
        risk += 50
    elif security == "WEP":
        risk += 40
    elif security not in ("WPA2", "WPA3"):
        risk += 25

    if not bool(network.get("Reference", False)):
        risk += 40

    try:
        signal = int(network.get("Signal", 0))
    except (TypeError, ValueError):
        signal = 0

    if signal >= 90 and not bool(network.get("Reference", False)):
        risk += 10

    return min(risk, 100)


def get_status(risk):
    if risk >= 70:
        return "Suspicious"
    if risk >= 30:
        return "Needs Review"
    return "Trusted reference"


def get_risk_factors(network):
    factors = []
    security = str(network.get("Security", "Unknown"))

    if security == "Open":
        factors.append("Open network: no wireless encryption is indicated (+50)")
    elif security == "WEP":
        factors.append("Legacy WEP security is weak (+40)")
    elif security not in ("WPA2", "WPA3"):
        factors.append("Unknown or unsupported security type (+25)")

    if not bool(network.get("Reference", False)):
        factors.append("Does not match the trusted reference record (+40)")

    try:
        signal = int(network.get("Signal", 0))
    except (TypeError, ValueError):
        signal = 0

    if signal >= 90 and not bool(network.get("Reference", False)):
        factors.append("Very strong signal on a non-reference record (+10)")

    if not factors:
        factors.append("No configured risk indicators were triggered.")

    return factors


def get_risk_breakdown(network):
    """Return the illustrative points assigned to each configured risk indicator."""
    items = []
    security = str(network.get("Security", "Unknown"))

    if security == "Open":
        items.append({"Factor": "Open security", "Points": 50})
    elif security == "WEP":
        items.append({"Factor": "Legacy WEP security", "Points": 40})
    elif security not in ("WPA2", "WPA3"):
        items.append({"Factor": "Unknown security type", "Points": 25})

    if not bool(network.get("Reference", False)):
        items.append({"Factor": "Not a trusted reference record", "Points": 40})

    try:
        signal = int(network.get("Signal", 0))
    except (TypeError, ValueError):
        signal = 0

    if signal >= 90 and not bool(network.get("Reference", False)):
        items.append({"Factor": "Very strong signal on non-reference record", "Points": 10})

    return items


def get_tailored_recommendations(network):
    """Provide defensive review suggestions based on the fictional record."""
    suggestions = []
    security = str(network.get("Security", "Unknown"))

    if security == "Open":
        suggestions.append("Confirm with the network administrator whether an open network is expected; do not assume it is legitimate.")
    elif security == "WEP":
        suggestions.append("Ask the administrator to replace legacy WEP with modern Wi-Fi security.")
    elif security not in ("WPA2", "WPA3"):
        suggestions.append("Verify the reported security mode with the authorized network administrator.")

    if not bool(network.get("Reference", False)):
        suggestions.append("Compare the record with an authorized inventory before treating it as a trusted access point.")

    try:
        signal = int(network.get("Signal", 0))
    except (TypeError, ValueError):
        signal = 0

    if signal >= 90 and not bool(network.get("Reference", False)):
        suggestions.append("Do not use signal strength alone as proof; verify the access point through an approved process.")

    if not suggestions:
        suggestions.append("No configured risk indicators were triggered; continue routine monitoring and follow organizational Wi-Fi policy.")

    return suggestions


df["Risk"] = df.apply(calculate_risk, axis=1)
df["Status"] = df["Risk"].apply(get_status)

# =========================================================
# SIDEBAR FILTERS
# =========================================================
st.sidebar.title("🔎 Analysis Controls")
st.sidebar.caption("Filter the fictional network dataset.")

status_options = ["All", "Suspicious", "Needs Review", "Trusted reference"]
status_filter = st.sidebar.selectbox("Risk status", status_options)

security_options = ["All"] + sorted(df["Security"].unique().tolist())
security_filter = st.sidebar.selectbox("Security type", security_options)

search_text = st.sidebar.text_input("Search SSID or BSSID", placeholder="Type a network name...")
min_risk, max_risk = st.sidebar.slider("Risk score range", 0, 100, (0, 100))

filtered_df = df.copy()
if status_filter != "All":
    filtered_df = filtered_df[filtered_df["Status"] == status_filter]
if security_filter != "All":
    filtered_df = filtered_df[filtered_df["Security"] == security_filter]
if search_text:
    mask = (
        filtered_df["SSID"].str.contains(search_text, case=False, na=False)
        | filtered_df["BSSID"].str.contains(search_text, case=False, na=False)
    )
    filtered_df = filtered_df[mask]
filtered_df = filtered_df[
    filtered_df["Risk"].between(min_risk, max_risk)
].copy()

st.sidebar.divider()
st.sidebar.caption("Dataset: fictional records only")
st.sidebar.caption("Model: rule-based educational scoring")

st.sidebar.divider()
page = st.sidebar.radio(
    "Navigate",
    ["Overview", "Risk Analysis", "Simulator", "Reports"],
    captions=["KPIs and charts", "Risk details and comparison", "Test fictional scenarios", "Recommendations and exports"]
)

# =========================================================
if page == "Overview":
    # OVERVIEW METRICS
    # =========================================================
    st.header("📊 Network Overview")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Access Points", len(df))
    m2.metric("Suspicious Records", int((df["Status"] == "Suspicious").sum()))
    m3.metric("Needs Review", int((df["Status"] == "Needs Review").sum()))
    m4.metric("Highest Risk", f"{int(df['Risk'].max())}/100")

    st.divider()

    # =========================================================
if page == "Risk Analysis":
    # ANALYSIS CHARTS
    # =========================================================
    st.header("📡 Network Analysis")
    if filtered_df.empty:
        st.warning("No network records match the selected filters.")
    else:
        chart_col, donut_col = st.columns([1.55, 1])

        with chart_col:
            st.subheader("Risk Score by Access Point")
            risk_chart = px.bar(
                filtered_df,
                x="BSSID",
                y="Risk",
                color="Status",
                hover_data=["SSID", "Security", "Signal"],
                range_y=[0, 100],
                color_discrete_map={
                    "Trusted reference": "#22c55e",
                    "Needs Review": "#f59e0b",
                    "Suspicious": "#ef4444"
                }
            )
            risk_chart.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                yaxis_title="Risk score",
                xaxis_title="Access point (BSSID)",
                legend_title="Assessment",
                margin=dict(l=10, r=10, t=25, b=10)
            )
            st.plotly_chart(risk_chart, use_container_width=True)

        with donut_col:
            st.subheader("Risk Status Distribution")
            status_counts = filtered_df["Status"].value_counts().rename_axis("Status").reset_index(name="Records")
            donut = px.pie(
                status_counts,
                names="Status",
                values="Records",
                hole=0.62,
                color="Status",
                color_discrete_map={
                    "Trusted reference": "#22c55e",
                    "Needs Review": "#f59e0b",
                    "Suspicious": "#ef4444"
                }
            )
            donut.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=5, r=5, t=20, b=5),
                legend_title=""
            )
            st.plotly_chart(donut, use_container_width=True)

        st.subheader("Network Records")
        display_columns = [
            "SSID", "BSSID", "Security", "Signal", "Channel",
            "Reference", "Risk", "Status"
        ]
        st.dataframe(
            filtered_df[display_columns].sort_values("Risk", ascending=False),
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    # =========================================================
    # RISK ASSESSMENT WITH EXPLANATIONS
    # =========================================================
    st.header("⚠️ Risk Assessment")
    if filtered_df.empty:
        st.info("There are no records to assess under the current filters.")
    else:
        for _, network in filtered_df.sort_values("Risk", ascending=False).iterrows():
            risk = int(network["Risk"])
            with st.container(border=True):
                title_col, score_col = st.columns([3, 1])
                title_col.markdown(f"**{network['SSID']}**")
                title_col.caption(
                    f"BSSID: {network['BSSID']}  |  Security: {network['Security']}  |  Signal: {network['Signal']}%"
                )
                score_col.metric("Risk score", f"{risk}/100")

                st.progress(risk)
                if risk >= 70:
                    st.error(f"High Risk · {network['Status']}")
                elif risk >= 30:
                    st.warning(f"Medium Risk · {network['Status']}")
                else:
                    st.success(f"Low Risk · {network['Status']}")

                with st.expander("Why was this score assigned?"):
                    for factor in get_risk_factors(network):
                        st.write(f"• {factor}")

                with st.expander("Risk Intelligence: score breakdown and next steps"):
                    breakdown = get_risk_breakdown(network)
                    if breakdown:
                        breakdown_df = pd.DataFrame(breakdown)
                        st.dataframe(breakdown_df, hide_index=True, use_container_width=True)
                        factor_chart = px.bar(
                            breakdown_df,
                            x="Points",
                            y="Factor",
                            orientation="h",
                            text="Points",
                            title="Contribution of each configured indicator",
                        )
                        factor_chart.update_layout(
                            template="plotly_dark",
                            paper_bgcolor="rgba(0,0,0,0)",
                            plot_bgcolor="rgba(0,0,0,0)",
                            xaxis_title="Illustrative points",
                            yaxis_title="",
                            margin=dict(l=10, r=10, t=45, b=10),
                        )
                        st.plotly_chart(factor_chart, use_container_width=True)
                    else:
                        st.success("No configured risk indicators were triggered.")

                    st.markdown("**Recommended defensive review**")
                    for suggestion in get_tailored_recommendations(network):
                        st.write(f"• {suggestion}")

    st.divider()

    # =========================================================
    # NETWORK COMPARISON
    # =========================================================
    st.header("🆚 Network Comparison")
    if len(df) >= 2:
        comparison_choices = df["BSSID"].tolist()
        default_pair = comparison_choices[:2]
        selected_pair = st.multiselect(
            "Choose up to two access points to compare",
            options=comparison_choices,
            default=default_pair,
            max_selections=2
        )
        if len(selected_pair) == 2:
            comparison = df[df["BSSID"].isin(selected_pair)][
                ["SSID", "BSSID", "Security", "Signal", "Reference", "Risk", "Status"]
            ]
            st.dataframe(comparison, use_container_width=True, hide_index=True)
        else:
            st.caption("Select exactly two access points to display a comparison.")

    st.divider()

    # =========================================================
if page == "Simulator":
    # INTERACTIVE SIMULATOR
    # =========================================================
    st.header("🧪 Interactive Risk Simulator")
    st.markdown(
        '<div class="note">Experiment with fictional network properties and observe how this educational rule-based model responds.</div>',
        unsafe_allow_html=True
    )

    with st.container(border=True):
        sim_col1, sim_col2 = st.columns(2)
        with sim_col1:
            sim_security = st.selectbox(
                "Simulated security type",
                ["WPA2", "WPA3", "WEP", "Open"],
                key="sim_security"
            )
            sim_reference = st.checkbox(
                "Matches trusted reference record",
                value=True,
                key="sim_reference"
            )
        with sim_col2:
            sim_signal = st.slider(
                "Simulated signal strength",
                min_value=0,
                max_value=100,
                value=80,
                key="sim_signal"
            )

        simulated_network = {
            "Security": sim_security,
            "Signal": sim_signal,
            "Reference": sim_reference
        }
        simulated_risk = calculate_risk(simulated_network)
        sim_a, sim_b = st.columns(2)
        sim_a.metric("Simulated Risk Score", f"{simulated_risk}/100")
        sim_b.metric("Assessment", get_status(simulated_risk))
        st.progress(simulated_risk)

        with st.expander("View simulated risk factors"):
            for factor in get_risk_factors(simulated_network):
                st.write(f"• {factor}")

        if simulated_risk >= 70:
            st.error("High simulated risk — review the fictional record.")
        elif simulated_risk >= 30:
            st.warning("Medium simulated risk — further review is recommended.")
        else:
            st.success("Low simulated risk — no configured risk factors were detected.")

        st.caption("Fictional inputs only. This is not a real network security assessment.")

    st.divider()

    # =========================================================
if page == "Reports":
    # EXECUTIVE SUMMARY
    # =========================================================
    st.header("📋 Executive Security Summary")
    summary_a, summary_b, summary_c, summary_d = st.columns(4)
    summary_a.metric("Records in dataset", len(df))
    summary_b.metric("Suspicious", int((df["Status"] == "Suspicious").sum()))
    summary_c.metric("Needs review", int((df["Status"] == "Needs Review").sum()))
    summary_d.metric("Average risk", f"{df['Risk'].mean():.1f}/100")

    high_risk_records = df[df["Risk"] >= 70]
    if not high_risk_records.empty:
        st.warning(
            f"{len(high_risk_records)} fictional record(s) meet the model's high-risk threshold. "
            "Review them with an authorized network administrator."
        )
        st.dataframe(
            high_risk_records[["SSID", "BSSID", "Security", "Risk", "Status"]],
            hide_index=True,
            use_container_width=True,
        )
    else:
        st.success("No fictional records currently meet the high-risk threshold.")

    st.caption(
        "This summary describes only the built-in fictional dataset and the illustrative scoring rules."
    )
    st.divider()

    # MITIGATION RECOMMENDATIONS
    # =========================================================
    st.header("🛡️ Mitigation Recommendations")
    recommendations = [
        "Verify unexpected access-point records with the authorized network administrator.",
        "Avoid connecting to unknown or untrusted Wi-Fi access points.",
        "Prefer modern Wi-Fi security such as WPA3, or properly configured WPA2-AES.",
        "Disable automatic connection to unknown wireless networks.",
        "Use HTTPS and multi-factor authentication when accessing online services.",
        "Report unusual network records to the responsible IT or security team."
    ]
    for item in recommendations:
        st.markdown(f"- {item}")

    st.divider()

    # =========================================================
    # PDF REPORT
    # =========================================================
    def generate_pdf(data):
        buffer = BytesIO()
        document = SimpleDocTemplate(
            buffer,
            pagesize=landscape(A4),
            rightMargin=30,
            leftMargin=30,
            topMargin=30,
            bottomMargin=30
        )
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "ReportTitle",
            parent=styles["Title"],
            textColor=colors.HexColor("#17365D"),
            alignment=TA_CENTER,
            fontSize=19,
            spaceAfter=12
        )
        elements = [
            Paragraph("Wi-Fi Security Analysis Report", title_style),
            Paragraph(
                f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                styles["Normal"]
            ),
            Spacer(1, 12),
            Paragraph("Summary", styles["Heading2"]),
            Paragraph(
                f"Records in this report: {len(data)} | "
                f"Suspicious: {int((data['Status'] == 'Suspicious').sum())} | "
                f"Needs review: {int((data['Status'] == 'Needs Review').sum())}",
                styles["Normal"]
            ),
            Spacer(1, 12),
            Paragraph("Network Analysis Results", styles["Heading2"])
        ]

        table_data = [[
            "SSID", "BSSID", "Security", "Signal", "Risk", "Status"
        ]]
        for _, row in data.iterrows():
            table_data.append([
                str(row["SSID"]),
                str(row["BSSID"]),
                str(row["Security"]),
                str(row["Signal"]),
                str(row["Risk"]),
                str(row["Status"])
            ])

        report_table = Table(
            table_data,
            repeatRows=1,
            colWidths=[105, 125, 65, 45, 40, 100]
        )
        report_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#aab7c4")),
            ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#f4f7fa")),
            ("TEXTCOLOR", (0, 1), (-1, -1), colors.HexColor("#172b4d")),
            ("PADDING", (0, 0), (-1, -1), 7),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
        ]))
        elements.extend([report_table, Spacer(1, 18)])
        elements.append(Paragraph("Risk Indicator Details", styles["Heading2"]))
        for _, record in data.iterrows():
            elements.append(Paragraph(
                f"<b>{record['SSID']} ({record['BSSID']})</b> — Risk {record['Risk']}/100",
                styles["Normal"]
            ))
            for item in get_risk_breakdown(record):
                elements.append(Paragraph(
                    f"- {item['Factor']}: +{item['Points']} points",
                    styles["Normal"]
                ))
            if not get_risk_breakdown(record):
                elements.append(Paragraph(
                    "- No configured risk indicators were triggered.",
                    styles["Normal"]
                ))
            elements.append(Spacer(1, 6))

        elements.append(Paragraph("Mitigation Recommendations", styles["Heading2"]))
        for recommendation in recommendations:
            elements.append(Paragraph(f"- {recommendation}", styles["Normal"]))
            elements.append(Spacer(1, 4))

        elements.extend([
            Spacer(1, 12),
            Paragraph(
                "Disclaimer: This report uses fictional educational data. "
                "Risk scores are illustrative rule-based indicators and do not "
                "confirm or detect a real Evil Twin attack.",
                styles["Italic"]
            )
        ])
        document.build(elements)
        buffer.seek(0)
        return buffer.getvalue()

    # =========================================================
    # EXPORT REPORTS
    # =========================================================
    st.header("📁 Export Security Reports")
    export_df = filtered_df.copy()

    csv_data = export_df.to_csv(index=False).encode("utf-8-sig")
    pdf_data = generate_pdf(export_df)

    download_col1, download_col2 = st.columns(2)
    with download_col1:
        st.download_button(
            "📄 Download CSV Report",
            data=csv_data,
            file_name="evil_twin_security_report.csv",
            mime="text/csv",
            use_container_width=True
        )
    with download_col2:
        st.download_button(
            "📕 Download PDF Report",
            data=pdf_data,
            file_name="evil_twin_security_report.pdf",
            mime="application/pdf",
            use_container_width=True
        )

    # =========================================================
# FOOTER / DISCLAIMER
# =========================================================
st.divider()
st.info(
    "Educational simulation using fictional network records. "
    "The risk score is an illustrative rule-based model, not proof of a real attack."
)
st.caption("Wi-Fi Security Analysis Lab | Python • Streamlit • Pandas • Plotly • ReportLab")
