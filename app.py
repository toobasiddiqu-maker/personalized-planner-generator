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

st.markdown('<div class="sub">Answer a few questions and get a beautiful planner made just for you, as a designed PDF.</div>', unsafe_allow_html=True)


THEMES = {

    "Echoes Beige": {"bg": (246, 241, 232), "main": (168, 132, 84), "dark": (92, 76, 54)},

    "Teal Calm": {"bg": (231, 244, 242), "main": (15, 118, 110), "dark": (28, 58, 55)},

    "Blush Pink": {"bg": (250, 238, 241), "main": (196, 120, 143), "dark": (94, 55, 66)},

    "Midnight Gold": {"bg": (250, 247, 240), "main": (176, 141, 87), "dark": (27, 42, 74)},

}


if "pdf_bytes" not in st.session_state:

    st.session_state.pdf_bytes = None

if "pdf_name" not in st.session_state:

    st.session_state.pdf_name = "my-personalized-planner.pdf"


def clean(t):

    t = str(t).replace("**", "").replace("#", "").replace("|", " ")

    t = t.replace("\u2011", "-").replace("\u2014", "-").replace("\u2013", "-")

    t = t.replace("\u201c", '"').replace("\u201d", '"')

    t = t.replace("\u2018", "'").replace("\u2019", "'")

    return t.encode("latin-1", "ignore").decode("latin-1")


