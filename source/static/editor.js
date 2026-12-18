const editor=one('#editor'), kind=editor.dataset.kind, count=one('#id_form-TOTAL_FORMS')
const active=()=>all('.line:not(.removed)')
function numberLines(){
 active().forEach((line,i)=>one('h2 span',line).textContent=i+1)
}
function bind(line){
 const field=k=>one('[name$="-'+k+'"]',line)
 const deleted=field('DELETE'), results=one('.results',line), photo=one('.photo',line)
 const quantity=field('quantity')
 quantity.addEventListener('beforeinput',event=>{
  if(!event.data || !event.inputType.startsWith('insert')) return
  const next=quantity.value.slice(0,quantity.selectionStart)+event.data+quantity.value.slice(quantity.selectionEnd)
  if(!/^\d*(?:[.,]\d*)?$/.test(next)) event.preventDefault()
 })
 quantity.addEventListener('input',()=>{
  if(quantity.value.includes(',')) quantity.value=quantity.value.replace(',','.')
 })
 function remove(){
  deleted.checked=true
  line.classList.add('removed')
  numberLines()
 }
 if(deleted.checked)remove()
 if(kind==='MR'&&field('number').value)line.dataset.filled='1'
 one('.remove',line).onclick=()=>{remove();refreshWarnings()}
 let timer, serial=0
 function clearPhoto(){
  field('image').value=''
  photo.hidden=true
  photo.removeAttribute('src')
 }
 function fill(item){
  for(const [k,v] of Object.entries(item)) if(field(k)&&k!=='image')field(k).value=v
  if(kind==='PR'){
   one('.find',line).value=''
   field('origin').value=item.id
   photo.hidden=!item.image
   if(item.image)photo.src='/photo/master/'+item.id+'/'
   field('image').value=''
  }
  results.textContent=''
  refreshWarnings()
 }
 function search(input,check=false){
  const version=++serial
  clearTimeout(timer)
  const q=input.value.trim()
  results.textContent=''
  if(!q)return
  timer=setTimeout(async()=>{
   try{
    const response=await fetch('/lookup/'+kind+'/?q='+encodeURIComponent(q)+(kind==='MR'?'&exact=1':''))
    if(!response.ok)throw new Error()
    const rows=await response.json()
    if(serial!==version)return
    if(kind==='MR'){
     if(rows.length){fill(rows[0]);line.dataset.filled='1'}
     else results.textContent=response.headers.get('X-Material-Status')==='inactive'
      ? editor.dataset.inactive : editor.dataset.new
     return
    }
    if(!check && !rows.length)results.textContent=results.dataset.empty
    if(check && rows.length)results.textContent=editor.dataset.similar
    for(const item of rows){
     const b=document.createElement('button')
     b.type='button'
     b.textContent=['EQ-'+item.id,item.name,item.brand,item.model,item.specification].join(' · ')
     if(item.image){
      const img=new Image()
      img.src='/photo/master/'+item.id+'/'
      b.prepend(img)
     }
     b.onclick=()=>fill(item)
     results.append(b)
    }
   }catch{if(serial===version)results.textContent=editor.dataset.error}
  },250)
 }
  field('image').onchange=e=>{
   if(e.target.files.length){photo.src=URL.createObjectURL(e.target.files[0]);photo.hidden=false}
  }
 if(kind==='PR'){
  for(const key of ['brand','model'])field(key).addEventListener('input',()=>{
   if(field('origin').value || !photo.hidden){
    field('origin').value=''
    clearPhoto()
    results.textContent=editor.dataset.changed
   }
  })
  one('.find',line).oninput=e=>search(e.target)
  field('name').oninput=e=>{if(!field('origin').value)search(e.target,true)}
 }else field('number').oninput=e=>{
   clearPhoto()
   if(line.dataset.filled){
    for(const k of ['name','model','specification'])field(k).value=''
    delete line.dataset.filled
   }
   search(e.target)
  }
}
all('.line').forEach(bind)
numberLines()
one('#add').onclick=()=>{
 if(+count.value>=100)return
 one('#lines').insertAdjacentHTML('beforeend',one('template').innerHTML.replaceAll('__prefix__',count.value++))
 bind(one('#lines').lastElementChild)
 numberLines()
 refreshWarnings()
 one('#lines').lastElementChild.scrollIntoView()
}
const warning=one('#request-warning')
function validateLines(focus=false){
 const lines=active()
 let first=null
 for(const line of lines){
  for(const field of all('[data-required]',line)){
   const empty=field.type==='file'
    ? !field.files.length && one('.photo',line).hidden
    : !field.value.trim()
   let message=empty ? field.dataset.required : ''
   if(!empty && field.name.endsWith('-quantity') && !(Number(field.value)>0)){
    message=warning.dataset.positive
   }
   const id=field.id+'-warning'
   let hint=document.getElementById(id)
   if(message){
    if(!hint){
     hint=document.createElement('small')
     hint.id=id
     hint.className='error'
     const notes=one('.field-notes',field.parentElement)
     if(notes)notes.append(hint)
     else field.after(hint)
    }
    hint.textContent=message
    field.classList.add('is-invalid')
    field.setAttribute('aria-invalid','true')
    field.setAttribute('aria-errormessage',id)
    first ||= field
   }else if(hint){
    hint.remove()
    field.classList.remove('is-invalid')
    field.removeAttribute('aria-invalid')
    field.removeAttribute('aria-errormessage')
   }
  }
 }
 warning.hidden=!!lines.length && !first
 if(!warning.hidden)warning.textContent=lines.length ? warning.dataset.missing : warning.dataset.empty
 if(!warning.hidden && focus){
  one('dialog',editor).close()
  const target=first || one('#add')
  target.focus({preventScroll:true})
  target.scrollIntoView({block:'center'})
 }
 return warning.hidden
}
function refreshWarnings(){
 if(!warning.hidden)validateLines()
}
editor.addEventListener('input',refreshWarnings)
editor.addEventListener('change',refreshWarnings)
one('#review').onclick=()=>{
 if(!validateLines(true))return
 const summary=one('#summary')
 summary.replaceChildren()
 const table=document.createElement('table')
 const header=table.createTHead().insertRow()
 const body=table.createTBody()
 function heading(label){
  const th=document.createElement('th')
  th.textContent=label
  header.append(th)
 }
 heading(editor.dataset.index)
 active().forEach((line,i)=>{
  const row=body.insertRow()
  row.insertCell().textContent=i+1
  for(const div of all('.grid > div',line)){
   const field=one('input,textarea,select',div)
   if(!i)heading(one('label',div).textContent.replace(/[:：]$/, ''))
   const cell=row.insertCell()
   if(field.type==='file'){
    const image=one('.photo',line)
    if(!image.hidden)cell.append(image.cloneNode())
   }else cell.textContent=field.value || '—'
  }
 })
 summary.append(table)
 one('dialog').showModal()
}
editor.onsubmit=e=>{
 if(!e.submitter?.name || editor.dataset.busy ||
    (e.submitter.value==='submit' && !validateLines(true)))e.preventDefault()
 else editor.dataset.busy='1'
}
