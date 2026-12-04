import React,{useEffect,useRef,useState} from "react";
import {createRoot} from "react-dom/client";
import * as maplibregl from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";
import "./style.css";
import {sources,territories,communesUrl,type Base} from "./catalog";

import {initialState,transition,status as mapStatus} from "./map-state.mjs";
function App(){
 const host=useRef<HTMLDivElement>(null), map=useRef<maplibregl.Map|null>(null);
 const [base,setBase]=useState<Base>("osm"),[territory,setTerritory]=useState<keyof typeof territories>("hg");
 const [status,setStatus]=useState("Chargement"),[message,setMessage]=useState("");
 const [communes,setCommunes]=useState(false),[selected,setSelected]=useState("Aucune"),[count,setCount]=useState<number|null>(null);
 const [ready,setReady]=useState(false);
 const [layerMessage,setLayerMessage]=useState("");
 const [generation,setGeneration]=useState(0);
 const [layerStatus,setLayerStatus]=useState("Masquée");
 const source=sources[base];
 useEffect(()=>{
  let disposed=false; let evidence=initialState(); setReady(false); setStatus("Chargement");setMessage("");setCount(null);setSelected("Aucune");
  const signal=(event:string)=>{if(!disposed){evidence=transition(evidence,event);setStatus(mapStatus(evidence));}};
  let instance:maplibregl.Map|undefined;
  const fail=(msg:string)=>{if(!disposed){signal("fatal");setMessage(msg)}};
  let timer:number|undefined;
  try {
   instance=new maplibregl.Map({container:host.current!,center:territories[territory].center,zoom:territories[territory].zoom,style:{version:8,sources:{base:{type:"raster",tiles:[source.tiles],tileSize:256,maxzoom:source.maxzoom,attribution:source.attribution}},layers:[{id:"background",type:"background",paint:{"background-color":"#243645"}},{id:"base",type:"raster",source:"base"}]}});
   map.current=instance;
   instance.addControl(new maplibregl.NavigationControl(),"top-right");
   instance.on("error",()=>{signal("error");if(!disposed)setMessage("Une ressource a signalé une erreur ; le fond peut rester visible. Vérifier la console.");});
   let initialized=false;
   const init=()=>{if(!disposed&&!initialized&&instance?.isStyleLoaded()){initialized=true;setReady(true);setGeneration(n=>n+1);}};
   instance.on("styledata",init);
   instance.on("load",init);
   instance.on("idle",init);
   instance.on("sourcedata",e=>{if(e.sourceId==="base"&&e.sourceDataType==="content"&&e.isSourceLoaded){signal("tile");}});
   timer=window.setTimeout(()=>signal("timeout"),12000);
  }catch{fail("Moteur cartographique indisponible (WebGL ou navigateur).")}
  return()=>{disposed=true;if(timer!==undefined)clearTimeout(timer);instance?.remove();map.current=null;};
 },[base]);
 useEffect(()=>{map.current?.jumpTo({center:territories[territory].center,zoom:territories[territory].zoom});},[territory,ready]);
 useEffect(()=>{
  const m=map.current;if(!communes){setLayerStatus("Masquée");setLayerMessage("");return;}if(!m||!ready){setLayerStatus("En attente du style");return;}
  setLayerStatus("Chargement des communes");setLayerMessage("");
  const ctrl=new AbortController();let active=true;
  const click=(e:maplibregl.MapMouseEvent)=>{if(!m.getLayer("communes-fill"))return;const p=m.queryRenderedFeatures(e.point,{layers:["communes-fill"]})[0]?.properties;if(p){setSelected(String(p.nom??"Commune")+" ("+String(p.code??"code absent")+")");m.setFilter("communes-selected",["==",["get","code"],String(p.code)]);}};
  (async()=>{try{
   const response=await fetch(communesUrl,{signal:ctrl.signal});if(!response.ok)throw Error("HTTP "+response.status);
   const data=await response.json();
   if(data.type!=="FeatureCollection"||!Array.isArray(data.features)||!data.features.length||data.features.some((f:any)=>!/^31[0-9]{3}$/.test(String(f.properties?.code))||!["Polygon","MultiPolygon"].includes(f.geometry?.type)))throw Error("Format ou périmètre inattendu");
   if(!active||map.current!==m)return;
   m.addSource("communes",{type:"geojson",data});
   m.addLayer({id:"communes-fill",type:"fill",source:"communes",paint:{"fill-color":"#60b79d","fill-opacity":0.25}});
   m.addLayer({id:"communes-outline",type:"line",source:"communes",paint:{"line-color":"#67d3b5","line-width":["interpolate",["linear"],["zoom"],6,1.2,12,2]}});
   m.addLayer({id:"communes-selected",type:"line",source:"communes",filter:["==",["get","code"],""],paint:{"line-color":"#ffcf68","line-width":3}});
   m.on("click",click);setCount(data.features.length);setLayerStatus("Géométries chargées — rendu à vérifier");
  }catch(e){if(active){setCount(null);setLayerStatus("Erreur");setLayerMessage("Limites communales indisponibles ou invalides. "+String(e));}}})();
  return()=>{active=false;ctrl.abort();setCount(null);setSelected("Aucune");try{m.off("click",click);for(const id of ["communes-selected","communes-outline","communes-fill"])if(m.getLayer(id))m.removeLayer(id);if(m.getSource("communes"))m.removeSource("communes");}catch{}};
 },[communes,ready,generation,base]);
 return <div className="app"><header><div className="brand"><span className="mark">VF</span><div><strong>Vigie Feux AI</strong><small>GEO INTELLIGENCE PLATFORM</small></div></div><span className="badge">POC · v0.1.2</span></header>
 <aside><div className="eyebrow">EXPLORATION TERRITORIALE</div><h1>Geo Explorer</h1><p>Préparer la saison des feux 2027.</p><label htmlFor="territory">Territoire</label><select id="territory" value={territory} onChange={e=>setTerritory(e.target.value as keyof typeof territories)}>{Object.entries(territories).map(([k,v])=><option key={k} value={k}>{v.label}</option>)}</select><h2>Fonds cartographiques</h2>{Object.entries(sources).map(([k,v])=><label className="choice" key={k}><input type="radio" name="base" checked={base===k} onChange={()=>setBase(k as Base)}/>{v.label}</label>)}<h2>Couches</h2><label className="choice"><input type="checkbox" checked={communes} onChange={e=>setCommunes(e.target.checked)}/>Communes du 31</label><small>Limites : aperçu non qualifié, millésime à vérifier.</small><h2>À qualifier</h2><p>Relief 3D · forêt · vent · observations satellitaires</p><div className="notice">Démonstrateur pédagogique. Pas de guidage opérationnel.</div></aside>
 <main><div className="maphead"><div><strong>{territories[territory].label}</strong><small>Exploration géographique</small></div><span role="status" className="badge">{status}</span></div><div className="mapwrap"><div className="map" ref={host}/>{status==="Indisponible"&&<div className="overlay" role="alert">Moteur cartographique indisponible.</div>}</div><div className="details"><div><h2>Provenance du fond</h2><p>{source.provider} · {source.vintage}</p><p>{source.coverage} · unité : tuiles raster</p><a href={source.url} target="_blank" rel="noreferrer">Documentation et droits</a><p>Licence et accès effectif : qualification en attente.</p></div><div><h2>Limites communales</h2><p role="status">{layerStatus}</p><p>{count===null?"Non disponibles / non demandées":count+" géométries reçues, non qualifiées"}</p><p>Sélection : {selected}</p><p>Source : API Géo · millésime non vérifié · unité : commune.</p><p>Exposition forestière et KPI : non intégrés.</p></div></div>{message&&<p className="error" role="alert">{message}</p>}{layerMessage&&communes&&<p className="error" role="alert">{layerMessage}</p>}</main><footer>HETIC · Cas pédagogique SDIS 31 · Sources candidates · Aucun feu inventé</footer></div>;
}
createRoot(document.getElementById("root")!).render(<App/>);
