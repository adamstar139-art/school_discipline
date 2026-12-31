import os
import sqlite3
import tempfile
import urllib.parse
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

DEFAULT_STUDENT_PHONES_MAP = {}

def render_clean_html(html_str):
    """إزالة المسافات البادئة والأسطر الفارغة لتفادي تحويل Streamlit لـ HTML إلى كتل كود"""
    clean = "\n".join([line.strip() for line in html_str.splitlines() if line.strip()])
    st.markdown(clean, unsafe_allow_html=True)


##### ==========================================
##### 1. Page Configuration & Custom Styling (RTL & Clean Print)
##### ==========================================
st.set_page_config(
    page_title="تدوين المخالفات السلوكية والتعليمية والانضباط المدرسي - متوسطة الثغر النموذجية الأهلية",
    page_icon="🏫",
    layout="wide",
    initial_sidebar_state="collapsed"
)

##### Global CSS Rules for RTL and Professional Styling
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700;800&display=swap');
html, body, [class*="css"], div, p, span, h1, h2, h3, h4, h5, h6, input, button, select, textarea {
    font-family: 'Tajawal', sans-serif !important;
    direction: rtl;
    text-align: right;
}
.stApp {
    background-color: #f8fafc;
}
.main .block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1200px;
}
.incident-box {
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    padding: 16px 20px;
    background-color: #ffffff;
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
    margin-bottom: 15px;
    border-right: 5px solid #1e3c72;
}
.incident-title {
    font-size: 16px;
    font-weight: bold;
    color: #1e3c72;
    margin-bottom: 10px;
    display: flex;
    justify-content: space-between;
    align-items: center;
}
.badge-deg-1 { background-color: #e0f2fe; color: #0369a1; padding: 4px 10px; border-radius: 12px; font-size: 12px; font-weight: bold; }
.badge-deg-2 { background-color: #fef3c7; color: #b45309; padding: 4px 10px; border-radius: 12px; font-size: 12px; font-weight: bold; }
.badge-deg-3 { background-color: #ffedd5; color: #c2410c; padding: 4px 10px; border-radius: 12px; font-size: 12px; font-weight: bold; }
.badge-deg-4 { background-color: #fee2e2; color: #b91c1c; padding: 4px 10px; border-radius: 12px; font-size: 12px; font-weight: bold; }
.badge-deg-5 { background-color: #f3e8ff; color: #6b21a8; padding: 4px 10px; border-radius: 12px; font-size: 12px; font-weight: bold; }
.info-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 10px;
    margin-top: 10px;
}
.info-item {
    background-color: #f8fafc;
    padding: 8px 12px;
    border-radius: 6px;
    font-size: 13px;
    border: 1px solid #f1f5f9;
}
.info-label { font-weight: bold; color: #64748b; display: block; font-size: 11px; margin-bottom: 2px; }
.info-value { color: #1e293b; font-weight: 600; }

/* ===== Top navigation redesign: sidebar removed from view ===== */
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"],
[data-testid="collapsedControl"], [data-testid="stExpandSidebarButton"] { display: none !important; }
[data-testid="stHeader"] { background: transparent; }
.main .block-container { padding-top: 0.7rem; padding-bottom: 2.5rem; max-width: 1240px; }
.top-banner { margin-bottom: 14px !important; }
div[data-testid="stVerticalBlockBorderWrapper"]:has(.top-nav-title),
div[data-testid="stVerticalBlockBorderWrapper"]:has(.top-auth-title) {
    background: #ffffff; border: 1px solid #dbe4f0; border-radius: 14px;
    box-shadow: 0 3px 14px rgba(30,60,114,0.08); padding: 6px 14px 12px 14px; margin-bottom: 14px;
}
.top-nav-title, .top-auth-title { font-weight: 800; color: #1e3c72; font-size: 15px; margin: 4px 0 8px 0; }
div[data-testid="stSegmentedControl"] { width: 100%; }
div[data-testid="stSegmentedControl"] > div { flex-wrap: wrap; gap: 6px; width: 100%; }
div[data-testid="stSegmentedControl"] button {
    min-height: 44px; border-radius: 10px !important; font-weight: 700; flex: 1 1 auto;
    border: 1px solid #cbd5e1 !important; background: #f1f5f9; color: #1e3c72; transition: all .15s ease;
}
div[data-testid="stSegmentedControl"] button:hover { background: #e2e8f0; }
div[data-testid="stSegmentedControl"] button[aria-checked="true"],
div[data-testid="stSegmentedControl"] button[aria-pressed="true"] {
    background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%) !important; color: #ffffff !important;
    border-color: #1e3c72 !important; box-shadow: 0 3px 10px rgba(30,60,114,0.28);
}
div[data-testid="stRadio"] > div { flex-wrap: wrap; gap: 6px; }
div[data-testid="stRadio"] label { background: #f1f5f9; border: 1px solid #cbd5e1; border-radius: 10px; padding: 8px 14px; font-weight: 700; }
.st-key-btn_login_side button { margin-top: 1.72rem; }
.stButton > button, .stLinkButton > a, .stFormSubmitButton > button {
    border-radius: 10px; font-weight: 700; min-height: 42px; transition: all .15s ease;
}
.stButton > button:hover, .stFormSubmitButton > button:hover { border-color: #2a5298; color: #1e3c72; box-shadow: 0 3px 10px rgba(30,60,114,0.15); }
div[data-baseweb="input"] > div, div[data-baseweb="select"] > div, div[data-baseweb="textarea"] > div { border-radius: 10px !important; }
div[data-testid="stExpander"] { border-radius: 12px; border-color: #dbe4f0; background: #ffffff; }
button[data-baseweb="tab"] { font-weight: 700; }
div[data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; }
@media (max-width: 700px) {
    .top-banner { padding: 16px 14px !important; }
    .top-banner h2 { font-size: 19px !important; line-height: 1.5; }
    div[data-testid="stSegmentedControl"] button { flex: 1 1 44%; font-size: 13px; }
    .st-key-btn_login_side button { margin-top: 0; }
}
@media print {
    .top-banner, [data-testid="stHeader"],
    div[data-testid="stVerticalBlockBorderWrapper"]:has(.top-nav-title),
    div[data-testid="stVerticalBlockBorderWrapper"]:has(.top-auth-title) { display: none !important; }
}
</style>
""", unsafe_allow_html=True)

##### Main Top Header Banner
st.markdown("""
<div class="top-banner" style="background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%); padding: 22px 25px; border-radius: 12px; color: white; margin-bottom: 25px; box-shadow: 0 4px 12px rgba(30,60,114,0.15); text-align: center;">
    <h2 style="margin: 0; color: #ffffff; font-size: 24px; font-weight: 800;">🏫 نظام تدوين المخالفات السلوكية والانضباط المدرسي</h2>
    <p style="margin: 6px 0 0 0; color: #e2e8f0; font-size: 14px;">متوسطة الثغر النموذجية الأهلية - الإشراف والمتابعة اليومية</p>
</div>
""", unsafe_allow_html=True)

##### ==========================================
##### 2. Database Setup & Helper Functions
##### ==========================================
DB_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(DB_DIR, 'school_discipline.db')

def get_connection():
    try:
        return sqlite3.connect(DB_PATH)
    except Exception:
        tmp_db = os.path.join(tempfile.gettempdir(), 'school_discipline.db')
        return sqlite3.connect(tmp_db)

def init_db():
    """Ensure database tables exist and seed default teachers and 167 students."""
    conn = get_connection()
    c = conn.cursor()

    c.execute('''
    CREATE TABLE IF NOT EXISTS teachers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL
    )
    ''')

    c.execute('''
    CREATE TABLE IF NOT EXISTS students (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        grade TEXT NOT NULL,
        section TEXT NOT NULL,
        phone TEXT
    )
    ''')

    try:
        c.execute("ALTER TABLE students ADD COLUMN phone TEXT")
        conn.commit()
    except Exception:
        pass

    c.execute('''
    CREATE TABLE IF NOT EXISTS incidents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        teacher_name TEXT NOT NULL,
        student_id TEXT NOT NULL,
        student_name TEXT NOT NULL,
        grade TEXT NOT NULL,
        section TEXT NOT NULL,
        period TEXT NOT NULL,
        incident_degree TEXT NOT NULL,
        incident_type TEXT NOT NULL,
        description TEXT NOT NULL,
        action_taken TEXT,
        vice_notes TEXT,
        status TEXT NOT NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME
    )
    ''')

    conn.commit()

    default_teachers = [
        "محمد سامي السعيد", "علي محمد معوض", "أحمد عبد الحميد سعيد",
        "محمد عبد المنعم أبو كيلة", "هيثم رضا عطية", "عماد الدين نصر كرم",
        "السيد الغريب بدوي", "محمد إبراهيم عبد الرحمن", "أسامة أحمد سالم",
        "عماد بكر عارف", "إبراهيم علي العتيبي", "عيسى خالد العويس", "زيد بن علي التميمي"
    ]
    c.executemany("INSERT OR IGNORE INTO teachers (name) VALUES (?)", [(t,) for t in default_teachers])

    default_students = [
        # 1st Intermediate
        ('1167628468', 'إبراهيم بن محمد بن علي الوهيبي', 'الصف الأول المتوسط', 'فصل 2', '966504158122'),
        ('1170348286', 'الوليد ابن خالد بن فهد العتيبي', 'الصف الأول المتوسط', 'فصل 2', '966558522229'),
        ('1172433185', 'باسل محمد فرج الدوسري', 'الصف الأول المتوسط', 'فصل 2', '966537589781'),
        ('1173391556', 'بسام بن عبدالكريم بن عبدالله الحرفان الدوسري', 'الصف الأول المتوسط', 'فصل 2', '966534467820'),
        ('2395664317', 'بلال عبدالرزاق عيسى العيسى', 'الصف الأول المتوسط', 'فصل 1', '966507448712'),
        ('1169185053', 'تركي عبدالله مسفر الدوسري', 'الصف الأول المتوسط', 'فصل 2', '966505258369'),
        ('1170108078', 'تميم فهد عبدالعزيز العزاز', 'الصف الأول المتوسط', 'فصل 2', '966554435692'),
        ('1170970741', 'جاسر بن عبدالله بن منصور المطاطحة الحارثي', 'الصف الأول المتوسط', 'فصل 1', '966559455545'),
        ('1170582165', 'حسام بن محمد بن علي ال رايان البارقي', 'الصف الأول المتوسط', 'فصل 1', '966504445699'),
        ('1166982427', 'راكان عبدالله يحيى كريري', 'الصف الأول المتوسط', 'فصل 2', '966581727444'),
        ('1169004353', 'ريان عبدالله جابر الأسمري', 'الصف الأول المتوسط', 'فصل 1', '966554260960'),
        ('1172590968', 'ريان عبدالله منصور البشير', 'الصف الأول المتوسط', 'فصل 2', '966566959670'),
        ('2392863888', 'ريان وليد - حلاق', 'الصف الأول المتوسط', 'فصل 2', '966530527662'),
        ('2446713998', 'زيد زياد عبد اللطيف ابو قبع', 'الصف الأول المتوسط', 'فصل 1', '966590123455'),
        ('2527104554', 'سامي سعد عباس حمد', 'الصف الأول المتوسط', 'فصل 1', '966591781701'),
        ('1170111759', 'سعد ناصر سعد السيف', 'الصف الأول المتوسط', 'فصل 1', '966503219351'),
        ('1170420473', 'سيف عبدالكريم بريك العصيمي', 'الصف الأول المتوسط', 'فصل 2', '966504277904'),
        ('1168942108', 'صالح حسن فتحي سندى', 'الصف الأول المتوسط', 'فصل 2', '966557553922'),
        ('1173182138', 'عبدالرحمن ابراهيم عبدالله الحضيف', 'الصف الأول المتوسط', 'فصل 2', '966558822674'),
        ('1195559479', 'عبدالعزيز عبدالله عبدالعزيز العمار', 'الصف الأول المتوسط', 'فصل 1', '966555838394'),
        ('1153310501', 'عبدالله بن سليمان بن عبدالله الراجحي', 'الصف الأول المتوسط', 'فصل 1', '0551418881'),
        ('1170836520', 'عبدالله سعد بن محمد العيشان', 'الصف الأول المتوسط', 'فصل 1', '966504217660'),
        ('1172448548', 'عبدالله صالح حمد الصفيان', 'الصف الأول المتوسط', 'فصل 2', '966558889978'),
        ('1171448515', 'علي احمد علي كريري', 'الصف الأول المتوسط', 'فصل 1', '966558885481'),
        ('1170853053', 'علي سعد علي القحطاني', 'الصف الأول المتوسط', 'فصل 1', '966505466546'),
        ('1172018036', 'عمر عبدالله سعد الجبرين', 'الصف الأول المتوسط', 'فصل 1', '966555249420'),
        ('1170000945', 'فهد ابن احمد بن فهد العثمان', 'الصف الأول المتوسط', 'فصل 2', '966504484898'),
        ('1167092616', 'فهد عويض ثعيل المطيري', 'الصف الأول المتوسط', 'فصل 2', '966508271056'),
        ('1170413171', 'فهد نايف فهد الحسينان', 'الصف الأول المتوسط', 'فصل 2', '966504140616'),
        ('1170294118', 'فيصل موينع عبدالله بن موينع', 'الصف الأول المتوسط', 'فصل 2', '966541600918'),
        ('1171524604', 'فيصل ناصر سيف العريفي', 'الصف الأول المتوسط', 'فصل 2', '966505474606'),
        ('2552851368', 'مازن اسلام احمد ابراهيم موسى', 'الصف الأول المتوسط', 'فصل 1', '966550490495'),
        ('013609321', 'محمد أحمد علي عقيل', 'الصف الأول المتوسط', 'فصل 1', '966501276888'),
        ('2502333707', 'محمد اسلام محمد دراز', 'الصف الأول المتوسط', 'فصل 1', '966556124553'),
        ('2394606749', 'محمد اشرف مسعود ابوخاطر', 'الصف الأول المتوسط', 'فصل 1', '966501276888'),
        ('1170042046', 'محمد بن فيصل بن مصلح الشمراني', 'الصف الأول المتوسط', 'فصل 1', '966555832145'),
        ('1169174164', 'محمد نايف فراج الدعجاني', 'الصف الأول المتوسط', 'فصل 1', '966554444782'),
        ('1170374993', 'مشاري عثمان سعد ناصر السعد', 'الصف الأول المتوسط', 'فصل 2', '966500330693'),
        ('2380890976', 'وائل - - بولعيش', 'الصف الأول المتوسط', 'فصل 1', '966591534495'),
        ('1170884165', 'يزن محمد علي اليحيى', 'الصف الأول المتوسط', 'فصل 2', '966557072133'),
        ('1170582165_2', 'يوسف محمد عبدالله الدوسري', 'الصف الأول المتوسط', 'فصل 2', '966556666176'),

        # 2nd Intermediate
        ('1166753291', 'ابراهيم بن مبارك بن راشد بن عبدالرحمن السبعان آل موينع', 'الصف الثاني المتوسط', 'فصل 2', '966555212896'),
        ('1163613795', 'ابراهيم ياسر ابراهيم الحلوى', 'الصف الثاني المتوسط', 'فصل 1', '966502220990'),
        ('1163760935', 'احمد سامي بن احمد العمران', 'الصف الثاني المتوسط', 'فصل 1', '966551501503'),
        ('1153756612', 'الوليد عبدالله بن ابراهيم المبدل', 'الصف الثاني المتوسط', 'فصل 1', '966505241627'),
        ('1166911709', 'ثامر عمر ابراهيم عثمان', 'الصف الثاني المتوسط', 'فصل 3', '966538384444'),
        ('008464815', 'جهاد فارس عبدالقادر حتاوي', 'الصف الثاني المتوسط', 'فصل 3', '966562674178'),
        ('1167148251', 'حامد بن محمد بن حامد شباط', 'الصف الثاني المتوسط', 'فصل 2', '966595001616'),
        ('1164599977', 'حسام حسن محمد الشهري', 'الصف الثاني المتوسط', 'فصل 2', '966557775278'),
        ('1169004353_2', 'خالد تركي عايض القحطاني', 'الصف الثاني المتوسط', 'فصل 2', '966536201378'),
        ('1164120600', 'خالد داود بن عابد الحارثي', 'الصف الثاني المتوسط', 'فصل 2', '966501076244'),
        ('1164830562', 'خالد محمد عبدالكريم الخفاجي', 'الصف الثاني المتوسط', 'فصل 3', '966533074601'),
        ('1164269209', 'ذياب بن محمد بن ذياب بن محمد ال مريع القحطاني', 'الصف الثاني المتوسط', 'فصل 1', '966561169999'),
        ('1163187972', 'راكان سالم بن محمد بن مسفر القحطاني', 'الصف الثاني المتوسط', 'فصل 1', '966556609291'),
        ('1165839455', 'سطام عبدالعزيز عبدالله العريفي', 'الصف الثاني المتوسط', 'فصل 2', '966599791658'),
        ('1188914319', 'سعد ابن مسفر بن سعد القحطاني', 'الصف الثاني المتوسط', 'فصل 3', '966508057005'),
        ('1165099498', 'سعود بن عبدالله بن سعود السحامي', 'الصف الثاني المتوسط', 'فصل 3', '966500650867'),
        ('1171617069', 'سعود خالد عبدالله الحمد', 'الصف الثاني المتوسط', 'فصل 2', '966555242944'),
        ('1163778960', 'سعود سلطان بن هليل العتيبي', 'الصف الثاني المتوسط', 'فصل 2', '966554820082'),
        ('1163458878', 'سعود مشعل بن ابراهيم الشثري', 'الصف الثاني المتوسط', 'فصل 2', '966598887996'),
        ('1167770468', 'سعود ناصر سيف العريفي', 'الصف الثاني المتوسط', 'فصل 3', '966505474606'),
        ('2344500760', 'سعید محمد - باوزير', 'الصف الثاني المتوسط', 'فصل 3', '966553435135'),
        ('1167623758', 'سلطان عبدالله حسن القحطاني', 'الصف الثاني المتوسط', 'فصل 1', '966563484825'),
        ('1164983874', 'طلال بن فهد بن عطيه بالحكم الزهراني', 'الصف الثاني المتوسط', 'فصل 3', '966567837159'),
        ('1166582989', 'طلال محمد منير المهدرس', 'الصف الثاني المتوسط', 'فصل 2', '966531167666'),
        ('2362260263', 'عبدالرحمن احمد جاسم الحمدي', 'الصف الثاني المتوسط', 'فصل 3', '966503432054'),
        ('1164769430', 'عبدالرحمن حمد بن محمد العريفي', 'الصف الثاني المتوسط', 'فصل 1', '966555556856'),
        ('1167893740', 'عبدالرحمن ربيع جابر خبراني', 'الصف الثاني المتوسط', 'فصل 1', '966535924655'),
        ('1159740032', 'عبدالعزيز سعود بن فهد العتيبي', 'الصف الثاني المتوسط', 'فصل 1', '966544155592'),
        ('1167153434', 'عبدالعزيز ماجد راشد الزير', 'الصف الثاني المتوسط', 'فصل 3', '966500933390'),
        ('1164512566', 'عبدالعزيز وليد ناصر بن سعران', 'الصف الثاني المتوسط', 'فصل 3', '966556660555'),
        ('1165143783', 'عبدالكريم مساعد عبدالعزيز الهزاع', 'الصف الثاني المتوسط', 'فصل 2', '966503210252'),
        ('1164277830', 'عبداللطيف ابراهيم محمد الطمره', 'الصف الثاني المتوسط', 'فصل 1', '966505404365'),
        ('1167267341', 'عبدالله بن بندر بن فهد المسيحل', 'الصف الثاني المتوسط', 'فصل 3', '966500155334'),
        ('1165495258', 'عبدالله سامي سعد الحوشاني', 'الصف الثاني المتوسط', 'فصل 2', '966555219086'),
        ('1164747436', 'عبدالمجيد بن محمد بن مسعود آل عايض القحطاني', 'الصف الثاني المتوسط', 'فصل 3', '966555275591'),
        ('2358022958', 'عز الدين احمد محمد سعد', 'الصف الثاني المتوسط', 'فصل 3', '966561317507'),
        ('1167515020', 'عزام خالد شلهوب بن شلهوب', 'الصف الثاني المتوسط', 'فصل 3', '966506404016'),
        ('1164747014', 'عزام فهد احمد صلوي', 'الصف الثاني المتوسط', 'فصل 3', '966555796951'),
        ('013609088', 'علي أحمد علي عقيل', 'الصف الثاني المتوسط', 'فصل 2', '966546000184'),
        ('1164825802', 'عمر بن سعد بن هلال الشبانات', 'الصف الثاني المتوسط', 'فصل 2', '966505213725'),
        ('4533080448', 'عمر وليد ياسين درويش علي', 'الصف الثاني المتوسط', 'فصل 3', '966557790508'),
        ('1163397811', 'فارس ابن محمد بن سالم بن نويشي الوهبي الحربي', 'الصف الثاني المتوسط', 'فصل 3', '966583228278'),
        ('1163537838', 'فارس مشعل عبدالله بن موينع', 'الصف الثاني المتوسط', 'فصل 2', '966555200719'),
        ('1162761306', 'فهد عيسى محمد العيسى', 'الصف الثاني المتوسط', 'فصل 1', '966554499908'),
        ('1160901128', 'فيصل بن عبدالله بن سعود بن عبدالعزيز الجميعة', 'الصف الثاني المتوسط', 'فصل 1', '966554949948'),
        ('1164997858', 'مازن خالد دخيل المطيري', 'الصف الثاني المتوسط', 'فصل 2', '966501110052'),
        ('2348937422', 'مازن رفعت حاج النيل', 'الصف الثاني المتوسط', 'فصل 2', '966501331089'),
        ('1162168627', 'مبارك صالح مبارك هليل', 'الصف الثاني المتوسط', 'فصل 1', '966553663819'),
        ('1163212978', 'محمد بن عبدالله بن حمد بن ناصر بن عمران', 'الصف الثاني المتوسط', 'فصل 1', '966544779170'),
        ('1172720045', 'محمد بن علي محسن العثيميني', 'الصف الثاني المتوسط', 'فصل 3', '966506256254'),
        ('1161858301', 'محمد عبدالمحسن ناصر الحزام', 'الصف الثاني المتوسط', 'فصل 1', '966505264075'),
        ('1175902442', 'محمد فايز عبدالرحمن بن يوسف', 'الصف الثاني المتوسط', 'فصل 1', '966505482728'),
        ('1165686179', 'مشاري سلطان سالم الشمراني', 'الصف الثاني المتوسط', 'فصل 1', '966553908888'),
        ('1166040053', 'معاذ عبدالله سعود العريفي', 'الصف الثاني المتوسط', 'فصل 1', '966505473192'),
        ('1167081981', 'ناصر حسين محمد ال جبران', 'الصف الثاني المتوسط', 'فصل 1', '966550004952'),
        ('1166803245', 'نايف بن بندر بن خلفان العلوي', 'الصف الثاني المتوسط', 'فصل 2', '966532225560'),
        ('1165668417', 'نواف عبدالعزيز عبدالله المرزوق', 'الصف الثاني المتوسط', 'فصل 2', '966501100076'),
        ('1164387977', 'هادي سلطان هادي القحطاني', 'الصف الثاني المتوسط', 'فصل 2', '966505936192'),
        ('1171868639', 'وائل بن عبدالله بن عامر علي ال عبد الغامدي', 'الصف الثاني المتوسط', 'فصل 3', '966548888663'),
        ('1165002153', 'يزيد بن حسين بن متعب بن محمد كعكم', 'الصف الثاني المتوسط', 'فصل 2', '966554084040'),
        ('1166629798', 'يزيد بن حمد بن مترك بن محمد ال مسعود القحطاني', 'الصف الثاني المتوسط', 'فصل 3', '966505203795'),
        ('1163191222', 'يزيد بن طارق بن علي الحديثي', 'الصف الثاني المتوسط', 'فصل 1', '966550117805'),
        ('1167371093', 'يوسف عايد عواد البلوي', 'الصف الثاني المتوسط', 'فصل 3', '966531066289'),

        # 3rd Intermediate
        ('1158966166', 'أاصيل ناصر بن محمد مذكور', 'الصف الثالث المتوسط', 'فصل 1', '966552149044'),
        ('1156933093', 'تركي عبدالعزيز عبدالله المرزوق', 'الصف الثالث المتوسط', 'فصل 2', '966501100076'),
        ('1160223317', 'تركي عثمان عبدالعزيز العثمان', 'الصف الثالث المتوسط', 'فصل 2', '966505226153'),
        ('1163525544', 'ثامر وليد بن عبدالعزيز الطليحي', 'الصف الثالث المتوسط', 'فصل 3', '966504437710'),
        ('1160712996', 'خالد بن عبدالرؤوف بن عبدالرحمن بن عبدالله الشنيبر', 'الصف الثالث المتوسط', 'فصل 3', '966504173163'),
        ('1162560054', 'خالد عبدالله خالد الخالدي', 'الصف الثالث المتوسط', 'فصل 3', '966558890881'),
        ('1174188647', 'خالد محمد بن عبدالله ال درعان', 'الصف الثالث المتوسط', 'فصل 3', '966505556029'),
        ('1162308223', 'خالد محمد مسدف معافا', 'الصف الثالث المتوسط', 'فصل 1', '966552680201'),
        ('1159683497', 'راشد احمد فهد ال سعيد', 'الصف الثالث المتوسط', 'فصل 2', '966555992829'),
        ('1159155223', 'راشد سعيد راشد عبدالسلام', 'الصف الثالث المتوسط', 'فصل 1', '966533177877'),
        ('1174226389', 'راشد صالح بن عبدالعزيز الجلوان', 'الصف الثالث المتوسط', 'فصل 3', '966551112126'),
        ('2310646332', 'راكان ابراهيم محمد ديوان', 'الصف الثالث المتوسط', 'فصل 2', '966500030732'),
        ('1161109093', 'راكان بن عبدالله بن سالم اليافعي', 'الصف الثالث المتوسط', 'فصل 1', '966504234219'),
        ('1167756897', 'رواد محمد ابراهيم الخليل', 'الصف الثالث المتوسط', 'فصل 3', '966502555411'),
        ('1161397599', 'ريان ناصر عبدالرحمن المرشود', 'الصف الثالث المتوسط', 'فصل 2', '966550666662'),
        ('1160805899', 'زياد احمد بن علي اللحيد', 'الصف الثالث المتوسط', 'فصل 1', '966504432362'),
        ('1160267124', 'سطام محمد سعود الدوسري', 'الصف الثالث المتوسط', 'فصل 1', '966555260669'),
        ('1163270869', 'سلطان احمد صالح الفتوخ', 'الصف الثالث المتوسط', 'فصل 1', '966555242266'),
        ('1159394046', 'صالح بن محمد بن صالح الميموني المطيري', 'الصف الثالث المتوسط', 'فصل 3', '966555097811'),
        ('1163112129', 'صالح بن ممدوح بن صالح بن خالد الجويعي', 'الصف الثالث المتوسط', 'فصل 2', '966549887719'),
        ('1161085236', 'ضاري صالح مهنا العازمي', 'الصف الثالث المتوسط', 'فصل 3', '966531111140'),
        ('2508581135', 'عبد الرحمن محمد صلاح بدر الدين', 'الصف الثالث المتوسط', 'فصل 2', '966507652707'),
        ('1158551372', 'عبدالرحمن بدر عبدالرحمن الطريقي', 'الصف الثالث المتوسط', 'فصل 3', '966507004114'),
        ('1195815558', 'عبدالرحمن خالد محمد سعيد', 'الصف الثالث المتوسط', 'فصل 3', '966504411393'),
        ('1162188872', 'عبدالعزيز تركي عبدالعزيز اللهيم', 'الصف الثالث المتوسط', 'فصل 2', '966505256806'),
        ('1160585624', 'عبدالعزيز عبدالله شراز المالكي', 'الصف الثالث المتوسط', 'فصل 1', '966556999627'),
        ('1160050678', 'عبدالعزيز عبدالله عايض الأسمري', 'الصف الثالث المتوسط', 'فصل 1', '966555992269'),
        ('1161340763', 'عبدالعزيز عبدالمحسن فهد بن بديع', 'الصف الثالث المتوسط', 'فصل 2', '966554457163'),
        ('1158561843', 'عبدالله تركي عبدالله الأحمد', 'الصف الثالث المتوسط', 'فصل 3', '966542800700'),
        ('1159977451', 'عبدالله عبدالرحمن عبدالله النجراني', 'الصف الثالث المتوسط', 'فصل 3', '966546416395'),
        ('1161021314', 'عبدالله عبيد عبدالله العتيبي', 'الصف الثالث المتوسط', 'فصل 1', '966597882020'),
        ('1160857700', 'عبدالله فهد جلويا سالم الشرعي', 'الصف الثالث المتوسط', 'فصل 1', '966555457732'),
        ('1171845140', 'عبدالله متعب بن عبدالرحمن الجبرين', 'الصف الثالث المتوسط', 'فصل 2', '966559898559'),
        ('1159200318', 'عبدالمحسن طارق بن عبدالرحمن العروان', 'الصف الثالث المتوسط', 'فصل 2', '966506291294'),
        ('1162387458', 'علي بن خالد بن علي العجيري', 'الصف الثالث المتوسط', 'فصل 3', '966505199500'),
        ('1158128270', 'علي عبدالله علي ال حمود', 'الصف الثالث المتوسط', 'فصل 3', '966545555161'),
        ('2502333723', 'عماد الدين اسلام محمد دراز', 'الصف الثالث المتوسط', 'فصل 1', '966556124553'),
        ('1162454266', 'عمر فهد محمد السقامي', 'الصف الثالث المتوسط', 'فصل 1', '966564234552'),
        ('1161333677', 'فارس وليد بن عبدالله الحوطي', 'الصف الثالث المتوسط', 'فصل 2', '966552805550'),
        ('1158198604', 'فهد بن خالد بن فهد بن عبدالعزيز الزيد', 'الصف الثالث المتوسط', 'فصل 3', '966555198633'),
        ('1161418593', 'فهد عبدالرحمن فهد العتيبي', 'الصف الثالث المتوسط', 'فصل 1', '966552270402'),
        ('1163074592', 'فيصل بن عبدالمحسن بن عايض العصيمي العتيبي', 'الصف الثالث المتوسط', 'فصل 1', '966505552320'),
        ('1159551264', 'فيصل عبدالرحمن عزيز القحطاني', 'الصف الثالث المتوسط', 'فصل 3', '966556444082'),
        ('1165152107', 'فيصل محمد صالح الفتوخ', 'الصف الثالث المتوسط', 'فصل 1', '966556488802'),
        ('1162325722', 'ماجد فهد عبدالعزيز الكثيري', 'الصف الثالث المتوسط', 'فصل 3', '966557609015'),
        ('1171918236', 'مازن خالد عبدربه الزهراني', 'الصف الثالث المتوسط', 'فصل 3', '966540707365'),
        ('1186515613', 'متعب مطر جمعان الدوسري', 'الصف الثالث المتوسط', 'فصل 3', '966530545913'),
        ('1162461857', 'محمد خالد محمد بن مشرف', 'الصف الثالث المتوسط', 'فصل 2', '966551777559'),
        ('1161288897', 'محمد سعد بن محمد العيشان', 'الصف الثالث المتوسط', 'فصل 2', '966504217660'),
        ('1158815876', 'محمد سلطان عبدالعزيز العبد', 'الصف الثالث المتوسط', 'فصل 1', '966503167770'),
        ('1156334813', 'محمد عبدالعزيز محمد الخالدي', 'الصف الثالث المتوسط', 'فصل 2', '966500091387'),
        ('1166075653', 'محمد مقعد ساير العتيبي', 'الصف الثالث المتوسط', 'فصل 1', '966536655992'),
        ('1160693949', 'مشاري ابراهيم عبداللطيف المغربي', 'الصف الثالث المتوسط', 'فصل 1', '966542744245'),
        ('1160803878', 'مشاري علي موسى عقيلي', 'الصف الثالث المتوسط', 'فصل 1', '966502259722'),
        ('1161661846', 'مهند عبدالله فهد الزكري', 'الصف الثالث المتوسط', 'فصل 1', '966558794720'),
        ('1162044851', 'مهند ماجد علي كعبي', 'الصف الثالث المتوسط', 'فصل 2', '966533313738'),
        ('1158021137', 'ناصر محمد عبدالله الزريعي', 'الصف الثالث المتوسط', 'فصل 2', '966505231121'),
        ('1161363443', 'نواف سعد بن علي القاسم', 'الصف الثالث المتوسط', 'فصل 2', '966504200199'),
        ('1159852746', 'نواف فهد بن ناصر القحطاني', 'الصف الثالث المتوسط', 'فصل 3', '966556557210'),
        ('1159404795', 'نواف وليد حمد الشعيلان', 'الصف الثالث المتوسط', 'فصل 1', '966555798074'),
        ('1162274086', 'ياسر تركي اسماعيل مسملي', 'الصف الثالث المتوسط', 'فصل 2', '966504261855'),
        ('1163027392', 'يوسف عبدالله عوض العتيبي', 'الصف الثالث المتوسط', 'فصل 3', '966506371377'),
        ('1168385894', 'يوسف نايف مقعد العتيبي', 'الصف الثالث المتوسط', 'فصل 1', '966505290037')
    ]
    c.executemany("INSERT OR IGNORE INTO students (id, name, grade, section, phone) VALUES (?, ?, ?, ?, ?)", default_students)

    # Force update phone for existing records where phone IS NULL or empty
    for st_item in default_students:
        sid, sname, sgrade, ssec, sphone = st_item
        if sphone:
            c.execute("""
                UPDATE students 
                SET phone = ? 
                WHERE (id = ? OR name = ?) AND (phone IS NULL OR phone = '' OR phone = 'None')
            """, (sphone, sid, sname))
            
            # Populate global fallback map
            if 'DEFAULT_STUDENT_PHONES_MAP' in globals():
                DEFAULT_STUDENT_PHONES_MAP[str(sid).strip()] = str(sphone).strip()
                DEFAULT_STUDENT_PHONES_MAP[str(sname).strip()] = str(sphone).strip()

    conn.commit()
    conn.close()

@st.cache_resource(show_spinner=False)
def _ensure_db_initialized():
    """Run the (unchanged) seeding init once per process, not on every rerun."""
    init_db()
    return True

_ensure_db_initialized()

@st.cache_data(ttl=300, show_spinner=False)
def fetch_teachers():
    conn = get_connection()
    df = pd.read_sql_query("SELECT name FROM teachers ORDER BY name", conn)
    conn.close()
    return df['name'].tolist()

def get_student_phone(student_id_or_name=None, student_name=None):
    """استدعاء رقم جوال ولي الأمر المعتمد تلقائياً من قاعدة البيانات باستعمال هوية الطالب أو اسمه مع نظام استعادة البيانات المضمونة"""
    sid = str(student_id_or_name).strip() if student_id_or_name else ""
    sname = str(student_name).strip() if student_name else ""

    if not sid and not sname:
        return ""
        
    phone = ""
    conn = get_connection()
    c = conn.cursor()

    # 1. Exact ID match
    if sid:
        c.execute("SELECT phone FROM students WHERE id = ? OR TRIM(id) = ?", (sid, sid))
        row = c.fetchone()
        if row and row[0] and str(row[0]).strip() and str(row[0]).strip() != "None":
            phone = str(row[0]).strip()
            
    # 2. Exact Name match
    if not phone and (sname or sid):
        target = sname if sname else sid
        c.execute("SELECT phone FROM students WHERE name = ? OR TRIM(name) = ?", (target, target))
        row = c.fetchone()
        if row and row[0] and str(row[0]).strip() and str(row[0]).strip() != "None":
            phone = str(row[0]).strip()
            
    # 3. Substring Name match
    if not phone and (sname or sid):
        target = sname if sname else sid
        c.execute("SELECT phone FROM students WHERE name LIKE ?", (f"%{target}%",))
        row = c.fetchone()
        if row and row[0] and str(row[0]).strip() and str(row[0]).strip() != "None":
            phone = str(row[0]).strip()
            
    # 4. Dictionary Fallback (100% Guarantee)
    if not phone:
        if sid in DEFAULT_STUDENT_PHONES_MAP:
            phone = DEFAULT_STUDENT_PHONES_MAP[sid]
        elif sname in DEFAULT_STUDENT_PHONES_MAP:
            phone = DEFAULT_STUDENT_PHONES_MAP[sname]
            
        if phone:
            c.execute("UPDATE students SET phone = ? WHERE id = ? OR name = ?", (phone, sid, sname))
            conn.commit()
            fetch_students.clear()
            
    conn.close()
    return phone

def update_student_phone(student_id_or_name, new_phone):
    """تحديث رقم جوال ولي الأمر في قاعدة البيانات للطلاب"""
    if not student_id_or_name or not new_phone:
        return False
    conn = get_connection()
    c = conn.cursor()
    val = str(student_id_or_name).strip()
    p_val = str(new_phone).strip()
    c.execute("UPDATE students SET phone = ? WHERE id = ? OR TRIM(id) = ? OR name = ? OR TRIM(name) = ?", (p_val, val, val, val, val))
    conn.commit()
    fetch_students.clear()
    conn.close()
    return True

def generate_whatsapp_link(phone_num, rep_id, student_name, grade, section, teacher_name, created_at, incident_degree, incident_type, description, action_taken, vice_notes):
    clean_phone = str(phone_num).strip().replace("+", "").replace(" ", "").replace("-", "")
    if clean_phone.startswith("05"):
        clean_phone = "966" + clean_phone[1:]
    elif not clean_phone.startswith("966") and len(clean_phone) == 9 and clean_phone.startswith("5"):
        clean_phone = "966" + clean_phone

    action_str = action_taken if action_taken else "قيد المعالجة"
    notes_str = vice_notes if vice_notes else "لا توجد ملاحظات إضافية"

    msg = f"""*تقرير مخالفة سلوكية - متوسطة الثغر النموذجية الأهلية* 🏫

--------------------------------------------------------------------------------

📌 *رقم التقرير:* #{rep_id}
👤 *اسم الطالب:* {student_name}
🏫 *الصف والفصل:* {grade} - {section}
👨‍🏫 *المعلم الراصد:* {teacher_name}
📅 *تاريخ الرصد:* {created_at}

⚠️ *درجة المخالفة:* {incident_degree}
📝 *نوع المخالفة:* {incident_type}
📄 *وصف المشكلة:* {description}

⚖️ *الإجراء المتخذ (الوكيل):* {action_str}
💬 *ملاحظات الوكيل:* {notes_str}

*إدارة متوسطة الثغر النموذجية الأهلية*"""
    encoded_msg = urllib.parse.quote(msg)
    if clean_phone and len(clean_phone) >= 9:
        return f"https://wa.me/{clean_phone}?text={encoded_msg}"
    else:
        return f"https://wa.me/?text={encoded_msg}"

@st.cache_data(ttl=300, show_spinner=False)
def fetch_students(grade=None, section=None):
    conn = get_connection()
    query = "SELECT id, name, grade, section, phone FROM students WHERE 1=1"
    params = []
    if grade:
        query += " AND grade = ?"
        params.append(grade)
    if section:
        query += " AND section = ?"
        params.append(section)
    query += " ORDER BY name"
    df = pd.read_sql_query(query, conn, params=params)

    conn.close()
    return df

##### Initialize Session State for Authentication
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'print_authenticated' not in st.session_state:
    st.session_state.print_authenticated = False

##### Violations & Procedures Data
# قواعد السلوك والمواظبة — المرحلة المتوسطة: خمس درجات، والحسم: 1، 2، 3، 10، 15
DEGREE_DEDUCTIONS = {
    "الدرجة الأولى (حسم درجة واحدة)": 1,
    "الدرجة الثانية (حسم درجتين)": 2,
    "الدرجة الثالثة (حسم ثلاث درجات)": 3,
    "الدرجة الرابعة (حسم عشر درجات)": 10,
    "الدرجة الخامسة (حسم خمس عشرة درجة)": 15,
}

VIOLATION_RULES = {
    "الدرجة الأولى (حسم درجة واحدة)": [
        "التأخر عن الحصة أو عن الطابور الصباحي دون عذر مقبول",
        "النوم داخل الفصل أو أثناء النشاط المدرسي",
        "إعاقة سير الحصة أو مقاطعة المعلم أثناء الشرح",
    ],
    "الدرجة الثانية (حسم درجتين)": [
        "التغيب عن بعض الحصص أو الهروب من الحصة",
        "الخروج من الفصل دون إذن المعلم",
        "إثارة الفوضى داخل الصف أو في ساحات المدرسة",
    ],
    "الدرجة الثالثة (حسم ثلاث درجات)": [
        "عدم الالتزام بالزي المدرسي أو المظهر العام",
        "المشاجرة أو الاعتداء الجسدي على زميل",
        "إساءة استخدام الكتب المدرسية أو إتلافها",
        "حيازة السجائر أو السجائر الإلكترونية داخل المدرسة",
    ],
    "الدرجة الرابعة (حسم عشر درجات)": [
        "الهروب من المدرسة أو مغادرتها دون إذن أثناء اليوم الدراسي",
        "التدخين داخل المدرسة أو في محيطها",
        "سرقة ممتلكات المدرسة أو المعلمين أو الزملاء",
        "تصوير الطلاب أو منسوبي المدرسة دون إذن",
        "إلحاق إصابة متعمدة بأحد الطلاب أو منسوبي المدرسة",
    ],
    "الدرجة الخامسة (حسم خمس عشرة درجة)": [
        "التنمر على الطلاب بأي صورة",
        "الابتزاز أو التهديد لطالب أو أحد منسوبي المدرسة",
        "ارتكاب جريمة معلوماتية",
        "تزوير المستندات أو التوقيع عن ولي الأمر",
        "إحضار الأسلحة أو الأدوات الحادة والخطرة إلى المدرسة",
    ]
}

PROCEDURES_BY_DEGREE = {
    "الدرجة الأولى (حسم درجة واحدة)": [
        "التنبيه الشفهي الانفرادي من المعلم",
        "تعهد خطي على الطالب بعدم التكرار",
        "إشعار ولي الأمر بمخالفة الطالب",
        "حسم درجة واحدة من درجات السلوك مع تمكين الطالب من تعويضها"
    ],
    "الدرجة الثانية (حسم درجتين)": [
        "تعهد خطي على الطالب مع إشعار ولي الأمر خطياً",
        "استدعاء ولي الأمر وتوقيع تعهد بعدم التكرار",
        "حسم درجتين من درجات السلوك مع تمكين الطالب من تعويضهما"
    ],
    "الدرجة الثالثة (حسم ثلاث درجات)": [
        "استدعاء ولي الأمر وأخذ تعهد خطي عليه وعلى الطالب",
        "إحالة الطالب للموجه الطلابي لدراسة حالته",
        "حسم ثلاث درجات من درجات السلوك مع إشعار ولي الأمر"
    ],
    "الدرجة الرابعة (حسم عشر درجات)": [
        "استدعاء ولي الأمر فوراً وأخذ تعهد شديد اللهجة",
        "إحالة الطالب إلى لجنة التوجيه الطلابي بالمدرسة",
        "حسم عشر درجات من درجات السلوك مع إشعار ولي الأمر"
    ],
    "الدرجة الخامسة (حسم خمس عشرة درجة)": [
        "إشعار ولي الأمر فوراً واستدعاؤه",
        "رفع الموضوع لإدارة التعليم لاتخاذ الإجراء النظامي",
        "تحويل القضية للجهات المختصة إذا لزم الأمر",
        "حسم خمس عشرة درجة من درجات السلوك"
    ]
}

# توافق مع السجلات المحفوظة سابقاً بالتسميات القديمة (لا تُحذف ولا تُعدَّل البيانات)
_LEGACY_DEGREE_ALIASES = {
    "الدرجة الأولى (المخالفات البسيطة)": "الدرجة الأولى (حسم درجة واحدة)",
    "الدرجة الثانية (المخالفات متوسطة الشدة)": "الدرجة الثانية (حسم درجتين)",
    "الدرجة الثالثة (المخالفات الخطيرة)": "الدرجة الثالثة (حسم ثلاث درجات)",
    "الدرجة الرابعة (المخالفات شديدة الخطورة)": "الدرجة الرابعة (حسم عشر درجات)",
    "الدرجة الخامسة والسادسة (المخالفات بالغ الخطورة)": "الدرجة الخامسة (حسم خمس عشرة درجة)",
}
for _old, _new in _LEGACY_DEGREE_ALIASES.items():
    PROCEDURES_BY_DEGREE.setdefault(_old, PROCEDURES_BY_DEGREE[_new])

def render_bulk_notification_section():
    st.subheader("📢 إرسال إشعارات ورسائل جماعية لأولياء الأمور")
    st.info("💡 تتيح هذه الشاشة للوكيل أو المدير كتابة رسالة نصية جماعية وتحديد الفئة المستهدفة ثم إرسالها فوراً لأولياء الأمور عبر الواتساب.")

    col_f1, col_f2 = st.columns(2)
    with col_f1:
        target_grade = st.selectbox(
            "🎯 تحديد الصف الدراسي المستهدف:",
            ["جميع الصفوف", "الصف الأول المتوسط", "الصف الثاني المتوسط", "الصف الثالث المتوسط"],
            key="bulk_target_grade"
        )
    with col_f2:
        target_sec = st.selectbox(
            "🎯 تحديد الفصل (الشعبة) المستهدف:",
            ["جميع الفصول", "فصل 1", "فصل 2", "فصل 3"],
            key="bulk_target_sec"
        )
        
    filter_grade = None if target_grade == "جميع الصفوف" else target_grade
    filter_sec = None if target_sec == "جميع الفصول" else target_sec
    target_students_df = fetch_students(filter_grade, filter_sec)

    st.markdown("---")
    st.subheader("📝 كتابة نص الرسالة الجماعية:")

    default_msg_template = "نحيطكم علماً بضرورة متابعة مستوى الطالب والالتزام بالانضباط المدرسي والحضور في المواعيد المحددة. شاكرين حسن تعاونكم مع إدارة المدرسة."

    bulk_message = st.text_area(
        "اكتب الرسالة النصية المراد إرسالها لكافة أولياء الأمور المستهدفين:",
        value=default_msg_template,
        height=140,
        key="bulk_msg_area",
        placeholder="اكتب هنا نص الرسالة التي يرغب الوكيل أو المدير في إرسالها..."
    )

    st.caption("💡 يمكنك استخدام الكلمات المفتاحية الاختيارية ليتم استبدالها تلقائياً عند الإرسال: {اسم_الطالب} ، {الصف} ، {الفصل}")

    st.markdown("---")

    if not target_students_df.empty:
        st.success(f"📊 عدد أولياء الأمور المستهدفين بالفلاتر المختارة: ({len(target_students_df)}) ولي أمر")
        
        # Extract phone numbers list
        phones_list = [str(p).strip() for p in target_students_df['phone'].dropna().tolist() if str(p).strip()]
        formatted_phones = []
        for p in phones_list:
            cp = p.replace("+", "").replace(" ", "").replace("-", "")
            if cp.startswith("05"):
                cp = "966" + cp[1:]
            elif not cp.startswith("966") and len(cp) == 9 and cp.startswith("5"):
                cp = "966" + cp
            if cp:
                formatted_phones.append(cp)
                
        # Mass Send Action Buttons Section
        target_wa_items = []
        for idx, st_row in target_students_df.iterrows():
            p_num = st_row['phone'] if st_row['phone'] else ''
            st_name = st_row['name']
            st_gr = st_row['grade']
            st_sec = st_row['section']
            
            clean_p = str(p_num).strip().replace("+", "").replace(" ", "").replace("-", "")
            if clean_p.startswith("05"):
                clean_p = "966" + clean_p[1:]
            elif not clean_p.startswith("966") and len(clean_p) == 9 and clean_p.startswith("5"):
                clean_p = "966" + clean_p
                
            customized_msg = bulk_message.replace("{اسم_الطالب}", st_name).replace("{الصف}", st_gr).replace("{الفصل}", st_sec)
            encoded_bulk = urllib.parse.quote(customized_msg)
            
            if clean_p and len(clean_p) >= 9:
                target_wa_items.append({"name": st_name, "phone": clean_p, "url": f"https://wa.me/{clean_p}?text={encoded_bulk}"})

        encoded_general_msg = urllib.parse.quote(bulk_message.replace("{اسم_الطالب}", "الطالب").replace("{الصف}", target_grade).replace("{الفصل}", target_sec))
        wa_general_broadcast_url = f"https://wa.me/?text={encoded_general_msg}"
        
        col_btn_m1, col_btn_m2 = st.columns([1, 1])
        with col_btn_m1:
            st.link_button("📲 📢 إرسال لمجموعة بث عامة (WhatsApp Broadcast)", wa_general_broadcast_url, use_container_width=True)
            
        with col_btn_m2:
            import json
            js_json = json.dumps(target_wa_items, ensure_ascii=False)
            js_script = f"""
            <div style="direction: rtl; text-align: center;">
                <button onclick="launchBatchWhatsApp()" style="
                    background: linear-gradient(135deg, #25D366 0%, #128C7E 100%);
                    color: white;
                    padding: 12px 24px;
                    font-size: 16px;
                    font-weight: bold;
                    border: none;
                    border-radius: 8px;
                    cursor: pointer;
                    width: 100%;
                    box-shadow: 0 4px 10px rgba(37,211,102,0.3);
                    transition: 0.3s;">
                    🚀 📲 إرسال الإشعار الجماعي لكافة أولياء الأمور دفعة واحدة (فتح تلقائي)
                </button>
            </div>
            <script>
            function launchBatchWhatsApp() {{
                const items = {js_json};
                if (!items || items.length === 0) {{
                    alert("لا توجد أرقام هواتف متاحة للإرسال.");
                    return;
                }}
                alert("سيتم فتح المحادثات لجميع أولياء الأمور المشمولين (عدد " + items.length + " ولي أمر) بالتتابع.");
                let delay = 0;
                items.forEach((item) => {{
                    setTimeout(() => {{
                        window.open(item.url, '_blank');
                    }}, delay);
                    delay += 500;
                }});
            }}
            </script>
            """
            components.html(js_script, height=65)

        phones_comma_str = ", ".join(formatted_phones)
        phones_line_str = "\n".join(formatted_phones)
        
        with st.expander("📋 الأرقام المجمعة لأولياء الأمور (للنسخ السريع واستخدامها في مجموعات البث)"):
            st.text_area("أرقام الجوالات مفصولة بفاصلة:", value=phones_comma_str, height=90, key="txt_comma_phones")
            st.text_area("أرقام الجوالات سطر بسطر:", value=phones_line_str, height=120, key="txt_line_phones")
            
        st.markdown("---")
        st.markdown("#### 🚀 قائمة المستهدفين والتوجيه المباشر للواتساب:")
        
        for idx, st_row in target_students_df.iterrows():
            p_num = st_row['phone'] if st_row['phone'] else ''
            st_name = st_row['name']
            st_gr = st_row['grade']
            st_sec = st_row['section']
            
            clean_p = str(p_num).strip().replace("+", "").replace(" ", "").replace("-", "")
            if clean_p.startswith("05"):
                clean_p = "966" + clean_p[1:]
            elif not clean_p.startswith("966") and len(clean_p) == 9 and clean_p.startswith("5"):
                clean_p = "966" + clean_p
                
            customized_msg = bulk_message.replace("{اسم_الطالب}", st_name).replace("{الصف}", st_gr).replace("{الفصل}", st_sec)
            encoded_bulk = urllib.parse.quote(customized_msg)
            
            if clean_p and len(clean_p) >= 9:
                single_wa_url = f"https://wa.me/{clean_p}?text={encoded_bulk}"
            else:
                single_wa_url = f"https://wa.me/?text={encoded_bulk}"
                
            col_s1, col_s2, col_s3 = st.columns([2, 1, 1])
            with col_s1:
                st.write(f"👤 **{st_name}** ({st_gr} - {st_sec})")
            with col_s2:
                st.write(f"📞 `{p_num}`")
            with col_s3:
                st.link_button("📲 إرسال عبر الواتساب", single_wa_url, use_container_width=True)
    else:
        st.warning("⚠️ لا يوجد طلاب مطابقون للتصفية المختارة.")


##### ==========================================
##### 3. Top Navigation & Login Handling (sidebar removed)
##### ==========================================
PAGES = ['👨\u200d🏫 شاشة المعلم (رصد مخالفة)', '👨\u200d💼 شاشة وكيل شؤون الطلاب', '📢 إرسال إشعارات جماعية', '🔍 البحث الشامل عن طالب', '⚙️ إدارة بيانات الطلاب', '🖨️ طباعة وتصدير التقرير']
_PAGE_SHORT_LABELS = {'👨\u200d🏫 شاشة المعلم (رصد مخالفة)': '👨\u200d🏫 شاشة المعلم', '👨\u200d💼 شاشة وكيل شؤون الطلاب': '👨\u200d💼 وكيل شؤون الطلاب', '📢 إرسال إشعارات جماعية': '📢 إشعارات جماعية', '🔍 البحث الشامل عن طالب': '🔍 البحث عن طالب', '⚙️ إدارة بيانات الطلاب': '⚙️ إدارة الطلاب', '🖨️ طباعة وتصدير التقرير': '🖨️ طباعة التقرير'}

with st.container(border=True):
    st.markdown('<div class="top-nav-title">📌 القائمة الرئيسية</div>', unsafe_allow_html=True)
    if hasattr(st, "segmented_control"):
        page = st.segmented_control(
            "اختر الشاشة المطلوب الانتقال إليها:",
            PAGES,
            default=PAGES[0],
            format_func=lambda p: _PAGE_SHORT_LABELS.get(p, p),
            key="top_page_nav",
            label_visibility="collapsed",
        )
    else:  # older Streamlit fallback: same choices, horizontal pills
        page = st.radio(
            "اختر الشاشة المطلوب الانتقال إليها:",
            PAGES,
            horizontal=True,
            format_func=lambda p: _PAGE_SHORT_LABELS.get(p, p),
            key="top_page_nav",
            label_visibility="collapsed",
        )
    if not page:  # segmented control can be deselected; stay on the last screen
        page = st.session_state.get("_last_page", PAGES[0])
    st.session_state["_last_page"] = page

PROTECTED_PAGES = ['👨\u200d💼 شاشة وكيل شؤون الطلاب', '📢 إرسال إشعارات جماعية', '🔍 البحث الشامل عن طالب', '⚙️ إدارة بيانات الطلاب', '🖨️ طباعة وتصدير التقرير']

##### Top Authentication Bar for All Protected Pages (was: sidebar login/logout)
if page in PROTECTED_PAGES:
    with st.container(border=True):
        if not st.session_state.authenticated:
            st.markdown('<div class="top-auth-title">🔒 تسجيل الدخول</div>', unsafe_allow_html=True)
            _col_pwd, _col_btn = st.columns([3, 1])
            with _col_pwd:
                password_input = st.text_input("أدخل كلمة المرور:", type="password", key="pwd_input_side")
            with _col_btn:
                _login_clicked = st.button("تسجيل الدخول", key="btn_login_side", use_container_width=True)
            if _login_clicked:
                if password_input == "9009":
                    st.session_state.authenticated = True
                    st.success("تم تسجيل الدخول بنجاح!")
                    st.rerun()
                else:
                    st.error("❌ كلمة المرور غير صحيحة!")
        else:
            _col_state, _col_out = st.columns([3, 1])
            with _col_state:
                st.markdown('<div class="top-auth-title">✅ تم تسجيل الدخول</div>', unsafe_allow_html=True)
            with _col_out:
                if st.button("🔒 تسجيل الخروج", key="logout_btn", use_container_width=True):
                    st.session_state.authenticated = False
                    st.rerun()

##### ==========================================
##### GLOBAL PROTECTED PAGES LOGIN ENFORCEMENT
##### ==========================================
if page in PROTECTED_PAGES and not st.session_state.authenticated:
    st.error("🔒 هذه الشاشة محمية بكلمة مرور. يرجى إدخال كلمة المرور الصحيحة لتسجيل الدخول.")
    with st.form("global_main_login_form"):
        pwd_main = st.text_input("أدخل كلمة المرور:", type="password", key="main_pwd_input_global")
        btn_login_main = st.form_submit_button("🔓 تسجيل الدخول للشاشة")
        if btn_login_main:
            if pwd_main == "987000":
                st.session_state.authenticated = True
                st.success("تم تسجيل الدخول بنجاح!")
                st.rerun()
            else:
                st.error("❌ كلمة المرور غير صحيحة!")

##### ==========================================
##### PAGE 1: Teacher Screen
##### ==========================================
elif page == "👨‍🏫 شاشة المعلم (رصد مخالفة)":
    st.subheader("📋 شاشة المعلم - رصد المخالفة السلوكية")
    st.info("💡 اختر الصف والفصل لتحديث قائمة الطلاب المنسدلة تلقائياً.")

    teachers_list = fetch_teachers()
    col1, col2 = st.columns(2)

    with col1:
        selected_teacher = st.selectbox("1️⃣ اختر اسم المعلم الراصد:", teachers_list, key="t_select")
        selected_grade = st.selectbox("2️⃣ اختر الصف الدراسي:", ["الصف الأول المتوسط", "الصف الثاني المتوسط", "الصف الثالث المتوسط"], key="g_select")
        selected_section = st.selectbox("3️⃣ اختر الفصل (الشعبة):", ["فصل 1", "فصل 2", "فصل 3"], key="s_select")
        selected_period = st.selectbox("4️⃣ اختر الحصة الدراسية:", [f"الحصة {i}" for i in range(1, 8)], key="p_select")

    with col2:
        students_df = fetch_students(selected_grade, selected_section)
        student_options = [f"{row['name']} ({row['id']})" for _, row in students_df.iterrows()]
        
        st.markdown("---")
        if student_options:
            st.success(f"👥 تم تحميل ({len(student_options)}) طالباً مسجلاً في ({selected_grade} - {selected_section})")
            selected_student_str = st.selectbox("5️⃣ 👤 اختر اسم الطالب المخالف من القائمة المنسدلة:", student_options, key="st_select")
        else:
            st.warning(f"⚠️ لا يوجد طلاب مسجلون في ({selected_grade} - {selected_section}). يرجى اختيار شعبة أخرى.")
            selected_student_str = None
            
        selected_degree = st.selectbox("6️⃣ اختر درجة المشكلة السلوكية:", list(VIOLATION_RULES.keys()), key="deg_select")
        selected_violation = st.selectbox("7️⃣ اختر المشكلة السلوكية:", VIOLATION_RULES[selected_degree], key="vio_select")

    st.markdown("---")
    description = st.text_area("8️⃣ وصف المشكلة التفصيلي (تدوين واقعة المخالفة):", placeholder="يكتب المعلم هنا وصفاً دقيقاً ومفصلاً لما حدث أثناء الحصة...", key="desc_input")

    if st.button("📤 إرسال البلاغ لوكيل شؤون الطلاب", key="submit_incident_btn"):
        if not selected_student_str:
            st.error("❌ يرجى اختيار الطالب من القائمة المنسدلة قبل إرسال البلاغ.")
        elif not description.strip():
            st.error("❌ يرجى تدوين وصف المشكلة السلوكية.")
        else:
            student_name = selected_student_str.split(" (")[0]
            student_id = selected_student_str.split("(")[1].replace(")", "")
            
            conn = get_connection()
            c = conn.cursor()
            c.execute('''
            INSERT INTO incidents 
            (teacher_name, student_id, student_name, grade, section, period, incident_degree, incident_type, description, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (selected_teacher, student_id, student_name, selected_grade, selected_section, selected_period, selected_degree, selected_violation, description.strip(), 'معلقة (بانتظار الإجراء)'))
            conn.commit()
            conn.close()
            st.success("✅ تم إرسال البلاغ بنجاح وتوثيقه في قاعدة البيانات لوكيل شؤون الطلاب!")

##### ==========================================
##### PAGE 2: Vice Principal Screen (PROFESSIONAL RTL CARD FORMAT)
##### ==========================================
elif page == "👨‍💼 شاشة وكيل شؤون الطلاب":
    st.subheader("👨‍💼 شاشة وكيل شؤون الطلاب - معالجة البلاغات واتخاذ الإجراءات")

    _ensure_db_initialized()
    conn = get_connection()
    incidents_df = pd.read_sql_query("SELECT * FROM incidents ORDER BY id DESC", conn)
    conn.close()

    if incidents_df.empty:
        st.info("لا توجد مخالفات سلوكية مرصودة حالياً في قاعدة البيانات.")
    else:
        pending_df = incidents_df[incidents_df['status'] == 'معلقة (بانتظار الإجراء)']
        processed_df = incidents_df[incidents_df['status'] != 'معلقة (بانتظار الإجراء)']
        
        tab1, tab2, tab3 = st.tabs([
            f"📥 البلاغات الواردة الجديدة ({len(pending_df)})", 
            f"✅ البلاغات المعالجة والمكتملة ({len(processed_df)})", 
            "📢 إرسال إشعارات جماعية"
        ])
        
        with tab1:
            if pending_df.empty:
                st.success("✨ لا توجد بلاغات معلقة جديدة حالياً.")
            else:
                for _, row in pending_df.iterrows():
                    deg_str = str(row['incident_degree'])
                    badge_class = "badge-deg-1"
                    if "الثانية" in deg_str: badge_class = "badge-deg-2"
                    elif "الثالثة" in deg_str: badge_class = "badge-deg-3"
                    elif "الرابعة" in deg_str: badge_class = "badge-deg-4"
                    elif "الخامسة" in deg_str or "السادسة" in deg_str: badge_class = "badge-deg-5"

                    expander_title = f"🚨 بلاغ رقم #{row['id']} - الطالب: {row['student_name']} ({row['grade']} - {row['section']})"
                    with st.expander(expander_title, expanded=True):
                        # Professional HTML RTL Card Display
                        card_html = f"""
                        <div class="incident-box">
                            <div class="incident-title">
                                <span>🚨 بلاغ مخالفة سلوكية رقم #{row['id']}</span>
                                <span class="{badge_class}">{row['incident_degree']}</span>
                            </div>
                            <div class="info-grid">
                                <div class="info-item">
                                    <span class="info-label">👤 اسم الطالب الثلاثي/الرباعي:</span>
                                    <span class="info-value">{row['student_name']}</span>
                                </div>
                                <div class="info-item">
                                    <span class="info-label">🆔 رقم الهوية / الطالب:</span>
                                    <span class="info-value">{row['student_id']}</span>
                                </div>
                                <div class="info-item">
                                    <span class="info-label">🏫 الصف والشعبة:</span>
                                    <span class="info-value">{row['grade']} - {row['section']}</span>
                                </div>
                                <div class="info-item">
                                    <span class="info-label">👨‍🏫 المعلم الراصد:</span>
                                    <span class="info-value">{row['teacher_name']}</span>
                                </div>
                                <div class="info-item">
                                    <span class="info-label">⏱️ الحصة وتاريخ الرصد:</span>
                                    <span class="info-value">{row['period']} | {row['created_at']}</span>
                                </div>
                                <div class="info-item">
                                    <span class="info-label">⚠️ درجة ونوع المخالفة:</span>
                                    <span class="info-value">{row['incident_degree']} - {row['incident_type']}</span>
                                </div>
                            </div>
                            <div class="info-item" style="margin-top: 10px; background-color: #fffbeb; border-color: #fde68a;">
                                <span class="info-label" style="color: #92400e;">📄 وصف المعلم الراصد للمشكلة السلوكية:</span>
                                <span class="info-value" style="color: #78350f;">{row['description']}</span>
                            </div>
                        </div>
                        """
                        render_clean_html(card_html)
                        
                        st.subheader("⚖️ اتخاذ الإجراء النظامي بحسب قواعد السلوك والمواظبة:")
                        
                        deg = row['incident_degree']
                        procedures_list = PROCEDURES_BY_DEGREE.get(deg, ["تنبيه شفهي", "تعهد خطي", "إشعار ولي الأمر"])
                        
                        with st.form(f"process_form_{row['id']}"):
                            selected_proc = st.selectbox("اختر الإجراء المطلوب اتخاذه:", procedures_list, key=f"proc_{row['id']}")
                            vice_notes = st.text_area("تدوين ملاحظات وتوجيهات الوكيل:", placeholder="يكتب الوكيل هنا توجيهاته وملاحظاته...", key=f"notes_{row['id']}")
                            
                            btn_proc = st.form_submit_button("💾 حفظ وتأكيد الإجراء النظامي")
                            if btn_proc:
                                conn = get_connection()
                                c = conn.cursor()
                                c.execute('''
                                UPDATE incidents 
                                SET action_taken = ?, vice_notes = ?, status = 'تم اتخاذ الإجراء', updated_at = CURRENT_TIMESTAMP
                                WHERE id = ?
                                ''', (selected_proc, vice_notes, row['id']))
                                conn.commit()
                                conn.close()
                                st.success("✅ تم اعتماد الإجراء بنجاح وتحديث حالة التقرير!")
                                st.rerun()
                        
                        st.markdown("---")
                        st.markdown("#### 📱 التواصل مع ولي الأمر عبر الواتساب:")
                        
                        # Auto-fetch phone number from students database (checking both ID and Name)
                        st_phone_p = get_student_phone(row['student_id'], row['student_name'])
                        phone_key_p = f"wa_p_phone_{row['id']}"
                        
                        # Set default state if not present or empty
                        if phone_key_p not in st.session_state or not st.session_state[phone_key_p]:
                            st.session_state[phone_key_p] = st_phone_p
                            
                        p_phone = st.text_input(
                            "📲 رقم جوال ولي الأمر (تعبئة تلقائية معتمدة من قاعدة البيانات):", 
                            value=st_phone_p if st_phone_p else "", 
                            placeholder="مثال: 9665XXXXXXXX", 
                            key=phone_key_p
                        )
                        
                        actual_phone_p = p_phone.strip() if p_phone and p_phone.strip() else st_phone_p
                        
                        col_p_wa_btn, col_p_save_btn, col_p_del = st.columns([1.5, 1.5, 1])
                        with col_p_wa_btn:
                            p_wa_url = generate_whatsapp_link(
                                actual_phone_p, row['id'], row['student_name'], row['grade'], 
                                row['section'], row['teacher_name'], row['created_at'], 
                                row['incident_degree'], row['incident_type'], row['description'], 
                                row['action_taken'], row['vice_notes']
                            )
                            st.link_button(f"📲 إرسال بلاغ #{row['id']} عبر الواتساب", p_wa_url, use_container_width=True)
                        with col_p_save_btn:
                            if st.button("💾 تحديث وتثبيت الرقم بالقاعدة", key=f"save_p_phone_{row['id']}", use_container_width=True):
                                if update_student_phone(row['student_id'], actual_phone_p) or update_student_phone(row['student_name'], actual_phone_p):
                                    st.session_state[phone_key_p] = actual_phone_p
                                    st.success("✅ تم تحديث رقم ولي الأمر في قاعدة البيانات بنجاح!")
                                    st.rerun()

                        with col_p_del:
                            if st.button(f"🗑️ حذف البلاغ #{row['id']}", key=f"del_pending_{row['id']}", use_container_width=True):
                                conn = get_connection()
                                c = conn.cursor()
                                c.execute("DELETE FROM incidents WHERE id = ?", (row['id'],))
                                conn.commit()
                                conn.close()
                                st.success(f"🗑️ تم حذف البلاغ رقم #{row['id']} بنجاح!")
                                st.rerun()

        with tab2:
            if processed_df.empty:
                st.info("لا توجد بلاغات معالجة ومكتملة حتى الآن.")
            else:
                for _, row in processed_df.iterrows():
                    deg_str = str(row['incident_degree'])
                    badge_class = "badge-deg-1"
                    if "الثانية" in deg_str: badge_class = "badge-deg-2"
                    elif "الثالثة" in deg_str: badge_class = "badge-deg-3"
                    elif "الرابعة" in deg_str: badge_class = "badge-deg-4"
                    elif "الخامسة" in deg_str or "السادسة" in deg_str: badge_class = "badge-deg-5"

                    with st.expander(f"✅ بلاغ مكتمل #{row['id']} - الطالب: {row['student_name']} (الإجراء: {row['action_taken']})"):
                        card_html = f"""
                        <div class="incident-box" style="border-right-color: #10b981;">
                            <div class="incident-title" style="color: #065f46;">
                                <span>✅ بلاغ معالج رقم #{row['id']} - {row['student_name']}</span>
                                <span class="{badge_class}">{row['incident_degree']}</span>
                            </div>
                            <div class="info-grid">
                                <div class="info-item">
                                    <span class="info-label">👤 اسم الطالب:</span>
                                    <span class="info-value">{row['student_name']}</span>
                                </div>
                                <div class="info-item">
                                    <span class="info-label">🆔 رقم الهوية / الطالب:</span>
                                    <span class="info-value">{row['student_id']}</span>
                                </div>
                                <div class="info-item">
                                    <span class="info-label">🏫 الصف والفصل:</span>
                                    <span class="info-value">{row['grade']} - {row['section']}</span>
                                </div>
                                <div class="info-item">
                                    <span class="info-label">👨‍🏫 المعلم الراصد:</span>
                                    <span class="info-value">{row['teacher_name']}</span>
                                </div>
                                <div class="info-item">
                                    <span class="info-label">⚖️ الإجراء المتخذ من الوكيل:</span>
                                    <span class="info-value" style="color: #047857; font-weight: bold;">{row['action_taken']}</span>
                                </div>
                                <div class="info-item">
                                    <span class="info-label">⏱️ تاريخ وتوقيت المعالجة:</span>
                                    <span class="info-value">{row['updated_at'] if row['updated_at'] else row['created_at']}</span>
                                </div>
                            </div>
                            <div class="info-item" style="margin-top: 10px; background-color: #f0fdf4; border-color: #a7f3d0;">
                                <span class="info-label" style="color: #065f46;">💬 ملاحظات وتوجيهات الوكيل:</span>
                                <span class="info-value" style="color: #064e3b;">{row['vice_notes'] if row['vice_notes'] else 'لا توجد ملاحظات إضافية'}</span>
                            </div>
                        </div>
                        """
                        render_clean_html(card_html)
                        
                        st.markdown("#### 📱 التواصل مع ولي الأمر عبر الواتساب:")
                        
                        # Auto-fetch phone number from students database (checking both ID and Name)
                        st_phone_pr = get_student_phone(row['student_id'], row['student_name'])
                        phone_key_pr = f"wa_pr_phone_{row['id']}"
                        
                        if phone_key_pr not in st.session_state or not st.session_state[phone_key_pr]:
                            st.session_state[phone_key_pr] = st_phone_pr
                            
                        pr_phone = st.text_input(
                            "📲 رقم جوال ولي الأمر (تعبئة تلقائية معتمدة من قاعدة البيانات):", 
                            value=st_phone_pr if st_phone_pr else "", 
                            placeholder="مثال: 9665XXXXXXXX", 
                            key=phone_key_pr
                        )
                        
                        actual_phone_pr = pr_phone.strip() if pr_phone and pr_phone.strip() else st_phone_pr
                        
                        col_pr_wa_btn, col_pr_save_btn, col_pr_del = st.columns([1.5, 1.5, 1])
                        with col_pr_wa_btn:
                            pr_wa_url = generate_whatsapp_link(
                                actual_phone_pr, row['id'], row['student_name'], row['grade'], 
                                row['section'], row['teacher_name'], row['created_at'], 
                                row['incident_degree'], row['incident_type'], row['description'], 
                                row['action_taken'], row['vice_notes']
                            )
                            st.link_button(f"📲 إرسال التقرير #{row['id']} عبر الواتساب", pr_wa_url, use_container_width=True)
                        with col_pr_save_btn:
                            if st.button("💾 تحديث وتثبيت الرقم بالقاعدة", key=f"save_pr_phone_{row['id']}", use_container_width=True):
                                if update_student_phone(row['student_id'], actual_phone_pr) or update_student_phone(row['student_name'], actual_phone_pr):
                                    st.session_state[phone_key_pr] = actual_phone_pr
                                    st.success("✅ تم تحديث رقم ولي الأمر في قاعدة البيانات بنجاح!")
                                    st.rerun()

                        with col_pr_del:
                            if st.button(f"🗑️ حذف البلاغ #{row['id']}", key=f"del_proc_{row['id']}", use_container_width=True):
                                conn = get_connection()
                                c = conn.cursor()
                                c.execute("DELETE FROM incidents WHERE id = ?", (row['id'],))
                                conn.commit()
                                conn.close()
                                st.success(f"🗑️ تم حذف البلاغ رقم #{row['id']} بنجاح!")
                                st.rerun()

        with tab3:
            render_bulk_notification_section()

##### ==========================================
##### PAGE 2.5: Bulk Notifications Screen
##### ==========================================
elif page == "📢 إرسال إشعارات جماعية":
    render_bulk_notification_section()

##### ==========================================
##### PAGE 3: Student Search
##### ==========================================
elif page == "🔍 البحث الشامل عن طالب":
    st.subheader("🔍 البحث الشامل عن سجل طالب سلوكي")
    search_query = st.text_input("أدخل اسم الطالب أو رقم هويته للبحث في القاعدة:")

    if search_query.strip():
        conn = get_connection()
        st_df = pd.read_sql_query(
            "SELECT * FROM students WHERE name LIKE ? OR id LIKE ?",
            conn, params=[f"%{search_query}%", f"%{search_query}%"]
        )
        
        if st_df.empty:
            st.warning("لم يتم العثور على طالب مطابق لكلمة البحث.")
        else:
            for _, student in st_df.iterrows():
                st.markdown(f"### 👤 الطالب: {student['name']} (رقم الهوية/الطالب: `{student['id']}`)")
                st.write(f"**الصف:** {student['grade']} | **الفصل:** {student['section']}")
                
                inc_df = pd.read_sql_query(
                    "SELECT * FROM incidents WHERE student_id = ? ORDER BY id DESC",
                    conn, params=[student['id']]
                )
                
                if inc_df.empty:
                    st.success("✨ هذا الطالب ليس لديه أي مخالفات سلوكية مرصودة في السجل.")
                else:
                    st.error(f"⚠️ يوجد عدد ({len(inc_df)}) مخالفة سلوكية مرصودة بحق الطالب:")
                    st.dataframe(inc_df[['id', 'teacher_name', 'period', 'incident_degree', 'incident_type', 'action_taken', 'status', 'created_at']], use_container_width=True)
        conn.close()

##### ==========================================
##### PAGE 4: Student Management
##### ==========================================
elif page == "⚙️ إدارة بيانات الطلاب":
    st.subheader("⚙️ إدارة الطلاب (عرض - إضافة - حذف - نقل)")
    m_tab0, m_tab1, m_tab2, m_tab3 = st.tabs([
        "📜 عرض قوائم الطلاب والتوزيع", 
        "➕ إضافة طالب جديد", 
        "❌ حذف طالب", 
        "🔄 نقل طالب من فصل لآخر"
    ])

    with m_tab0:
        st.markdown("#### 📜 قوائم الطلاب المسجلين حسب الصف والفصل")
        col_v1, col_v2 = st.columns(2)
        with col_v1:
            v_grade = st.selectbox("اختر الصف لتصفية الطلاب:", ["الصف الأول المتوسط", "الصف الثاني المتوسط", "الصف الثالث المتوسط"], key="v_g")
        with col_v2:
            v_sec = st.selectbox("اختر الفصل:", ["فصل 1", "فصل 2", "فصل 3"], key="v_s")
        
        if st.button("🔄 إدراج واستعادة جميع الطلاب الافتراضيين (167 طالب)", key="reseed_btn"):
            init_db()
            fetch_students.clear()
            st.success("تمت إعادة تعبئة قاعدة البيانات بجميع الطلاب الـ 167 بنجاح!")
            st.rerun()
            
        v_df = fetch_students(v_grade, v_sec)
        if v_df.empty:
            st.warning(f"لا يوجد طلاب مسجلون في ({v_grade} - {v_sec}).")
        else:
            st.success(f"إجمالي عدد الطلاب في ({v_grade} - {v_sec}): {len(v_df)} طالب")
            st.dataframe(v_df[['id', 'name', 'grade', 'section', 'phone']].rename(columns={
                'id': 'رقم الطالب/الهوية',
                'name': 'اسم الطالب الرباعي',
                'grade': 'الصف الدراسي',
                'section': 'الفصل',
                'phone': 'رقم جوال ولي الأمر'
            }), use_container_width=True)
            
    with m_tab1:
        st.markdown("#### إضافة طالب جديد لقاعدة البيانات")
        with st.form("add_student_form", clear_on_submit=True):
            new_id = st.text_input("رقم الهوية / رقم الطالب (فريد):")
            new_name = st.text_input("اسم الطالب الرباعي:")
            new_grade = st.selectbox("الصف الدراسي:", ["الصف الأول المتوسط", "الصف الثاني المتوسط", "الصف الثالث المتوسط"], key="add_g")
            new_section = st.selectbox("الفصل (الشعبة):", ["فصل 1", "فصل 2", "فصل 3"], key="add_s")
            new_phone = st.text_input("رقم جوال ولي الأمر (مثال: 9665XXXXXXXX):", key="add_p")
            
            btn_add = st.form_submit_button("حفظ الطالب الجديد")
            if btn_add:
                if not new_id.strip() or not new_name.strip():
                    st.error("يرجى ملء جميع الحقول المطلوب إدخالها.")
                else:
                    conn = get_connection()
                    c = conn.cursor()
                    try:
                        c.execute("INSERT INTO students (id, name, grade, section, phone) VALUES (?, ?, ?, ?, ?)", (new_id.strip(), new_name.strip(), new_grade, new_section, new_phone.strip()))
                        conn.commit()
                        fetch_students.clear()
                        st.success(f"تمت إضافة الطالب ({new_name}) بنجاح!")
                    except sqlite3.IntegrityError:
                        st.error("رقم الطالب/الهوية هذا موجود مسبقاً في قاعدة البيانات!")
                    conn.close()
                    
    with m_tab2:
        st.markdown("#### حذف طالب من قاعدة البيانات")
        all_st = fetch_students()
        st_list = [f"{r['name']} ({r['id']})" for _, r in all_st.iterrows()]
        
        if st_list:
            selected_del = st.selectbox("اختر الطالب المراد حذفه:", st_list, key="del_st")
            if st.button("🔴 حذف الطالب نهائياً"):
                del_id = selected_del.split("(")[1].replace(")", "")
                del_name = selected_del.split(" (")[0]
                conn = get_connection()
                c = conn.cursor()
                c.execute("DELETE FROM students WHERE id = ?", (del_id,))
                conn.commit()
                fetch_students.clear()
                conn.close()
                st.success(f"تم حذف الطالب ({del_name}) نهائياً من قاعدة البيانات!")
                st.rerun()
        else:
            st.info("لا يوجد طلاب لحذفهم.")

    with m_tab3:
        st.markdown("#### نقل طالب من فصل إلى فصل آخر")
        all_st = fetch_students()
        st_list_tr = [f"{r['name']} ({r['id']}) - حالياً: {r['grade']} ({r['section']})" for _, r in all_st.iterrows()]
        
        if st_list_tr:
            selected_tr = st.selectbox("اختر الطالب المراد نقله:", st_list_tr, key="tr_st")
            target_grade = st.selectbox("الصف الدراسي الجديد:", ["الصف الأول المتوسط", "الصف الثاني المتوسط", "الصف الثالث المتوسط"], key="tr_g")
            target_section = st.selectbox("الفصل الجديد:", ["فصل 1", "فصل 2", "فصل 3"], key="tr_s")
            
            if st.button("🔄 نقل الطالب للفصل الجديد"):
                tr_id = selected_tr.split("(")[1].split(")")[0]
                tr_name = selected_tr.split(" (")[0]
                conn = get_connection()
                c = conn.cursor()
                c.execute("UPDATE students SET grade = ?, section = ? WHERE id = ?", (target_grade, target_section, tr_id))
                conn.commit()
                fetch_students.clear()
                conn.close()
                st.success(f"تم نقل الطالب ({tr_name}) إلى ({target_grade} - {target_section}) بنجاح!")
                st.rerun()
        else:
            st.info("لا يوجد طلاب لنقلهم.")

##### ==========================================
##### PAGE 5: Printing & Exporting Reports
##### ==========================================
elif page == "🖨️ طباعة وتصدير التقرير":
    st.subheader("🖨️ طباعة التقرير الرسمي للمخالفة السلوكية")
    
    conn = get_connection()
    inc_df = pd.read_sql_query("SELECT * FROM incidents ORDER BY id DESC", conn)
    conn.close()

    if inc_df.empty:
        st.info("لا توجد تقارير مخالفات مسجلة للطباعة حتى الآن.")
    else:
        report_options = [f"تقرير #{r['id']} - الطالب: {r['student_name']} - تاريخ: {r['created_at']}" for _, r in inc_df.iterrows()]
        selected_rep = st.selectbox("اختر التقرير المراد معاينته وطباعته:", report_options)
        
        selected_id = int(selected_rep.split("#")[1].split(" -")[0])
        conn = get_connection()
        rep_data = pd.read_sql_query("SELECT * FROM incidents WHERE id = ?", conn, params=[selected_id]).iloc[0]
        conn.close()
        
        st.markdown("---")
        
        # Interactive Direct Print Button & WhatsApp Share Section
        col_print, col_wa = st.columns([1, 1])
        
        with col_print:
            components.html(
                """
                <div style="direction: rtl; text-align: center;">
                    <button onclick="window.parent.print()" style="
                        background-color: #1e3c72;
                        color: white;
                        padding: 14px 28px;
                        font-size: 17px;
                        font-weight: bold;
                        border: none;
                        border-radius: 8px;
                        cursor: pointer;
                        width: 100%;
                        box-shadow: 0 4px 6px rgba(0,0,0,0.15);
                        transition: 0.3s;">
                        🖨️ اضغط هنا لطباعة التقرير / حفظ PDF
                    </button>
                </div>
                """,
                height=70
            )
            
        with col_wa:
            st_parent_phone = get_student_phone(rep_data['student_id'], rep_data['student_name'])
            phone_rep_key = f"phone_rep_{selected_id}"
            if phone_rep_key not in st.session_state or not st.session_state[phone_rep_key]:
                st.session_state[phone_rep_key] = st_parent_phone
                
            phone_input = st.text_input(
                "📲 رقم جوال ولي الأمر لإرسال التقرير عبر الواتساب (تعبئة تلقائية):", 
                value=st_parent_phone if st_parent_phone else "", 
                placeholder="مثال: 9665XXXXXXXX", 
                key=phone_rep_key
            )
            
            actual_phone_rep = phone_input.strip() if phone_input and phone_input.strip() else st_parent_phone
            
            col_rep_wa_btn, col_rep_save_btn = st.columns([1, 1])
            with col_rep_wa_btn:
                wa_url = generate_whatsapp_link(
                    actual_phone_rep, 
                    rep_data['id'], 
                    rep_data['student_name'], 
                    rep_data['grade'], 
                    rep_data['section'], 
                    rep_data['teacher_name'], 
                    rep_data['created_at'], 
                    rep_data['incident_degree'], 
                    rep_data['incident_type'], 
                    rep_data['description'], 
                    rep_data['action_taken'], 
                    rep_data['vice_notes']
                )
                st.link_button("📲 إرسال عبر الواتساب", wa_url, use_container_width=True)
            with col_rep_save_btn:
                if st.button("💾 تحديث وتثبيت الرقم بالقاعدة", key=f"save_rep_phone_{selected_id}", use_container_width=True):
                    if update_student_phone(rep_data['student_id'], actual_phone_rep) or update_student_phone(rep_data['student_name'], actual_phone_rep):
                        st.session_state[phone_rep_key] = actual_phone_rep
                        st.success("✅ تم تحديث رقم ولي الأمر في قاعدة البيانات بنجاح!")
                        st.rerun()
        
        # Formatted Official Report Template for A4 Print (Without Main Header Banner, Single A4 Page)
        action_str = rep_data['action_taken'] if rep_data['action_taken'] else 'قيد المعالجة والإجراء النظامي'
        notes_str = rep_data['vice_notes'] if rep_data['vice_notes'] else 'لا توجد ملاحظات إضافية'

        report_html = f"""
        <style>
        @media print {{
            [data-testid="stSidebar"], header, footer, .stButton, .stSelectbox, .stTextInput, iframe, hr, .top-banner, div[data-testid="stVerticalBlockBorderWrapper"]:has(.top-nav-title), div[data-testid="stVerticalBlockBorderWrapper"]:has(.top-auth-title) {{
                display: none !important;
            }}
            .a4-print-report {{
                border: 2px solid #1e3c72 !important;
                box-shadow: none !important;
                margin: 0 auto !important;
                width: 100% !important;
            }}
        }}
        </style>
        <div class="a4-print-report" style="direction: rtl; text-align: right; border: 2px solid #1e3c72; padding: 20px 25px; border-radius: 12px; font-family: 'Tajawal', sans-serif; background-color: #ffffff; color: #111; max-width: 820px; margin: 0 auto; box-shadow: 0 4px 15px rgba(0,0,0,0.05); page-break-inside: avoid;">
            
            <!-- Official Ministry & School Header Grid -->
            <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #1e3c72; padding-bottom: 12px; margin-bottom: 18px;">
                <div style="text-align: right; font-size: 13px; line-height: 1.6; color: #222;">
                    <strong>المملكة العربية السعودية</strong><br>
                    <strong>وزارة التعليم</strong><br>
                    <strong>إدارة التعليم بمنطقة الرياض </strong><br>
                    <strong>متوسطة الثغر النموذجية الأهلية</strong>
                </div>
                <div style="text-align: center;">
                    <div style="font-size: 32px; line-height: 1;">🏫</div>
                    <div style="font-size: 12px; font-weight: bold; color: #1e3c72; margin-top: 4px;">الانضباط المدرسي</div>
                </div>
                <div style="text-align: left; font-size: 13px; line-height: 1.6; color: #222;">
                    <strong>رقم التقرير:</strong> #{rep_data['id']}<br>
                    <strong>تاريخ الرصد:</strong> {rep_data['created_at']}<br>
                    <strong>حالة التقرير:</strong> {rep_data['status']}
                </div>
            </div>

            <!-- Report Main Title Banner -->
            <div style="background: #1e3c72; color: white; text-align: center; padding: 8px 15px; border-radius: 6px; font-size: 18px; font-weight: bold; margin-bottom: 18px;">
                إشعار مخالفة سلوكية إداري رقم #{rep_data['id']}
            </div>

            <!-- Student & Incident Metadata Table -->
            <table style="width: 100%; border-collapse: collapse; margin-bottom: 16px; font-size: 14px;">
                <tr style="background-color: #f8fafc;">
                    <td style="padding: 9px 12px; border: 1px solid #cbd5e1; font-weight: bold; width: 18%; color: #1e3c72;">اسم الطالب:</td>
                    <td style="padding: 9px 12px; border: 1px solid #cbd5e1; font-weight: bold; font-size: 15px;">{rep_data['student_name']}</td>
                    <td style="padding: 9px 12px; border: 1px solid #cbd5e1; font-weight: bold; width: 18%; color: #1e3c72;">رقم الهوية:</td>
                    <td style="padding: 9px 12px; border: 1px solid #cbd5e1; font-family: monospace; font-size: 14px;">{rep_data['student_id']}</td>
                </tr>
                <tr>
                    <td style="padding: 9px 12px; border: 1px solid #cbd5e1; font-weight: bold; color: #1e3c72;">الصف والفصل:</td>
                    <td style="padding: 9px 12px; border: 1px solid #cbd5e1;">{rep_data['grade']} - {rep_data['section']}</td>
                    <td style="padding: 9px 12px; border: 1px solid #cbd5e1; font-weight: bold; color: #1e3c72;">الحصة الدراسية:</td>
                    <td style="padding: 9px 12px; border: 1px solid #cbd5e1;">{rep_data['period']}</td>
                </tr>
                <tr style="background-color: #f8fafc;">
                    <td style="padding: 9px 12px; border: 1px solid #cbd5e1; font-weight: bold; color: #1e3c72;">المعلم الراصد:</td>
                    <td style="padding: 9px 12px; border: 1px solid #cbd5e1;">{rep_data['teacher_name']}</td>
                    <td style="padding: 9px 12px; border: 1px solid #cbd5e1; font-weight: bold; color: #1e3c72;">رقم ولي الأمر:</td>
                    <td style="padding: 9px 12px; border: 1px solid #cbd5e1; font-family: monospace;">{actual_phone_rep if actual_phone_rep else 'غير مسجل'}</td>
                </tr>
            </table>

            <!-- Section 1: Violation Details -->
            <div style="border: 1px solid #e2e8f0; border-radius: 8px; padding: 12px 15px; margin-bottom: 16px; background-color: #ffffff;">
                <div style="font-weight: bold; color: #1e3c72; border-bottom: 1px solid #e2e8f0; padding-bottom: 6px; margin-bottom: 10px; font-size: 15px;">
                    ⚠️ تفاصيل الواقعة والمخالفة السلوكية:
                </div>
                <div style="display: flex; gap: 20px; margin-bottom: 8px; font-size: 14px;">
                    <div><strong>درجة المخالفة:</strong> <span style="background-color: #fee2e2; color: #991b1b; padding: 3px 10px; border-radius: 12px; font-weight: bold;">{rep_data['incident_degree']}</span></div>
                    <div><strong>نوع المخالفة:</strong> {rep_data['incident_type']}</div>
                </div>
                <div style="font-size: 14px; line-height: 1.6; background: #f8fafc; padding: 10px 14px; border-radius: 6px; border-right: 4px solid #1e3c72;">
                    <strong>وصف المشكلة (رصد المعلم):</strong> {rep_data['description']}
                </div>
            </div>

            <!-- Section 2: Administrative Action -->
            <div style="border: 1px solid #e2e8f0; border-radius: 8px; padding: 12px 15px; margin-bottom: 22px; background-color: #ffffff;">
                <div style="font-weight: bold; color: #1e3c72; border-bottom: 1px solid #e2e8f0; padding-bottom: 6px; margin-bottom: 10px; font-size: 15px;">
                    ⚖️ الإجراء الإداري والتوجيهات (وكيل شؤون الطلاب):
                </div>
                <div style="font-size: 14px; margin-bottom: 8px;">
                    <strong>الإجراء النظامي المعتمد:</strong> <span style="color: #1e3c72; font-weight: bold;">{action_str}</span>
                </div>
                <div style="font-size: 14px; line-height: 1.6; background: #f8fafc; padding: 10px 14px; border-radius: 6px; border-right: 4px solid #2563eb;">
                    <strong>ملاحظات وتوجيهات الوكيل:</strong> {notes_str}
                </div>
            </div>

            <!-- Section 3: Official Signatures Block -->
            <div style="margin-top: 25px; padding-top: 15px; border-top: 2px dashed #cbd5e1;">
                <div style="display: flex; justify-content: space-between; text-align: center; font-size: 14px;">
                    <div style="width: 30%;">
                        <p style="margin: 0 0 35px 0; font-weight: bold; color: #1e3c72;">المعلم الراصد</p>
                        <p style="margin: 0; font-weight: bold;">{rep_data['teacher_name']}</p>
                    </div>
                    <div style="width: 30%;">
                        <p style="margin: 0 0 35px 0; font-weight: bold; color: #1e3c72;">وكيل شؤون الطلاب</p>
                        <p style="margin: 0;">صالح بن عبدالله الدعجاني </p>
                    </div>
                    <div style="width: 30%;">
                        <p style="margin: 0 0 35px 0; font-weight: bold; color: #1e3c72;">مدير المدرسة والختم</p>
                        <p style="margin: 0;">إبراهيم بن موسى التميمي</p>
                    </div>
                </div>
            </div>

        </div>
        """
        render_clean_html(report_html)
