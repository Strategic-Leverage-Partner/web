/* Calendario tributario vivo de Strategic Leverage Partner.
   Calcula los próximos vencimientos a partir de la fecha de hoy: no necesita actualizarse a mano. */
(function(){
  var M=['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre'];
  function d(y,m,day){return new Date(y,m,day,23,59,59);}
  function items(y){
    var L=[];
    for(var m=0;m<12;m++){
      var prev=M[(m+11)%12];
      L.push({t:'IVA y retenciones en la fuente de '+prev,s:'SRI · formularios 104 y 103 · del 10 al 28 según el noveno dígito del RUC',f:d(y,m,28),a:d(y,m,10)});
      L.push({t:'Aportes al IESS de '+prev,s:'IESS · planillas de aportes y fondos de reserva',f:d(y,m,15)});
      L.push({t:'Anexo transaccional (ATS) de '+M[(m+10)%12],s:'SRI · del 10 al 28 según el noveno dígito',f:d(y,m,28),a:d(y,m,10)});
      L.push({t:'Reporte mensual a la UAFE de '+prev,s:'UAFE · sujetos obligados · dentro de los 15 días posteriores al cierre del mes',f:d(y,m,15)});
    }
    L.push({t:'IVA semestral (segundo semestre)',s:'SRI · del 10 al 28 de enero según el noveno dígito',f:d(y,0,28),a:d(y,0,10)});
    L.push({t:'Entrega del formulario 107 a los trabajadores',s:'SRI · comprobante de retenciones del año anterior',f:d(y,0,31)});
    L.push({t:'Predial de Quito con 10 % de descuento',s:'Municipio de Quito · luego 9 % hasta el 31 de enero',f:d(y,0,15)});
    L.push({t:'Décimo cuarto sueldo · Costa y Galápagos',s:'Ministerio de Trabajo',f:d(y,2,15)});
    L.push({t:'Impuesto a la renta de personas naturales',s:'SRI · del 10 al 28 de marzo según el noveno dígito',f:d(y,2,28),a:d(y,2,10)});
    L.push({t:'Pago del 15 % de utilidades a trabajadores',s:'Código del Trabajo',f:d(y,3,15)});
    L.push({t:'Impuesto a la renta de sociedades',s:'SRI · del 10 al 28 de abril según el noveno dígito',f:d(y,3,28),a:d(y,3,10)});
    L.push({t:'Estados financieros a la Superintendencia de Compañías',s:'Supercias · art. 20 de la Ley de Compañías',f:d(y,3,30)});
    L.push({t:'Último plazo con descuento del predial de Quito (1 %)',s:'Municipio de Quito · desde julio aplica recargo',f:d(y,5,30)});
    L.push({t:'IVA semestral (primer semestre)',s:'SRI · del 10 al 28 de julio según el noveno dígito',f:d(y,6,28),a:d(y,6,10)});
    L.push({t:'Décimo cuarto sueldo · Sierra y Amazonía',s:'Ministerio de Trabajo',f:d(y,7,15)});
    L.push({t:'Contribución anual a la Superintendencia de Compañías',s:'Supercias',f:d(y,8,30)});
    L.push({t:'Décimo tercer sueldo',s:'Ministerio de Trabajo',f:d(y,11,24)});
    return L;
  }
  function render(el){
    var hoy=new Date(), y=hoy.getFullYear();
    var L=items(y).concat(items(y+1)).filter(function(i){return i.f>=hoy;});
    L.sort(function(a,b){return a.f-b.f;});
    var n=parseInt(el.getAttribute('data-n')||'8',10), out='';
    L.slice(0,n).forEach(function(i){
      var dias=Math.ceil((i.f-hoy)/864e5), urg=dias<=7?' cv-urg':'';
      var fecha=i.f.getDate()+' de '+M[i.f.getMonth()]+(i.f.getFullYear()!==y?' de '+i.f.getFullYear():'');
      var rango=(i.a&&i.a>hoy)?'Desde el '+i.a.getDate()+' · ':'';
      out+='<li class="cv-i'+urg+'"><div class="cv-d"><b>'+(dias<=0?'Hoy':dias)+'</b><small>'+(dias<=0?'':(dias===1?'día':'días'))+'</small></div><div><strong>'+i.t+'</strong><span>'+rango+'Vence: '+fecha+'</span><em>'+i.s+'</em></div></li>';
    });
    el.innerHTML=out;
    var h=document.querySelectorAll('[data-cv-hoy]');
    for(var k=0;k<h.length;k++){h[k].textContent=hoy.getDate()+' de '+M[hoy.getMonth()]+' de '+y;}
  }
  function init(){var e=document.querySelectorAll('.cv-list');for(var i=0;i<e.length;i++)render(e[i]);}
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
