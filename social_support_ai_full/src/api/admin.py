from fastapi import APIRouter, HTTPException, Body
from src.services.redis_client import redis_client
import json

router = APIRouter(prefix='/admin')
REVIEW_QUEUE = 'ssai:review:queue'
APPLICATION_HASH = 'ssai:applications'

@router.get('/review/next')
def get_next_review():
    item = redis_client.rpop(REVIEW_QUEUE)
    if not item:
        return {'status':'empty'}
    obj = json.loads(item)
    app_id = obj['application_id']
    rec = redis_client.hget(APPLICATION_HASH, app_id)
    if not rec:
        raise HTTPException(status_code=404, detail='Application record not found')
    return json.loads(rec)

@router.post('/review/submit')
def submit_review(application_id: str = Body(...), reviewer: str = Body(...), override_label: int = Body(...), notes: str = Body('')):
    rec = redis_client.hget(APPLICATION_HASH, application_id)
    if not rec:
        raise HTTPException(status_code=404, detail='Application not found')
    record = json.loads(rec)
    review_entry = {'application_id': application_id, 'reviewer': reviewer, 'override_label': int(override_label), 'notes': notes}
    redis_client.rpush('ssai:reviews', json.dumps(review_entry))
    record['human_review'] = review_entry
    record['final_decision'] = override_label
    redis_client.hset(APPLICATION_HASH, application_id, json.dumps(record))
    redis_client.lpush('ssai:training:queue', json.dumps({'application_id': application_id, 'label': override_label}))
    return {'status':'saved'}
