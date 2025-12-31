import streamlit as st
import pandas as pd
from signals import shortlist_candidates
from config import UNIVERSE, RR_TARGET, ATR_BUFFER_MULT

# ---------- PAGE CONFIG ----------
st.set_page_config(page_title="Next-Day Intraday Picks", layout="wide")

# ---------- GLOBAL STYLES (MOBILE + UI) ----------
st.markdown("""
<style>
/* Mobile padding */
@media (max-width: 600px) {
    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }
}

/* Card UI */
.card {
    border-radius: 12px;
    padding: 16px;
    margin-bottom: 14px;
    background: #ffffff;
    box-shadow: 0 0 8px rgba(0,0,0,0.08);
}
.card h3 {
    margin-bottom: 4px;
}
.card p {
    margin: 3px 0;
    font-size: 15px;
}
</style>
""", unsafe_allow_html=True)

# ---------- HEADER ----------
st.title("📊 Next-Day Intraday Picks (NSE)")
st.caption("Automated shortlist — Buy price, Stop Loss, Targets based on EOD signals.")

# ---------- SIDEBAR ----------
with st.sidebar:
    st.header("⚙ Settings")
    st.write(f"Risk-Reward target: **{RR_TARGET}×**")
    st.write(f"ATR stop buffer: **{ATR_BUFFER_MULT}× ATR**")
    st.write(f"Universe size: **{len(UNIVERSE)}**")
    if st.button("🔄 Refresh picks"):
        st.experimental_rerun()

# ---------- FETCH SIGNALS ----------
with st.spinner("⏳ Computing signals..."):
    picks = shortlist_candidates()

# ---------- NO RESULTS ----------
if not picks:
    st.warning("🚫 No candidates found. Try expanding universe or adjusting filters.")
    st.stop()

# ---------- TOP SUMMARY CARDS ----------
top = picks[:3]
cols = st.columns(len(top))
for i, item in enumerate(top):
    with cols[i]:
        st.metric(label=item["ticker"],
                  value=f"Score {item['score']}",
                  delta=(f"RS {item['rs_excess']}" if item["rs_excess"] is not None else "RS n/a"))

# ---------- PAGINATION ----------
PAGE_SIZE = 8  # number of cards per page
total = len(picks)
total_pages = (total // PAGE_SIZE) + (1 if total % PAGE_SIZE else 0)

page = st.number_input(
    "Page",
    min_value=1,
    max_value=total_pages,
    step=1,
    value=1
)

start = (page - 1) * PAGE_SIZE
end = start + PAGE_SIZE
page_items = picks[start:end]

st.subheader(f"📌 Candidate List — Page {page}/{total_pages} (showing {len(page_items)} of {total})")

# ---------- CARD-VIEW RESULTS ----------
for item in page_items:
    st.markdown(
        f"""
        <div class="card">
            <h3>📌 {item['ticker']}</h3>
            <p>💹 <b>Score:</b> {item['score']}</p>
            <p>🟢 <b>Buy Price:</b> ₹{item['buy_price']}</p>
            <p>🔻 <b>Stop Loss:</b> ₹{item['stop_loss']}</p>
            <p>🎯 <b>Target:</b> ₹{item['target']}</p>
            <p>📈 <b>ATR:</b> {item['atr']}</p>
            <p style="font-size:13px;opacity:0.6;">Prev Close: {item['prev_close']}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ---------- EXPORT ----------
df = pd.DataFrame(picks)
csv = df.to_csv(index=False)

st.download_button(
    label="⬇ Download Picks (CSV)",
    data=csv,
    file_name="nextday_picks.csv",
    mime="text/csv"
)

# ---------- FOOTER ----------
st.markdown("---")
st.caption("📜 Educational use only — Validate levels with live prices at open.")
