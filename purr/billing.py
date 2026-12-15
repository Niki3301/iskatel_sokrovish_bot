"""Only signed SDK purchases can credit transferable currency."""
import base64,hashlib,hmac,json,os
import realm,storage
PRODUCT='purr_gold_250'
def available():
    return bool(storage.URL and os.getenv('PURR_YA_SECRET'))
def credit(c,s,signature):
    if not available() or not isinstance(signature,str):raise ValueError()
    sign,data=signature.split('.')
    raw=base64.b64decode(data,validate=True)
    expected=hmac.digest(os.environ['PURR_YA_SECRET'].encode(),raw,'sha256')
    if not hmac.compare_digest(base64.b64decode(sign,validate=True),expected):raise ValueError()
    body=json.loads(raw)
    if not isinstance(body,dict) or body.get('algorithm')!='HMAC-SHA256':raise ValueError()
    rows=body.get('data')
    consumed=[]
    for item in rows if isinstance(rows,list) else [rows]:
        if not isinstance(item,dict):raise ValueError()
        product=item.get('product') or {}
        if not isinstance(product,dict):raise ValueError()
        if (product.get('id') or item.get('productID'))!=PRODUCT:continue
        if item.get('developerPayload')!=s['public_id'] or item.get('errorCode'):continue
        if item.get('status') not in (None,'success','waiting','paid'):continue
        token=item.get('token') or item.get('purchaseToken')
        if not isinstance(token,str) or not 1<=len(token)<=512:raise ValueError()
        key=hashlib.sha256(token.encode()).hexdigest()
        new=c.execute('INSERT INTO receipts VALUES (?,?,?) ON CONFLICT DO NOTHING',(key,s['public_id'],PRODUCT))
        if new.rowcount:
            s['coins']+=250
            realm.note(s,'payment','Лавка','Пополнение · 250 монет',{},coins=250)
        elif c.execute('SELECT actor FROM receipts WHERE id=?',(key,)).fetchone()[0]!=s['public_id']:raise ValueError()
        consumed.append(token)
    return consumed
