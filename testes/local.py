import os,json
from playwright.sync_api import sync_playwright as P
# versao do GitHub Pages: sem Claude, dados no navegador. Uso: python testes/local.py ARQUIVO_DA_LOJA.json
import sys,threading,http.server,functools
H=functools.partial(type('Q',(http.server.SimpleHTTPRequestHandler,),{'log_message':lambda *a:None}),directory='.')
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
  pg.set_input_files('#lf',sys.argv[1]);pg.wait_for_timeout(500);print(pg.inner_text('#vn'),'|',pg.inner_text('#lt'));pg.screenshot(path='dados/telas/l2.png')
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
  print('largura',pg.evaluate('document.documentElement.scrollWidth'),'ERROS',er)
