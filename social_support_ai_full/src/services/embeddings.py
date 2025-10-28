from sentence_transformers import SentenceTransformer
import numpy as np, os, json
import redis
MODEL = os.getenv('EMBED_MODEL','sentence-transformers/all-MiniLM-L6-v2')
_embed = SentenceTransformer(MODEL)
REDIS_URL = os.getenv('REDIS_URL','redis://localhost:6379/0')
try:
    redis_client = redis.from_url(REDIS_URL, decode_responses=True)
    USING_REDIS = True
except Exception:
    redis_client = None
    USING_REDIS = False

NAMESPACE = 'ssai:vec:'
INDEX_SET = f"{NAMESPACE}index"

def embed_texts(texts):
    vecs = _embed.encode(texts, show_progress_bar=False, convert_to_numpy=True)
    return [v.tolist() for v in vecs]

def index_document_chunks(application_id, chunks):
    texts = [c['text'] for c in chunks]
    vecs = embed_texts(texts)
    if USING_REDIS:
        pipe = redis_client.pipeline()
        for c, v in zip(chunks, vecs):
            key = NAMESPACE + c['chunk_id']
            pipe.hset(key, mapping={'vector': json.dumps(v), 'text': c['text'], 'source': c.get('source',''), 'meta': json.dumps(c.get('meta',{}))})
            pipe.sadd(INDEX_SET, key)
        pipe.execute()
    else:
        os.makedirs('tmp_index', exist_ok=True)
        for c, v in zip(chunks, vecs):
            path = f"tmp_index/{c['chunk_id']}.json"
            with open(path,'w',encoding='utf-8') as fh:
                json.dump({'vector':v,'text':c['text'],'meta':c.get('meta',{})}, fh)

def retrieve_similar_chunks(query, top_k=5):
    qvec = embed_texts([query])[0]
    results = []
    if USING_REDIS:
        keys = redis_client.smembers(INDEX_SET)
        for raw in keys:
            key = raw
            h = redis_client.hgetall(key)
            if not h:
                continue
            vec = json.loads(h.get('vector'))
            text = h.get('text')
            score = float(np.dot(np.array(vec), np.array(qvec)) / (np.linalg.norm(vec)*np.linalg.norm(qvec)+1e-10))
            results.append({'chunk_id': key.replace(NAMESPACE,''), 'text': text, 'score': score, 'source': h.get('source')})
        results = sorted(results, key=lambda x: x['score'], reverse=True)[:top_k]
        return results
    else:
        import glob
        for path in glob.glob('tmp_index/*.json'):
            with open(path,'r',encoding='utf-8') as fh:
                obj = json.load(fh)
            vec = np.array(obj['vector'])
            score = float(np.dot(vec, np.array(qvec)) / (np.linalg.norm(vec)*np.linalg.norm(qvec)+1e-10))
            results.append({'chunk_id': path, 'text': obj['text'], 'score': score})
        results = sorted(results, key=lambda x: x['score'], reverse=True)[:top_k]
        return results
