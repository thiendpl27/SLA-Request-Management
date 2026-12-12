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
