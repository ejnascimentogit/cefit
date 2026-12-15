import sys,openpyxl,re,json,collections,datetime
s=openpyxl.load_workbook(sys.argv[1],data_only=True).worksheets[0]
def cor(c):
  f=c.font.color
  if f is None: return ''
  return str(f.rgb)[2:] if f.type=='rgb' and isinstance(f.rgb,str) else (f"t{f.theme}" if f.type=='theme' else '')
def cents(v): return round(float(v or 0)*100)
FIX={'VEMERLHO':'VERMELHO','TURQUEZA':'TURQUESA','MARRON':'MARROM','PLUZ':'PLUS','POLIAM ':'POLIAMIDA ','CHAMPANHE':'CHAMPANHE','AZULMAR':'AZUL MARINHO','AZULM ':'AZUL MARINHO ','AZUL MAR ':'AZUL MARINHO ','MARINH ':'MARINHO ','VERDMIL':'VERDE MILITAR','NIIKE':'NIKE','AZUK':'AZUL','CINZACLARO':'CINZA CLARO','SPORT SPORT':'SPORT','CONJ ':'CONJUNTO ','C/BOLSO':'C/ BOLSO','SHORT DUP ':'SHORT DUPLO ','FURAD ':'FURADINHO ','MASC ':'MASCULINO ','FEM ':'FEMININA ','EVANG ':'EVANGÉLICO '}
forn=None;sec='Feminina';itens=[];vazias=0;desp=[]
for r in range(1,305):
  v=[s.cell(r,c).value for c in range(1,12)]
  if r==2 or v[0]=='DATA COMPRA':
    forn=re.split(r'\(0?81\)',v[2])[0].strip(); continue
  if v[0]=='MODA MASCULINA': sec='Masculina';continue
  if r>=274:
    desp.append(dict(desc=v[2].strip(),valor=cents(v[5]),quem=str(v[6] or '').strip().title(),qtd=v[4] or 1));continue
  if not v[2] or 'TOTAL POR' in v[2] or r>=271: continue
  if v[4] is None and v[6] is None: vazias+=1;continue
  q=int(v[4] or 1);custo,preco=cents(v[5]),cents(v[6])
  if r==257: custo=round(custo/q)
  if r>=261 and q>1: custo=round(custo/q);preco=round(preco/q)
  d=re.sub(r'\s+',' ',v[2].strip())
  m=re.search(r'\(\s*(PP|P|M|G|GG|G1|G2)\s*\)\s*$|\s(P|M|G|GG)$',d)
  tam=(m.group(1) or m.group(2)) if m else ''
  if m:d=d[:m.start()].strip()
  m=re.search(r'TAM/ ?ÚNICO',d)
  if m: tam='Único';d=d[:m.start()].strip()
  d+=' '
  for a,b in FIX.items(): d=d.replace(a,b)
  d=re.sub(r'\s+',' ',d).strip()
  ci=cor(s.cell(r,9)); cr=cor(s.cell(r,3)); cl=str(v[8]).strip() if v[8] else None
  st='disp'
  if cl=='PERMUTA': st='permuta'
  elif cl: st={'FF0000':'falta','0070C0':'pago','00B0F0':'pago'}.get(ci,'?'+ci)
  itens.append(dict(r=r,data=v[0].strftime('%Y-%m-%d') if v[0] else None,ref=str(v[1] or ''),desc=d,tam=tam,forn=forn,sec='Acessórios' if r>=239 else sec,q=q,custo=custo,preco=preco,st=st,cli=cl,vend=(v[9] or '').strip().title(),verde=cr=='00B050',obs=v[10]))
if __name__=='__main__':
  c=collections.Counter();val=collections.Counter()
  for i in itens:
    q=i['q']
    if i['r']==264: c['falta']+=1;val['falta']+=i['preco'];i=dict(i,st='disp');q=6
    c[i['st']]+=q;val[i['st']]+=q*i['preco'];val['custo_'+i['st']]+=q*i['custo']
  print(len(itens),c,{k:v/100 for k,v in val.items()},'vazias',vazias)
  print('desp',sum(d['valor'] for d in desp)/100,collections.Counter({k:sum(d['valor'] for d in desp if d['quem']==k)/100 for k in {d['quem'] for d in desp}}))
  print('semcusto',[(i['r'],i['desc']) for i in itens if not i['custo']], 'verdes disp',sum(i['q'] for i in itens if i['verde'] and i['st']=='disp' and i['r']!=264))
  cl=collections.defaultdict(lambda:[0,0])
  for i in itens:
    if i['st'] in('falta','pago'): cl[i['cli']][i['st']=='pago']+=i['preco']*(1 if i['r']==264 else i['q'])
  for k,v in sorted(cl.items(),key=lambda x:-x[1][0]): print(k,v)
  for d in sorted({(i['sec'],i['desc'],i['tam']) for i in itens}): print(d)
