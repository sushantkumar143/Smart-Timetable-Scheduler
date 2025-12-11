# app.py
import streamlit as st
import pandas as pd
import random
import time
from io import BytesIO

st.set_page_config(page_title="Smart Timetable Scheduler", layout="wide", page_icon="📚")

# -----------------------------------
# HEADER
# -----------------------------------
st.markdown("<h1 style='text-align:center'>📚 Smart Timetable Scheduler</h1>", unsafe_allow_html=True)

st.write("Upload CSVs or use sample files → Generate timetable → Visualize & Download.")

# -----------------------------------
# LOAD SAMPLE OR USER FILES
# -----------------------------------
use_sample = st.sidebar.checkbox("Use sample CSVs", value=True)

if use_sample:
    # Convert Google Drive shareable links to direct download links
    faculty_url = "https://drive.google.com/uc?id=1VS0MHf9MVkfMW_3N3NYmO7LeveY8QHIJ"
    room_url = "https://drive.google.com/uc?id=1EnKZGjY2AM2_UONJvHQ-hKQAWS9UVRd7"
    course_url = "https://drive.google.com/uc?id=1Y3HWuuUhJlN8pJs3GtkVDnWoHOZKw02S"
    section_url = "https://drive.google.com/uc?id=17kG2lP1lW_4ZlvlNUoycKAqUJCxObijr"
    slot_url = "https://drive.google.com/uc?id=1kBV53HBvj9OK8d8eE-0sFnR-v99qTLVB"

    # Read CSVs directly from Drive
    faculty_df = pd.read_csv(faculty_url)
    room_df = pd.read_csv(room_url)
    course_df = pd.read_csv(course_url)
    section_df = pd.read_csv(section_url)
    slot_df = pd.read_csv(slot_url)


else:
    st.sidebar.markdown("### Upload CSVs")
    f = st.sidebar.file_uploader("Faculty CSV", type="csv")
    r = st.sidebar.file_uploader("Rooms CSV", type="csv")
    c = st.sidebar.file_uploader("Courses CSV", type="csv")
    s = st.sidebar.file_uploader("Sections CSV", type="csv")
    t = st.sidebar.file_uploader("Timeslots CSV", type="csv")

    if f and r and c and s and t:
        faculty_df = pd.read_csv(f)
        room_df = pd.read_csv(r)
        course_df = pd.read_csv(c)
        section_df = pd.read_csv(s)
        slot_df = pd.read_csv(t)
    else:
        st.info("Please upload all 5 CSVs or enable sample CSVs.")
        st.stop()

# -----------------------------------
# TOP SUMMARY METRICS
# -----------------------------------
col1, col2, col3, col4 = st.columns(4)
col1.metric("Sections", len(section_df))
col2.metric("Courses", len(course_df))
col3.metric("Rooms", len(room_df))
col4.metric("Faculty", len(faculty_df))

# -----------------------------------
# INPUT PREVIEW
# -----------------------------------
st.subheader("📄 Input Preview")
with st.expander("Click to view uploaded CSV data"):
    st.write("### Faculty")
    st.dataframe(faculty_df)

    st.write("### Rooms")
    st.dataframe(room_df)

    st.write("### Courses")
    st.dataframe(course_df)

    st.write("### Sections")
    st.dataframe(section_df)

    st.write("### Timeslots")
    st.dataframe(slot_df)

# -----------------------------------
# GENETIC ALGORITHM ENGINE
# -----------------------------------
timeslots = slot_df['Slot'].tolist()

