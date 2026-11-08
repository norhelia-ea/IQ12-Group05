"""Curated, page-preserving local retrieval. Embeddings come from the GWU API."""
from pathlib import Path
import hashlib
import json
import re
import numpy as np
from pypdf import PdfReader
from .client import azure_client, AIUnavailable
from ..config import ROOT, RAG_DIR

CORPUS = [
    ("Goal Prompting/01_Gallup_Employee_Engagement_Hierarchy.pdf", "Gallup: Elements of Engagement", None),
    ("RAG Model Documents/Gallup Context Materials/02_Interpreting_Your_Engagement_Results.pdf", "Gallup: Interpreting Your Engagement Results", None),
    ("RAG Model Documents/Gallup Context Materials/04_Five_Signs_of_an_Effective_Team_Conversation.pdf", "Gallup: Effective Team Conversations", None),
    ("RAG Model Documents/Gallup Context Materials/Q12 Employee Engagement Background to Reference.pdf", "Project reference: Q12 engagement background", None),
    ("RAG Model Documents/Healthcare Sources – Proposed./HWEStandards.pdf", "AACN: Healthy Work Environments", (13,38)),
    ("RAG Model Documents/Healthcare Sources – Proposed./2024-109revised072024.pdf", "NIOSH: Healthcare Worker Wellbeing", (18,43)),
    ("RAG Model Documents/Healthcare Sources – Proposed./teamstepps-pocket-guide.pdf", "TeamSTEPPS: Teamwork and Communication", (4,28)),
    ("RAG Model Documents/Industry Relevant Information/7 Tactics for Successfully Driving Health Care Team Engagement _ AHA News.pdf", "AHA: Healthcare Team Engagement", None),
    ("RAG Model Documents/Industry Relevant Information/Meta-analysis Employee Engagement and Patient Safety.pdf", "Engagement and Patient Safety: Meta-analysis", (1,7)),
    ("RAG Model Documents/Industry Relevant Information/Exploring Impact of Employee Engagement in Healthcare.pdf", "Review: Engagement and Patient Safety", (1,6)),
]

def source_records():
    return [{"id": hashlib.sha256(path.encode()).hexdigest()[:12], "path": path, "title": title, "page_range": pages} for path,title,pages in CORPUS]

def extract_chunks():
    chunks = []
    for source in source_records():
        pdf = PdfReader(ROOT / source["path"])
        for page_index,page in enumerate(pdf.pages,1):
            if source["page_range"] and not source["page_range"][0] <= page_index <= source["page_range"][1]:
                continue
            text = re.sub(r"\s+", " ", page.extract_text() or "").strip()
            # Never combine content from different pages; preserve citation provenance.
            for start in range(0,len(text),1400):
                section = text[start:start+1600]
                if len(section) < 80:
                    continue
                cid = f'{source["id"]}-p{page_index}-c{start//1400}'
                chunks.append({"id": cid, "source_id": source["id"], "title": source["title"], "page": page_index, "text": section})
    return chunks

def corpus_fingerprint():
    digest = hashlib.sha256()
    for s in source_records():
        digest.update(json.dumps(s,sort_keys=True).encode())
        digest.update((ROOT/s["path"]).read_bytes())
    return digest.hexdigest()


REFERENCE_HEADING=re.compile(r'^\s*(?:\d+\s+)?(?:references|bibliography|works cited|suggested reading)\b',re.I)


def filter_reference_passages(chunks):
    """Reject an entire reference-list page, including its continuation chunks.

    A bibliography names publications; it cannot support claims about findings.
    The index and its original page/chunk provenance remain unchanged.
    """
    pages={(c['source_id'],c['page']) for c in chunks if REFERENCE_HEADING.match(c['text'])}
    for c in chunks:
        years=len(re.findall(r'\b(?:19|20)\d{2}\b',c['text']))
        records=len(re.findall(r'(?:https?://|doi\b|\bPress;|\b\d+\(\d+\):\d+)',c['text'],re.I))
        if years>=4 and records>=3:pages.add((c['source_id'],c['page']))
    return [c for c in chunks if (c['source_id'],c['page']) not in pages]


def conversation_guidance(chunk):
    # Content as well as title must support conversation practice; a study title
    # alone is never treated as evidence for advice or findings.
    text=chunk['text'].casefold()
    return bool(re.search(r'\b(listen(?:ing)?|open[- ]ended|ask(?:ing)?|encourage|participation|contribute|collaborative|ownership|action plan)\b',text)
                and re.search(r'\b(question|employee|team|manager|conversation|listen)\b',text))

