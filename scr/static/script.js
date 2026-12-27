const el = id => document.getElementById(id);
const pct = val => (100*val).toLocaleString('vi-VN',{minimumFractionDigits:1,maximumFractionDigits:1})+'%';
const num = (val,digits=3)=>Number(val).toLocaleString('vi-VN',{maximumFractionDigits:digits});
let lastResult=null;
let requestId=0;
async function fetchJSON(url, options) {
 const response=await fetch(url,options);
 const data=await response.json();
 if(!response.ok) throw Error(data.error||'Không thể kết nối.');
 return data;
}
function setDirty(){el('char-count').textContent=num(el('email-input').value.length,0)+' ký tự';if(lastResult){el('risk-badge').textContent='Chưa cập nhật';el('risk-badge').className='pill neutral';el('result-caption').textContent='Email hoặc ngưỡng đã thay đổi. Bấm phân loại để cập nhật.';}}
function drawROC(points){
 const svg=el('roc'),ns='http://www.w3.org/2000/svg';svg.replaceChildren();
 const x=v=>44+v*254,y=v=>224-v*202;
 const add=(tag,attrs,txt)=>{let e=document.createElementNS(ns,tag);Object.entries(attrs).forEach(([k,v])=>e.setAttribute(k,v));if(txt)e.textContent=txt;svg.append(e);return e;};
 for(let i=0;i<=5;i++){const v=i/5;add('line',{x1:x(0),x2:x(1),y1:y(v),y2:y(v),stroke:'#e2e8f0'});add('text',{x:35,y:y(v)+4,fill:'#718096','font-size':10,'text-anchor':'end'},v.toFixed(1));add('text',{x:x(v),y:241,fill:'#718096','font-size':10,'text-anchor':'middle'},v.toFixed(1));}
 add('path',{d:'M44 22 V224 H298',fill:'none',stroke:'#8fa4bb','stroke-width':1.1});
 add('line',{x1:x(0),y1:y(0),x2:x(1),y2:y(1),stroke:'#a6bad0','stroke-dasharray':'5 5'});
 const line=points.map(([a,b],i)=>(i?'L':'M')+x(a)+' '+y(b)).join(' ');
 add('path',{d:line+' L298 224 Z',fill:'#e3edfb'});
 add('path',{d:line,fill:'none',stroke:'#2563c9','stroke-width':3,'stroke-linejoin':'round'});
 add('text',{x:171,y:258,'text-anchor':'middle',fill:'#536e8b','font-size':10},'Tỷ lệ dương tính giả (FPR)');
 add('text',{x:10,y:123,transform:'rotate(-90 10 123)','text-anchor':'middle',fill:'#536e8b','font-size':10},'Tỷ lệ dương tính thật (TPR)');
}
function showMetrics(m){
 el('top-acc').textContent=pct(m.accuracy);el('top-auc').textContent=m.auc.toFixed(3);el('roc-auc').textContent='AUC '+m.auc.toFixed(3);
 el('eval-threshold').textContent=pct(m.threshold);
 const items=[['Accuracy',pct(m.accuracy),'Tỷ lệ dự đoán đúng'],['Precision',pct(m.precision),'Dự đoán Spam đúng'],['Recall',pct(m.recall),'Spam được phát hiện'],['F1-score',pct(m.f1),'Cân bằng P & R'],['ROC-AUC',m.auc.toFixed(3),'Khả năng phân biệt']];
 el('metrics').replaceChildren();
 for(const [label,value,desc] of items){let box=document.createElement('div');box.className='metric';let small=document.createElement('small');small.textContent=label;let strong=document.createElement('strong');strong.textContent=value;let p=document.createElement('p');p.textContent=desc;box.append(small,strong,p);el('metrics').append(box);}
 Object.keys(m.matrix).forEach(k=>el(k).textContent=m.matrix[k]);drawROC(m.roc);
}
function showResult(r){
 lastResult=r;const spam=r.class===1;
 el('prob').textContent=pct(r.probability);el('gauge').setAttribute('stroke-dasharray',(100*r.probability)+' 100');el('gauge').setAttribute('stroke',r.insufficient?'#8da1b5':spam?'#cf7958':'#399579');
 const badge=el('risk-badge');
 badge.textContent=r.insufficient?'Thiếu đặc trưng':spam?'SPAM · Lớp 1':'KHÔNG SPAM · Lớp 0';
 badge.className='pill '+(r.insufficient?'neutral':spam?'high':'low');
 el('result-caption').textContent=r.insufficient?'Không có từ/cụm từ phù hợp từ tập huấn luyện. Không nên dựa vào xác suất này.':'Ngưỡng '+pct(r.threshold)+' · z = '+num(r.logit)+' · Lớp '+r.class;
 const max=Math.max(...r.reasons.map(x=>Math.abs(x.contribution)),.001);el('reasons').replaceChildren();
 for(const item of r.reasons){
  const row=document.createElement('div');row.className='reason';
  const label=document.createElement('span');label.className='reason-label';label.textContent=item.term;
  const track=document.createElement('div');track.className='bar';const bar=document.createElement('span');const width=50*Math.abs(item.contribution)/max;
  bar.style.width=width+'%';bar.style.left=(item.contribution>=0?50:50-width)+'%';bar.style.background=item.contribution>=0?'#d07548':'#399579';track.append(bar);
  const value=document.createElement('span');value.className='reason-value';value.textContent=(item.contribution>0?'+':'')+num(item.contribution);
  row.append(label,track,value);el('reasons').append(row);
 }
 if(!r.reasons.length){const note=document.createElement('p');note.className='sub';note.textContent='Không có đặc trưng được nhận diện.';el('reasons').append(note);}
 el('recognized').textContent='Nhận diện '+num(r.recognized_features,0)+' đặc trưng ('+pct(r.recognized_ratio)+'). Đóng góp = TF-IDF × β; tổng đóng góp và hệ số chặn tạo z.';
 showMetrics(r.metrics);
}
async function predict(){
 const form=el('predict-form');if(!form.reportValidity())return;
 const myID=++requestId;el('error').textContent='';el('submit').disabled=true;
 try{const r=await fetchJSON('/api/predict',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:el('email-input').value,threshold:Number(el('threshold').value)/100})});if(myID===requestId)showResult(r);}catch(e){if(myID===requestId)el('error').textContent=e.message;}finally{if(myID===requestId)el('submit').disabled=false;}
}
el('predict-form').addEventListener('submit',e=>{e.preventDefault();predict();});
el('email-input').addEventListener('input',()=>{document.querySelectorAll('.presets button').forEach(b=>b.classList.remove('selected'));setDirty();});
el('threshold').addEventListener('input',()=>{el('threshold-label').textContent=el('threshold').value+'%';setDirty();});
el('clear').addEventListener('click',()=>{requestId++;el('submit').disabled=false;el('email-input').value='';setDirty();el('risk-badge').textContent='Chờ dự đoán';el('risk-badge').className='pill neutral';el('prob').textContent='—';el('gauge').setAttribute('stroke-dasharray','0 100');el('result-caption').textContent='Nhập nội dung email và bấm phân loại.';el('reasons').replaceChildren();el('recognized').textContent='Chưa có kết quả.';lastResult=null;el('email-input').focus();document.querySelectorAll('.presets button').forEach(b=>b.classList.remove('selected'));});
const pageNames={predict:'Phân loại email',evaluate:'Đánh giá mô hình',data:'Dữ liệu & phương pháp'};
document.querySelectorAll('.nav').forEach(btn=>btn.addEventListener('click',()=>{document.querySelectorAll('.nav').forEach(b=>b.classList.toggle('active',b===btn));document.querySelectorAll('.page').forEach(p=>p.classList.toggle('active',p.id===btn.dataset.page));el('crumb').textContent=pageNames[btn.dataset.page];window.scrollTo({top:0});}));
(async()=>{try{
  const d=await fetchJSON('/api/info');el('n-samples').textContent=num(d.samples,0);el('raw-count').textContent=num(d.raw_count,0);el('data-total').textContent=num(d.samples,0);el('data-pos').textContent=num(d.spam,0);el('data-neg').textContent=num(d.ham,0);el('data-train').textContent=num(d.train,0);el('data-test').textContent=num(d.test,0);el('features').textContent=num(d.features,0);el('ham-segment').style.width=100*d.ham/d.samples+'%';el('spam-segment').style.width=100*d.spam/d.samples+'%';el('source').textContent=d.source;if(d.source_url)el('source').href=d.source_url;else el('source').removeAttribute('href');showMetrics(d.metrics);
  for(const example of d.examples){const button=document.createElement('button');button.type='button';button.textContent=example.name;button.addEventListener('click',()=>{document.querySelectorAll('.presets button').forEach(b=>b.classList.toggle('selected',b===button));el('email-input').value=example.text;setDirty();predict();});el('examples').append(button);}
 }catch(e){el('error').textContent='Không thể khởi tạo: '+e.message;}})();
