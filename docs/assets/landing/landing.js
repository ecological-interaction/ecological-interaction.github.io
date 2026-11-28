/* Small progressive enhancement for the inline SVG; no third-party dependencies. */
(async () => {
  const root=document.querySelector('.ei-landing'); if(!root)return;
  const response=await fetch(new URL('diagram-data.json',document.currentScript?.src || [...document.scripts].find(s=>s.src.endsWith('/landing.js')).src));
  if(!response.ok)return;
  const {blocks}=await response.json();
  const controls=[...root.querySelectorAll('[data-block]')];
  const select=(key,announce=true)=>{
    const block=blocks[key]; if(!block)return;
    controls.forEach(control=>control.setAttribute('aria-pressed',String(control.dataset.block===key)));
    const panel=root.querySelector('#block-details');panel.setAttribute('aria-live',announce?'polite':'off');
    root.querySelector('#block-name').textContent=block.name;
    root.querySelector('#block-description').textContent=block.description;
    const navigation=root.querySelector('#block-navigation');navigation.replaceChildren();
    if(block.url){const a=document.createElement('a');a.href=block.url;a.textContent=`Explore ${block.name} →`;navigation.append(a);}
    else{const status=document.createElement('p');status.className='ei-pending';status.textContent='Section destination pending confirmation.';navigation.append(status);}
    if(block.capability_url){const a=document.createElement('a');a.href=block.capability_url;a.textContent=block.capability_label+' →';navigation.append(a);}
  };
  controls.forEach(control=>{
    control.addEventListener('click',event=>{event.preventDefault();select(control.dataset.block)});
    control.addEventListener('keydown',event=>{if(event.key===' '){event.preventDefault();select(control.dataset.block)}});
  });
  select('UNDERSTANDING',false);
})();
