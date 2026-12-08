import streamlit as st
from groq import Groq
from fpdf import FPDF

st.set_page_config(page_title="Personalized Planner Generator")

st.markdown("""
<style>
.stApp { background-color: #F6F1E8; }
h1 { color: #5C4C36; text-align: center; }
.stButton > button, .stDownloadButton > button {
    background-color: #A88454; color: white; border: none;
    border-radius: 10px; padding: 0.5rem 1.5rem; font-weight: bold;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    background-color: #8F6F42; color: white;
}
.banner {
    background-color: #A88454; color: white; text-align: center;
    padding: 14px; border-radius: 12px; font-size: 20px;
    font-weight: bold; letter-spacing: 3px; margin-bottom: 12px;
}
.sub { text-align: center; color: #5C4C36; margin-bottom: 8px; }
</style>
<div class="banner">ECHOES OF GRATITUDE</div>
""", unsafe_allow_html=True)

st.title("Personalized Planner Generator")
st.markdown('<div class="sub">Answer a few questions and get a beautiful 7-day planner made just for you, as a designed PDF.</div>', unsafe_allow_html=True)

THEMES = {
    "Echoes Beige": {"bg": (246, 241, 232), "main": (168, 132, 84), "dark": (92, 76, 54)},
    "Teal Calm": {"bg": (231, 244, 242), "main": (15, 118, 110), "dark": (28, 58, 55)},
    "Blush Pink": {"bg": (250, 238, 241), "main": (196, 120, 143), "dark": (94, 55, 66)},
}

name = st.text_input("Your Name", placeholder="e.g. Sarah")
focus = st.selectbox("Planner Focus", ["Gratitude and Mindfulness", "Self-Care", "Healthy Habits"])
theme_name = st.selectbox("Theme Colour", list(THEMES.keys()))

if "pdf_bytes" not in st.session_state:
    st.session_state.pdf_bytes = None

def clean(t):
    t = t.replace("**", "").replace("#", "").replace("|", " ")
    t = t.replace("\u2011", "-").replace("\u2014", "-").replace("\u2013", "-")
    t = t.replace("\u201c", '"').replace("\u201d", '"')
    t = t.replace("\u2018", "'").replace("\u2019", "'")
    return t.encode("latin-1", "ignore").decode("latin-1")

def generate_plan(person, focus):
    client = Groq(api_key=st.secrets["GROQ_API_KEY"])
    prompt = f"""
    You are a kind wellness coach from the brand Echoes Of Gratitude.
    Create a gentle 7-day {focus} plan for a person named {person}.
    Use simple plain text only. No markdown, no emojis, no tables, no special symbols.
    Follow this exact format for every day, with nothing before Day 1 and nothing after Day 7:

    DAY 1 TITLE: a short day title
    AFFIRMATION: one warm affirmation line using the person's name once
    QUOTE: one short well-known quote with the author's name
    INTENTION: one sentence suggesting a gentle intention for the morning
    REFLECT: one thoughtful question to think and write about during the day
    EVENING: one short question for evening reflection
    TASK: one small easy task for the day

    Repeat the same 7 lines for DAY 2 up to DAY 7.
    """
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

def parse_days(text):
    days = []
    current = {}
    keys = ["AFFIRMATION", "QUOTE", "INTENTION", "REFLECT", "EVENING", "TASK"]
    for raw in text.splitlines():
        line = raw.strip()
        if line.upper().startswith("DAY") and "TITLE:" in line.upper():
            if current:
                days.append(current)
            current = {"title": line.split(":", 1)[1].strip()}
        else:
            for k in keys:
                if line.upper().startswith(k + ":"):
                    current[k.lower()] = line.split(":", 1)[1].strip()
    if current:
        days.append(current)
    return days

def label(pdf, th, text):
    pdf.set_text_color(*th["main"])
    pdf.set_font("helvetica", "B", 12)
    pdf.cell(0, 7, text, new_x="LMARGIN", new_y="NEXT")

def body(pdf, text, style=""):
    pdf.set_text_color(40, 40, 40)
    pdf.set_font("helvetica", style, 12)
    pdf.multi_cell(0, 6.5, clean(text))

def write_lines(pdf, n):
    pdf.set_draw_color(208, 200, 186)
    pdf.set_line_width(0.3)
    for j in range(n):
        y = pdf.get_y() + 9
        pdf.line(15, y, 195, y)
        pdf.set_y(y)
    pdf.ln(4)

def footer(pdf):
    pdf.set_auto_page_break(auto=False)
    pdf.set_y(-16)
    pdf.set_text_color(150, 145, 135)
    pdf.set_font("helvetica", "", 8)
    pdf.cell(0, 8, "Echoes Of Gratitude", align="C")
    pdf.set_auto_page_break(auto=True, margin=14)

