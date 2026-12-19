import json,os
os.makedirs('dados/telas',exist_ok=True)
from playwright.sync_api import sync_playwright as P
b={n:json.load(open('dados/'+n+'.json')) for n in('produtos','vendas','movs','despesas')}
mock="""const B=%s,st={base:B},L=[];const snap=c=>({docs:Object.entries(st[c]||{}).map(([id,d])=>({id,data:()=>d})),metadata:{fromCache:false}});
window.claude={use:async n=>n!='db'?{save:async f=>window.F=f}:{doc:p=>({set:async d=>{const[c,i]=p.split('/');(st[c]??={})[i]=JSON.parse(JSON.stringify(d));L.filter(x=>x[0]==c).forEach(x=>x[1](snap(c)))}}),collection:c=>({limit(){return this},onSnapshot(f){L.push([c,f]);setTimeout(()=>f(snap(c)),20)}})}}"""%json.dumps(b)
with P() as p:
  br=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=br.new_page(viewport={'width':1200,'height':850});er=[]
  pg.on('pageerror',lambda e:er.append(str(e)));pg.add_init_script(mock);pg.goto('file://'+os.path.abspath('index.html'));pg.wait_for_timeout(700)

  # contraste de todos os temas, de varias cores base e de fundos dificeis, nos dois modos
  print('abaixo de 4,5:',pg.evaluate('''()=>{const{T,HA,gera,ct}=window.__cores,f=[];const v=p=>{for(const e of[false,true]){const t=gera(p,e);for(const[n,a,b]of[['ink',t.ink,t.bg],['ink/soft',t.ink,t.soft],['mut',t.mut,t.bg],['mut/soft',t.mut,t.soft],['bt',t.btt,t.bt],['topo',t.hf,t.vinho],['aba',t.hi,t.ha],['telha',t.telha,t.bg],['ok',t.ok,t.bg]])if(ct(a,b)<4.5)f.push([p.id,p.h,p.s,p.harm,p.menu,p.fundo,p.dest,e,n,ct(a,b).toFixed(2)].join(' '))}};T.forEach(v);
  for(let h=0;h<360;h+=30)for(const s of[12,50,92])for(const harm in HA)for(const menu of['escuro','claro'])v({id:'livre',h,s,harm,menu});for(const c of['#777777','#000000','#808000','#ffcc00','#2244aa'])for(const id of['cefit','livre']){v({id,h:200,s:60,harm:'mono',menu:'escuro',fundo:c});v({id,h:200,s:60,harm:'mono',menu:'escuro',dest:c})}return[f.length,f.slice(0,8)]}'''))
  bg=lambda:pg.evaluate("getComputedStyle(document.querySelector('header')).backgroundColor")
  ini=bg();pg.click('#mb');pg.click('#kb');pg.click('[data-k=oceano]');oc=bg();assert oc!=ini;pg.screenshot(path='dados/telas/cores-pc.png');pg.click('#k1');assert bg()==ini
  pg.click('#mb');pg.click('#kb');pg.click('[data-k=uva]');pg.click('#kmd [data-k=dark]');pg.click('#k2');uv=bg();pg.reload();pg.wait_for_timeout(500);assert bg()==uv,'nao guardou';pg.screenshot(path='dados/telas/cores-uva.png')
  pg.click('#mb');pg.click('#kb');b=pg.locator('#kr').scroll_into_view_if_needed();b=pg.locator('#kr').bounding_box();pg.mouse.move(b['x']+b['width']-8,b['y']+b['height']/2);pg.mouse.down();g=pg.inner_text('#kn');pg.mouse.move(b['x']+b['width']/2,b['y']+b['height']-8);pg.mouse.up();print('roda',g,pg.inner_text('#kn'))
  pg.click('#kh [data-k=triade]');pg.fill('#ke','Verao <b>');pg.click('#ku button');assert pg.locator('#kg button').last.inner_text()=='Verao <b>';pg.click('#kd');pg.click('#k0');pg.click('#kmd [data-k=auto]');pg.click('#k2');assert bg()==ini
  pg.set_viewport_size({'width':390,'height':800});pg.click('#mb');pg.click('#kb');pg.wait_for_timeout(100);print('largura',pg.evaluate('document.documentElement.scrollWidth'));pg.click('[data-k=pessego]');pg.screenshot(path='dados/telas/cores-cel.png');pg.click('#k2');pg.wait_for_timeout(4500);pg.screenshot(path='dados/telas/cores-cel2.png');print('ERROS',er)
