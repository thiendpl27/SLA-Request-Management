const one=(s,p=document)=>p.querySelector(s), all=(s,p=document)=>Array.from(p.querySelectorAll(s))
one('#menu')?.addEventListener('click',()=>document.body.classList.toggle('collapsed'))
one('#show')?.addEventListener('click',()=>{
 const field=one('#id_password')
 field.type=field.type==='password'?'text':'password'
 one('#show i').classList.toggle('bi-eye-slash')
})
all('nav a').filter(a=>a.pathname===location.pathname || (a.pathname!=='/'&&location.pathname.startsWith(a.pathname))).forEach(a=>a.classList.add('active'))
all('[data-link]').forEach(row=>row.onclick=event=>{
  if(!event.target.closest('a') && !window.getSelection()?.toString()) location.assign(row.dataset.link)
})

const unreadDot=one('#unread-comments')
if(unreadDot){
 let pending=false
 async function refreshComments(){
  if(document.hidden || pending)return
  pending=true
  try{
   const response=await fetch('/requests/unread/',{cache:'no-store'})
   if(!response.ok || response.redirected)return
   const ids=new Set(await response.json())
   unreadDot.hidden=!ids.size
   unreadDot.closest('a').href=ids.size?'/requests/?all=1':'/requests/'
   for(const dot of all('[data-unread-id]'))dot.hidden=!ids.has(Number(dot.dataset.unreadId))
  }catch{ /* Retry on the next refresh. */ }
  finally{pending=false}
 }
 window.addEventListener('pageshow',refreshComments)
 document.addEventListener('visibilitychange',refreshComments)
 setInterval(refreshComments,30000)
}

for (const stock of all('input[name="stock"]')) {
  stock.addEventListener('input', () => {
    if (stock.value.includes(',')) stock.value = stock.value.replace(',', '.')
  })
}
