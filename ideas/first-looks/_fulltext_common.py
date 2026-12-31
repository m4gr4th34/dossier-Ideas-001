# Shared by the looks that read papers' own text (ideas 77 and 88). Fetches a paper's source from arXiv's export site and
# returns its text (TeX where there is TeX, the PDF's text otherwise), with TeX comments and an in-file reference list removed.
import re, gzip, io, tarfile, subprocess, tempfile, urllib.request, time
ABS = re.compile(r'language models?|\bllms?\b|\bai[- ]agents?\b|\bai[- ]assisted\b|\bai[- ]scientists?\b', re.I)
TOOL = re.compile(r'chat\s?gpt|\bgpt[- ]?\d|\bopenai\b|\bclaude\b|\bgemini\b|\bcopilot\b|\bdeepseek\b|\bgrammarly\b|\bllama\b|\bgrok\b|\banthropic\b|'
                  r'language models?|\bllms?\b|generative (ai|artificial intelligence)|\bgen\s?ai\b|chatbots?|artificial intelligence|'
                  r'\bai[- ](tools?|assist\w*|agents?|models?|systems?|scientists?|generated|based|powered|driven|writing|coding)\b', re.I)
_T = r'(?:chat\s?gpt|gpt[- ]?\d|claude|gemini|copilot|codex|deepseek|grok|grammarly|(?:large )?language models?|\bllms?\b|generative ai|\bai[- ](?:tools?|assist\w*|agents?|models?|systems?))'
_V = r'(?:use[ds]?|using|utili[sz]\w+|employ\w+|assist\w+|help\w*|aid(?:ed)?|support(?:ed)?|generated|drafted|polish\w+|proofread\w*|edit\w+|check\w+|develop\w+|deriv\w+|written|wrote|consult\w+|interact\w+|conversations?|collaborat\w+|produced)'
# DECL: wording that looks like a statement that a tool was used. A net for passages to read, not a verdict.
# It is applied only to short windows around a tool word (see windows_with_decl), never to a whole paper: on whole TeX files
# an earlier form of the pattern ran for minutes.
DECL = re.compile(_V + r'\s+(?:\S+\s+){0,12}?' + _T + r'|' + _T + r'[\w .,\-()~\\{}]{0,60}?(?:(?:was|were|is|are|has been|have been)\s+(?:also\s+)?(?:used|employed|utili[sz]ed|consulted)|assist\w+|helped)'
                  r'|\bai[- ]?(?:use|usage|assistance)?\s*(?:disclosure|declaration|statement)|declaration of (?:generative )?ai|use of (?:generative )?ai', re.I)
def pdf_text(b):
    with tempfile.NamedTemporaryFile(suffix='.pdf') as f:
        f.write(b); f.flush()
        try: return re.sub(r'\s+', ' ', subprocess.run(['pdftotext', f.name, '-'], capture_output=True, timeout=120).stdout.decode('utf-8', 'replace'))
        except Exception: return ''
def clean(t):
    t = re.sub(r'(?<!\\)%.*', '', t); t = re.sub(r'\\begin\{thebibliography\}.*?\\end\{thebibliography\}', ' ', t, flags=re.S)
    return re.sub(r'\s+', ' ', t)
def text_of(data):
    if data[:4] == b'%PDF': return 'pdf', pdf_text(data)
    if data[:2] != b'\x1f\x8b': return 'other', ''
    raw = gzip.decompress(data)
    try:
        tf = tarfile.open(fileobj=io.BytesIO(raw)); parts = []
        for m in tf.getmembers():
            if m.isfile() and m.name.lower().endswith(('.tex', '.ltx')): parts.append(tf.extractfile(m).read().decode('latin-1'))
        return ('tex', clean('\n'.join(parts))) if parts else ('tar, no tex', '')
    except tarfile.ReadError:
        if raw[:4] == b'%PDF': return 'pdf', pdf_text(raw)
        return 'tex', clean(raw.decode('latin-1'))
def fetch_text(arxiv_id):
    data = b''
    for attempt in range(3):
        try: data = urllib.request.urlopen('https://export.arxiv.org/src/' + arxiv_id, timeout=180).read(80 * 1024 * 1024); break
        except Exception: time.sleep(25)
    try: return text_of(data) if data else ('no answer', '')
    except Exception: return 'unreadable', ''
def passages(t, pat, width=230, gap=300):
    out = []; last = -10 ** 9
    for m in pat.finditer(t):
        if m.start() - last < gap: continue
        last = m.start(); out.append(t[max(0, m.start() - width): m.end() + width])
    return out
def windows_with_decl(t, width=230, gap=300):
    """Passages around a tool word that also match the declaration net; the count of all tool-word passages comes back too."""
    ws = passages(t, TOOL, width, gap); return len(ws), [w for w in ws if DECL.search(w)]
