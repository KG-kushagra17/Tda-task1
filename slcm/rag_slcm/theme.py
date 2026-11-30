import os
import base64

def get_base64_image(image_path: str) -> str:
    """Reads a local image and encodes it to base64 string."""
    if os.path.exists(image_path):
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
    return ""

def get_old_school_library_css(image_path: str = "assets/parchment_bg.jpg") -> str:
    """Generates an enhanced Old School Library theme with uniform button styling and refined typography."""
    bg_base64 = get_base64_image(image_path)
    bg_rule = ""
    if bg_base64:
        bg_rule = f"""
            background-image: linear-gradient(rgba(247, 241, 230, 0.45), rgba(247, 241, 230, 0.45)), url("data:image/jpeg;base64,{bg_base64}");
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            background-attachment: fixed;
        """

    css_template = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600;700;800&family=EB+Garamond:ital,wght@0,400..800;1,400..800&family=Courier+Prime:ital,wght@0,400;0,700;1,400&family=Playfair+Display:ital,wght@0,500;0,700;1,400&display=swap');

    /* === ROOT DESIGN TOKENS === */
    :root {
        --mahogany: #28140B;
        --deep-walnut: #3A1E10;
        --button-base: #2E170E;
        --button-hover: #462415;
        --button-border: #784E29;
        --accent-gold: #C59B4B;
        --ink-dark: #1E120A;
        --ink-muted: #4A3425;
        --card-parchment: rgba(255, 252, 247, 0.88);
        --card-border: #D1BFA9;
    }

    /* Global background */
    .stApp {
        __BG_RULE__
        color: var(--ink-dark);
        font-family: 'EB Garamond', Georgia, serif;
    }

    /* Vignette & Content Container */
    .main .block-container {
        background: rgba(253, 249, 242, 0.42);
        backdrop-filter: blur(1.5px);
        padding-top: 2rem;
        padding-bottom: 4rem;
        border-radius: 6px;
    }

    /* === TYPOGRAPHY === */
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Cinzel', 'Playfair Display', serif !important;
        color: var(--mahogany) !important;
        font-weight: 700 !important;
        letter-spacing: 0.6px;
        text-shadow: 0 1px 1px rgba(255, 255, 255, 0.5);
    }

    p, span, div, label, li {
        font-family: 'EB Garamond', Georgia, serif;
        color: var(--ink-dark);
        font-size: 1.05rem;
        line-height: 1.6;
    }

    code, pre, kbd {
        font-family: 'Courier Prime', monospace !important;
        background-color: #EFE4D2 !important;
        color: #381E10 !important;
        border: 1px solid #D6C2A9 !important;
        border-radius: 3px !important;
        padding: 2px 5px !important;
    }

    /* === HEADER CREST === */
    .library-title {
        font-family: 'Cinzel', serif !important;
        font-size: 2.3rem !important;
        font-weight: 800 !important;
        color: #261208 !important;
        text-align: center;
        text-transform: uppercase;
        letter-spacing: 3px;
        margin-bottom: 0.2rem;
        text-shadow: 1px 1px 2px rgba(255,255,255,0.7);
    }

    .library-subtitle {
        font-family: 'Playfair Display', serif !important;
        font-style: italic;
        font-size: 1.1rem;
        color: #52341F;
        text-align: center;
        margin-bottom: 0.4rem;
    }

    .ornament-rule {
        text-align: center;
        color: #7D5933;
        font-family: 'Cinzel', serif;
        font-size: 0.85rem;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-bottom: 1.8rem;
        opacity: 0.85;
    }

    /* === SIDEBAR (DARK MAHOGANY CABINET) === */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1A0D07 0%, #26140A 50%, #170C06 100%) !important;
        border-right: 2px solid #502E17 !important;
        box-shadow: 3px 0 14px rgba(0, 0, 0, 0.4);
    }

    section[data-testid="stSidebar"] * {
        color: #E6D4BF !important;
    }

    section[data-testid="stSidebar"] h1, 
    section[data-testid="stSidebar"] h2, 
    section[data-testid="stSidebar"] h3, 
    section[data-testid="stSidebar"] h4 {
        color: #E6C082 !important;
        font-family: 'Cinzel', serif !important;
        font-size: 1rem !important;
        letter-spacing: 1px;
        border-bottom: 1px solid #452411;
        padding-bottom: 4px;
        margin-top: 1rem;
    }

    section[data-testid="stSidebar"] hr {
        border-color: #3D200E !important;
    }

    /* === UNIFORM BUTTON STYLING ACROSS THE ENTIRE APPLICATION === */
    .stButton > button,
    .stDownloadButton > button,
    button[kind="primary"],
    button[kind="secondary"],
    .stFormSubmitButton > button,
    div.stButton > button,
    div.stDownloadButton > button,
    div[data-testid="stFileUploader"] button {
        background: #2E170E !important;
        color: #FFFFFF !important;
        font-family: 'Cinzel', 'EB Garamond', serif !important;
        font-size: 0.95rem !important;
        font-weight: 700 !important;
        letter-spacing: 0.8px !important;
        border: 1px solid #784E29 !important;
        border-radius: 4px !important;
        padding: 0.55rem 1.35rem !important;
        box-shadow: 0 2px 5px rgba(25, 12, 6, 0.3) !important;
        transition: all 0.2s ease-in-out !important;
        text-transform: none !important;
    }

    /* Force all text inside buttons to pure white */
    .stButton > button *,
    .stButton > button p,
    .stButton > button span,
    .stButton > button div,
    .stDownloadButton > button *,
    .stDownloadButton > button p,
    .stDownloadButton > button span,
    .stDownloadButton > button div,
    button[kind="primary"] *,
    button[kind="secondary"] *,
    .stFormSubmitButton > button *,
    div[data-testid="stFileUploader"] button * {
        color: #FFFFFF !important;
        text-shadow: 0 1px 2px rgba(0, 0, 0, 0.4) !important;
    }

    /* CRITICAL: Protect Material Symbol icon ligatures from font-family override */
    [data-testid="stIconMaterial"], 
    .material-symbols-rounded, 
    .material-icons,
    div[data-testid="stFileUploader"] button [data-testid="stIconMaterial"] {
        font-family: 'Material Symbols Rounded', 'Material Icons' !important;
        font-weight: normal !important;
        font-style: normal !important;
        text-transform: none !important;
        letter-spacing: normal !important;
        line-height: 1 !important;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover,
    button[kind="primary"]:hover,
    button[kind="secondary"]:hover,
    .stFormSubmitButton > button:hover,
    div[data-testid="stFileUploader"] button:hover {
        background: #462415 !important;
        border-color: #C59B4B !important;
        box-shadow: 0 4px 12px rgba(25, 12, 6, 0.4) !important;
        transform: translateY(-1px);
    }

    .stButton > button:hover *,
    .stDownloadButton > button:hover *,
    button[kind="primary"]:hover *,
    button[kind="secondary"]:hover *,
    .stFormSubmitButton > button:hover *,
    div[data-testid="stFileUploader"] button:hover * {
        color: #FFFFFF !important;
    }

    .stButton > button:active,
    .stDownloadButton > button:active,
    button[kind="primary"]:active,
    button[kind="secondary"]:active,
    .stFormSubmitButton > button:active {
        background: #1B0B04 !important;
        transform: translateY(0);
    }

    /* === TABS (SCHOLARLY FOLIOS) === */
    .stTabs [data-baseweb="tab-list"] {
        background-color: rgba(238, 227, 210, 0.65);
        border-bottom: 2px solid #845F34;
        border-radius: 5px 5px 0 0;
        padding: 4px 6px 0 6px;
        gap: 4px;
    }

    .stTabs [data-baseweb="tab"] {
        font-family: 'Cinzel', serif !important;
        font-size: 0.92rem !important;
        font-weight: 600 !important;
        color: #52341E !important;
        padding: 8px 16px !important;
        border-radius: 4px 4px 0 0 !important;
        background-color: transparent !important;
        transition: all 0.2s ease;
    }

    .stTabs [aria-selected="true"] {
        background-color: rgba(255, 253, 248, 0.95) !important;
        color: #241107 !important;
        border: 1px solid #845F34 !important;
        border-bottom: 2px solid #FFFDF8 !important;
        font-weight: 700 !important;
    }

    /* === CARDS & CONTAINERS === */
    .metric-card {
        background: var(--card-parchment) !important;
        border: 1px solid var(--card-border) !important;
        border-top: 3px double #845F34 !important;
        box-shadow: 0 3px 8px rgba(35, 18, 9, 0.06);
        border-radius: 4px;
        padding: 14px 16px;
        margin-bottom: 10px;
    }

    .streamlit-expanderHeader {
        background-color: rgba(246, 238, 224, 0.85) !important;
        border: 1px solid #D2BEA6 !important;
        font-family: 'Cinzel', serif !important;
        font-weight: 600 !important;
        color: #30180B !important;
        border-radius: 4px !important;
    }

    div[data-testid="stExpander"] {
        background-color: rgba(255, 252, 246, 0.92) !important;
        border: 1px solid #D5C2AB !important;
        border-radius: 4px !important;
        box-shadow: 0 2px 6px rgba(35, 18, 9, 0.04);
        margin-bottom: 8px;
    }

    /* Input fields */
    .stTextInput input, 
    .stSelectbox select, 
    .stTextArea textarea, 
    div[data-baseweb="select"] > div {
        background-color: rgba(255, 253, 249, 0.94) !important;
        border: 1px solid #BCA68E !important;
        color: #21130B !important;
        font-family: 'EB Garamond', Georgia, serif !important;
        font-size: 1.05rem !important;
        border-radius: 4px !important;
    }

    /* Chat Messages */
    .stChatMessage {
        background: rgba(255, 253, 247, 0.94) !important;
        border: 1px solid #D5C2AB !important;
        border-left: 3px solid #633318 !important;
        box-shadow: 0 2px 6px rgba(35, 18, 9, 0.05);
        border-radius: 5px;
        margin-bottom: 1rem;
    }

    /* Refined Badges (Understated Archival Tags) */
    .co-badge-high {
        background-color: #EFE4DC !important;
        color: #661E14 !important;
        border: 1px solid #8C3E32 !important;
        padding: 3px 8px;
        border-radius: 3px;
        font-family: 'Cinzel', serif;
        font-weight: 700;
        font-size: 0.78rem;
        letter-spacing: 0.5px;
        display: inline-block;
    }

    .co-badge-med {
        background-color: #EFE8DC !important;
        color: #543912 !important;
        border: 1px solid #8F692E !important;
        padding: 3px 8px;
        border-radius: 3px;
        font-family: 'Cinzel', serif;
        font-weight: 700;
        font-size: 0.78rem;
        letter-spacing: 0.5px;
        display: inline-block;
    }

    .co-badge-norm {
        background-color: #E6EAE4 !important;
        color: #1E3B27 !important;
        border: 1px solid #4D6E55 !important;
        padding: 3px 8px;
        border-radius: 3px;
        font-family: 'Cinzel', serif;
        font-weight: 700;
        font-size: 0.78rem;
        letter-spacing: 0.5px;
        display: inline-block;
    }

    /* Radio labels */
    div[data-testid="stRadio"] label {
        font-family: 'EB Garamond', Georgia, serif !important;
        font-size: 1.05rem !important;
        color: #26150C !important;
    }

    /* Alert callouts */
    div[data-testid="stAlert"] {
        background-color: rgba(250, 244, 233, 0.95) !important;
        border: 1px solid #CDB79E !important;
        border-left: 3px solid #7E5830 !important;
        color: #2D1A0F !important;
        font-family: 'EB Garamond', Georgia, serif !important;
    }
    </style>
    """
    return css_template.replace("__BG_RULE__", bg_rule)
