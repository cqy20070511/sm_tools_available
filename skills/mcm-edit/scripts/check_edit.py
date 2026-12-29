"""Compare evidence markers in two aligned UTF-8 text, Markdown or TeX drafts.

This is a conservative flagger. It neither reads raw PDFs nor certifies equivalence.
"""
import argparse
import difflib
import json
import re
import sys
from collections import Counter
from pathlib import Path

FORMULA = re.compile(
    r'\\begin\{(equation\*?|align\*?|gather\*?|multline\*?)\}.*?\\end\{\1\}'
    r'|\\\[.*?\\\]|\\\(.*?\\\)|(?<!\\)\$\$.+?(?<!\\)\$\$'
    r'|(?<![\\$])\$(?!\s)[^$\n]+?(?<![\\\s])\$', re.S)
REFERENCE = re.compile(
    r'\\(?:[A-Za-z]*cite[A-Za-z]*|[Cc]?[Ff]?[Rr]ef|autoref|eqref|pageref|label)'
    r'\*?(?:\s*\[[^\]]*\]){0,2}\s*\{[^{}]+\}'
    r'|\[\s*\d+(?:\s*[,;–-]\s*\d+)*\s*\]'
    r'|\((?:[A-Z][^()\n]{1,55}?\b(?:19|20)\d\d[a-z]?)(?:;[^()\n]{1,56})?\)')
LOCATOR = re.compile(r'\b(?:fig(?:ure)?s?|tables?|eq(?:uation)?s?|sections?|appendix|algorithms?)\.?'
                     r'\s*\(?[A-Z]?\d+(?:\.\d+)*(?:[a-z]|\([a-z]\))?\)?', re.I)
VALUE = re.compile(
    r'(?<![A-Za-z_])(?:[<>=≤≥±]\s*)?[+\-−]?(?:[$£€])?'
    r'(?:(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?|\.\d+)(?:[eE][+\-−]?\d+)?'
    r'(?:[ \t]*(?:\\?%|‰|percentage\s+points?\b|percent\b|°[CF]?|'
    r'(?:USD|EUR|GBP|CNY|km|mm|cm|m|kg|mg|g|kW|Wh|MW|kWh|ha|min|h|s|ms|'
    r'hours?|minutes?|days?|weeks?|seconds?|months?|years?|miles?|liters?|tonnes?)'
    r'(?:[²³]|[23]\b)?(?:/(?:h|hr|min|s|day|kg|m[²³]?))?(?![A-Za-z])))?', re.I)
WARNINGS = {
    'scope': r"not|no|none|never|neither|without|unless|except|only|all|every|always|solely|cannot|can't",
    'certainty': r'may|might|could|possibly|suggests?|suggested|proves?|proved|guarantee[ds]?|'
                 r'causes?|caused|causal|statistically|significan(?:t|tly)|optimal|projected|simulated',
    'direction': r'lower|higher|fewer|more|less|greater|smaller|larger|fell|rose|'
                 r'decrease[sd]?|increase[sd]?|improve[sd]?|reduce[sd]?|decline[sd]?|outperform(?:ed|s)?|'
                 r'before|after|versus|vs|below|above|respectively',
    'partition': r'train(?:ing)?|validat(?:ion|ing|ed)|testing|test|held[- ]out|'
                 r'in[- ]sample|out[- ]of[- ]sample|external|independent(?:ly)?|baseline',
}
LABEL = re.compile(r'\b(?:model|method|option|group|site|scenario|case|strategy|route|plan|'
                   r'algorithm|region|city|dataset|policy|team|class|sample) (?:[A-Z]\d*|\d+)\b',re.I)
ACRONYM = re.compile(r'(?<!\w)[A-Z]{2,}[A-Za-z0-9-]*(?!\w)')


def norm(text):
    return ' '.join(text.split())


def features(text, terms):
    result = {}
    for name, pattern in [('formula', FORMULA), ('citation', REFERENCE),
                          ('locator', LOCATOR), ('quantity', VALUE)]:
        result[name] = [norm(m.group()) for m in pattern.finditer(text)]
    words = REFERENCE.sub(' ', FORMULA.sub(' ', text))
    result['subject'] = [norm(m.group()).lower() for m in LABEL.finditer(words)]
    result['abbreviation'] = ACRONYM.findall(words)
    if terms:
        result['term'] = [m.group() for m in re.finditer(
            r'(?<!\w)(?:'+'|'.join(re.escape(t) for t in sorted(terms,key=len,reverse=True))+r')(?!\w)',words)]
    for key, pattern in WARNINGS.items():
        result[key] = [w.lower() for w in re.findall(r'\b(?:'+pattern+r')\b',words,re.I)]
    # Preserve the local binding even when global token order per category stays unchanged.
    all_marks = ((m.start(), key, norm(m.group()).lower())
                 for key, pattern in [('subject',LABEL),('value',VALUE),('reference',REFERENCE)]
                 for m in pattern.finditer(text))
    result['binding'] = [k+' '+v for _,k,v in sorted(all_marks)]
    return result


def inspect(original, candidate, terms=()):
    groups = [re.split(r'\r?\n[ \t]*\r?\n+',draft.strip()) for draft in (original,candidate)]
    issues = []
    if len(groups[0]) != len(groups[1]):
        issues.append(dict(kind='paragraph-count',before=len(groups[0]),after=len(groups[1])))
    for i in range(max(map(len,groups))):
        left,right = [records[i] if i<len(records) else '' for records in groups]
        a,b = (features(t,terms) for t in (left,right))
        diff = {}
        for key in a:
            if a[key] == b[key]:
                continue
            missing = list((Counter(a[key])-Counter(b[key])).elements())
            added = list((Counter(b[key])-Counter(a[key])).elements())
            diff[key] = dict(missing=missing, added=added,
                             reordered=not (missing or added),
                             before=a[key], after=b[key])
        if diff:
            issues.append(dict(kind='review',paragraph=i+1,before=left,after=right,signals=diff))
    return {'status':'needs-review' if issues else 'no-marker-change',
            'scope':'Marker checks only. Verify every claim, unit and comparison in context.',
            'paragraphs':[len(g) for g in groups], 'issues':issues,
            'diff':'\n'.join(difflib.unified_diff(original.splitlines(), candidate.splitlines(),
                                                 fromfile='original',tofile='candidate',lineterm=''))}


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('original',type=Path)
    cli.add_argument('candidate',type=Path)
    cli.add_argument('--term',action='append',default=[],help='Case-sensitive protected term, repeatable')
    cli.add_argument('--out',type=Path)
    cli.add_argument('--strict',action='store_true')
    args=cli.parse_args()
    if any(not t.strip() for t in args.term):
        cli.error('Empty term')
    try:
        paths=(args.original,args.candidate)
        if args.out and args.out.resolve() in (p.resolve() for p in paths):
            cli.error('Choose an output path separate from the drafts.')
        texts=[p.read_text('utf-8-sig') for p in paths]
        if any(not t.strip() or '\x00' in t or t.startswith('%PDF-') for t in texts):
            cli.error('Expected two nonempty UTF-8 text files.')
        result=inspect(*texts,args.term)
        report=json.dumps(result,ensure_ascii=False,indent=2)+'\n'
        if args.out:
            args.out.write_text(report,'utf8')
        else:
            sys.stdout.buffer.write(report.encode('utf8'))
    except (OSError,UnicodeError) as exc:
        cli.error(str(exc))
    return int(args.strict and bool(result['issues']))


if __name__=='__main__':
    sys.exit(main())