def generate_days(person, focus, start, end, mood_hint):

    client = Groq(api_key=st.secrets["GROQ_API_KEY"])

    prompt = f"""

    You are a kind wellness coach from the brand Echoes Of Gratitude.

    Create days {start} to {end} of a gentle 30-day {focus} plan for a person named {person}.

    Overall feeling for these days: {mood_hint}.

    Use simple plain text only. No markdown, no emojis, no tables, no special symbols.

    Follow this exact format for every day, with nothing before the first day and nothing after the last day:

    DAY {start} TITLE: a short day title

    AFFIRMATION: one warm affirmation line using the person's name once

    QUOTE: one short well-known quote with the author's name

    INTENTION: one sentence suggesting a gentle intention for the morning

    REFLECT: one thoughtful question to think and write about during the day

    EVENING: one short question for evening reflection

    TASK: one small easy task for the day

    Repeat the same 7 lines for every day up to DAY {end}, numbering the days {start} to {end}.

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


def section_page(pdf, th, title):

    pdf.add_page()

    pdf.set_fill_color(*th["main"])

    pdf.rect(0, 0, 210, 27, "F")

    pdf.set_draw_color(*th["main"])

    pdf.set_line_width(0.4)

    pdf.rect(8, 32, 194, 257)

    pdf.set_text_color(255, 255, 255)

    pdf.set_font("helvetica", "B", 15)

    pdf.set_xy(12, 9)

    pdf.cell(186, 9, clean(title)[:52])

    pdf.set_y(40)


def info_row(pdf, th, label_text, value):

    y = pdf.get_y()

    pdf.set_xy(15, y)

    pdf.set_text_color(*th["main"])

    pdf.set_font("helvetica", "B", 12)

    pdf.cell(52, 8, clean(label_text))

    pdf.set_xy(69, y)

    pdf.set_text_color(40, 40, 40)

    pdf.set_font("helvetica", "", 12)

    if value and str(value).strip():

        pdf.cell(126, 8, clean(value)[:58])

    else:

        pdf.set_draw_color(208, 200, 186)

        pdf.set_line_width(0.3)

        pdf.line(69, y + 7, 195, y + 7)

    pdf.set_y(y + 13)


def cover_page(pdf, th, title_lines, person, tagline):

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

    pdf.multi_cell(0, 13, clean(title_lines), align="C")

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

    pdf.cell(0, 8, clean(tagline), align="C")


def day_page(pdf, th, i, day):

    moods = ["Calm", "Happy", "Okay", "Tired", "Low"]

    section_page(pdf, th, "Day " + str(i) + " - " + day.get("title", ""))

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


def notes_page(pdf, th, title="My Notes"):

    section_page(pdf, th, title)

    pdf.set_draw_color(208, 200, 186)

    pdf.set_line_width(0.3)

    for j in range(20):

        y = pdf.get_y() + 11

        pdf.line(15, y, 195, y)

        pdf.set_y(y)

    footer(pdf)


def closing_page(pdf, th, heading, message):

    pdf.add_page()

    pdf.set_fill_color(*th["bg"])

    pdf.rect(0, 0, 210, 297, "F")

    pdf.set_draw_color(*th["main"])

    pdf.set_line_width(1.2)

    pdf.rect(10, 10, 190, 277)

    pdf.set_y(95)

    pdf.set_text_color(*th["main"])

    pdf.set_font("helvetica", "B", 25)

    pdf.cell(0, 12, clean(heading), align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(6)

    pdf.set_text_color(*th["dark"])

    pdf.set_font("helvetica", "I", 13)

    pdf.multi_cell(0, 8, clean(message), align="C")

    pdf.set_y(252)

    pdf.set_font("helvetica", "B", 11)

    pdf.set_text_color(*th["main"])

    pdf.cell(0, 8, "E C H O E S   O F   G R A T I T U D E", align="C")


def new_pdf():

    pdf = FPDF()

    pdf.set_auto_page_break(auto=True, margin=14)

    pdf.set_left_margin(15)

    pdf.set_right_margin(15)

    return pdf


def make_free_pdf(person, focus, theme_name, days):

    th = THEMES[theme_name]

    pdf = new_pdf()

    cover_page(pdf, th, "My 7-Day\n" + focus + "\nPlanner", person,

               "A gentle plan, made just for you.")

    for i, day in enumerate(days, 1):

        day_page(pdf, th, i, day)

    notes_page(pdf, th)

    closing_page(pdf, th, "Week Complete",

                 person + ", you gave yourself seven gentle days. "

                 "Carry this calm with you, one day at a time.")

    return bytes(pdf.output())


def make_diary_pdf(person, focus, theme_name, days, about, favourites, year):

    th = THEMES[theme_name]

    pdf = new_pdf()

    # Cover
    cover_page(pdf, th, "My Personalized\nDiary\n2027", person,

               "A whole year, made just for you.")

    # About Me
    section_page(pdf, th, "About Me")

    pdf.set_text_color(*th["dark"])

    pdf.set_font("helvetica", "I", 12)

    pdf.multi_cell(0, 7, clean("This diary belongs to " + person + ". "

                               "A few little things about me:"))

    pdf.ln(6)

    info_row(pdf, th, "My name", person)

    info_row(pdf, th, "My birthday", about.get("birthday", ""))

    info_row(pdf, th, "I live in", about.get("city", ""))

    info_row(pdf, th, "My height", about.get("height", ""))

    info_row(pdf, th, "My weight", about.get("weight", ""))

    info_row(pdf, th, "My hobby", about.get("hobby", ""))

    info_row(pdf, th, "I am good at", about.get("good_at", ""))

    info_row(pdf, th, "My dream", about.get("dream", ""))

    pdf.ln(4)

    label(pdf, th, "Three words that describe me")

    write_lines(pdf, 2)

    label(pdf, th, "Things that make me smile")

    write_lines(pdf, 3)

    footer(pdf)

    # My Favourite Things
    section_page(pdf, th, "My Favourite Things")

    info_row(pdf, th, "Favourite food", favourites.get("food", ""))

    info_row(pdf, th, "Favourite place", favourites.get("place", ""))

    info_row(pdf, th, "Favourite colour", favourites.get("colour", ""))

    info_row(pdf, th, "Favourite song", favourites.get("song", ""))

    info_row(pdf, th, "Favourite film", favourites.get("film", ""))

    info_row(pdf, th, "Favourite season", favourites.get("season", ""))

    info_row(pdf, th, "Favourite book", favourites.get("book", ""))

    info_row(pdf, th, "Comfort item", favourites.get("comfort", ""))

    pdf.ln(4)

    label(pdf, th, "My perfect day looks like")

    write_lines(pdf, 4)

    label(pdf, th, "Little luxuries I love")

    write_lines(pdf, 3)

    footer(pdf)

    # My 2027
    section_page(pdf, th, "My 2027")

    info_row(pdf, th, "Word of the year", year.get("word", ""))

    pdf.ln(2)

    label(pdf, th, "My top 3 goals for 2027")

    for n in range(1, 4):

        y = pdf.get_y() + 10

        pdf.set_xy(15, y - 6)

        pdf.set_text_color(40, 40, 40)

        pdf.set_font("helvetica", "", 12)

        pdf.cell(8, 6, str(n) + ".")

        pdf.set_draw_color(208, 200, 186)

        pdf.line(24, y, 195, y)

        pdf.set_y(y)

    pdf.ln(6)

    label(pdf, th, "One dream I am chasing")

    if year.get("goal", "").strip():

        body(pdf, year["goal"], "I")

    write_lines(pdf, 2)

    label(pdf, th, "Habits I want to build")

    write_lines(pdf, 3)

    label(pdf, th, "Things I want to let go of")

    write_lines(pdf, 3)

    label(pdf, th, "By December 2027, I want to feel")

    write_lines(pdf, 2)

    footer(pdf)

    # Important Dates
    section_page(pdf, th, "Important Dates")

    months = ["January", "February", "March", "April", "May", "June",

              "July", "August", "September", "October", "November", "December"]

    for m in months:

        info_row(pdf, th, m, "")

    pdf.ln(2)

    pdf.set_text_color(*th["dark"])

    pdf.set_font("helvetica", "I", 11)

    pdf.multi_cell(0, 7, clean("Birthdays, anniversaries and days you never want to forget."))

    footer(pdf)

    # Habit Tracker
    section_page(pdf, th, "30-Day Habit Tracker")

    pdf.set_text_color(*th["dark"])

    pdf.set_font("helvetica", "I", 11)

    pdf.multi_cell(0, 7, clean("Write your habits on the left. Tick one box for every day you do it."))

    pdf.ln(6)

    top = pdf.get_y()

    pdf.set_font("helvetica", "", 6.5)

    pdf.set_text_color(90, 90, 90)

    for d in range(30):

        pdf.set_xy(63 + d * 4.4, top)

        pdf.cell(4.4, 4, str(d + 1), align="C")

    pdf.set_draw_color(*th["main"])

    pdf.set_line_width(0.3)

    for r in range(8):

        ry = top + 7 + r * 12

        pdf.line(15, ry + 8, 60, ry + 8)

        for d in range(30):

            pdf.rect(63.4 + d * 4.4, ry + 1.5, 3.6, 3.6)

    pdf.set_y(top + 7 + 8 * 12 + 8)

    label(pdf, th, "My reward for finishing 30 days")

    write_lines(pdf, 2)

    footer(pdf)

    # Mood Tracker
    section_page(pdf, th, "30-Day Mood Tracker")

    pdf.set_text_color(*th["dark"])

    pdf.set_font("helvetica", "I", 11)

    pdf.multi_cell(0, 7, clean("Colour one circle every day: gold for a great day, "

                               "soft for an okay day, grey for a hard day. "

                               "Watch your month take shape."))

    pdf.ln(10)

    top = pdf.get_y()

    for r in range(5):

        for c in range(6):

            n = r * 6 + c + 1

            cx = 35 + c * 28

            cy = top + 12 + r * 34

            pdf.set_draw_color(*th["main"])

            pdf.set_line_width(0.5)

            pdf.circle(cx, cy, 10)

            pdf.set_xy(cx - 7, cy + 12)

            pdf.set_text_color(90, 90, 90)

            pdf.set_font("helvetica", "", 9)

            pdf.cell(14, 5, "Day " + str(n), align="C")

    footer(pdf)

    # 30 day pages
    for i, day in enumerate(days, 1):

        day_page(pdf, th, i, day)

    # Weekly reviews
    for w in range(1, 5):

        section_page(pdf, th, "Week " + str(w) + " Review")

        label(pdf, th, "My wins this week")

        write_lines(pdf, 3)

        label(pdf, th, "What I learned")

        write_lines(pdf, 3)

        label(pdf, th, "I am grateful for")

        write_lines(pdf, 3)

        label(pdf, th, "Next week I will focus on")

        write_lines(pdf, 3)

        label(pdf, th, "One kind thing I did for myself")

        write_lines(pdf, 2)

        footer(pdf)

    # Gratitude page
    section_page(pdf, th, "Gratitude Moments")

    pdf.set_text_color(*th["dark"])

    pdf.set_font("helvetica", "I", 11)

    pdf.multi_cell(0, 7, clean("Small moments worth remembering, " + person + "."))

    pdf.ln(4)

    write_lines(pdf, 18)

    footer(pdf)

    # Notes
    notes_page(pdf, th, "My Notes")

    notes_page(pdf, th, "Brain Dump")

    # Letter to Future Self
    section_page(pdf, th, "A Letter to Future Me")

    info_row(pdf, th, "Open on", "")

    pdf.ln(2)

    pdf.set_text_color(*th["dark"])

    pdf.set_font("helvetica", "I", 11)

    pdf.multi_cell(0, 7, clean("Dear future " + person + ", here is where I am today, "

                               "what I hope for, and what I want you to remember."))

    pdf.ln(4)

    write_lines(pdf, 16)

    footer(pdf)

    # Closing
    closing_page(pdf, th, "Your Year, Your Story",

                 person + ", this diary is yours - your favourites, your goals, "

                 "your gentle days. Open it often, and let 2027 be kind to you.")

    return bytes(pdf.output())


mode = st.radio(

    "Choose your planner",

    ["Free 7-Day Planner", "Premium Diary 2027 (access code)"],

    horizontal=True,

)


if mode == "Free 7-Day Planner":

    name = st.text_input("Your Name", placeholder="e.g. Sarah")

    focus = st.selectbox("Planner Focus", ["Gratitude and Mindfulness", "Self-Care", "Healthy Habits"])

    theme_name = st.selectbox("Theme Colour", list(THEMES.keys()))

    if st.button("Create My Planner"):

        if name.strip() == "":

            st.warning("Please enter your name first.")

        else:

            with st.spinner("Designing your planner..."):

                text = generate_days(name.strip(), focus, 1, 7,

                                     "a gentle one-week reset")

                days = parse_days(text)

                if len(days) < 5:

                    st.error("Something went wrong while creating the plan. Please try again.")

                else:

                    st.session_state.pdf_bytes = make_free_pdf(

                        name.strip(), focus, theme_name, days[:7])

                    st.session_state.pdf_name = "my-personalized-planner.pdf"

                    st.success("Your planner is ready! Download it below.")

    st.markdown(

        '<div class="sub">Want the full 30-day Personalized Diary 2027, with About Me, '

        'favourites and goal pages? It is on our Gumroad store.</div>',

        unsafe_allow_html=True)


else:

    st.markdown(

        '<div class="sub">Enter the access code from your Gumroad purchase, '

        'then tell us a little about you.</div>',

        unsafe_allow_html=True)

    code = st.text_input("Access Code", type="password")

    expected = st.secrets.get("ACCESS_CODE", "")

    if not expected:

        st.warning("Premium diary is not switched on yet. Please check back soon.")

    elif code.strip() != expected:

        if code:

            st.error("That access code does not look right. Please check your Gumroad purchase.")

    else:

        st.success("Welcome! Let us make your diary.")

        st.subheader("About You")

        name = st.text_input("Your Name", placeholder="e.g. Sarah")

        birthday = st.text_input("Your Birthday (optional)", placeholder="e.g. 14 March")

        city = st.text_input("City and Country (optional)", placeholder="e.g. London, UK")

        height = st.text_input("Your Height (optional)", placeholder="e.g. 5 ft 6 in")

        weight = st.text_input("Your Weight (optional)", placeholder="e.g. 65 kg")

        hobby = st.text_input("Your Hobby (optional)", placeholder="e.g. Gardening")

        good_at = st.text_input("Something You Are Good At (optional)",

                                placeholder="e.g. Baking for friends")

        dream = st.text_input("Your Dream (optional)",

                              placeholder="e.g. A little cottage by the sea")

        st.subheader("Your Favourite Things")

        fav_food = st.text_input("Favourite Food (optional)", placeholder="e.g. Pasta")

        fav_place = st.text_input("Favourite Place (optional)", placeholder="e.g. The beach")

        fav_colour = st.text_input("Favourite Colour (optional)", placeholder="e.g. Sage green")

        fav_song = st.text_input("Favourite Song (optional)")

        fav_film = st.text_input("Favourite Film (optional)")

        fav_season = st.selectbox("Favourite Season",

                                  ["Spring", "Summer", "Autumn", "Winter"])

        fav_book = st.text_input("Favourite Book (optional)")

        fav_comfort = st.text_input("Your Comfort Item (optional)",

                                    placeholder="e.g. A warm blanket and tea")

        st.subheader("Your 2027")

        word = st.text_input("Your Word of the Year (optional)",

                             placeholder="e.g. Bloom, Calm, Brave")

        goal = st.text_input("One Dream You Are Chasing (optional)",

                             placeholder="e.g. Start my own little business")

        focus = st.selectbox("Diary Focus",

                             ["Gratitude and Mindfulness", "Self-Care", "Healthy Habits"])

        theme_name = st.selectbox("Theme Colour", list(THEMES.keys()))

        if st.button("Create My Diary"):

            if name.strip() == "":

                st.warning("Please enter your name first.")

            else:

                with st.spinner("Designing your 30-day diary... this takes a little longer."):

                    batches = [

                        (1, 10, "a gentle fresh start, small easy steps"),

                        (11, 20, "building a calm rhythm and confidence"),

                        (21, 30, "going a little deeper, celebrating progress"),

                    ]

                    days = []

                    for start, end, hint in batches:

                        text = generate_days(name.strip(), focus, start, end, hint)

                        days.extend(parse_days(text))

                    if len(days) < 25:

                        st.error("Something went wrong while creating your diary. Please try again.")

                    else:

                        about = {

                            "birthday": birthday, "city": city, "height": height,

                            "weight": weight, "hobby": hobby, "good_at": good_at,

                            "dream": dream,

                        }

                        favourites = {

                            "food": fav_food, "place": fav_place,

                            "colour": fav_colour, "song": fav_song,

                            "film": fav_film, "season": fav_season,

                            "book": fav_book, "comfort": fav_comfort,

                        }

                        year = {"word": word, "goal": goal}

                        st.session_state.pdf_bytes = make_diary_pdf(

                            name.strip(), focus, theme_name, days[:30],

                            about, favourites, year)

                        st.session_state.pdf_name = "my-personalized-diary-2027.pdf"

                        st.success("Your diary is ready! Download it below.")


if st.session_state.pdf_bytes:

    st.download_button(

        label="Download My Planner (PDF)",

        data=st.session_state.pdf_bytes,

        file_name=st.session_state.pdf_name,

        mime="application/pdf"

    )
