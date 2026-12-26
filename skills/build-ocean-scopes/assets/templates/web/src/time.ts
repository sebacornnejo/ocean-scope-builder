import type { Lang } from './contract';

/** Zona de la campaña. La hora del equipo puede estar mal puesta: no se usa. */
export const ZONE = '{{ZONE}}';

/**
 * Claves de tiempo del manifiesto: 'AAAA-MM-DD' (dato diario), 'AAAA-MM-DDTHH' (inicio de una corrida, con todos sus pasos)
 * o 'AAAA-MM-DDTHH+PPP' (corrida y paso en horas). Siempre UTC.
 */
export function parseKey(key: string, step = 0): { init: Date; step: number; valid: Date } {
  const m = /^(\d{4}-\d{2}-\d{2})(?:T(\d{2})(?:\+(\d{3}))?)?$/.exec(key);
  if (!m) throw new Error('clave de tiempo: ' + key);
  const init = new Date(`${m[1]}T${m[2] ?? '00'}:00:00Z`);
  const h = m[3] ? Number(m[3]) : step;
  return { init, step: h, valid: new Date(init.getTime() + h * 3600e3) };
}

const text = (d: Date, lang: Lang, zone: string) =>
  new Intl.DateTimeFormat(lang === 'es' ? 'es-419' : 'en-GB', {
    weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit', hourCycle: 'h23', timeZone: zone,
  }).format(d);

/** Las dos horas que se muestran juntas, cada una con su día: cambian de fecha en momentos distintos. */
export function stamp(d: Date, lang: Lang, zone = ZONE): { local: string; utc: string } {
  return { local: text(d, lang, zone), utc: text(d, lang, 'UTC') + ' UTC' };
}
