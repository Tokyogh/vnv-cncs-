document.addEventListener('keydown',e=>{if(e.key==='Escape'){const root=document.getElementById('modal-root');if(root)root.innerHTML='';}});

(function(){
  function normalize(value){return (value||'').toString().toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');}
  function enhanceSelect(select){
    if(!select || select.dataset.enhancedSearch==='true') return;
    select.dataset.enhancedSearch='true';
    const wrapper=document.createElement('div');
    wrapper.className='searchable-select-wrap';
    const input=document.createElement('input');
    input.type='search';
    input.className='form-control searchable-select-input';
    input.placeholder=select.dataset.searchPlaceholder || 'Buscar en la lista...';
    input.autocomplete='off';
    select.parentNode.insertBefore(wrapper, select);
    wrapper.appendChild(input);
    wrapper.appendChild(select);
    const original=[...select.options].map(option=>({value:option.value,text:option.text,option}));
    function filter(){
      const q=normalize(input.value);
      let visible=0;
      original.forEach(({option,text,value})=>{
        const keep=!q || normalize(text).includes(q) || normalize(value).includes(q);
        option.hidden=!keep;
        option.disabled = option.dataset.originalDisabled === 'true';
        if(keep) visible++;
      });
      wrapper.dataset.empty = visible ? 'false' : 'true';
    }
    original.forEach(({option})=>{ if(option.disabled) option.dataset.originalDisabled='true'; });
    input.addEventListener('input', filter);
    if(select.multiple){
      const help=document.createElement('small');
      help.className='searchable-select-help';
      help.textContent='Puedes mantener Ctrl presionado para seleccionar varios elementos.';
      wrapper.appendChild(help);
    }
  }
  function boot(){ document.querySelectorAll('select[data-searchable-select="true"]').forEach(enhanceSelect); }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',boot); else boot();
  document.body.addEventListener('htmx:afterSwap', boot);
})();
