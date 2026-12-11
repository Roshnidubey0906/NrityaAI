
import streamlit as st
from PIL import Image
from pathlib import Path
from datetime import datetime
import io

st.set_page_config(
    page_title="NrityaAI",
    page_icon="N",
    layout="wide"
)

BASE = Path(__file__).parent
ASSETS = BASE / "assets"
CARDS = ASSETS / "cards"

# ---------------- CUSTOM THEME ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');

.stApp {
    background: #faf8f2;
    color: #29382e;
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stSidebar"] {
    background: #354b3d;
}

[data-testid="stSidebar"] * {
    color: #f8f6ec;
}

.brand {
    font-family: 'Playfair Display', serif;
    font-size: 35px;
    padding: 15px 0;
    color: white;
}

.brand small {
    display: block;
    font: 10px 'DM Sans', sans-serif;
    letter-spacing: 2px;
    margin-top: 7px;
    color: #d3dacd;
}

.eyebrow {
    font-size: 10px;
    letter-spacing: 2px;
    color: #71866f;
    font-weight: bold;
}

h1, h2, h3 {
    font-family: 'Playfair Display', serif !important;
    color: #354b3d;
}

.card {
    background: #fffefa;
    border: 1px solid #e8e6dc;
    border-radius: 12px;
    padding: 16px;
    margin-bottom: 12px;
}

.card p {
    font-size: 12px;
    color: #788078;
    line-height: 1.7;
}

div.stButton > button {
    background: #354b3d;
    color: white;
    border: none;
    border-radius: 7px;
    padding: 10px 18px;
}

div.stButton > button:hover {
    background: #526b59;
    color: white;
}

div[data-testid="stFileUploader"] {
    background: #fffefa;
    border: 1px dashed #cbd4c9;
    border-radius: 10px;
    padding: 12px;
}

div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e8e6dc;
    padding: 15px;
    border-radius: 10px;
}