def generate_chromosome():
    timetable = []
    for _, sec in section_df.iterrows():
        section = sec["SectionID"]
        students = sec["Students"]

        for _, cr in course_df.iterrows():
            cname = cr["Course"]
            hours = int(cr["Hours"])
            is_lab = int(cr["IsLab"])
            faculty_options = [x.strip() for x in str(cr["Faculty"]).split(",")]

            for h in range(hours):
                faculty_choice = random.choice(faculty_options)

                if is_lab == 1:
                    allowed = room_df[room_df["Type"].str.lower() == "lab"]
                else:
                    allowed = room_df[room_df["Type"].str.lower() == "class"]

                room_choice = allowed.sample(1).iloc[0]["RoomID"]
                slot_choice = random.choice(timeslots)

                timetable.append({
                    "section": section,
                    "course": cname,
                    "faculty": faculty_choice,
                    "room": room_choice,
                    "slot": slot_choice
                })
    return timetable


def fitness(timetable):
    score = 1000
    faculty_slots = set()
    room_slots = set()
    section_slots = set()

    for row in timetable:
        f, s, r, sl = row["faculty"], row["section"], row["room"], row["slot"]

        if (f, sl) in faculty_slots: score -= 60
        faculty_slots.add((f, sl))

        if (r, sl) in room_slots: score -= 60
        room_slots.add((r, sl))

        if (s, sl) in section_slots: score -= 60
        section_slots.add((s, sl))

        # capacity check
        students = int(section_df[section_df['SectionID'] == s]["Students"].values[0])
        capacity = int(room_df[room_df['RoomID'] == r]["Capacity"].values[0])
        if students > capacity:
            score -= 20

    return score


def crossover(p1, p2):
    cut = len(p1) // 2
    return p1[:cut] + p2[cut:]


def mutate(chrom):
    c = chrom.copy()
    entry = random.choice(c)
    entry["slot"] = random.choice(timeslots)
    return c


def run_ga(generations=150, pop_size=30):
    pop = [generate_chromosome() for _ in range(pop_size)]
    progress = st.progress(0)
    best = pop[0]
    best_score = fitness(best)

    for g in range(generations):
        pop = sorted(pop, key=lambda x: -fitness(x))
        if fitness(pop[0]) > best_score:
            best = pop[0]
            best_score = fitness(best)

        if best_score >= 990:
            break

        next_gen = pop[:6]
        while len(next_gen) < pop_size:
            p1 = random.choice(pop[:12])
            p2 = random.choice(pop[:12])
            child = crossover(p1, p2)

            if random.random() < 0.25:
                child = mutate(child)

            next_gen.append(child)
        pop = next_gen
        progress.progress((g + 1) / generations)

    progress.empty()
    return best, best_score

# -----------------------------------
# RUN BUTTON
# -----------------------------------
st.subheader("⚙️ Generate Timetable")

gen_col1, gen_col2 = st.columns([1, 3])
with gen_col1:
    gens = st.number_input("Generations", min_value=50, max_value=1000, value=150)
    pop = st.number_input("Population Size", min_value=10, max_value=200, value=30)

run_btn = st.button("🚀 Run Scheduler")

# -----------------------------------
# MAIN EXECUTION
# -----------------------------------
if run_btn:
    start = time.time()
    best, score = run_ga(generations=gens, pop_size=pop)
    end = time.time()

    result_df = pd.DataFrame(best)
    result_df.columns = result_df.columns.str.strip().str.lower()   # <--- FIX

    st.success(f"Timetable Generated — Score: {score} (Time: {end-start:.1f}s)")
    st.subheader("📌 Final Timetable (Full)")
    st.dataframe(result_df)

    # -----------------------------------
    # TIMETABLE BY SECTION
    # -----------------------------------
    st.subheader("📚 Timetable by Section")
    for sec in section_df["SectionID"].tolist():
        st.markdown(f"### 🏫 {sec}")
        sec_df = result_df[result_df["section"] == sec]
        sec_df = sec_df.sort_values("slot").reset_index(drop=True)
        st.table(sec_df)

    # -----------------------------------
    # DOWNLOAD CSV
    # -----------------------------------
    csv_data = result_df.to_csv(index=False).encode()
    st.download_button(
        label="⬇️ Download Timetable CSV",
        data=csv_data,
        file_name="final_timetable.csv",
        mime="text/csv"
    )
