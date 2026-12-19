import sys,json,datetime
from urllib.parse import parse_qs,urlparse
from playwright.sync_api import sync_playwright as P
# login e nuvem, com um Supabase de mentira. Uso: python testes/nuvem.py ARQUIVO_DA_LOJA.json SUPABASE_JS
import re
H=re.sub(r"NUVEM=\{url:'[^']*',chave:'[^']*'\}","NUVEM={url:'https://teste.supabase.co',chave:'publica'}",open('index.html').read());assert 'teste.supabase.co' in H
DB={};FT=[];ON=[True];EQ={'u1':{'nome':'Jeane','papel':'dona'},'u2':{'nome':'Edimilson','papel':'suporte'}};US={'jeane@x.com':'u1','ed@x.com':'u2','fora@x.com':'u9'}
agora=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
def api(rt):
  q=rt.request;h={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*','access-control-expose-headers':'*'};f=lambda st,b=None:rt.fulfill(status=st,headers=h,json=b)
  if q.method=='OPTIONS':return rt.fulfill(status=204,headers=h)
  if not ON[0]:return rt.abort()
  u=q.url;tk=q.headers.get('authorization','')[7:]
  if '/auth/v1/token' in u:
    b=q.post_data_json;i=US.get(b.get('email'))
    if not i or b['password']!='senha-boa':return f(400,{'code':'invalid_credentials','msg':'Invalid login credentials'})
    t=int(datetime.datetime.now().timestamp())+3600
    return f(200,{'access_token':i,'refresh_token':'r','token_type':'bearer','expires_in':3600,'expires_at':t,'user':{'id':i,'aud':'authenticated','email':b['email'],'app_metadata':{},'user_metadata':{},'created_at':agora()}})
  if '/auth/v1/' in u:return f(200,{})
  if '/rest/v1/equipe' in u:return f(200,[EQ[tk]] if tk in EQ else [])
  if tk not in EQ:return f(403,{'code':'42501','message':'rls'})
  if '/storage/v1/object/fotos/' in u:
    FT.append((q.headers.get('content-type'),len(q.post_data_buffer or b'')));return f(200,{'Key':'fotos/x','Id':'1'})
  if 'auditoria_ler' in u:
    if EQ[tk]['papel']!='dona':return f(403,{'code':'42501','message':'só a dona'})
    return f(200,[{'n':2,'quando':agora(),'nome':'Claudia','acao':'alteração','colecao':'vendas','id':'v1','antes':{'cliente':'Ana','pago':0},'depois':{'cliente':'Ana','pago':5000}},{'n':1,'quando':agora(),'nome':'Jeane','acao':'inclusão','colecao':'clientes','id':'c1','antes':None,'depois':{'nome':'Bia'}}])
  if 'carregar_loja' in u:
    if DB:return f(400,{'code':'P0001','message':'a loja já tem dados'})
    for c,o in q.post_data_json['dados'].items():
      for i,d in o.items():DB[c,i]=(d,agora())
    return f(200,len(DB))
  if q.method=='GET':
    o=int(parse_qs(urlparse(u).query).get('offset',['0'])[0]);a=[{'colecao':c,'id':i,'dados':d,'atualizado_em':t} for (c,i),(d,t) in sorted(DB.items())];return f(200,a[o:o+1000])
  b=q.post_data_json
  for x in b if isinstance(b,list) else [b]:DB[x['colecao'],x['id']]=(x['dados'],agora())
  return f(201,[{'atualizado_em':agora()}])
with P() as p:
  br=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--lang=pt-BR']);er=[]
  def novo(semente=None):
    c=br.new_context(viewport={'width':390,'height':760});c.route('http://localhost/**',lambda r:r.fulfill(body=H,content_type='text/html'));c.route('https://teste.supabase.co/**',api);c.route('https://cdn.jsdelivr.net/npm/@supabase/**',lambda r:r.fulfill(body=open(sys.argv[2]).read(),content_type='application/javascript',headers={'access-control-allow-origin':'*'}))
    g=c.new_page();g.on('pageerror',lambda e:er.append(str(e)));g.goto('http://localhost/')
    if semente:g.evaluate("d=>localStorage.setItem('cefit-dados',d)",semente);g.reload()
    g.wait_for_selector('#en:not([hidden])',timeout=8000);return g
  def entra(g,e,s='senha-boa'):g.fill('#e1',e);g.fill('#e2',s);g.click('#e4');g.wait_for_timeout(800)
  nv=lambda:len([k for k in DB if k[0]=='vendas'])
  g=novo();g.screenshot(path='dados/telas/n1.png');assert g.is_hidden('#grade') and g.is_hidden('nav')
  entra(g,'jeane@x.com','errada');print(g.inner_text('#e3'));entra(g,'fora@x.com');print(g.inner_text('#e3'))
  entra(g,'jeane@x.com');assert g.is_visible('#ab') and g.is_hidden('#w4');g.set_input_files('#lf',sys.argv[1]);g.wait_for_timeout(900)
  print(g.inner_text('#vn'),'|',g.inner_text('#lt'),'|',len(DB));assert g.is_hidden('#l1') and g.is_hidden('#l2');g.wait_for_timeout(4500);g.screenshot(path='dados/telas/n2.png')
  g.evaluate("location.hash='estoque'");g.wait_for_timeout(200);assert 'modelos' in g.inner_text('#eqn') and g.is_visible('#eqn');g.evaluate("location.hash='vender'");g.wait_for_timeout(200)
  g.click('#mb');assert g.is_visible('#hx');g.click('#hx');g.wait_for_timeout(500);h=g.inner_text('#hl');assert 'Claudia' in h and 'R$' in h and 'Bia' in h,h;g.fill('#hq','bia');assert g.locator('#hl .hi').count()==1;g.screenshot(path='dados/telas/n4.png');g.click('[data-x]');print('historico ok')
  g.click('#mb');g.click('#mcat');g.wait_for_timeout(200);assert g.input_value('#cl0').endswith('?catalogo');g.click('[data-x]')
  g.evaluate("location.hash='estoque'");g.wait_for_timeout(300);ed=g.locator('#el .li [data-ed]').first;ed.click();g.wait_for_timeout(300);nome=g.input_value('#a1')
  g.set_input_files('#af','dados/foto-teste.jpg');g.wait_for_timeout(1500);assert g.locator('#afv img').count()==1 and FT and FT[0][0].startswith(('image/jpeg','multipart')) and FT[0][1]<400000,FT;g.screenshot(path='dados/telas/foto.png');g.click('#fp .p');g.wait_for_timeout(600)
  com=[(k,d.get('desc')) for (c,k),(d,_) in DB.items() if c=='produtos' and d.get('foto')];print('fotos:',len(com),com[:3]);assert com and all(x[1].lower().strip()==nome.lower().strip() for x in com)
  assert g.locator('#el img.ft').count()>=1;print('foto ok');g.evaluate("location.hash='vender'");g.wait_for_timeout(200)
  o=novo();entra(o,'ed@x.com');o.click('#mb');assert o.is_hidden('#hx');o.keyboard.press('Escape');o.evaluate("location.hash='vendas'");o.wait_for_timeout(200);n=nv();t=o.locator('#wl .li').first.inner_text()
  def vende():g.click('#grade button');g.select_option('#cv','Jeane');g.fill('#cc','Cliente Teste');g.click('#fin');g.wait_for_timeout(400)
  vende();assert nv()==n+1;g.click('[data-x]');o.evaluate("document.dispatchEvent(new Event('visibilitychange'))");o.wait_for_timeout(600);assert 'Cliente Teste' in o.locator('#wl .li').first.inner_text();print('a outra pessoa viu a venda')
  ON[0]=False;vende();print(g.inner_text('#ts'),'|',g.inner_text('#lt'));assert nv()==n+1 and g.locator('.ci').count()==1;ON[0]=True;g.click('#fin');g.wait_for_timeout(400);assert nv()==n+2;g.click('[data-x]')
  g.reload();g.wait_for_timeout(900);assert g.is_visible('#grade'),'nao manteve o login';assert g.inner_text('#mb')=='Jeane' and g.is_hidden('#lo');g.click('#mb');g.click('#l5');g.wait_for_timeout(900);assert g.is_visible('#en') and g.is_hidden('#grade');print('saiu')
  DB.clear();loc=json.load(open(sys.argv[1]))['dados'];x=novo(json.dumps(loc));entra(x,'jeane@x.com');assert x.is_visible('#w4');x.click('#w4');x.wait_for_timeout(900);assert x.is_visible('#grade');print('aproveitou o aparelho:',len(DB),'largura',x.evaluate('document.documentElement.scrollWidth'),'ERROS',er)
