import json,datetime as D
from playwright.sync_api import sync_playwright as P
# entrada com fornecedor, data, custo e nota; despesa com fornecedor; registro; compras por fornecedor
b={n:json.load(open('dados/'+n+'.json')) for n in('produtos','vendas','movs','despesas')}
h=D.date.today();d=lambda n:str(h+D.timedelta(days=n))
mock="""const st={base:%s},L=[];const snap=c=>({docs:Object.entries(st[c]||{}).map(([id,d])=>({id,data:()=>d})),metadata:{fromCache:false}});
window.claude={use:async n=>n!='db'?null:{doc:p=>({set:async d=>{const[c,i]=p.split('/');(st[c]??={})[i]=JSON.parse(JSON.stringify(d));L.filter(x=>x[0]==c).forEach(x=>x[1](snap(c)))}}),collection:c=>({onSnapshot(f){L.push([c,f]);setTimeout(()=>f(snap(c)),20)}})}};window.ST=st"""%json.dumps(b)
with P() as p:
  br=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);er=[]
  for w in(1100,390):
    c=br.new_context(viewport={'width':w,'height':900});c.add_init_script(mock);c.route('http://localhost/**',lambda r:r.fulfill(body=open('index.html').read(),content_type='text/html'))
    g=c.new_page();g.on('pageerror',lambda e:er.append(str(e)));g.goto('http://localhost/');g.wait_for_timeout(700)
    go=lambda t:(g.evaluate("t=>location.hash=t",t),g.wait_for_timeout(200));T=lambda s:g.inner_text(s).replace('\xa0',' ')
    assert T('#lt')=='' and g.is_hidden('#lt') or T('#lt')==''
    go('movimento');assert g.input_value('#mx')==d(0) and g.is_visible('#mfo') and g.is_visible('#mcu')
    g.select_option('#mm','Devolução de cliente');assert g.is_hidden('#mfo');g.select_option('#mt','saida');g.select_option('#mm','Devolução ao fornecedor');assert g.is_visible('#mfo') and g.is_hidden('#mcu');g.select_option('#mt','entrada')
    opts=g.evaluate("[...document.querySelectorAll('#lfo option')].map(o=>o.value)");assert 'KAZUAKI SPORT' in opts,opts[:5]
    g.fill('#mp','CF0137');g.fill('#mq','4');g.fill('#mx',d(-3));g.fill('#mfo','Kazuaki Sport');g.fill('#mcu','25,50');g.fill('#mnf','123');g.screenshot(path=f'dados/telas/forn-{w}.png');g.click('#mf .p');g.wait_for_timeout(300)
    m=[x for x in g.evaluate("Object.values(ST.movs||{})") if x.get('nota')=='123'][-1];print('entrada:',{k:m[k] for k in('data','forn','custo','nota','q')});assert m['data']==d(-3) and m['custo']==2550 and m['forn']=='Kazuaki Sport'
    t=g.locator('#ml .li').first.inner_text();print(t.replace('\n',' / '));assert 'Kazuaki Sport' in t and '4 x R$' in t and 'nota 123' in t and 'Lançado em' in t
    assert g.input_value('#mfo')=='Kazuaki Sport' and g.input_value('#mcu')==''
    g.fill('#mp','CF0137');g.fill('#mx',d(2));g.click('#mf .p');assert 'depois de hoje' in T('#ts')
    go('despesas');g.fill('#dd','Sacolas');g.fill('#dv','80');g.fill('#dfo','Gráfica Boa');g.click('#df .p');g.wait_for_timeout(300);t=g.locator('#dl .li').first.inner_text();print(t.replace('\n',' / '));assert 'Gráfica Boa' in t and 'pago por Loja' in t and 'Lançado em' in t
    g.locator('#dl [data-de]').first.click();g.wait_for_timeout(200);assert g.input_value('#ed1')=='Sacolas' and g.input_value('#ed2')=='80,00'
    g.fill('#ed5',d(1));g.click('#fde .p');g.wait_for_timeout(200);assert g.evaluate("document.getElementById('dg').open") and not [v for v in g.evaluate("Object.values(ST.despesas||{})") if v.get('data')=="%s"%d(1)]
    g.fill('#ed5',d(-10));g.fill('#ed2','85,5');g.fill('#ed1','Sacolas kraft');g.screenshot(path=f'dados/telas/edes-{w}.png');g.click('#fde .p');g.wait_for_timeout(300);assert not g.evaluate("document.getElementById('dg').open")
    x=[v for v in g.evaluate("Object.values(ST.despesas||{})") if v.get('desc')=='Sacolas kraft'];assert len(x)==1 and x[0]['valor']==8550 and x[0]['data']==d(-10) and x[0]['forn']=='Gráfica Boa' and x[0]['quando'],x
    n0=g.locator('#dl .li').count();sem=g.locator('#dl .li',has_text='sem data').first
    if sem.count():
      sem.locator('[data-de]').click();g.wait_for_timeout(200);g.fill('#ed5',d(-2));g.click('#fde .p');g.wait_for_timeout(300);assert g.locator('#dl .li').count()==n0
    assert g.locator('#dl [data-dd]').count()==0
    g.locator('#dl .li',has_text='Sacolas kraft').locator('[data-de]').click();g.wait_for_timeout(200);g.click('#edx');assert g.evaluate("document.getElementById('dg').open") and 'Confirmar' in T('#edx');g.screenshot(path=f'dados/telas/edes2-{w}.png');g.click('#edx');g.wait_for_timeout(300)
    assert not g.evaluate("document.getElementById('dg').open") and 'Sacolas kraft' not in T('#dl') and [v for v in g.evaluate("Object.values(ST.despesas||{})") if v.get('desc')=='Sacolas kraft'][0]['apagado']
    g.screenshot(path=f'dados/telas/dl-{w}.png');print('editar despesa ok')
    go('resumo');g.select_option('#zsp','7');assert 'Compras por fornecedor' in T('#sb') and 'Kazuaki Sport' in T('#sb');print('resumo ok');print('largura',g.evaluate('document.documentElement.scrollWidth'))
  print('ERROS',er)
