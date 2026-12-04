import React,{useEffect,useRef,useState} from "react";
import {createRoot} from "react-dom/client";
import * as maplibregl from "maplibre-gl";
import workerUrl from "maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url";
import "maplibre-gl/dist/maplibre-gl.css";
import "./style.css";
import {sources,territories,communesUrl,type Base} from "./catalog";

import {initialState,transition,status as mapStatus} from "./map-state.mjs";
// MapLibre v6 ESM: Vite doit résoudre explicitement le worker avant toute carte.
maplibregl.setWorkerUrl(workerUrl);
function App(){
 const host=useRef<HTMLDivElement>(null), map=useRef<maplibregl.Map|null>(null);
 const [base,setBase]=useState<Base>("osm"),[territory,setTerritory]=useState<keyof typeof territories>("hg");
 const [status,setStatus]=useState("Chargement"),[message,setMessage]=useState("");
 const [communes,setCommunes]=useState(false),[selected,setSelected]=useState("Aucune"),[count,setCount]=useState<number|null>(null);
 const [ready,setReady]=useState(false);
 const bounds=useRef<maplibregl.LngLatBounds|null>(null);
 const [visible,setVisible]=useState(0);
 const recenter=()=>{const m=map.current;if(!m)return;if(territory==="hg"&&bounds.current&&!fixture)m.fitBounds(bounds.current,{padding:35,duration:0});else m.jumpTo({center:territories[territory].center,zoom:territories[territory].zoom});};
 const [fixture,setFixture]=useState(false);
 const [layerMessage,setLayerMessage]=useState("");
 const [generation,setGeneration]=useState(0);
 const [layerStatus,setLayerStatus]=useState("Masquée");
 const source=sources[base];
 const synthetic={type:"FeatureCollection" as const,features:[{type:"Feature" as const,properties:{code:"TEST",nom:"Polygone synthétique — diagnostic uniquement"},geometry:{type:"Polygon" as const,coordinates:[[[1.1,43.25],[1.3,43.25],[1.3,43.45],[1.1,43.45],[1.1,43.25]]]}}]};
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
   instance.on("error",e=>{console.error("MapLibre",e.error);signal("error");if(!disposed)setMessage("Une ressource a signalé une erreur ; le fond peut rester visible. Vérifier la console.");});
   let initialized=false;
   const init=()=>{if(!disposed&&!initialized&&instance?.isStyleLoaded()){initialized=true;setReady(true);setGeneration(n=>n+1);}};
   instance.on("styledata",init);
   instance.on("load",init);
   instance.on("idle",init);
   instance.on("idle",()=>{if(!disposed&&!evidence.seen){signal("timeout");}});
   instance.on("sourcedata",e=>{if(e.sourceId==="base"&&e.sourceDataType==="content"&&e.tile?.state==="loaded"){signal("tile");}});
   timer=window.setTimeout(()=>signal("timeout"),12000);
  }catch{fail("Moteur cartographique indisponible (WebGL ou navigateur).")}
  return()=>{disposed=true;if(timer!==undefined)clearTimeout(timer);instance?.remove();map.current=null;};
 },[base]);
 useEffect(()=>{recenter();},[territory,ready]);
 useEffect(()=>{
  const m=map.current;if(!communes){setLayerStatus("Masquée");setLayerMessage("");return;}if(!m||!ready){setLayerStatus("En attente du style");return;}
  setVisible(0);setLayerStatus("Chargement des communes");setLayerMessage("");
  const ctrl=new AbortController();let active=true;
  const updateVisible=()=>{if(active&&m.getLayer("communes-fill")){const rendered=m.queryRenderedFeatures({layers:["communes-fill"]});const unique=new Set(rendered.map(f=>String(f.properties.code))).size;setVisible(unique);setLayerStatus(unique?"Couche affichée — aperçu candidat":"Aucun objet dans la vue");console.info("GEO rendu",{objects:rendered.length,unique});}};
  const click=(e:maplibregl.MapMouseEvent)=>{if(!m.getLayer("communes-fill"))return;const p=m.queryRenderedFeatures(e.point,{layers:["communes-fill"]})[0]?.properties;if(p){setSelected(String(p.nom??"Commune")+" ("+String(p.code??"code absent")+")");m.setFilter("communes-selected",["==",["get","code"],String(p.code)]);}};
  (async()=>{try{
   const data=fixture?synthetic:await (async()=>{const response=await fetch(communesUrl,{signal:ctrl.signal});if(!response.ok)throw Error("HTTP "+response.status);return response.json();})();
   if(!fixture&&(data.type!=="FeatureCollection"||!Array.isArray(data.features)||data.features.length!==586||new Set(data.features.map((f:any)=>String(f.properties?.code))).size!==586||data.features.some((f:any)=>!/^31[0-9]{3}$/.test(String(f.properties?.code))||!["Polygon","MultiPolygon"].includes(f.geometry?.type))))throw Error("Format ou périmètre inattendu");
   if(!active||map.current!==m)return;
   if(!fixture){const bb=new maplibregl.LngLatBounds();const visit=(a:any)=>{if(typeof a[0]==="number")bb.extend([a[0],a[1]]);else a.forEach(visit);};data.features.forEach((f:any)=>visit(f.geometry.coordinates));bounds.current=bb;if(territory==="hg")m.fitBounds(bb,{padding:35,duration:0});}
   m.addSource("communes",{type:"geojson",data});
   console.info("GEO diagnostic", {fixture,count:data.features.length,center:m.getCenter(),zoom:m.getZoom(),canvas:[m.getCanvas().width,m.getCanvas().height]});
   m.addLayer({id:"communes-fill",type:"fill",source:"communes",paint:{"fill-color":"#60b79d","fill-opacity":0.25}});
   m.addLayer({id:"communes-outline",type:"line",source:"communes",paint:{"line-color":"#67d3b5","line-width":["interpolate",["linear"],["zoom"],6,1.2,12,2]}});
   m.addLayer({id:"communes-selected",type:"line",source:"communes",filter:["==",["get","code"],""],paint:{"line-color":"#ffcf68","line-width":3}});
   m.on("click",click);setCount(data.features.length);setLayerStatus("Géométries chargées — rendu à vérifier");
   m.on("idle",updateVisible);
  }catch(e){if(active){console.error("GEO couche",e);setCount(null);setLayerStatus("Erreur");setLayerMessage("Limites communales indisponibles ou invalides. "+String(e));}}})();
  return()=>{active=false;ctrl.abort();setCount(null);setVisible(0);setSelected("Aucune");try{m.off("click",click);m.off("idle",updateVisible);for(const id of ["communes-selected","communes-outline","communes-fill"])if(m.getLayer(id))m.removeLayer(id);if(m.getSource("communes"))m.removeSource("communes");}catch{}};
 },[communes,ready,generation,base,fixture]);
 return <div className="app"><header><div className="brand"><span className="mark">VF</span><div><strong>Vigie Feux AI</strong><small>GEO INTELLIGENCE PLATFORM</small></div></div><span className="badge">POC · v0.1.5</span></header>
 <aside><div className="eyebrow">EXPLORATION TERRITORIALE</div><h1>Geo Explorer</h1><p>Préparer la saison des feux 2027.</p><label htmlFor="territory">Territoire</label><select id="territory" value={territory} onChange={e=>setTerritory(e.target.value as keyof typeof territories)}>{Object.entries(territories).map(([k,v])=><option key={k} value={k}>{v.label}</option>)}</select><h2>Fonds cartographiques</h2>{Object.entries(sources).map(([k,v])=><label className="choice" key={k}><input type="radio" name="base" checked={base===k} onChange={()=>setBase(k as Base)}/>{v.label}</label>)}<h2>Couches</h2><label className="choice"><input type="checkbox" checked={communes} onChange={e=>setCommunes(e.target.checked)}/>Communes du 31</label><details><summary>Diagnostic technique</summary><label className="choice"><input type="checkbox" checked={fixture} onChange={e=>{setFixture(e.target.checked);setCommunes(true);setTerritory("hg");map.current?.jumpTo({center:[1.2,43.35],zoom:8.2});}}/>Diagnostic synthétique (pas une commune réelle)</label></details><button className="recenter" onClick={recenter}>Recentrer</button><small>Limites : aperçu non qualifié, millésime à vérifier.</small><h2>À qualifier</h2><p>Relief 3D · forêt · vent · observations satellitaires</p><div className="notice">Démonstrateur pédagogique. Pas de guidage opérationnel.</div></aside>
 <main><div className="maphead"><div><strong>{territories[territory].label}</strong><small>Exploration géographique</small></div><span role="status" className="badge">{status}</span></div><div className="mapwrap"><div className="map" ref={host}/>{status==="Indisponible"&&<div className="overlay" role="alert">Moteur cartographique indisponible.</div>}</div><div className="details"><div><h2>Provenance du fond</h2><p>{source.provider} · {source.vintage}</p><p>{source.coverage} · unité : tuiles raster</p><a href={source.url} target="_blank" rel="noreferrer">Documentation et droits</a><p>Licence et accès effectif : qualification en attente.</p></div><div><h2>Limites communales</h2><p role="status">{layerStatus}</p><p>{count===null?"Non disponibles / non demandées":count+(fixture?" géométrie synthétique — test uniquement":" géométries reçues, non qualifiées")}</p><p>Entités distinctes dans la vue : {visible}</p><p>Sélection : {selected}</p><p>{fixture?"Fixture synthétique — aucun usage métier.":"Source : API Géo · millésime non vérifié · unité : commune."}</p><p>Exposition forestière et KPI : non intégrés.</p></div></div>{message&&<p className="error" role="alert">{message}</p>}{layerMessage&&communes&&<p className="error" role="alert">{layerMessage}</p>}</main><footer>HETIC · Cas pédagogique SDIS 31 · Sources candidates · Aucun feu inventé</footer></div>;
}
createRoot(document.getElementById("root")!).render(<App/>);
