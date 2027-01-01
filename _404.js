(function(){var X=__DATI__;
var D=new Date(),G=""+D.getFullYear()+("0"+(D.getMonth()+1)).slice(-2)+("0"+D.getDate()).slice(-2),noi=false;try{noi=localStorage.getItem("bussola_interno")==="1"}catch(e){}
var hit=function(k){if(noi)return;try{fetch("https://abacus.jasoncameron.dev/hit/bussolaacquisti-it/"+k,{mode:"cors",keepalive:true,credentials:"omit",referrerPolicy:"no-referrer"}).catch(function(){})}catch(e){}};
var p="";try{p=decodeURIComponent(location.pathname)}catch(e){p=location.pathname}
p=p.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"").replace(/\.html?$/,"").replace(/^\/+|\/+$/g,"").split("/").pop().replace(/[^a-z0-9-]/g,"");
var q=p.replace(/-/g,""),dest=X.m[p]||X.m[q]||(X.s.indexOf(p)>=0?p:null);
var lev=function(a,b){var d=[],i,j;for(i=0;i<=a.length;i++)d[i]=[i];for(j=0;j<=b.length;j++)d[0][j]=j;for(i=1;i<=a.length;i++)for(j=1;j<=b.length;j++)d[i][j]=Math.min(d[i-1][j]+1,d[i][j-1]+1,d[i-1][j-1]+(a[i-1]===b[j-1]?0:1));return d[a.length][b.length]};
if(!dest&&q.length>=3){var best=null,bd=9;for(var k in X.m){var dd=lev(q,k);if(dd<bd){bd=dd;best=k}}if(best&&bd<=(q.length>6?2:1))dest=X.m[best];
if(!dest)for(var k2 in X.m)if(k2.length>=4&&(q.indexOf(k2)===0||k2.indexOf(q)===0)){dest=X.m[k2];break}}
hit("404-"+G);if(p)hit("404p-"+p.slice(0,50));
if(dest){hit("404r-"+G);location.replace("/"+dest+".html?da=video"+location.hash);}
})();
