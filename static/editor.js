const editor=one('#editor'), kind=editor.dataset.kind, count=one('#id_form-TOTAL_FORMS')
const active=()=>all('.line:not(.removed)')
function numberLines(){
 active().forEach((line,i)=>one('h2 span',line).textContent=i+1)
}
function bind(line){
 const field=k=>one('[name$="-'+k+'"]',line)
 const deleted=field('DELETE'), results=one('.results',line), photo=one('.photo',line)
 function remove(){
  deleted.checked=true
  line.classList.add('removed')
  numberLines()
 }
 if(deleted.checked)remove()
 if(kind==='MR'&&field('number').value)line.dataset.filled='1'
 one('.remove',line).onclick=remove
 let timer, serial=0
 function fill(item){
  for(const [k,v] of Object.entries(item)) if(field(k)&&k!=='image')field(k).value=v
  if(kind==='PR'){
   field('origin').value=item.id
   photo.hidden=!item.image
   if(item.image)photo.src='/photo/master/'+item.id+'/'
   field('image').value=''
  }
  results.textContent=''
 }
 function search(input,check=false){
  const version=++serial
  clearTimeout(timer)
  const q=input.value.trim()
  results.textContent=''
  if(!q)return
  timer=setTimeout(async()=>{
   try{
    const rows=await (await fetch('/lookup/'+kind+'/?q='+encodeURIComponent(q)+(kind==='MR'?'&exact=1':''))).json()
    if(serial!==version)return
    if(kind==='MR'){
     if(rows.length){fill(rows[0]);line.dataset.filled='1'}
     else results.textContent='New material'
     return
    }
    if(check && rows.length)results.textContent='Similar equipment found. Check the catalog.'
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
   }catch{results.textContent='Lookup unavailable'}
  },250)
 }
 if(kind==='PR'){
  one('.find',line).oninput=e=>search(e.target)
  field('name').oninput=e=>{if(!field('origin').value)search(e.target,true)}
  field('image').onchange=e=>{
   if(e.target.files.length){photo.src=URL.createObjectURL(e.target.files[0]);photo.hidden=false}
  }
 }else field('number').oninput=e=>{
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
 one('#lines').lastElementChild.scrollIntoView()
}
one('#review').onclick=()=>{
 const summary=one('#summary')
 summary.replaceChildren()
 active().forEach((line,i)=>{
  const block=document.createElement('p')
  block.className='border-bottom py-3'
  block.textContent=(i+1)+'. '+all('.grid div',line).map(d=>one('label',d).textContent+' '+one('input,textarea',d).value).join(' · ')
  if(!one('.photo',line).hidden)block.prepend(one('.photo',line).cloneNode())
  summary.append(block)
 })
 one('dialog').showModal()
}
editor.onsubmit=e=>{
 if(!e.submitter?.name||editor.dataset.busy)e.preventDefault()
 else editor.dataset.busy='1'
}
