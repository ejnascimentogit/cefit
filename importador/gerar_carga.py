import json,re,os,collections
from ler_planilha import itens,desp
def nome(d):
  d=re.sub(r'^((?:CAMISA|BERMUDA|REGATA)\b.*?)MASCULINO',r'\1MASCULINA',d).replace('MASCULINA A AZUL','MASCULINA AZUL').replace('SHORT PLUS SHORT','SHORT PLUS').replace('TERMICA','TÉRMICA').replace('LIMAO','LIMÃO').replace('LILAS','LILÁS').replace('C/SHORT','C/ SHORT').replace('C/FRISO','C/ FRISO').replace('S/BOLSO','S/ BOLSO').replace('PEROLA','PÉROLA')
  d=d.lower();d=d[0].upper()+d[1:]
  for a in('adidas','nike','pernambuco'): d=re.sub(r'\b'+a+r'\b',a.capitalize(),d)
  return d.replace(' bb',' BB')
os.makedirs('dados',exist_ok=True)
P={};mv=[];V=collections.OrderedDict()
for i in itens:
  k=(i['sec'],i['desc'],i['tam'],i['forn'],i['ref'])
  p=P.get(k)
  if not p: p=P[k]=dict(id='p%03d'%(len(P)+1),cod='CF%04d'%(len(P)+1),desc=nome(i['desc']),tam=i['tam'],ref=i['ref'],forn=i['forn'],sec=i['sec'],custo=i['custo'],preco=i['preco'],ini=0,data=i['data'],inc=False,ean='')
  p['ini']+=i['q'];p['preco']=max(p['preco'],i['preco'])
  disp=i['st']=='disp' or i['r']==264
  if disp: p['custo']=i['custo'];p['inc']=p['inc'] or i['verde'] or not i['custo'] or not i['preco']
  if i['st']=='permuta': mv.append(dict(id='m%02d'%(len(mv)+1),tipo='saida',motivo='Permuta',pid=p['id'],q=i['q'],data=None,obs='Da planilha'))
  elif i['st']!='disp':
    q=1 if i['r']==264 else i['q']
    vk=(i['cli'],i['vend'],i['st'])
    v=V.setdefault(vk,dict(id='v%02d'%(len(V)+1),cliente=i['cli'].title(),vend=i['vend'],data=None,itens=[],desc=0,pago=0,forma='Não informado',obs='Da planilha'))
    v['itens'].append(dict(pid=p['id'],nome=p['desc'],tam=p['tam'],q=q,preco=i['preco'],custo=i['custo'],dev=0))
    if i['r']==43: v['obs']='Da planilha. Levou só o short do conjunto; conferir o valor cobrado, veio o preço do conjunto inteiro.'
    if i['st']=='pago': v['pago']+=q*i['preco']
P['x']=dict(id='p%03d'%(len(P)+1),cod='CF%04d'%(len(P)+1),desc='Top azul marinho (sobrou do conjunto c/ short duplo)',tam='G',ref='960',forn='LUCA MODA FITNESS',sec='Feminina',custo=0,preco=0,ini=1,data='2026-08-21',inc=True,ean='')
prods=list(P.values());vs=list(V.values())
D=[dict(id='d%02d'%(n+1),data=None,**{k:(nome(d[k].upper()) if k=='desc' else d[k]) for k in('desc','valor')},quem=d['quem'].replace('?','Não informado')) for n,d in enumerate(desp)]
for n,x in(('produtos',prods),('vendas',vs),('movs',mv),('despesas',D)): json.dump({'itens':x},open('dados/'+n+'.json','w'),ensure_ascii=False)
est={p['id']:p['ini'] for p in prods}
for v in vs:
  for i in v['itens']: est[i['pid']]-=i['q']
for m in mv: est[m['pid']]-=m['q']
print(len(prods),len(vs),'disp',sum(est.values()),'venda',sum(est[p['id']]*p['preco'] for p in prods)/100,'custo',sum(est[p['id']]*p['custo'] for p in prods)/100,'neg',[k for k,e in est.items() if e<0])
t=sum(i['q']*i['preco'] for v in vs for i in v['itens']);print('vendido',t/100,'pago',sum(v['pago'] for v in vs)/100,'lucro',(t-sum(i['q']*i['custo'] for v in vs for i in v['itens']))/100,'inc',sum(est[p['id']] for p in prods if p['inc']),sum(1 for p in prods if p['inc']))
