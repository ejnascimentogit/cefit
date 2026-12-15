import json,os
os.makedirs('dados/telas',exist_ok=True)
from playwright.sync_api import sync_playwright as P
b={n:json.load(open('dados/'+n+'.json')) for n in('produtos','vendas','movs','despesas')}
mock="""const B=%s,st={base:B},L=[];const snap=c=>({docs:Object.entries(st[c]||{}).map(([id,d])=>({id,data:()=>d})),metadata:{fromCache:false}});
window.claude={use:async n=>n!='db'?{save:async f=>window.F=f}:{doc:p=>({set:async d=>{const[c,i]=p.split('/');(st[c]??={})[i]=JSON.parse(JSON.stringify(d));L.filter(x=>x[0]==c).forEach(x=>x[1](snap(c)))}}),collection:c=>({limit(){return this},onSnapshot(f){L.push([c,f]);setTimeout(()=>f(snap(c)),20)}})}}"""%json.dumps(b)
with P() as p:
  br=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=br.new_page(viewport={'width':1200,'height':850});er=[]
  pg.on('pageerror',lambda e:er.append(str(e)));pg.add_init_script(mock);pg.goto('file://'+os.path.abspath('index.html'));pg.wait_for_timeout(700)
  pg.fill('#vq','calca rosa g');pg.click('#grade button');pg.fill('#vq','CF0001');pg.press('#vq','Enter')
  pg.select_option('#cv','Jeane');pg.fill('#cc','Teste');pg.fill('#cd','9,98');pg.click('[data-f="A prazo"]');pg.fill('#ce','20');pg.screenshot(path='dados/telas/a.png')
  pg.click('#fin');pg.wait_for_timeout(200);print(pg.inner_text('#dg pre'));pg.click('[data-x]')
  def go(h): pg.evaluate("h=>location.hash=h",h);pg.wait_for_timeout(150)
  go('receber');print(pg.inner_text('#rt'));pg.click('text=Teste >> xpath=ancestor::div[@class="li"] >> button');pg.fill('#rv','50');pg.click('#fr .p');pg.wait_for_timeout(150);print(pg.inner_text('#rt'))
  pg.click('[data-rc="geovane"]');pg.fill('#dc0','2026-08-20');pg.fill('#dw0','2026-08-01');pg.click('#fdt button');print(pg.inner_text('#ts'));pg.fill('#dw0','2026-09-20');pg.screenshot(path='dados/telas/datas.png');pg.click('#fdt button');pg.wait_for_timeout(200)
  pg.select_option('#ro','d');print(pg.inner_text('#rx'),pg.inner_text('#rl .li'));assert 'Venceu em 20/09/2026' in pg.inner_text('#rl .li');assert 'Comprou em 20/08/2026' in pg.inner_text('#rl .li');pg.screenshot(path='dados/telas/receber-pc.png')
  go('vendas');pg.fill('#wq','Teste');pg.click('[data-vv]');pg.click('[data-dev="0"]');pg.wait_for_timeout(150);print(pg.inner_text('#dg pre'));pg.click('#can');pg.click('#can');pg.wait_for_timeout(150);pg.click('[data-x]')
  go('receber');print(pg.inner_text('#rt'))
  go('movimento');pg.fill('#mp','cf0001');pg.select_option('#mt','saida');pg.click('#mf button');pg.wait_for_timeout(100);print(pg.inner_text('#ts'));pg.click('[data-dm]');pg.wait_for_timeout(100)
  go('estoque');pg.select_option('#ef','i');print(pg.inner_text('#en'));pg.fill('#eq','calça c/ bolso');pg.click('[data-ed]');pg.wait_for_timeout(100);print('sep',pg.locator('#sep').count());pg.locator('#sep').count() and pg.click('#sep');pg.wait_for_timeout(150);pg.fill('#a1','Calça c/ bolso preto');pg.fill('#a2','m');pg.click('#fp .p');pg.wait_for_timeout(150);print(pg.inner_text('#en'))
  pg.fill('#eq','');pg.select_option('#ef','d');print(pg.inner_text('#en'));pg.click('#bx1');print(pg.evaluate('F.data.slice(0,200)'))
  go('resumo');print(pg.inner_text('#sb'));pg.screenshot(path='dados/telas/b.png')
  pg.set_viewport_size({'width':390,'height':800})
  for h in('vender','estoque','movimento','receber','vendas','despesas','resumo'):
    go(h);print(h,pg.evaluate('document.documentElement.scrollWidth'));
    if h in('vender','receber','estoque'):pg.fill('#vq','') if h=='vender' else 0;pg.wait_for_timeout(100);pg.screenshot(path='dados/telas/'+h+'.png')
  print('ERROS',er)
