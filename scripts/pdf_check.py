"""Quick look at a PDF: page count, words, sample text."""
import sys, random
from pypdf import PdfReader

path = sys.argv[1]
r = PdfReader(path)
n = len(r.pages)
texts = [(p.extract_text() or "") for p in r.pages]
words = sum(len(t.split()) for t in texts)
empty = sum(1 for t in texts if len(t.split()) < 20)
print(f"pages={n} words={words:,} near-empty pages={empty}")
random.seed(1)
for i in sorted(random.sample(range(n), 3)):
    print(f"\n===== page {i+1} (first 900 chars) =====")
    print(texts[i][:900])
