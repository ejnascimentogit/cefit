import json
from playwright.sync_api import sync_playwright as P
# cadastro de clientes: busca, edicao, renomear, juntar, venda com cliente novo e existente
b={n:json.load(open('dados/'+n+'.json')) for n in('produtos','movs','despesas')}
I=lambda p:[dict(pid='p001',nome='Top',tam='M',q=1,preco=p,custo=1000,dev=0)]
b['vendas']={'itens':[dict(id='a',cliente='ANA',vend='Jeane',data='2026-12-10',itens=I(10000),desc=0,pago=0),dict(id='b',cliente='Glaucio',vend='Claudia',data=None,itens=I(5000),desc=0,pago=5000),dict(id='c',cliente='Claucio',vend='Claudia',data=None,itens=I(3000),desc=0,pago=0)]}
CL={'c0001':dict(nome='Ana',tel='',insta='',nasc='',end='',obs='',nomes=[],ids=[]),'c0002':dict(nome='Glaucio',tel='',insta='',nasc='',end='',obs='',nomes=[],ids=[]),'c0003':dict(nome='Claucio',tel='',insta='',nasc='',end='',obs='',nomes=[],ids=[])}
mock="""const st={base:%s,clientes:%s},L=[];const snap=c=>({docs:Object.entries(st[c]||{}).map(([id,d])=>({id,data:()=>d})),metadata:{fromCache:false}});
window.claude={use:async n=>n!='db'?{save:async f=>window.F=f}:{doc:p=>({set:async d=>{const[c,i]=p.split('/');(st[c]??={})[i]=JSON.parse(JSON.stringify(d));L.filter(x=>x[0]==c).forEach(x=>x[1](snap(c)))}}),collection:c=>({onSnapshot(f){L.push([c,f]);setTimeout(()=>f(snap(c)),20)}})}};window.ST=st""" % (json.dumps(b),json.dumps(CL))
with P() as p:
  br=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);er=[]
  for w in(1100,390):
    c=br.new_context(viewport={'width':w,'height':800});c.add_init_script(mock);c.route('http://localhost/**',lambda r:r.fulfill(body=open('index.html').read(),content_type='text/html'))
    g=c.new_page();g.on('pageerror',lambda e:er.append(str(e)));g.goto('http://localhost/');g.wait_for_timeout(700)
    go=lambda t:(g.evaluate("t=>location.hash=t",t),g.wait_for_timeout(200));T=lambda s:g.inner_text(s).replace('\xa0',' ')
    go('clientes');print(T('#ct'),'|',T('#cnn'));assert g.locator('#cl .li').count()==3
    g.select_option('#cf','d');assert 'Ana' in T('#cl') and 'Glaucio' not in T('#cl');g.select_option('#cf','')
    g.fill('#cq','ana');g.click('#cl [data-ce]');g.fill('#c1','Ana Souza');g.fill('#c2','(81) 99999-1234');g.screenshot(path=f'dados/telas/cli-{w}.png');g.click('#fc .p');g.wait_for_timeout(250);g.fill('#cq','')
    assert 'WhatsApp' in T('#cl');go('vendas');assert 'Ana Souza' in T('#wl') and 'ANA' not in T('#wl');go('receber');assert 'Ana Souza' in T('#rl');print('renomeou nas vendas e no a receber')
    go('clientes');g.fill('#cq','99999');assert 'Ana Souza' in T('#cl');g.fill('#cq','glaucio');g.click('#cl [data-ce]');g.click('summary');g.fill('#c8','Claucio');g.click('#c9');g.click('#c9');g.wait_for_timeout(300);g.fill('#cq','')
    assert g.locator('#cl .li').count()==2 and 'Glaucio' not in T('#cl');g.fill('#cq','claucio');assert '2 compras' in T('#cl');g.fill('#cq','glaucio');assert 'Claucio' in T('#cl');print('juntou:',T('#cl').split(chr(10))[0:3])
    go('vender');g.click('#grade button');g.select_option('#cv','Jeane');g.fill('#cc','Maria Nova');g.click('#fin');g.wait_for_timeout(400);g.click('#dg [data-x]')
    g.click('#grade button');g.select_option('#cv','Jeane');g.fill('#cc','ana souza');g.click('#fin');g.wait_for_timeout(400);g.click('#dg [data-x]')
    cl=g.evaluate("Object.values(ST.clientes).filter(c=>!c.apagado).map(c=>c.nome)");print('clientes:',cl);assert 'Maria Nova' in cl and len(cl)==3
    vv=g.evaluate("Object.values(ST.vendas||{}).map(v=>[v.cliente,!!v.cid])");print('vendas novas:',vv);assert all(x[1] for x in vv) and ['Ana Souza',True] in vv
    go('clientes');g.fill('#cq','ana');assert '2 compras' in T('#cl');print('largura',g.evaluate('document.documentElement.scrollWidth'))
  print('ERROS',er)
