export const sources = {
  osm: {label:"Carte topographique", provider:"OpenStreetMap", tiles:"https://tile.openstreetmap.org/{z}/{x}/{y}.png", attribution:"© OpenStreetMap contributors", url:"https://www.openstreetmap.org/copyright", vintage:"Fond courant, date exacte non vérifiée", coverage:"Monde", maxzoom:19},
  ortho: {label:"Photographie aérienne",provider:"IGN — BD ORTHO",tiles:"https://data.geopf.fr/wmts?SERVICE=WMTS&VERSION=1.0.0&REQUEST=GetTile&LAYER=ORTHOIMAGERY.ORTHOPHOTOS&STYLE=normal&FORMAT=image/jpeg&TILEMATRIXSET=PM&TILEMATRIX={z}&TILEROW={y}&TILECOL={x}",attribution:"© IGN",url:"https://geoservices.ign.fr/bdortho",vintage:"Millésime local non vérifié",coverage:"France, couverture effective à vérifier",maxzoom:18}
} as const;
export type Base = keyof typeof sources;
export const territories = {occitanie:{label:"Occitanie",center:[2.5,43.65] as [number,number],zoom:6.5},hg:{label:"Haute-Garonne",center:[1.2,43.35] as [number,number],zoom:8.2}};
export const communesUrl = "https://geo.api.gouv.fr/departements/31/communes?fields=nom,code,contour&format=geojson&geometry=contour";
