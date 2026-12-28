"""Structural signals only, for local public author copies and one's own papers."""
import re
import unicodedata
import pymupdf

SECTION_LABELS = {
    "summary":"摘要", "introduction":"研究问题", "assumptions":"假设",
    "notation":"符号", "model":"模型", "validation":"验证", "sensitivity":"敏感性",
    "limitations":"局限与优缺点", "conclusion":"结论", "references":"参考文献",
    "appendix":"附录", "memo":"备忘录或信件", "ai_report":"AI 使用报告",
}

PATTERNS = {
    "summary": r"^(?:summary(?: sheet)?|abstract)$",
    "introduction": r"\b(?:introduction|problem (?:background|restatement)|background|restatement of (?:the )?problems?)\b",
    "assumptions": r"\b(?:assumptions?|hypotheses|simplifying assumptions)\b",
    "notation": r"\b(?:notations?|nomenclature|glossary|symbols?|variables? and parameters?)\b",
    "model": r"\b(?:models?|modeling|modelling|solutions? (?:of|to|for)|task\s*[1-9]|problem\s*[1-9])\b",
    "validation": r"\b(?:[a-z-]*validation|verification|model (?:test(?:ing)?|checking)|testing (?:the |our )?model|forecast accuracy|tests? of (?:the )?model|backtest(?:ing)?|error analysis|performance (?:test|evaluation)|goodness.of.fit|prediction accuracy|out.of.sample|model accuracy|model verification)\b",
    "sensitivity": r"\b(?:sensitivit(?:y|ies)|sensitive analysis|robustness|stability (?:analysis|test)|parameter perturbation)\b",
    "limitations": r"\b(?:weakness(?:es)?|limitations|disadvantages?|strengths|shortcomings?|pros and cons|deficiencies)\b",
    "conclusion": r"\b(?:conclusions?|concluding remarks|final remarks)\b",
    "references": r"^(?:references?|works cited|bibliograph(?:y|ies)|literature cited|reference list|citations?)$",
    "appendix": r"^(?:appendix|appendices|appendixes|supplementary materials?)\b",
    "memo": r"^(?:(?:a |the |one.page |two.page |policy )?(?:memo(?:randum)?|letter|policy brief|executive brief|open letter)\b|dear\s+(?:sir|madam|members|[A-Z][a-z]+))",
    "ai_report": r"^(?:report (?:on |of |for |about )?(?:the )?(?:use of |usage of )?(?:gen(?:erative)? )?(?:AI|artificial intelligence)|(?:AI|artificial intelligence) (?:use|tools?|usage|using) (?:report|statement|disclosure)|use of AI(?: tools?)? report)",
}
SECTION_RE = {k:re.compile(v,re.I) for k,v in PATTERNS.items()}
METHODS = {
    "Archard wear model":r"archard(?:'s)?",
    "Power–velocity model":r"power\s*-\s*velocity model",
    "Monte Carlo":r"monte[- ]carlo",
    "Markov chain":r"markov(?:ian)? (?:model|chain|process|decision)",
    "Bayesian":r"bayes(?:ian)?",
    "Bootstrap":r"bootstrapp?(?:ing|ed)?",
    "OLS":r"ordinary least squares|OLS",
    "Linear regression":r"(?:multi(?:ple|variate) )?linear regression",
    "Logistic regression":r"logistic regression|logit model",
    "Poisson regression":r"poisson (?:regression|model)",
    "Negative binomial":r"negative binomial",
    "Ridge / Lasso":r"ridge regression|lasso|elastic net",
    "Time series":r"ARIMA|SARIMA|GARCH|exponential smoothing|ARIMAX",
    "Random forest":r"random forest[s]?",
    "Decision tree":r"decision trees?",
    "Gradient boosting":r"xgboost|lightgbm|catboost|gradient boost(?:ing|ed)",
    "Support vector machine":r"SVM|SVR|support vector",
    "Neural network":r"neural networks?|multilayer perceptrons?",
    "LSTM":r"LSTM|long short[- ]term memory",
    "K-means":r"k[- ]?means",
    "Clustering":r"hierarchical cluster(?:ing)?|agglomerative|DBSCAN",
    "PCA":r"PCA|principal component[s]? analysis",
    "Correlation":r"(?:spearman|pearson|kendall)(?:'s)?(?: correlation)?",
    "Differential equations":r"differential equations?|ODEs?|PDEs?",
    "Runge–Kutta":r"runge[- ]kutta|RK4",
    "Cellular automata":r"cellular automata|cellular automaton",
    "Agent-based modeling":r"agent[- ]based model(?:l?ing)?|multi[- ]agent simulation",
    "System dynamics":r"system dynamics|stock[- ](?:and[- ])?flow",
    "Queueing":r"queueing|queuing",
    "Network analysis":r"network analysis|graph theory|network centrality|degree centrality|betweenness|closeness centrality",
    "PageRank":r"page[- ]?rank",
    "Community detection":r"community detection|louvain",
    "Shortest path":r"shortest path|dijkstra|floyd[- ]warshall",
    "Linear programming":r"linear program(?:ming)?",
    "Integer programming":r"(?:mixed[- ])?integer (?:linear )?program(?:ming)?|MILP|ILP",
    "Dynamic programming":r"dynamic programming",
    "Multi-objective optimization":r"multi[- ]?objective (?:model|problem|optim(?:iz|is)ation|programming)|pareto front(?:ier)?|NSGA[- ]?II",
    "Genetic algorithm":r"genetic algorithms?|NSGA[- ]?II",
    "Particle swarm":r"particle swarm|PSO",
    "Simulated annealing":r"simulated annealing",
    "Gradient descent":r"gradient descent|SGD",
    "AHP":r"AHP|analytic(?:al)? hierarchy process",
    "Entropy weighting":r"entropy[- ]weight(?:ing)?",
    "TOPSIS":r"TOPSIS",
    "Fuzzy evaluation":r"fuzzy (?:comprehensive |synthetic )?evaluation",
    "GWR / MGWR":r"geographically weighted regression|MGWR|GWR",
    "Game theory":r"game theory|Nash equilibrium|Shapley value",
    "Causal inference":r"difference[- ]in[- ]differences|propensity score|instrumental variables?",
    "Cross-validation":r"cross[- ]?validation|k[- ]?fold",
}
METHOD_RE={k:re.compile(r"\b(?:"+v+r")\b",re.I) for k,v in METHODS.items()}

