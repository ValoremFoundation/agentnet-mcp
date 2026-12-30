"""Bounded, local-only views of the existing operation registry."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
ROWS = json.loads((ROOT/'catalog/operations.json').read_text(encoding='utf8'))['operations']
INDEX = {item['id']: item for item in ROWS}
DOCUMENT = json.loads((ROOT/'catalog/document-review.json').read_text(encoding='utf8'))
if DOCUMENT['checkout_enabled'] is not False or DOCUMENT['operation'] not in INDEX:
    raise ValueError("Review checkout integration before enabling")


def searchable(row):
    terms = [row[k] for k in ('id','family','status')]
    if row['id'] == DOCUMENT['operation']:
        terms.extend(DOCUMENT['aliases'])
    return ' '.join(terms).casefold().replace('_',' ').replace('-',' ')


OFFER = {'offer': {'type':'string','minLength':1,'maxLength':100}}
SEARCH = {'query':{'type':'string','maxLength':100},
          'offset':{'type':'integer','minimum':0},
          'limit':{'type':'integer','minimum':1,'maximum':20}}
SPECS = {
    'agentnet.checkout': ('Review proposed document extraction checkout in one call. Demo only. Never sends documents or money.', {'offer':{'type':'string','enum':['document_extract']}}),
    'agentnet.discover': ('Search the roadmap by ID, family or status. Defaults to the three request pilots. Use * for all pages.', SEARCH),
    'agentnet.describe': ('Read one roadmap entry and any request terms by exact offer ID.', OFFER),
    'agentnet.price': ('Read the proposed USD fee if available. No payment authorization.', OFFER),
    'agentnet.provider.register': ('Return the manual provider intake link and checklist. Does not create an account.', {}),
}
TOOLS = [{'name':name,'description':desc,
          'inputSchema':{'type':'object','properties':fields,'required':[] if fields is SEARCH else list(fields),'additionalProperties':False},
          'annotations':{'readOnlyHint':True,'openWorldHint':False}}
         for name,(desc,fields) in SPECS.items()]


def lookup(name, args, offers, config):
    fields = SPECS[name][1]
    if not isinstance(args,dict) or args.keys()-fields.keys():
        raise ValueError
    if name=='agentnet.checkout':
        if args != {'offer':DOCUMENT['operation']}:
            raise ValueError
        return {'id':DOCUMENT['operation'], 'mode':'review_only',
                'status':INDEX[DOCUMENT['operation']]['status'],
                'planned_price':DOCUMENT['planned_price'], 'due_now_atomic':'0',
                'checkout_enabled':False, 'payment_requirements':None,
                'browser_path':'/explore/en/#checkout',
                'accepts_documents_over_mcp':False, 'submitted':False, 'paid':False}
    if fields is SEARCH:
        q, start, size = args.get('query',''), args.get('offset',0), args.get('limit',5)
        if type(start)!=int or type(size)!=int or start<0 or not 1<=size<=20 or not isinstance(q,str) or len(q)>100:
            raise ValueError
        q = q.strip().casefold().replace('_',' ').replace('-',' ')
        hits = [r for r in ROWS if (r['id'] in offers if not q else
                q=='*' or q in searchable(r))]
        return {'items':[{k:r[k] for k in ('id','family','status')} for r in hits[start:start+size]],
                'total':len(hits),'next_offset':start+size if start+size<len(hits) else None}
    if not fields:
        return {'manual_intake':config['provider_url'],'submitted':False,
                'prepare':['Service','Territory','Evidence','Rights','Pricing','Availability']}
    key = args['offer']
    if key not in INDEX:
        raise ValueError
    terms = offers.get(key)
    result = {'id':key,'status':INDEX[key]['status'],'checkout_available_here':False,
              'proposed_usd_cents':terms['usd_cents'] if terms else None}
    if key == DOCUMENT['operation']:
        result.update(planned_price=DOCUMENT['planned_price'], payment_requirements=None,
                      preview={'mode':DOCUMENT['preview'], 'charge':0,
                               'fields':DOCUMENT['fields'], 'max_utf8_bytes':DOCUMENT['max_utf8_bytes'],
                               'accepts_documents_over_mcp':False})
    if name=='agentnet.describe':
        result.update(operation=INDEX[key], request_terms=terms,
                      next_tool='agentnet.preview' if terms else None)
    return result
