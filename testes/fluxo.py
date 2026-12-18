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
  pg.click('#fin');pg.wait_for_timeout(200);print(pg.get_attribute('#rc img','alt'));pg.click('[data-x]')
  def go(h): pg.evaluate("h=>location.hash=h",h);pg.wait_for_timeout(150)
  go('receber');print(pg.inner_text('#rt'));pg.click('text=Teste >> xpath=ancestor::div[@class="li"] >> button');pg.fill('#rv','50');pg.click('#fr .p');pg.wait_for_timeout(150);print(pg.inner_text('#rt'))
  A,B,C=[x.split(chr(10))[0] for x in pg.locator('#rl .li').all_inner_texts()[:3]];pg.click('#rl [data-rc] >> nth=0');pg.fill('#dc0','2026-08-20');pg.fill('#dw0','2026-08-01');pg.click('#fdt button');print(pg.inner_text('#ts'));pg.fill('#dw0','2026-09-20');pg.screenshot(path='dados/telas/datas.png');pg.click('#fdt button');pg.wait_for_timeout(200)
  pg.select_option('#ro','d');print(pg.inner_text('#rx'),pg.inner_text('#rl .li'));assert 'Venceu em 20/09/2026' in pg.inner_text('#rl .li');assert 'Comprou em 20/08/2026' in pg.inner_text('#rl .li');pg.screenshot(path='dados/telas/receber-pc.png')
  go('receber');pg.select_option('#ro','v');pg.click('#rl [data-rc] >> nth=1');pg.fill('#dw0',pg.evaluate("(d=>{d.setDate(d.getDate()+5);return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')})(new Date())"));pg.click('#fdt button');pg.wait_for_timeout(200)
  go('relatorio');print(pg.inner_text('#qg'));pg.screenshot(path='dados/telas/relatorio-pc.png')
  for k,e in(('venceu',A),('vencer','daqui a 5 dias'),('sem',C),('pago','Pago, sem data')):
    pg.click(f'[data-s={k}]');x=pg.inner_text('#ql');assert e in x,(k,x[:300]);print(k,pg.inner_text('#qn'),'|',x[:90].replace(chr(10),' / '))
  pg.select_option('#qt','pag');pg.select_option('#qp','h');print('pagos hoje',pg.inner_text('#ql'));pg.select_option('#qt','');pg.click('#bx3');print(pg.evaluate('F.data').split(chr(10))[:3])
  pg.click('[data-s=falta]');pg.fill('#qq','teste');pg.click('#ql [data-rc]');pg.click('#fr .p');pg.wait_for_timeout(200);pg.click('[data-s=pago]');pg.select_option('#qt','pag');pg.select_option('#qp','h');assert 'Pagou em' in pg.inner_text('#ql');print(pg.inner_text('#ql'));pg.fill('#qq','');pg.select_option('#qt','')
  # acrescentar peca a uma venda: a pagar, paga e limite do estoque
  go('vendas');pg.fill('#wq','Teste');pg.click('#wl [data-vv]');pg.wait_for_timeout(200);num=lambda i:float(pg.locator('.vn b').nth(i).inner_text().replace('R$','').replace('.','').replace(',','.').strip());t0,p0,f0=num(0),num(1),num(2)
  pg.fill('#n1','top preto');pg.locator('#n2 [data-np]').first.click();pg.fill('#n3','99');pg.evaluate("document.getElementById('n3').removeAttribute('max')");pg.click('#n2 .p');assert 'no estoque' in pg.inner_text('#ts');pg.fill('#n3','1');pg.fill('#n4','30');pg.screenshot(path='dados/telas/mais.png');pg.click('#n2 .p');pg.wait_for_timeout(250)
  assert abs(num(0)-t0-30)<.001 and abs(num(2)-f0-30)<.001 and num(1)==p0,(num(0),num(1),num(2))
  pg.fill('#n1','bolsa tecido');pg.locator('#n2 [data-np]').first.click();pg.fill('#n4','20');pg.select_option('#n5','Pix');pg.click('#n2 .p');pg.wait_for_timeout(250);assert abs(num(0)-t0-50)<.001 and abs(num(1)-p0-20)<.001 and abs(num(2)-f0-30)<.001,(num(0),num(1),num(2));print('acrescentou:',t0,'->',num(0),'|',pg.inner_text('#ts'));pg.click('#dg [data-x]')
  go('vendas');pg.fill('#wq','Teste');pg.click('#wl [data-vv]');pg.click('[data-dev="0"]');pg.wait_for_timeout(150);print(pg.get_attribute('#rc img','alt'));pg.click('#can');pg.click('#can');pg.wait_for_timeout(150);pg.click('[data-x]')
  go('receber');print(pg.inner_text('#rt'))
  go('movimento');pg.fill('#mp','cf0001');pg.select_option('#mt','saida');pg.click('#mf button');pg.wait_for_timeout(100);print(pg.inner_text('#ts'));pg.click('[data-dm]');pg.wait_for_timeout(100)
  go('estoque');pg.select_option('#ef','i');print(pg.inner_text('#eqn'));pg.fill('#eq','calça c/ bolso');pg.click('[data-ed]');pg.wait_for_timeout(100);print('sep',pg.locator('#sep').count());pg.locator('#sep').count() and pg.click('#sep');pg.wait_for_timeout(150);pg.fill('#a1','Calça c/ bolso preto');pg.fill('#a2','m');pg.click('#fp .p');pg.wait_for_timeout(150);print(pg.inner_text('#eqn'))
  pg.fill('#eq','');pg.select_option('#ef','d');print(pg.inner_text('#eqn'));pg.click('#bx1');print(pg.evaluate('F.data.slice(0,200)'))
  go('resumo');print(pg.inner_text('#sb'));pg.screenshot(path='dados/telas/b.png')
  pg.set_viewport_size({'width':390,'height':800})
  for h in('vender','estoque','movimento','receber','relatorio','vendas','despesas','resumo'):
    go(h);print(h,pg.evaluate('document.documentElement.scrollWidth'));
    if h in('vender','receber','estoque','relatorio'):pg.fill('#vq','') if h=='vender' else 0;pg.wait_for_timeout(100);pg.screenshot(path='dados/telas/'+h+'.png')
  print('ERROS',er)
