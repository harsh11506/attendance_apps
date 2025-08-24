# attendance_app.py
import streamlit as st
import math
import pandas as pd

st.set_page_config(page_title="Attendance Manager", page_icon="🎓", layout="centered")

# ----- Helper functions -----
def pct(attended, total):
    return (attended / total) * 100 if total > 0 else 0.0

def need_consecutive_to_reach(attended, total, p):
    num = p * total - 100 * attended
    den = 100 - p
    if den <= 0 or total < 0:
        return 0
    if num <= 0:
        return 0
    return math.ceil(num / den)

def need_with_remaining(attended, total, remaining, p):
    m = math.ceil((p * (total + remaining)) / 100 - attended)
    if m <= 0:
        return 0, True
    if m > remaining:
        return m, False
    return m, True

def bunkable(attended, total, p):
    if p <= 0 or total < 0:
        return 0
    val = math.floor((100 * attended) / p - total)
    return max(0, int(val))

# ----- UI -----
st.title("🎓 Attendance Manager")
st.write("Enter subjects and classes. The tool shows attendance %, how many classes to reach target (default 75%), and more.")

target_percent = st.slider("Target attendance % (use 75 for college)", min_value=50, max_value=95, value=75, step=1)

st.markdown("---")
n = st.number_input("Number of subjects", min_value=1, value=1, step=1)

with st.form("subjects_form"):
    subject_data = []
    for i in range(1, n + 1):
        st.subheader(f"Subject {i}")
        name = st.text_input(f"Subject {i} name", value=f"Subject {i}", key=f"name_{i}")
        cols = st.columns(3)
        total = cols[0].number_input(f"Total classes held ({name})", min_value=0, value=0, step=1, key=f"total_{i}")
        attended = cols[1].number_input(f"Classes attended ({name})", min_value=0, value=0, step=1, key=f"attended_{i}")
        remaining = cols[2].number_input(f"Remaining classes this term ({name})", min_value=0, value=0, step=1, key=f"remaining_{i}")
        subject_data.append({
            "name": name.strip() or f"Subject {i}",
            "total": int(total),
            "attended": int(attended),
            "remaining": int(remaining)
        })
    submitted = st.form_submit_button("Calculate")

if submitted:
    rows = []
    for s in subject_data:
        name = s["name"]
        total = s["total"]
        attended = s["attended"]
        remaining = s["remaining"]

        if attended > total:
            attended = total

        current_pct = pct(attended, total)
        need_next = need_consecutive_to_reach(attended, total, target_percent)
        bunk = bunkable(attended, total, target_percent)
        finish_need, possible = need_with_remaining(attended, total, remaining, target_percent)

        if total == 0:
            status = "No classes held yet"
        elif current_pct >= target_percent:
            status = f"✅ Safe (≥ {target_percent}%)"
        else:
            status = f"⚠️ Need {need_next} consecutive classes to reach {target_percent}%"

        if remaining > 0:
            if finish_need == 0:
                finish_msg = f"🎯 With {remaining} remaining, you're already guaranteed ≥ {target_percent}%."
            elif possible:
                finish_msg = f"🎯 Of {remaining} remaining, attend at least {finish_need} to finish ≥ {target_percent}%."
            else:
                finish_msg = f"❌ Impossible this term (need {finish_need}, but only {remaining} remain)."
        else:
            finish_msg = "No remaining count provided."

        rows.append({
            "Subject": name,
            "Total": total,
            "Attended": attended,
            "Attendance %": round(current_pct, 2),
            "Status": status,
            "Finish with R": finish_msg,
            "Bunkable classes": bunk
        })

    df = pd.DataFrame(rows)
    st.subheader("📊 Attendance Report")
    st.table(df)

    st.markdown("---")
    st.write("Visuals:")
    for row in rows:
        st.write(f"**{row['Subject']}** — {row['Attendance %']:.2f}% — {row['Status']}")
        bar_val = max(0, min(100, int(round(row['Attendance %']))))
        st.progress(bar_val)
