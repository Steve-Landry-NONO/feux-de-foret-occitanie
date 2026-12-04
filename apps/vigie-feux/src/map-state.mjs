// A decoded raster tile is evidence of access, not of full viewport coverage.
export function initialState(){return {seen:false,errors:0,timeout:false,fatal:false};}
export function transition(s,event){
 switch(event){
 case "tile":return {...s,seen:true};
 case "error":return {...s,errors:s.errors+1};
 case "timeout":return {...s,timeout:true};
 case "fatal":return {...s,fatal:true};
 default:return s;
 }
}
export function status(s){
 if(s.fatal)return "Indisponible";
 if(s.seen)return s.errors?"Aperçu partiel — non qualifié":"Aperçu — non qualifié";
 if(s.timeout)return "Rendu non confirmé";
 return "Chargement";
}
