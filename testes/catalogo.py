import json,sys
from urllib.parse import unquote
from playwright.sync_api import sync_playwright as P
# catálogo público: agrupa por modelo, só tamanhos com estoque, pedido pelo WhatsApp, sem custo
A=[{'id':'p1','desc':'Top preto','tam':'M','sec':'Feminina','preco':5000,'foto':None,'est':1},{'id':'p2','desc':'Top preto','tam':'P','sec':'Feminina','preco':5000,'foto':'p2-x.jpg','est':2},
   {'id':'p3','desc':'Bermuda azul','tam':'G','sec':'Masculina','preco':3499,'foto':None,'est':1},{'id':'p4','desc':'Meia','tam':'Único','sec':'Acessórios','preco':900,'foto':None,'est':5}]
H=open('index.html').read();er=[];vistos=[]
def api(rt):
  h={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*'}
  if rt.request.method=='OPTIONS':return rt.fulfill(status=204,headers=h)
  vistos.append(rt.request.url);return rt.fulfill(status=200,headers=h,json=A)
with P() as p:
  br=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
  for w in(390,1100):
    c=br.new_context(viewport={'width':w,'height':850});c.route('http://localhost/**',lambda r:r.fulfill(body=H,content_type='text/html'));c.route('https://chfpamsfyjzyahtkrrqz.supabase.co/rest/**',api)
    c.route('https://chfpamsfyjzyahtkrrqz.supabase.co/storage/**',lambda r:r.fulfill(body=open('dados/foto-teste.jpg','rb').read(),content_type='image/jpeg'))
    c.route('https://cdn.jsdelivr.net/**',lambda r:r.abort())
    g=c.new_page();g.on('pageerror',lambda e:er.append(str(e)));g.goto('http://localhost/?catalogo');g.wait_for_timeout(800)
    T=lambda s:g.inner_text(s).replace('\xa0',' ')
    assert g.is_hidden('#e1') and g.is_hidden('nav'),'mostrou o sistema'
    assert g.locator('.cc').count()==3,g.locator('.cc').count();assert '3 modelos' in T('#k-cn')
    assert g.locator('.cc').first.inner_text().startswith('Top preto'),'com foto primeiro'
    t=g.locator('.cc').first.locator('.tm button').all_inner_texts();assert t==['P','M'],t
    assert 'custo' not in T('.cv main').lower()
    g.locator('#k-cs button',has_text='Masculina').click();assert g.locator('.cc').count()==1;g.locator('#k-cs button',has_text='Tudo').click()
    g.fill('#k-cq','meia');assert g.locator('.cc').count()==1;g.fill('#k-cq','')
    assert g.is_hidden('#k-cb')
    g.click('[data-i="p2"]');g.click('[data-i="p2"]');g.click('[data-i="p2"]');assert g.locator('[data-i="p2"] b').count()==0,'passou do estoque'
    g.click('[data-i="p2"]');g.click('[data-i="p3"]');assert g.is_visible('#k-cb') and '2 peças' in T('#k-ct') and 'R$ 84,99' in T('#k-ct'),T('#k-ct')
    g.screenshot(path=f'dados/telas/cat-{w}.png',full_page=False)
    g.click('#k-cp');g.wait_for_timeout(200);g.fill('#k-cnm','Maria');u=unquote(g.get_attribute('#k-cz','href'))
    print(u);assert u.startswith('https://wa.me/558199495512?text=') and 'Top preto, tam. P' in u and 'Bermuda azul, tam. G' in u and 'Total: R$' in u and 'Maria' in u
    g.click('[data-a="p3"]');assert g.input_value('#k-cnm')=='Maria' and g.locator('.pi').count()==2
    g.screenshot(path=f'dados/telas/catp-{w}.png');g.click('[data-m="p3"]');assert g.locator('.pi').count()==1
    print('largura',g.evaluate('document.documentElement.scrollWidth'))
  assert all('rpc/catalogo' in v for v in vistos),vistos
  print('ERROS',er)