def normalize(text):
    return unicodedata.normalize("NFKC",text).translate(str.maketrans({"–":"-","—":"-","‐":"-","−":"-","’":"'"}))

def heading(raw):
    line = re.sub(r"\s+", " ", raw.strip())
    line = re.split(r"(?:\.\s*){3,}",line)[0]
    line = re.sub(r"^(?:\d+(?:\.\d+)*[.):]?|[IVX]{1,5}\.)\s*", "", line)
    if len(line)>100 or line.endswith(('.', ';', '?', '!')) or len(line.split())>14:
        return ""
    if re.match(r"^(?:table|fig(?:ure|\.)?|step|equation|note|thus|we|it|this|as|in|the following|to|our main)\b",line,re.I):
        return ""
    if not line or not line[0].isupper() or ". " in line or ";" in line or "=" in line:
        return ""
    return line.strip(' :')

def summary_words(front, title=""):
    s = normalize(front)
    s = re.split(r"\bKey\s*words?\b", s, flags=re.I)[0]
    words = re.split(r"(?mi)^\s*(?:summary|abstract)\s*[:.]?\s*$",s)
    if len(words)>1:
        s=words[-1]
    else:
        s = re.sub(r"(?im)^\s*(?:(?:Problem Chosen|Team Control Number|Summary Sheet|MCM(?:/ICM)?|ICM|20\d\d|[A-FYZ]|\d{5,7}|x{6,7})\s*)+$","",s)
        s = " ".join(s.split()).removeprefix(normalize(title))
    count = len(re.findall(r"[A-Za-z]+(?:[-'][A-Za-z]+)*",re.sub(r"-\s*\n","",s)))
    return count if "summary" in front.lower() and 75<=count<=800 else None

def method_pages(pages):
    found={}
    for n,src in enumerate(pages,1):
        text = re.sub(r"\s+", " ", re.sub(r"(?<=[a-z])-\s*\n(?=[a-z])","",src))
        for name,rx in METHOD_RE.items():
            if rx.search(text):
                found.setdefault(name,[]).append(n)
    return found

def analyze_pages(pages, title=""):
    pages=[normalize(p) for p in pages]
    if not pages or len("".join(pages).strip())<200:
        raise ValueError("无法可靠提取正文，请先对扫描件进行 OCR。")
    anchors={}
    occurrence={}
    for n,text in enumerate(pages,1):
        if anchors.get("ai_report"):
            break
        is_toc = n<=4 and ("contents" in text[:200].lower() or text.count("...")>=5 or text.count(". . .")>=7)
        lines = text.splitlines()
        for raw in lines:
            label = heading(raw)
            if not label:
                continue
            if anchors.get("ai_report"):
                break
            for key, rx in SECTION_RE.items():
                if key in anchors or not rx.search(label):
                    continue
                if key=="summary" and n!=1:
                    continue
                if n==1 and key not in ("summary","memo"):
                    continue
                if key=="ai_report" and n<max(2,len(pages)//2):
                    continue
                if key in ("references","appendix") and n<max(2,len(pages)//3) and not is_toc:
                    continue
                if not is_toc:
                    anchors[key]=n
                else:
                    occurrence[key]=n
    for key in occurrence:
        if key not in anchors:
            anchors[key]=None
    first = pages[0]
    words = summary_words(first,title)
    if words and "summary" not in anchors:
        anchors["summary"]=1
    cutoff = min([v for k,v in anchors.items() if k in ("references","appendix","ai_report") and v]+[len(pages)+1])
    body=pages[:cutoff-1]
    caps={kind:set() for kind in ["figures","tables"]}
    for src in body:
        for label,number in re.findall(r"(?im)^[ \t]*(Figure|Fig\.?|Table)\s*(\d+(?:[.-]\d+)*)(?=\s|[.:)\-]|$)",src):
            caps["tables" if label.lower()=="table" else "figures"].add(number)
    mp=method_pages(body)
    return {
        "pages":len(pages), "summary_words":words,
        "figures":len(caps["figures"]) or None, "tables":len(caps["tables"]) or None,
        "sections":[k for k in SECTION_LABELS if k in anchors], "section_pages":anchors,
        "methods":list(mp), "method_pages":mp,
    }

def extract_pdf(path, title=""):
    with pymupdf.open(path) as document:
        pages=[p.get_text("text") for p in document]
    return analyze_pages(pages,title)

