import os,json,re
from playwright.sync_api import sync_playwright as P
# versao do GitHub Pages: sem Claude, dados no navegador. Uso: python testes/local.py ARQUIVO_DA_LOJA.json
import sys,threading,http.server,functools
# testa o modo sem nuvem, em uma copia da pagina
os.makedirs('dados/sem-nuvem',exist_ok=True);open('dados/sem-nuvem/index.html','w').write(re.sub(r"NUVEM=\{[^}]*\}","NUVEM={url:'',chave:''}",open('index.html').read()))
H=functools.partial(type('Q',(http.server.SimpleHTTPRequestHandler,),{'log_message':lambda *a:None}),directory='dados/sem-nuvem')
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
U=f'http://127.0.0.1:{srv.server_port}/index.html'
with P() as p:
  br=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);cx=br.new_context(viewport={'width':390,'height':800},accept_downloads=True);pg=cx.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)))
  pg.goto(U);pg.wait_for_timeout(400);pg.screenshot(path='dados/telas/l1.png')
  ruim='dados/ruim.json';open(ruim,'w').write('{"sistema":"cefit","dados":{"movs":{"a":{"q":"<img>","tipo":"entrada"}}}}')
  pg.set_input_files('#lf',ruim);pg.wait_for_timeout(200);assert 'não é a planilha' in pg.inner_text('#w3')
  open('dados/x.xlsx','w').write('PK')
  LIB=os.environ.get('EXCELJS')
  if LIB: cx.route('https://cdn.jsdelivr.net/**',lambda r:r.fulfill(body=open(LIB).read(),content_type='application/javascript',headers={'access-control-allow-origin':'*'}))
  pg.set_input_files('#lf','dados/x.xlsx');pg.wait_for_timeout(1500);print(pg.inner_text('#w3'))
  if len(sys.argv)>2:
    q=cx.new_page();q.on('pageerror',lambda e:er.append(str(e)));q.goto(U);q.set_input_files('#lf',sys.argv[2]);q.wait_for_selector('#lo:not([hidden])');q.wait_for_timeout(300)
    n=json.loads(q.evaluate("localStorage.getItem('cefit-dados')"))['base'];a=json.load(open(sys.argv[1]))['dados']['base']
    for k in a:
      A,B=a[k]['itens'],n[k]['itens'];dif=[(x,y) for x,y in zip(A,B) if x!=y];print('planilha x carga:',k,len(A),len(B),'diferentes',len(dif),dif[:3]);assert len(A)==len(B) and not dif
    q.evaluate('localStorage.clear()');q.close();pg.reload();pg.wait_for_timeout(300)
  pg.set_input_files('#lf',sys.argv[1]);pg.wait_for_timeout(500);print(pg.inner_text('#vn'),'|',pg.inner_text('#lt'));assert pg.is_hidden('#l3');pg.screenshot(path='dados/telas/l2.png')
  go=lambda h:(pg.evaluate("h=>location.hash=h",h),pg.wait_for_timeout(200))
  go('receber');rt=pg.inner_text('#rt');print(rt)
  go('vender');pg.click('#grade button');pg.select_option('#cv','Jeane');pg.fill('#cc','Teste');pg.click('[data-f="A prazo"]');pg.click('#fin');pg.wait_for_timeout(200);pg.click('[data-x]')
  go('receber');n=pg.inner_text('#rt');assert n!=rt;pg.reload();pg.wait_for_timeout(500);assert pg.inner_text('#rt')==n,'nao guardou'
  with pg.expect_download() as d: pg.click('#l1')
  d.value.save_as('dados/copia.json');print(pg.inner_text('#lt'))
  o=cx.new_page();o.goto(U+'#receber');o.wait_for_timeout(500);assert o.inner_text('#rt')==n
  pg.click('#l2');pg.click('#l2');pg.set_input_files('#lf',sys.argv[1]);pg.wait_for_timeout(400);assert pg.inner_text('#rt')==rt;o.wait_for_timeout(200);assert o.inner_text('#rt')==rt,'outra aba'
  go('estoque')
  with pg.expect_download() as d: pg.click('#bx1')
  print(d.value.suggested_filename)
  c2=br.new_context().new_page();c2.goto(U+'#receber');c2.wait_for_timeout(300);c2.set_input_files('#lf','dados/copia.json');c2.wait_for_timeout(400);assert c2.inner_text('#rt')==n,'outro aparelho'
  c3=br.new_context().new_page();c3.goto(U);c3.wait_for_timeout(300);c3.click('#w2');c3.wait_for_timeout(300);print(c3.inner_text('#av'))
  # copia automatica, com um GitHub de mentira
  import base64,re
  G={'arq':{},'priv':True,'ok':True,'n':0}
  def api(rt):
    q=rt.request;h={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*'};f=lambda st,b={}:rt.fulfill(status=st,headers=h,json=b)
    if q.method=='OPTIONS':return rt.fulfill(status=204,headers=h)
    if not G['ok']:return rt.abort()
    if q.headers.get('authorization')!='Bearer github_pat_certo':return f(401)
    u=q.url.split('cefit-dados')[1]
    if u=='':return f(200,{'private':G['priv']})
    if q.method=='GET':return f(200,G['arq'][u]) if u in G['arq'] else f(404)
    b=q.post_data_json
    if u in G['arq'] and G['arq'][u]['sha']!=b.get('sha'):return f(409)
    G['n']+=1;G['arq'][u]={'sha':'s%d'%G['n'],'content':b['content']};return f(200,{'content':{'sha':'s%d'%G['n']}})
  def novo():
    c=br.new_context(viewport={'width':390,'height':800});c.route('https://api.github.com/**',api);g=c.new_page();g.on('pageerror',lambda e:er.append(str(e)));g.goto(U+'?copia');g.set_input_files('#lf',sys.argv[1]);g.wait_for_selector('#lo:not([hidden])');g.wait_for_timeout(200);return g
  def liga(g,n,c):g.click('#l3');g.fill('#g1',n);g.fill('#g2',c);g.click('#fg .p');g.wait_for_timeout(500)
  g=novo();liga(g,'Jeane PC','errado');print(g.inner_text('#g3'));g.click('[data-x]')
  G['priv']=False;liga(g,'Jeane PC','github_pat_certo');print(g.inner_text('#g3'));assert not G['arq'];g.click('[data-x]');G['priv']=True
  liga(g,'Jeane PC','github_pat_certo');print(g.inner_text('#lt'));assert G['n']==1 and list(G['arq'])==['/contents/aparelhos/jeane-pc.json']
  def vende(g):g.evaluate("location.hash='vender'");g.wait_for_timeout(150);g.click('#grade button');g.select_option('#cv','Jeane');g.click('#fin');g.wait_for_timeout(300);g.click('[data-x]')
  rem=lambda:json.loads(base64.b64decode(G['arq']['/contents/aparelhos/jeane-pc.json']['content']))['dados']
  v0=len(rem()['vendas']);vende(g);print(g.inner_text('#lt'));g.wait_for_timeout(5000);assert len(rem()['vendas'])==v0+1;print('foi sozinho:',g.inner_text('#lt'));g.screenshot(path='dados/telas/g1.png')
  G['ok']=False;vende(g);g.wait_for_timeout(5000);print(g.inner_text('#lt'));assert len(rem()['vendas'])==v0+1;G['ok']=True;g.reload();g.wait_for_timeout(1200);assert len(rem()['vendas'])==v0+2,'nao reenviou';print(g.inner_text('#lt'))
  G['arq']['/contents/aparelhos/jeane-pc.json']['sha']='perdido';vende(g);g.wait_for_timeout(5000);assert len(rem()['vendas'])==v0+3
  o=novo();liga(o,'jeane pc','github_pat_certo');print(o.inner_text('#g3'));o.screenshot(path='dados/telas/g2.png');assert len(rem()['vendas'])==v0+3;o.click('#g6');o.wait_for_timeout(700);assert len(json.loads(o.evaluate("localStorage.getItem('cefit-dados')"))['vendas'])==v0+3
  vende(g);g.wait_for_timeout(5000);print('mesmo nome:',g.inner_text('#lt'))
  g.click('#l3');g.click('#g5');assert g.evaluate("localStorage.getItem('cefit-git')") is None
  print('largura',pg.evaluate('document.documentElement.scrollWidth'),'ERROS',er)
