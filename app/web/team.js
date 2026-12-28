'use strict';
window.teamRequest=async (path,options)=>{
   let r=await fetch(path,options);
   while(r.status===202){
     const {ticket}=await r.json();
     await new Promise(ok=>setTimeout(ok,850));
     r=await fetch('/api/team/tasks/'+encodeURIComponent(ticket));
   }

   return r
 };
