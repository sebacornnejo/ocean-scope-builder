/**
 * Contrato entre el servidor de cálculo, los datos publicados y los módulos de la app.
 * Se escribe antes que el resto y manda sobre cualquier encargo. Un cambio aquí obliga a revisar pipeline/ y las pruebas.
 */

export type LngLat = [lon: number, lat: number];
export type Lang = 'es' | 'en';
export type Text = Record<Lang, string>;

/* ------------------------------------------------------------------ datos */

/** Un campo por capa y día de dato. Agrega aquí cada capa nueva: solo minúsculas y números, igual que en pipeline/almacen.py. */
export type DataId = {{LAYERS}};

export interface FileRef {
  /** ruta relativa a data/, con la huella del contenido en el nombre: nunca cambia */
  f: string;
  /** bytes a descargar: la interfaz los muestra antes de bajar */
  b: number;
  /** versión con más detalle, solo a pedido */
  hd?: { f: string; b: number };
  /** porcentaje del área con dato */
  cov?: number;
}

export type NoticeCode =
  | 'stale'        // la fuente no publicó nada nuevo: se muestra lo último
  | 'missing'      // no hay ningún dato en la ventana
  | 'download'     // el servidor no pudo descargar
  | 'compute'      // falló un cálculo propio
  | 'manual';      // texto escrito por el equipo

export interface Notice {
  id: string;
  level: 'info' | 'warn' | 'error';
  code: NoticeCode;
  /** capas afectadas; vacío = toda la web */
  layers: DataId[];
  source?: string;
  /** clave de tiempo del último dato */
  last?: string;
  /** solo para code = manual */
  text?: Text;
}

export interface Manifest {
  v: 1;
  /** última corrida que terminó, ISO UTC */
  generated: string;
  /** oeste, sur, este, norte */
  region: [number, number, number, number];
  /** claves de tiempo navegables, ascendente: días, o corridas de un pronóstico (ver time.ts) */
  days: string[];
  layers: Partial<Record<DataId, Record<string, FileRef>>>;
  notices: Notice[];
}

/** Transformación aplicada antes de cuantizar. l20: ln(1 + v/20), para profundidad en metros. */
export type Transform = 'lin' | 'log10' | 'l20';

export interface Band {
  name: string;
  /** 0 = sin dato; 1..255 = min..max en el espacio transformado */
  q: Uint8Array;
  min: number;
  max: number;
  tf: Transform;
}

/** Grilla regular lon/lat. Fila 0 al norte; lon0/lat0 son el centro de la primera celda y dlat es negativo. */
export interface Field {
  id: string;
  /** clave de tiempo, ver time.ts */
  day: string;
  nx: number;
  ny: number;
  lon0: number;
  lat0: number;
  dlon: number;
  dlat: number;
  bands: Band[];
}

/* ------------------------------------------------------------------ mapa */

export interface VesselFix {
  lon: number;
  lat: number;
  /** m; null si se ingresó a mano */
  accuracy: number | null;
  source: 'gps' | 'manual';
  time: number;
  /** grados y m/s, si el equipo los informa */
  heading: number | null;
  speed: number | null;
}

export interface MapEvents {
  tap: (p: LngLat) => void;
  hold: (p: LngLat) => void;
  hover: (p: LngLat | null) => void;
  /** la persona movió el mapa: deja de seguir al barco */
  userPan: () => void;
  ready: () => void;
}

/** Lo único que la interfaz sabe del mapa. Así se escriben y prueban por separado. */
export interface MapView {
  on<K extends keyof MapEvents>(e: K, fn: MapEvents[K]): void;
  setField(field: Field | null): void;
  setFlow(current: Field | null): void;
  setVessel(fix: VesselFix | null, follow: boolean): void;
  setLang(lang: Lang): void;
  flyTo(p: LngLat, zoom?: number): void;
  fitRegion(): void;
  /** espacio tapado por paneles, en px, para centrar bien */
  setPadding(p: { top: number; right: number; bottom: number; left: number }): void;
  resize(): void;
}