def build_index():
    RAG_DIR.mkdir(parents=True,exist_ok=True)
    chunks = extract_chunks()
    client = azure_client()
    vectors = []
    try:
        # Bounded batches avoid deployment token/array limits; no automatic retries.
        for start in range(0,len(chunks),64):
            result = client.embeddings.create(model="text-embedding-3-small", input=[c["text"] for c in chunks[start:start+64]])
            vectors.extend(x.embedding for x in sorted(result.data,key=lambda x:x.index))
    finally:
        client.close()
    matrix = np.asarray(vectors,dtype=np.float32)
    if matrix.shape != (len(chunks),1536) or not np.isfinite(matrix).all():
        raise AIUnavailable("The embedding index did not pass validation.")
    matrix /= np.maximum(np.linalg.norm(matrix,axis=1,keepdims=True),1e-12)
    np.save(RAG_DIR/"rag-vectors.npy",matrix,allow_pickle=False)
    (RAG_DIR/"rag-chunks.json").write_text(json.dumps({"fingerprint": corpus_fingerprint(), "model": "text-embedding-3-small", "chunks": chunks}))
    return {"sources": len(CORPUS), "chunks": len(chunks), "dimensions": matrix.shape[1], "embedding_requests": (len(chunks)+63)//64}

class Retriever:
    def __init__(self):
        self.query_cache = {}
        self.loaded = False

    def load(self):
        if self.loaded:
            return
        try:
            data = json.loads((RAG_DIR/"rag-chunks.json").read_text())
            if data["fingerprint"] != corpus_fingerprint():
                raise AIUnavailable("The source documents changed. Rebuild the knowledge index before generating explanations.")
            self.chunks = data["chunks"]
            self.fingerprint = data["fingerprint"]
            self.vectors = np.load(RAG_DIR/"rag-vectors.npy",allow_pickle=False)
            self.loaded = True
        except FileNotFoundError:
            raise AIUnavailable("The reference knowledge index is not ready. Run the documented indexing command first.") from None

    def retrieve(self, query, limit=5):
        self.load()
        if query not in self.query_cache:
            client = azure_client()
            try:
                result = client.embeddings.create(model="text-embedding-3-small",input=[query])
                vector = np.asarray(result.data[0].embedding,dtype=np.float32)
                self.query_cache[query] = vector / max(float(np.linalg.norm(vector)),1e-12)
            finally:
                client.close()
        similarities = self.vectors @ self.query_cache[query]
        words = set(re.findall(r"[a-z]{4,}",query.lower()))
        lexical = np.asarray([len(words & set(re.findall(r"[a-z]{4,}",c["text"].lower()))) / max(len(words),1) for c in self.chunks])
        order = np.argsort(-(similarities + .15*lexical))
        # Filter BEFORE limiting, so bibliography continuations cannot consume
        # the five available slots and filtered slots are filled substantively.
        usable={c['id'] for c in filter_reference_passages(self.chunks)}
        candidates=[int(i) for i in order if self.chunks[int(i)]['id'] in usable]
        selected, seen_pages = [], set()
        def append(idx):
            chunk=self.chunks[idx];page=(chunk['source_id'],chunk['page'])
            if page in seen_pages:return
            seen_pages.add(page)
            selected.append({**chunk,'similarity':float(similarities[idx])})
        if 'employee-conversation guidance' in query and candidates:
            # Reserve up to two reasonably relevant substantive guidance pages,
            # then one item-definition page, within the same existing index.
            floor=float(similarities[candidates[0]])-.20
            guidance=[i for i in candidates if float(similarities[i])>=floor and conversation_guidance(self.chunks[i])]
            specific=[i for i in guidance if 'Effective Team Conversations' in self.chunks[i]['title']]
            for idx in (specific+guidance):
                if sum(conversation_guidance(c) for c in selected)>=min(2,limit):break
                append(idx)
            qs=set(re.findall(r'\bQ\d{2}\b',query))
            for idx in candidates:
                if qs & set(re.findall(r'\bQ\d{2}\b',self.chunks[idx]['text'])):
                    append(idx);break
        for idx in candidates:
            if len(selected)>=limit:break
            append(idx)
        return selected[:limit]
