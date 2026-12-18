import json,datetime as D
from playwright.sync_api import sync_playwright as P
# filtro de periodo em Entrada e saida, A receber, Vendas, Despesas e Resumo
b={n:json.load(open('dados/'+n+'.json')) for n in('produtos','despesas')}
h=D.date.today();d=lambda n:str(h+D.timedelta(days=n));I=lambda p:[dict(pid='p001',nome='Top',tam='M',q=1,preco=p,custo=1000,dev=0)]
V=[dict(id='a',cliente='Ana',vend='Jeane',data=d(0),vence=d(20),itens=I(10000),desc=0,pago=0),
   dict(id='b',cliente='Bia',vend='Jeane',data=d(-45),vence=d(-40),itens=I(5000),desc=0,pago=0),
   dict(id='c',cliente='Cris',vend='Claudia',data=d(-3),itens=I(3000),desc=0,pago=3000),
   dict(id='e',cliente='Duda',vend='Jeane',data=None,itens=I(2000),desc=0,pago=0)]
b['vendas']={'itens':V};b['movs']={'itens':[dict(id='m1',tipo='entrada',motivo='Compra',pid='p002',q=5,data=d(-2)),dict(id='m2',tipo='saida',motivo='Permuta',pid='p001',q=1,data=None)]}
b['despesas']={'itens':[dict(id='x1',desc='Aluguel',valor=80000,quem='Loja',data=d(-1)),dict(id='x2',desc='Sacola',valor=5000,quem='Loja',data=d(-50)),dict(id='x3',desc='Antiga',valor=1000,quem='Loja',data=None)]}
G=[dict(id='g1',cliente='Bia',valor=1000,forma='Pix',data=d(0),quando=d(0)+'T12:00:00Z',rateio=[{'v':'b','valor':1000}])]
mock="const B=%s,PG=%s;window.claude={use:async n=>n!='db'?{save:async f=>window.F=f}:{doc:p=>({set:async d=>{}}),collection:c=>({onSnapshot(f){setTimeout(()=>f({docs:c=='base'?Object.entries(B).map(([id,d])=>({id,data:()=>d})):c=='pagamentos'?PG.map(g=>({id:g.id,data:()=>g})):[],metadata:{fromCache:false}}),20)}})}}"%(json.dumps(b),json.dumps(G))
with P() as p:
  br=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);er=[]
  for w in(1100,390):
    c=br.new_context(viewport={'width':w,'height':800});c.add_init_script(mock);c.route('http://localhost/**',lambda r:r.fulfill(body=open('index.html').read(),content_type='text/html'))
    g=c.new_page();g.on('pageerror',lambda e:er.append(str(e)));g.goto('http://localhost/');g.wait_for_timeout(700)
    go=lambda t:(g.evaluate("t=>location.hash=t",t),g.wait_for_timeout(200));T=lambda s:g.inner_text(s).replace('\xa0',' ');N=lambda s:g.locator(s).count()
    go('vendas');g.fill('#wq','Bia');assert 'Bia' in T('#wl') and 'Ana' not in T('#wl');g.fill('#wq','')
    go('movimento');tot=N('#ml .li');g.select_option('#zmp','7');print('mov 7d:',T('#mn'));assert 'entraram 5' in T('#mn') and N('#ml .li')<tot
    go('receber');g.select_option('#zrp','pm');print('receber prox mes:',T('#rx'),'|',T('#rt'));assert 'Ana' in T('#rl') and 'Bia' not in T('#rl')
    g.select_option('#zrt','data');g.select_option('#zrp','x');g.fill('#zra',d(-60));g.fill('#zrb',d(-30));assert 'Bia' in T('#rl') and 'Ana' not in T('#rl');print('receber compra:',T('#rt'))
    g.select_option('#zrp','');print('cartoes:',T('#rab').replace(chr(10),' '));g.click('#rab [data-k=venc]');assert 'Bia' in T('#rl') and 'Ana' not in T('#rl');print(T('#rt'))
    g.click('#rab [data-k=pag]');g.select_option('#zrp','h');print('pagamentos:',T('#plt'),'|',T('#rt'));assert 'R$ 10,00' in T('#plt') and g.is_hidden('#rl') and g.is_visible('#pl');g.fill('#rq','zzz');assert N('#pl .li')==0;g.fill('#rq','');g.screenshot(path=f'dados/telas/rec-{w}.png');g.click('#rab [data-k=deve]');assert g.is_visible('#rl')
    g.click('#rab [data-k=deve]');g.select_option('#zrp','');g.fill('#rq','bia');assert 'Bia' in T('#rl') and 'Ana' not in T('#rl');print('cliente:',T('#rab').replace(chr(10),' '));g.fill('#rq','')
    go('relatorio');g.fill('#qq','ana');g.click('[data-s=falta]');assert T('#ql').count('Receber')==1 and 'Ana' in T('#ql');g.fill('#qq','')
    go('vendas');g.fill('#wq','Claudia');assert 'Cris' in T('#wl') and 'Ana' not in T('#wl');g.fill('#wq','cris');assert 'Cris' in T('#wl');g.fill('#wq','');g.select_option('#zwp','7');print('vendas:',T('#wn'));assert 'Cris' in T('#wl') and 'Bia' not in T('#wl');g.click('#bx2');assert 'Bia' not in g.evaluate('F.data')
    go('despesas');g.select_option('#zdp','7');print('despesas:',T('#dt'),'|',T('#dn'));assert 'R$ 800,00' in T('#dt')
    go('resumo');g.select_option('#zsp','7');print('resumo:',T('#sb').split('\n')[0:2]);assert 'R$ 130,00' in T('#sb')
    g.select_option('#zsp','');assert 'R$ 200,00' in T('#sb');g.select_option('#zsp','7');g.screenshot(path=f'dados/telas/datas-{w}.png')
    print('largura',g.evaluate('document.documentElement.scrollWidth'))
  print('ERROS',er)
