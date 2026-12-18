import json,datetime as D
from playwright.sync_api import sync_playwright as P
# filtro de datas do relatorio: compra, vencimento e pagamento
b={n:json.load(open('dados/'+n+'.json')) for n in('produtos','movs','despesas')}
h=D.date.today();d=lambda n:str(h+D.timedelta(days=n));I=lambda p:[dict(pid='p001',nome='Top',tam='M',q=1,preco=p,custo=100,dev=0)]
V=[dict(id='a',cliente='Ana',vend='Jeane',data=d(-2),vence=d(10),itens=I(10000),desc=0,pago=0),   # compra recente, a vencer
   dict(id='b',cliente='Bia',vend='Jeane',data=d(-40),vence=d(-35),itens=I(5000),desc=0,pago=0),   # compra antiga, vencida
   dict(id='c',cliente='Cris',vend='Jeane',data=d(-1),itens=I(3000),desc=0,pago=3000),             # paga na hora, ontem
   dict(id='e',cliente='Duda',vend='Jeane',data=None,itens=I(2000),desc=0,pago=2000),               # planilha, sem data
   dict(id='f',cliente='Eva',vend='Jeane',data=d(-60),vence=d(-50),itens=I(8000),desc=0,pago=0)]    # pagou parte hoje
G=[dict(id='g1',cliente='Eva',valor=3000,forma='Pix',data=d(0),quando=d(0)+'T12:00:00Z',rateio=[{'v':'f','valor':3000}])]
b['vendas']={'itens':V}
mock="const B=%s,PG=%s;window.claude={use:async n=>n!='db'?{save:async f=>window.F=f}:{doc:p=>({set:async d=>{}}),collection:c=>({onSnapshot(f){setTimeout(()=>f({docs:c=='base'?Object.entries(B).map(([id,d])=>({id,data:()=>d})):c=='pagamentos'?PG.map(g=>({id:g.id,data:()=>g})):[],metadata:{fromCache:false}}),20)}})}}"%(json.dumps(b),json.dumps(G))
with P() as p:
  br=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);er=[]
  for w in(1100,390):
    c=br.new_context(viewport={'width':w,'height':800},permissions=['clipboard-read','clipboard-write']);c.add_init_script(mock);c.route('http://localhost/**',lambda r:r.fulfill(body=open('index.html').read(),content_type='text/html'))
    g=c.new_page();g.on('pageerror',lambda e:er.append(str(e)));g.goto('http://localhost/#relatorio');g.wait_for_timeout(700)
    nomes=lambda k:(g.click(f'[data-s={k}]'),[x.split('\n')[0] for x in g.locator('#ql .li').all_inner_texts()])[1]
    assert g.is_hidden('#qp');assert sorted(nomes('falta'))==['Ana','Bia','Eva'] and sorted(nomes('pago'))==['Cris','Duda']
    g.select_option('#qt','compra');g.select_option('#qp','7');assert nomes('falta')==['Ana'] and nomes('pago')==['Cris'];print('compra 7d:',g.inner_text('#qn'))
    g.select_option('#qt','vence');g.select_option('#qp','x');g.fill('#qa',d(-55));g.fill('#qb',d(0));assert sorted(nomes('falta'))==['Bia','Eva'] and nomes('venceu')!=[];print('vence:',g.inner_text('#qn'))
    g.select_option('#qt','pag');g.select_option('#qp','h');assert nomes('falta')==['Eva'] and nomes('pago')==[];print('pag hoje:',g.inner_text('#qn'));g.click('[data-s=falta]');print(repr(g.inner_text('#ql')));assert 'Pagou R$' in g.inner_text('#ql') and '30,00 no período' in g.inner_text('#ql')
    g.select_option('#qp','7');assert nomes('pago')==['Cris'];g.click('#bx3');print(g.evaluate('F.data').split('\r\n')[:3])
    g.click('#qc');print(g.evaluate("navigator.clipboard.readText()").replace('\n',' / '));g.screenshot(path=f'dados/telas/rel-{w}.png')
    print('largura',g.evaluate('document.documentElement.scrollWidth'))
  print('ERROS',er)
