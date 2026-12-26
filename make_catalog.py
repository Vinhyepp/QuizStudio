from game import BASE,questions
import json
data=questions('quiz-school.txt')
html="""<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Kho câu hỏi · QuizStudio</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f5fa;color:#192043;font:16px/1.55 'Segoe UI',sans-serif}main{max-width:1240px;margin:auto;padding:0 4%}header{background:#201c51;color:white;padding:30px 0 38px;border-bottom:5px solid #64e2c9}b.logo{color:#76ead4;letter-spacing:2px;font-size:14px}h1{font-size:clamp(28px,4vw,42px);margin:8px 0;letter-spacing:-1px}header span{color:#d6d2ff}nav{background:#f4f5fa;padding:20px 0 12px;position:sticky;top:0;z-index:1;display:flex;gap:10px;flex-wrap:wrap}button,select,input{font:inherit;padding:10px 14px;border-radius:10px;border:1px solid #d6d8e6;background:white;color:inherit;max-width:100%}button,select{cursor:pointer;font-weight:600}button:hover{border-color:#6357d4}button:disabled{opacity:.4;cursor:default}input{flex:1;min-width:210px}#toggle{background:#4537b2;color:white;border:0}.bar{display:flex;align-items:center;gap:8px;padding:8px 0 16px;flex-wrap:wrap}#count{margin-right:auto;font-weight:600;color:#585d7a}article{border:1px solid #e2e3ed;background:white;border-radius:14px;overflow:hidden;margin-bottom:36px}section,.head{display:grid;grid-template-columns:86px 148px 1.7fr 1fr;gap:17px;padding:17px 20px;align-items:baseline}section{border-top:1px solid #edeef5}section:hover{background:#f9f9ff}.head{background:#eaeaf6;color:#555477;font-size:13px;font-weight:700;text-transform:uppercase;letter-spacing:.7px}.tag{font-size:14px;color:#5c4ab7;font-weight:600}.id{font-size:14px;color:#797996;font-variant-numeric:tabular-nums}.answer{color:#067460;font-weight:700}.gold{background:#fff7de}.gold .tag{color:#945600}small{color:#656d86;display:block;font-weight:400;margin-top:3px}.hide .answer{visibility:hidden}.hide section{cursor:pointer}.hide section.reveal .answer{visibility:visible}.hide section:not(.reveal) .answer{position:relative}.hide section:not(.reveal) .answer:before{position:absolute;visibility:visible;content:'Xem đáp án';color:#6357bf;font-size:14px}footer{padding:0 0 36px;color:#666a84}@media(max-width:800px){section{grid-template-columns:80px 1fr;gap:6px;padding:14px}.head{display:none}.prompt,.answer{grid-column:1/-1}nav{position:static}input{flex-basis:100%}select,button{font-size:14px;padding:9px}#count{width:100%}}
</style>
<header><main><b class="logo">✦ QUIZSTUDIO</b><h1>Đấu trường tri thức</h1><span>1.000 câu hỏi &nbsp; · &nbsp; 50 mùa &nbsp; · &nbsp; 20 chủ đề</span></main></header>
<main><nav><input type="search" placeholder="Tìm câu hỏi hoặc đáp án…" aria-label="Tìm kiếm"><select id="season" aria-label="Mùa"><option value="0">Tất cả mùa</option></select><select id="cat" aria-label="Chủ đề"><option value="">Tất cả chủ đề</option></select><button id="toggle">Ẩn đáp án</button></nav>
<div class="bar"><span id="count"></span><button id="prev">← Trước</button><button id="next">Tiếp →</button></div>
<article></article><footer>Câu 20 có 60 giây và điểm đôi. Khi ẩn đáp án, bấm vào từng câu để xem lại.</footer></main>
<script>
const rows=DATA, $=s=>document.querySelector(s),season=$('#season'),cat=$('#cat'),list=$('article'),find=$('input'),toggle=$('#toggle'),prev=$('#prev'),next=$('#next');
const clean=s=>s.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').replaceAll('đ','d').replace(/[^a-z0-9]/g,'');
const index=rows.map(r=>clean(r.flat().join(' ')));
for(let i=1;i<=50;i++)season.add(new Option('Mùa '+i,i));
season.value='1';
for(const name of new Set(rows.map(r=>r[0])))cat.add(new Option(name,name));
function el(parent,tag,css,value){let n=document.createElement(tag);n.className=css;n.textContent=value;parent.append(n);return n}
function render(){
let s=+season.value,q=clean(find.value),total=0;
list.replaceChildren();let head=el(list,'div','head','');
for(let t of ['Mùa · Câu','Chủ đề','Câu hỏi','Đáp án'])el(head,'span','',t);
rows.forEach(([c,p,a],i)=>{
let m=Math.floor(i/20)+1,n=i%20+1;
if(s&&s!==m||cat.value&&cat.value!==c||!index[i].includes(q))return;
total++;let row=el(list,'section',n===20?'gold':'','');
el(row,'b','id',m+' · '+String(n).padStart(2,'0'));
el(row,'span','tag',c+(n===20?' ×2':''));
el(row,'span','prompt',p);
let ans=el(row,'div','answer',a[0]);if(a.length>1)el(ans,'small','',a.slice(1).join(' · '));
row.onclick=()=>row.classList.toggle('reveal')
});
$('#count').textContent=(s?'Mùa '+s:'Tất cả mùa')+'  ·  '+total+' câu';
if(!total)el(list,'section','', 'Không tìm thấy câu phù hợp.');
prev.disabled=s<=1;next.disabled=s===50;window.scrollTo(0,0)}
prev.onclick=()=>{season.value=+season.value-1;render()};next.onclick=()=>{season.value=+season.value+1;render()};
toggle.onclick=()=>{toggle.textContent=list.classList.toggle('hide')?'Hiện đáp án':'Ẩn đáp án';list.querySelectorAll('.reveal').forEach(e=>e.classList.remove('reveal'))};
find.oninput=()=>{if(find.value)season.value='0';render()};season.onchange=cat.onchange=render;render();
</script></html>"""
(BASE/'Kho-cau-hoi.html').write_text(html.replace('const rows=DATA','const rows='+json.dumps(data,ensure_ascii=False).replace('<',r'\u003c')),encoding='utf8')