def make_pdf(person, focus, theme_name, days):
    th = THEMES[theme_name]
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=14)
    pdf.set_left_margin(15)
    pdf.set_right_margin(15)

    pdf.add_page()
    pdf.set_fill_color(*th["bg"])
    pdf.rect(0, 0, 210, 297, "F")
    pdf.set_draw_color(*th["main"])
    pdf.set_line_width(1.2)
    pdf.rect(10, 10, 190, 277)
    pdf.set_y(50)
    pdf.set_text_color(*th["dark"])
    pdf.set_font("helvetica", "B", 13)
    pdf.cell(0, 10, "E C H O E S   O F   G R A T I T U D E", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(14)
    pdf.set_text_color(*th["main"])
    pdf.set_font("helvetica", "B", 27)
    pdf.multi_cell(0, 13, clean("My 7-Day\n" + focus + "\nPlanner"), align="C")
    pdf.ln(8)
    y = pdf.get_y()
    pdf.set_line_width(0.6)
    pdf.line(75, y, 135, y)
    pdf.ln(10)
    pdf.set_text_color(*th["dark"])
    pdf.set_font("helvetica", "I", 13)
    pdf.cell(0, 8, "Specially made for", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("helvetica", "B", 21)
    pdf.cell(0, 11, clean(person), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_y(252)
    pdf.set_font("helvetica", "I", 10)
    pdf.cell(0, 8, "A gentle plan, made just for you.", align="C")

    moods = ["Calm", "Happy", "Okay", "Tired", "Low"]
    for i, day in enumerate(days, 1):
        pdf.add_page()
        pdf.set_fill_color(*th["main"])
        pdf.rect(0, 0, 210, 27, "F")
        pdf.set_draw_color(*th["main"])
        pdf.set_line_width(0.4)
        pdf.rect(8, 32, 194, 257)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("helvetica", "B", 15)
        pdf.set_xy(12, 9)
        pdf.cell(186, 9, clean(("Day " + str(i) + " - " + day.get("title", ""))[:48]))
        pdf.set_y(37)
        label(pdf, th, "Today's Affirmation")
        body(pdf, day.get("affirmation", ""), "I")
        pdf.ln(3)
        pdf.set_fill_color(*th["bg"])
        pdf.set_text_color(*th["dark"])
        pdf.set_font("helvetica", "I", 11)
        pdf.multi_cell(0, 8, clean('"' + day.get("quote", "") + '"'), align="C", fill=True)
        pdf.ln(4)
        label(pdf, th, "Morning Intention")
        body(pdf, day.get("intention", ""))
        write_lines(pdf, 2)
        label(pdf, th, "Reflect and Write")
        body(pdf, day.get("reflect", ""))
        write_lines(pdf, 4)
        label(pdf, th, "Today I Am Grateful For")
        pdf.set_text_color(40, 40, 40)
        pdf.set_font("helvetica", "", 12)
        for n in range(1, 4):
            y = pdf.get_y() + 9
            pdf.set_xy(15, y - 6)
            pdf.cell(8, 6, str(n) + ".")
            pdf.set_draw_color(208, 200, 186)
            pdf.line(24, y, 195, y)
            pdf.set_y(y)
        pdf.ln(4)
        label(pdf, th, "Evening Reflection")
        body(pdf, day.get("evening", ""))
        write_lines(pdf, 2)
        y = pdf.get_y() + 2
        pdf.set_xy(15, y)
        pdf.set_text_color(*th["main"])
        pdf.set_font("helvetica", "B", 12)
        pdf.cell(30, 7, "Today's Task")
        pdf.set_xy(128, y)
        pdf.cell(30, 7, "Today's Mood")
        ty = y + 10
        pdf.set_draw_color(*th["main"])
        pdf.rect(15, ty, 5.5, 5.5)
        pdf.set_xy(24, ty - 1)
        pdf.set_text_color(40, 40, 40)
        pdf.set_font("helvetica", "", 11)
        pdf.multi_cell(98, 6, clean(day.get("task", "")))
        for m, mood in enumerate(moods):
            cx = 136 + m * 13
            pdf.set_draw_color(*th["main"])
            pdf.circle(cx, ty + 3, 3.4)
            pdf.set_xy(cx - 6.5, ty + 8)
            pdf.set_text_color(90, 90, 90)
            pdf.set_font("helvetica", "", 6.5)
            pdf.cell(13, 4, mood, align="C")
        footer(pdf)

    pdf.add_page()
    pdf.set_fill_color(*th["main"])
    pdf.rect(0, 0, 210, 27, "F")
    pdf.set_draw_color(*th["main"])
    pdf.set_line_width(0.4)
    pdf.rect(8, 32, 194, 257)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("helvetica", "B", 15)
    pdf.set_xy(12, 9)
    pdf.cell(186, 9, "My Notes")
    pdf.set_y(40)
    pdf.set_draw_color(208, 200, 186)
    pdf.set_line_width(0.3)
    for j in range(20):
        y = pdf.get_y() + 11
        pdf.line(15, y, 195, y)
        pdf.set_y(y)
    footer(pdf)

    pdf.add_page()
    pdf.set_fill_color(*th["bg"])
    pdf.rect(0, 0, 210, 297, "F")
    pdf.set_draw_color(*th["main"])
    pdf.set_line_width(1.2)
    pdf.rect(10, 10, 190, 277)
    pdf.set_y(95)
    pdf.set_text_color(*th["main"])
    pdf.set_font("helvetica", "B", 25)
    pdf.cell(0, 12, "Week Complete", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)
    pdf.set_text_color(*th["dark"])
    pdf.set_font("helvetica", "I", 13)
    pdf.multi_cell(0, 8, clean(person + ", you gave yourself seven gentle days. Carry this calm with you, one day at a time."), align="C")
    pdf.set_y(252)
    pdf.set_font("helvetica", "B", 11)
    pdf.set_text_color(*th["main"])
    pdf.cell(0, 8, "E C H O E S   O F   G R A T I T U D E", align="C")

    return bytes(pdf.output())

if st.button("Create My Planner"):
    if name.strip() == "":
        st.warning("Please enter your name first.")
    else:
        with st.spinner("Designing your planner..."):
            text = generate_plan(name.strip(), focus)
            days = parse_days(text)
            if len(days) < 5:
                st.error("Something went wrong while creating the plan. Please try again.")
            else:
                st.session_state.pdf_bytes = make_pdf(name.strip(), focus, theme_name, days)
                st.success("Your planner is ready! Download it below.")

if st.session_state.pdf_bytes:
    st.download_button(
        label="Download My Planner (PDF)",
        data=st.session_state.pdf_bytes,
        file_name="my-personalized-planner.pdf",
        mime="application/pdf"
    )
