const $ = (id) => document.getElementById(id);
let subscriptions = JSON.parse(localStorage.getItem('subtrack_subscriptions') || '[]');
const today = new Date(); today.setHours(0,0,0,0);
const money = n => new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:0}).format(n);
const dateObj = s => new Date(s+'T00:00:00');
const niceDate = s => dateObj(s).toLocaleDateString('en-IN',{day:'numeric',month:'short',year:'numeric'});
const daysUntil = s => Math.ceil((dateObj(s)-today)/86400000);
const save = () => localStorage.setItem('subtrack_subscriptions',JSON.stringify(subscriptions));
const monthlyCost = s => s.cycle === 'monthly' ? Number(s.cost) : Number(s.cost)/12;
$('today-label').textContent = today.toLocaleDateString('en-IN',{weekday:'short',day:'numeric',month:'short',year:'numeric'});

function render(){
  const monthly = subscriptions.reduce((a,s)=>a+monthlyCost(s),0);
  const monthlyPlans = subscriptions.filter(s=>s.cycle==='monthly').reduce((a,s)=>a+Number(s.cost),0);
  const annualPlans = subscriptions.filter(s=>s.cycle==='yearly').reduce((a,s)=>a+Number(s.cost)/12,0);
  const upcoming = subscriptions.filter(s=>daysUntil(s.renewal)>=0 && daysUntil(s.renewal)<=30).sort((a,b)=>a.renewal.localeCompare(b.renewal));
  $('total-count').textContent=subscriptions.length;
  $('monthly-total').textContent=money(monthly);
  $('annual-total').textContent=money(monthly*12);
  $('upcoming-count').textContent=upcoming.length;
  $('spend-total').innerHTML=`${money(monthly)} <span>/ month</span>`;
  $('monthly-plan-total').textContent=money(monthlyPlans);
  $('annual-plan-monthly').textContent=money(annualPlans);
  $('monthly-bar').style.width=monthly ? `${monthlyPlans/monthly*100}%` : '0%';
  $('upcoming-list').innerHTML=upcoming.length ? upcoming.map(itemHTML).join('') : '<div class="empty-state">No renewals in the next 30 days.</div>';
  renderRows();
  renderCalendar();
}
function itemHTML(s){
  const d=daysUntil(s.renewal);
  return `<div class="renewal-item"><div class="app-icon">${escapeHTML(s.name.slice(0,2).toUpperCase())}</div><div class="renewal-info"><strong>${escapeHTML(s.name)}</strong><small>${escapeHTML(s.owner)} · ${money(Number(s.cost))} / ${s.cycle==='monthly'?'month':'year'}</small></div><div class="renewal-date"><strong>${niceDate(s.renewal)}</strong>${d===0?'Today':d===1?'Tomorrow':`In ${d} days`}</div></div>`;
}
function renderRows(){
  const q=($('search-input')?.value||'').toLowerCase();
  const list=subscriptions.filter(s=>(s.name+' '+s.owner).toLowerCase().includes(q));
  $('subscription-rows').innerHTML=list.map(s=>{
    const d=daysUntil(s.renewal),soon=d>=0&&d<=30;
    return `<tr><td>${escapeHTML(s.name)}</td><td>${escapeHTML(s.owner)}</td><td>${money(Number(s.cost))}</td><td>${s.cycle==='monthly'?'Monthly':'Yearly'}</td><td>${niceDate(s.renewal)}</td><td><span class="status ${soon?'soon':''}">${d<0?'Past due':soon?'Renewing soon':'Upcoming'}</span></td><td><button class="delete-btn" title="Delete subscription" data-delete="${s.id}">×</button></td></tr>`;
  }).join('');
  $('empty-state').classList.toggle('hidden',list.length>0);
}
function renderCalendar(){
  const days=Math.max(0,Number($('reminder-days').value)||0);
  const list=[...subscriptions].sort((a,b)=>a.renewal.localeCompare(b.renewal));
  const filtered=list.filter(s=>daysUntil(s.renewal)>=0&&daysUntil(s.renewal)<=days);
  $('calendar-list').innerHTML=filtered.length?filtered.map(itemHTML).join(''):'<div class="empty-state">No renewals found in this reminder window.</div>';
}
function escapeHTML(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
function openModal(){ $('modal').classList.remove('hidden'); $('form-error').textContent=''; }
function closeModal(){ $('modal').classList.add('hidden'); $('subscription-form').reset(); }
$('add-top').onclick=openModal;
$('close-modal').onclick=closeModal;
$('cancel-modal').onclick=closeModal;
$('modal').addEventListener('click',e=>{if(e.target===$('modal'))closeModal();});
$('subscription-form').addEventListener('submit',e=>{
  e.preventDefault();
  const f=new FormData(e.target), name=f.get('name').trim(), owner=f.get('owner').trim(), cost=Number(f.get('cost')), cycle=f.get('cycle'), renewal=f.get('renewal');
  if(!name||!owner||!Number.isFinite(cost)||cost<=0||!renewal){$('form-error').textContent='Please enter valid details in every field.';return;}
  if(subscriptions.some(s=>s.name.toLowerCase()===name.toLowerCase())){$('form-error').textContent='A subscription with this name already exists.';return;}
  subscriptions.push({id:Date.now().toString(),name,owner,cost,cycle,renewal});
  save();render();closeModal();
});
$('subscription-rows').addEventListener('click',e=>{
  const id=e.target.dataset.delete;if(!id)return;
  if(confirm('Delete this subscription?')){subscriptions=subscriptions.filter(s=>s.id!==id);save();render();}
});
$('search-input').addEventListener('input',renderRows);
$('reminder-days').addEventListener('input',renderCalendar);
document.querySelectorAll('.nav-item').forEach(btn=>btn.addEventListener('click',()=>showView(btn.dataset.view)));
document.querySelectorAll('[data-goto]').forEach(btn=>btn.addEventListener('click',()=>showView(btn.dataset.goto)));
function showView(view){
  document.querySelectorAll('.view').forEach(v=>v.classList.add('hidden'));
  $(`${view}-view`).classList.remove('hidden');
  document.querySelectorAll('.nav-item').forEach(b=>b.classList.toggle('active',b.dataset.view===view));
  $('page-title').textContent={dashboard:'Dashboard',subscriptions:'Subscriptions',calendar:'Renewal calendar'}[view];
}
$('export-btn').onclick=()=>{
  const rows=[['Subscription','Owner','Cost (INR)','Billing cycle','Renewal date'],...subscriptions.slice().sort((a,b)=>a.renewal.localeCompare(b.renewal)).map(s=>[s.name,s.owner,s.cost,s.cycle,s.renewal])];
  const csv=rows.map(row=>row.map(v=>`"${String(v).replace(/"/g,'""')}"`).join(',')).join('\n');
  const blob=new Blob([csv],{type:'text/csv;charset=utf-8;'});
  const url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download='renewal_calendar.csv';a.click();URL.revokeObjectURL(url);
};
render();