.hero-box {
    background: linear-gradient(110deg,#e7eee5,#f0ebf4);
    border-radius: 14px;
    padding: 35px;
    min-height: 230px;
}

.hero-box h1 {
    font-size: 42px;
}

hr {
    border-color: #e8e6dc;
}
</style>
""", unsafe_allow_html=True)


# ---------------- DANCE DATABASE ----------------

DANCES = {
    "Bharatanatyam": {
        "Origin": "Tamil Nadu",
        "History": "One of India's oldest classical dance traditions, shaped by temple and court performance.",
        "Culture": "Known for geometric movements, expressive storytelling and hand gestures.",
        "Costume": "Pleated silk costume with a fan-shaped front panel.",
        "Jewellery": "Temple jewellery, head ornaments, earrings and ankle bells.",
        "Music": "Carnatic music.",
        "Instruments": "Mridangam, violin, flute, veena and nattuvangam.",
        "Famous Artists": "Rukmini Devi Arundale, Balasaraswati and Alarmel Valli.",
        "Interesting Facts": "Combines nritta, nritya and natya."
    },
    "Kathak": {
        "Origin": "Uttar Pradesh and North India",
        "History": "Developed through storytelling traditions and royal court performances.",
        "Culture": "Known for spins, intricate footwork and rhythmic patterns.",
        "Costume": "Anarkali, lehenga-choli or angarkha styles.",
        "Jewellery": "Traditional ornaments and ankle bells.",
        "Music": "Hindustani music.",
        "Instruments": "Tabla, sarangi, harmonium and sitar.",
        "Famous Artists": "Birju Maharaj, Sitara Devi and Shovana Narayan.",
        "Interesting Facts": "The name is associated with kathakar, meaning storyteller."
    },
    "Kathakali": {
        "Origin": "Kerala",
        "History": "A traditional dance-drama developed in Kerala.",
        "Culture": "Known for elaborate makeup, expressive gestures and epic storytelling.",
        "Costume": "Layered skirts, structured jackets and elaborate headgear.",
        "Jewellery": "Large decorative ornaments.",
        "Music": "Sopana-influenced performance music.",
        "Instruments": "Chenda, maddalam and chengila.",
        "Famous Artists": "Kalamandalam Gopi and Kalamandalam Ramankutty Nair.",
        "Interesting Facts": "Traditional makeup colours represent different character types."
    },
    "Kuchipudi": {
        "Origin": "Andhra Pradesh",
        "History": "A dance-drama tradition associated with Kuchipudi village.",
        "Culture": "Combines graceful movement, expression and rhythmic passages.",
        "Costume": "Silk costume with pleated fan.",
        "Jewellery": "Traditional dance jewellery and ankle bells.",
        "Music": "Carnatic music.",
        "Instruments": "Mridangam, violin, flute and veena.",
        "Famous Artists": "Vempati Chinna Satyam and Raja and Radha Reddy.",
        "Interesting Facts": "Some performances include dancing on a brass plate."
    },
    "Odissi": {
        "Origin": "Odisha",
        "History": "Rooted in Odisha's temple and performance traditions.",
        "Culture": "Known for tribhangi, fluid torso movement and sculptural poses.",
        "Costume": "Sambalpuri or Bomkai silk.",
        "Jewellery": "Traditional silver filigree jewellery.",
        "Music": "Odissi music.",
        "Instruments": "Mardala, flute, violin and manjira.",
        "Famous Artists": "Kelucharan Mohapatra and Sanjukta Panigrahi.",
        "Interesting Facts": "Tribhangi creates three bends in the body."
    },
    "Sattriya": {
        "Origin": "Assam",
        "History": "Developed in the Vaishnavite satras of Assam.",
        "Culture": "A devotional tradition combining dance, music and storytelling.",
        "Costume": "Traditional Assamese silk, including pat and muga textiles.",
        "Jewellery": "Traditional Assamese ornaments.",
        "Music": "Borgeet and devotional compositions.",
        "Instruments": "Khol, taal and flute.",
        "Famous Artists": "Jatin Goswami and Indira P. P. Bora.",
        "Interesting Facts": "Recognised as a classical dance in 2000."
    },
    "Manipuri": {
        "Origin": "Manipur",
        "History": "Developed within Manipur's Vaishnavite cultural environment.",
        "Culture": "Known for soft movements and Radha-Krishna themes.",
        "Costume": "Cylindrical potloi skirt and translucent veil.",
        "Jewellery": "Delicate traditional ornaments.",
        "Music": "Manipuri devotional music.",
        "Instruments": "Pung, kartal, flute and pena.",
        "Famous Artists": "Guru Bipin Singh and the Jhaveri Sisters.",
        "Interesting Facts": "Pung cholom combines drumming with energetic movement."
    },
    "Mohiniyattam": {
        "Origin": "Kerala",
        "History": "A graceful solo dance tradition associated with Kerala.",
        "Culture": "Known for gentle swaying movements and subtle expressions.",
        "Costume": "Off-white kasavu attire with a gold border.",
        "Jewellery": "Gold ornaments and jasmine-adorned hair.",
        "Music": "Carnatic and regional sopana influences.",
        "Instruments": "Mridangam, edakka, veena and flute.",
        "Famous Artists": "Kalamandalam Kalyanikutty Amma and Kanak Rele.",
        "Interesting Facts": "The name is often interpreted as the dance of the enchantress."
    },
    "Chhau": {
        "Origin": "Odisha, Jharkhand and West Bengal",
        "History": "A martial, folk and theatrical dance tradition.",
        "Culture": "Combines vigorous movement, martial techniques and storytelling.",
        "Costume": "Regional costumes, sometimes including elaborate masks.",
        "Jewellery": "Decorative ornaments and costume accessories.",
        "Music": "Percussion-led regional music.",
        "Instruments": "Dhol, dhamsa, shehnai and mohuri.",
        "Famous Artists": "Seraikella, Purulia and Mayurbhanj Chhau tradition bearers.",
        "Interesting Facts": "Its three prominent styles are Seraikella, Purulia and Mayurbhanj."
    }
}


# ---------------- SESSION STATE ----------------

if "history" not in st.session_state:
    st.session_state.history = []

if "latest" not in st.session_state:
    st.session_state.latest = None

if "quiz_score" not in st.session_state:
    st.session_state.quiz_score = 0


# ---------------- HELPER FUNCTIONS ----------------

def show_profile(name):
    data = DANCES[name]

    st.markdown(f"## {name}")
    st.caption("ORIGIN: " + data["Origin"])

    columns = st.columns(2)

    for i, (key, value) in enumerate(data.items()):
        with columns[i % 2]:
            st.markdown(
                f"""
                <div class="card">
                    <b>{key.upper()}</b>
                    <p>{value}</p>
                </div>
                """,
                unsafe_allow_html=True
            )


def show_card_image(filename, title):
    path = CARDS / filename

    if path.exists():
        st.image(str(path), use_container_width=True)
    else:
        st.info(f"Add image: assets/cards/{filename}")

    st.markdown(f"**{title}**")


def add_history(category, detail):
    st.session_state.history.insert(0, {
        "category": category,
        "detail": detail,
        "date": datetime.now().strftime("%d %b %Y, %I:%M %p")
    })


def make_pdf():
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    from reportlab.lib import colors

    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)

    width, height = A4
    result = st.session_state.latest
    dance = result["dance"]
    data = DANCES[dance]

    pdf.setFillColor(colors.HexColor("#354b3d"))
    pdf.rect(0, height - 100, width, 100, fill=1)

    pdf.setFillColor(colors.white)
    pdf.setFont("Helvetica-Bold", 24)
    pdf.drawString(45, height - 55, "NrityaAI")

    pdf.setFillColor(colors.HexColor("#26342b"))
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(45, height - 140, "Dance Analysis Report")

    y = height - 180

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(45, y, "Prediction: " + dance)
    y -= 22

    pdf.drawString(45, y, "Confidence: " + str(result["confidence"]) + "%")
    y -= 35

    for key, value in data.items():
        pdf.setFont("Helvetica-Bold", 11)
        pdf.setFillColor(colors.HexColor("#526b59"))
        pdf.drawString(45, y, key)
        y -= 16

        pdf.setFont("Helvetica", 10)
        pdf.setFillColor(colors.black)

        words = value.split()
        line = ""

        for word in words:
            test = (line + " " + word).strip()

            if pdf.stringWidth(test, "Helvetica", 10) > 500:
                pdf.drawString(45, y, line)
                y -= 14
                line = word
            else:
                line = test

        if line:
            pdf.drawString(45, y, line)
            y -= 24

        if y < 65:
            pdf.showPage()
            y = height - 60

    pdf.save()
    buffer.seek(0)

    return buffer.getvalue()


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.markdown("""
    <div class="brand">
        NrityaAI
        <small>FEEL · LEARN · PRESERVE</small>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    page = st.radio(
        "WORKSPACE",
        [
            "Home",
            "AI Dance Recognition",
            "Complete Dance Profile",
            "Pose Estimation & Feedback",
            "Dance Heritage & Culture",
            "Explore 9 Dance Forms",
            "Dance Knowledge Quiz",
            "My Learning History",
            "Download Report PDF"
        ]
    )

    st.markdown("---")
    st.caption("INDIAN CLASSICAL ARTS")


# ---------------- HOME ----------------

if page == "Home":

    left, right = st.columns([1.2, 1])

    with left:
        st.markdown("""
        <div class="hero-box">
        <span class="eyebrow">A JOURNEY THROUGH INDIA'S CLASSICAL ARTS</span>
        <h1>Discover the Soul<br>of Indian Dance.</h1>
        <p>Explore timeless traditions, understand every movement
        and celebrate the stories behind the art.</p>
        </div>
        """, unsafe_allow_html=True)

    with right:
        hero = ASSETS / "hero.png"

        if hero.exists():
            st.image(str(hero), use_container_width=True)

    st.write("")
    st.markdown("## Welcome to NrityaAI")

    st.caption(
        "A thoughtful space to identify, learn and preserve "
        "India's classical dance heritage."
    )

    cols = st.columns(3)

    cards = [
        ("recognition.jpg", "AI Dance Recognition"),
        ("profile.jpg", "Complete Dance Profile"),
        ("pose.jpg", "Pose Estimation & Feedback")
    ]

    for col, (image, title) in zip(cols, cards):
        with col:
            show_card_image(image, title)

    st.divider()

    cols = st.columns(4)

    other_cards = [
        ("heritage.jpg", "Dance Heritage"),
        ("forms.jpg", "Explore 9 Dance Forms"),
        ("quiz.jpg", "Knowledge Quiz"),
        ("history.jpg", "Learning History")
    ]

    for col, (image, title) in zip(cols, other_cards):
        with col:
            show_card_image(image, title)


# ---------------- RECOGNITION ----------------

elif page == "AI Dance Recognition":

    st.markdown('<span class="eyebrow">ART MEETS INTELLIGENCE</span>',
                unsafe_allow_html=True)

    st.title("AI Dance Recognition")

    st.write("Upload a dance image to identify its classical form.")

    uploaded = st.file_uploader(
        "Choose an image",
        type=["jpg", "jpeg", "png", "webp"]
    )

    if uploaded:

        image = Image.open(uploaded).convert("RGB")
        st.image(image, width=450, caption="Uploaded dance image")

        if st.button("Identify Dance Form"):

            # MODEL INTEGRATION POINT
            # Replace this demo output with your trained model.

            prediction = "Bharatanatyam"
            confidence = 94.2

            st.session_state.latest = {
                "dance": prediction,
                "confidence": confidence
            }

            st.success("Demo prediction: " + prediction)
            st.metric("Confidence Score", str(confidence) + "%")

            st.warning(
                "Demo prediction only. Connect your trained "
                "classification model for actual results."
            )

            show_profile(prediction)

            add_history(
                "Recognition",
                prediction + " - " + str(confidence) + "%"
            )


# ---------------- COMPLETE PROFILE ----------------

elif page == "Complete Dance Profile":

    st.markdown('<span class="eyebrow">KNOW THE ART</span>',
                unsafe_allow_html=True)

    st.title("Complete Dance Profile")

    default = "Bharatanatyam"

    if st.session_state.latest:
        default = st.session_state.latest["dance"]

    name = st.selectbox(
        "Select a dance form",
        list(DANCES.keys()),
        index=list(DANCES.keys()).index(default)
    )

    show_profile(name)


# ---------------- POSE ESTIMATION ----------------

elif page == "Pose Estimation & Feedback":

    st.markdown('<span class="eyebrow">ALIGN · OBSERVE · IMPROVE</span>',
                unsafe_allow_html=True)

    st.title("Pose Estimation & Feedback")

    left, right = st.columns(2)

    with left:
        st.subheader("Upload Practice Image")

        pose_image = st.file_uploader(
            "Upload your pose",
            type=["jpg", "jpeg", "png"],
            key="pose_image"
        )

        if pose_image:
            st.image(pose_image, use_container_width=True)

    with right:
        st.subheader("Live Camera")

        camera_image = st.camera_input("Capture a dance pose")

        if camera_image:
            st.image(camera_image, use_container_width=True)

    st.divider()

    st.subheader("Pose Analysis Workspace")

    st.info(
        "Connect your MediaPipe/OpenCV pose estimation model "
        "to display body keypoints, compare reference images "
        "and generate corrective suggestions."
    )

    cols = st.columns(3)

    with cols[0]:
        st.markdown("**Body Keypoints**")
        st.caption("Model integration pending.")

    with cols[1]:
        st.markdown("**Reference Comparison**")
        st.caption("Comparison logic pending.")

    with cols[2]:
        st.markdown("**Corrective Feedback**")
        st.caption("Feedback model pending.")


# ---------------- HERITAGE ----------------

elif page == "Dance Heritage & Culture":

    st.markdown('<span class="eyebrow">ROOTED IN TRADITION</span>',
                unsafe_allow_html=True)

    st.title("Dance Heritage & Culture")

    st.markdown("""
    <div class="hero-box">
    <h2>Many Traditions. One Shared Heritage.</h2>
    <p>Indian classical dance preserves poetry, mythology,
    music, rituals and regional identity.</p>
    </div>
    """, unsafe_allow_html=True)

    cols = st.columns(3)

    topics = [
        ("Storytelling", "Gestures and expressions bring stories to life."),
        ("Music & Rhythm", "Each dance form has its own musical tradition."),
        ("Costumes & Jewellery", "Traditional attire reflects regional artistry.")
    ]

    for col, (title, description) in zip(cols, topics):
        with col:
            st.markdown(
                f'<div class="card"><h3>{title}</h3><p>{description}</p></div>',
                unsafe_allow_html=True
            )


# ---------------- EXPLORE ----------------

elif page == "Explore 9 Dance Forms":

    st.markdown('<span class="eyebrow">NINE CLASSICAL TRADITIONS</span>',
                unsafe_allow_html=True)

    st.title("Explore 9 Dance Forms")

    cols = st.columns(3)

    for i, name in enumerate(DANCES.keys()):

        with cols[i % 3]:

            st.markdown(
                f'<div class="card"><h3>{name}</h3>'
                f'<p>{DANCES[name]["Origin"]}</p></div>',
                unsafe_allow_html=True
            )

            if st.button("View Profile", key="dance_" + name):
                st.session_state.selected_dance = name

    if "selected_dance" in st.session_state:
        show_profile(st.session_state.selected_dance)


# ---------------- QUIZ ----------------

elif page == "Dance Knowledge Quiz":

    st.markdown('<span class="eyebrow">TEST YOUR KNOWLEDGE</span>',
                unsafe_allow_html=True)

    st.title("Dance Knowledge Quiz")

    questions = [
        ("Which dance originated in Tamil Nadu?",
         ["Kathak", "Bharatanatyam", "Odissi", "Sattriya"], 1),

        ("Which dance is known for Tribhangi?",
         ["Odissi", "Kathakali", "Manipuri", "Chhau"], 0),

        ("Sattriya originated in which state?",
         ["Kerala", "Assam", "Odisha", "Manipur"], 1),

        ("Which dance is famous for elaborate makeup?",
         ["Mohiniyattam", "Kathak", "Kathakali", "Kuchipudi"], 2),

        ("Which instrument is associated with Pung Cholom?",
         ["Pung", "Veena", "Mardala", "Sarangi"], 0)
    ]

    if "quiz_index" not in st.session_state:
        st.session_state.quiz_index = 0

    if "quiz_points" not in st.session_state:
        st.session_state.quiz_points = 0

    index = st.session_state.quiz_index

    if index < len(questions):

        question, options, answer = questions[index]

        st.progress(index / len(questions),
                    text=f"Question {index+1} of {len(questions)}")

        st.subheader(question)

        choice = st.radio(
            "Select your answer",
            options,
            key=f"answer_{index}"
        )

        if st.button("Submit Answer"):

            if options.index(choice) == answer:
                st.session_state.quiz_points += 1
                st.success("Correct answer!")
            else:
                st.info("Incorrect answer. Correct answer: " +
                        options[answer])

            st.session_state.quiz_index += 1

            st.rerun()

    else:

        st.success(
            f"Your score: {st.session_state.quiz_points}/"
            f"{len(questions)}"
        )

        if st.button("Try Again"):
            st.session_state.quiz_index = 0
            st.session_state.quiz_points = 0
            st.rerun()


# ---------------- LEARNING HISTORY ----------------

elif page == "My Learning History":

    st.markdown('<span class="eyebrow">YOUR PERSONAL JOURNEY</span>',
                unsafe_allow_html=True)

    st.title("My Learning History")

    st.metric("Total Activities", len(st.session_state.history))

    if not st.session_state.history:
        st.info("Your learning activities will appear here.")

    for item in st.session_state.history:

        st.markdown(
            f'<div class="card"><b>{item["category"]}</b>'
            f'<p>{item["detail"]}<br>{item["date"]}</p></div>',
            unsafe_allow_html=True
        )


# ---------------- PDF REPORT ----------------

elif page == "Download Report PDF":

    st.markdown('<span class="eyebrow">SAVE YOUR DISCOVERIES</span>',
                unsafe_allow_html=True)

    st.title("Download Report PDF")

    if not st.session_state.latest:

        st.info("Complete a recognition first to generate a report.")

    else:

        result = st.session_state.latest

        st.subheader(result["dance"])

        st.metric("Confidence", str(result["confidence"]) + "%")

        pdf = make_pdf()

        st.download_button(
            "Download NrityaAI Report",
            data=pdf,
            file_name="NrityaAI_Report.pdf",
            mime="application/pdf"
        )

st.divider()

st.caption("NRITYAAI | Preserving Indian Classical Dance through Technology")
