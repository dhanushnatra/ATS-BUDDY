
from PyPDF2 import PdfReader
import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from io import BytesIO

nltk.download('punkt')
nltk.download('punkt_tab')
nltk.download('stopwords')


def clean_text(text):
    text = re.sub(r'\s+', ' ', text)         # remove extra spaces/newlines
    text = re.sub(r'[^a-zA-Z0-9 ]', '', text) # remove symbols
    return text.lower()

def tokenize_text(text):
    stop_words = set(stopwords.words('english'))
    words = word_tokenize(clean_text(text))
    return [w for w in words if w not in stop_words]

def extract_keywords_from_jd(jd_text):
    jd_text = jd_text.lower()
    stop_words = set(stopwords.words('english'))

    # 1️⃣ Extract bullet points or lines
    lines = re.split(r'•|\n|-', jd_text)
    lines = [line.strip() for line in lines if len(line.strip()) > 3]

    # 2️⃣ Tokenize and remove stopwords
    words = []
    for line in lines:
        tokens = word_tokenize(line)
        tokens = [t for t in tokens if t.isalpha() and t not in stop_words]
        words.extend(tokens)

    # 3️⃣ Keep only unique and meaningful words
    unique_keywords = sorted(set(words))

    return unique_keywords



# Must-have sections for ATS
SECTIONS = [
    "education", "experience", "skills", "projects", "summary"
]

# Powerful verbs that boost resume readability
ACTION_VERBS = [
    "developed", "led", "implemented", "built", "designed",
    "analyzed", "created", "managed", "optimized", "automated"
]





def extract_from_pdf(file_bytes:bytes):
    pdf_file = PdfReader(BytesIO(file_bytes))
    text = ""
    for page in pdf_file.pages:
        text += page.extract_text()
    return text




def keyword_score(tokens, keywords):
    matched = [k for k in keywords if k in ' '.join(tokens)]
    return round((len(matched) / len(keywords)) * 100, 2), matched

def section_score(text, sections):
    found = [s for s in sections if re.search(s, text.lower())]
    return round((len(found) / len(sections)) * 100, 2), found

def action_verb_score(tokens, verbs):
    used = [v for v in verbs if v in tokens]
    return round((len(used) / len(verbs)) * 100, 2), used

def ats_score_analysis(resume_text, job_description):
    
    job_keywords = extract_keywords_from_jd(job_description)
    
    tokens = tokenize_text(resume_text)
    keyword_percent, matched_keywords = keyword_score(tokens, job_keywords)
    section_percent, matched_sections = section_score(resume_text, SECTIONS)
    verb_percent, matched_verbs = action_verb_score(tokens, ACTION_VERBS)

    # weighted average (tweak as needed)
    total_score = round((0.5 * keyword_percent) + (0.3 * section_percent) + (0.2 * verb_percent), 2)

    def format_markdown_report(result):
        md = f"# ATS Resume Report\n\n**Overall Score:** {result['ATS_Score']}%\n"
        md += f"## Keyword Matches ({len(result['Keyword_Match'])})\n" + ', '.join(result['Keyword_Match']) + "\n"
        md += f"## Sections Found ({len(result['Section_Match'])})\n" + ', '.join(result['Section_Match']) + "\n"
        md += f"## Action Verbs Used ({len(result['Action_Verbs_Used'])})\n" + ', '.join(result['Action_Verbs_Used']) + "\n"
        md += f"## Use the following Keywords\n" + ', '.join([word for word in job_keywords if word not in matched_keywords]) + "\n"
        md += f"## Add Following Sections \n" + ', '.join([s for s in SECTIONS if s not in matched_sections]) + "\n"
        md += f"## Include More Action Verbs\n" + ', '.join([v for v in ACTION_VERBS if v not in matched_verbs]) + "\n"
        return md
    return format_markdown_report({
        "ATS_Score": total_score,
        "Keyword_Match": matched_keywords,
        "Section_Match": matched_sections,
        "Action_Verbs_Used": matched_verbs,
        "Breakdown": {
            "Keyword_Score": keyword_percent,
            "Section_Score": section_percent,
            "Verb_Score": verb_percent
        }
    })
    

