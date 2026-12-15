import json,os,base64,sys
from playwright.sync_api import sync_playwright as P
# recibo em imagem: venda a prazo, paga, com desconto, muitas pecas e nomes longos
b={n:json.load(open('dados/'+n+'.json')) for n in('produtos','movs','despesas')}
I=lambda n,t,q,p,d=0:dict(pid='p001',nome=n,tam=t,q=q,preco=p,custo=100,dev=d)
V=[dict(id='a',cliente='Ana Souza',vend='Claudia',data=None,itens=[I('Conjunto top e short preto','',1,7499),I('Conjunto c/ short duplo preto','G',1,8499)],desc=0,pago=0,forma='Não informado',obs=''),
 dict(id='b',cliente='Maria Aparecida dos Santos Albuquerque',vend='Jeane',data='2026-12-15',vence='2026-12-30',itens=[I('Camisa masculina manga longa furadinho poliamida azul marinho','GG',3,5999,1),I('Boné tactel Nike verde limão','',1,2999)],desc=998,pago=5000,forma='A prazo',obs=''),
 dict(id='c',cliente='',vend='Virna',data='2026-12-15',itens=[I('Garrafa térmica rosa','',1,3999)],desc=0,pago=3999,forma='Pix',obs=''),
 dict(id='d',cliente='Bia Lima',vend='Jeane',data='2026-12-10',itens=[I(f'Short preto modelo {n}','M',1,4999) for n in range(12)],desc=0,pago=59988,forma='Pix',obs='')]
b['vendas']={'itens':V};os.makedirs('dados/telas',exist_ok=True)
mock="const B=%s;window.claude={use:async n=>n!='db'?null:{doc:p=>({set:async d=>{}}),collection:c=>({onSnapshot(f){setTimeout(()=>f({docs:c=='base'?Object.entries(B).map(([id,d])=>({id,data:()=>d})):[],metadata:{fromCache:false}}),20)}})}}"%json.dumps(b)
with P() as p:
  br=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--lang=pt-BR']);er=[]
  for cel in(False,True):
    c=br.new_context(viewport={'width':390 if cel else 1100,'height':800},has_touch=cel,is_mobile=cel,permissions=['clipboard-read','clipboard-write']);c.add_init_script(mock)
    if cel:c.add_init_script("navigator.canShare=()=>true;navigator.share=async d=>{window.S=d.files.map(f=>[f.name,f.type,f.size])}")
    if len(sys.argv)>1:c.route('https://fonts.googleapis.com/**',lambda r:r.fulfill(body=open(sys.argv[1]).read(),content_type='text/css'))
    c.route('http://localhost/**',lambda r:r.fulfill(body=open('index.html').read(),content_type='text/html'))
    g=c.new_page();g.on('pageerror',lambda e:er.append(str(e)));g.goto('http://localhost/#vendas');g.wait_for_timeout(700)
    for v in V:
      g.click(f'[data-vv="{v["id"]}"]');g.wait_for_selector('#rc img');g.wait_for_timeout(150)
      if not cel:
        d=g.evaluate("async()=>{const b=await(await fetch(document.querySelector('#rc img').src)).blob();return new Promise(r=>{const f=new FileReader;f.onload=()=>r(f.result.split(',')[1]);f.readAsDataURL(b)})}");open(f'dados/telas/rec-{v["id"]}.png','wb').write(base64.b64decode(d))
      if v['id'] in 'bc':print(g.get_attribute('#rc img','alt'),'\n')if not cel else 0
      g.click('#cop');g.wait_for_timeout(250)
      if cel:assert g.evaluate('S')[0][1]=='image/png'
      else:assert 'image/png' in g.evaluate("async()=>(await navigator.clipboard.read())[0].types")
      if v['id']=='b':
        assert g.evaluate("document.getElementById('dg').scrollWidth<=document.getElementById('dg').clientWidth"),'dialogo largo demais'
        g.evaluate("document.getElementById('ts').hidden=true");g.screenshot(path=f'dados/telas/rec-tela-{int(cel)}.png')
        if cel:g.evaluate("document.querySelector('.ve').scrollIntoView()");g.screenshot(path='dados/telas/rec-tela-2.png')
      g.click('#dg [data-x]')
  print('ERROS',er)
