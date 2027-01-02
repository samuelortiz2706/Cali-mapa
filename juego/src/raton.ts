/** Captura el mouse sin la aceleracion de Windows; si el navegador no puede, lo captura normal. */
export function captura(c: HTMLElement) { const f = () => { try { (c.requestPointerLock() as any)?.catch?.(() => { }); } catch { /* sin captura */ } }; try { (c.requestPointerLock as any)({ unadjustedMovement: true })?.catch?.((e: any) => { if (e?.name === 'NotSupportedError') f(); }); } catch { f(); } }
/** Giro con el mouse. Con el puntero capturado, Chrome en Windows a veces entrega un movimiento falso enorme: una muestra mucho mayor que las vecinas se guarda y solo cuenta si la siguiente va igual de rapido hacia el mismo lado. */
export class Raton {
  private media = 0; private px = 0; private py = 0; private tp = -1; private desde = 0; private ult = 0;
  constructor(private gira: (dx: number, dy: number) => void) {
    document.addEventListener('pointerlockchange', () => { this.desde = performance.now(); this.media = 0; this.tp = -1; });
    addEventListener('pointermove', e => { if (!document.pointerLockElement) return; const l = e.getCoalescedEvents?.() ?? []; for (const q of l.length ? l : [e]) this.muestra(q.movementX, q.movementY, q.timeStamp || e.timeStamp); });
  }
  /** t en ms, del mismo reloj que performance.now() */
  muestra(dx: number, dy: number, t: number) {
    if (t - this.desde < 60) return; const m = Math.hypot(dx, dy); if (!m) return; if (t - this.ult > 250) this.media *= .3; this.ult = t;
    if (this.tp >= 0) { const g = Math.hypot(this.px, this.py), bien = t - this.tp < 60 && m > g * .35 && dx * this.px + dy * this.py > .6 * m * g; this.tp = -1; if (bien) { this.gira(this.px, this.py); this.gira(dx, dy); this.media = m; return; } }
    if (m > Math.max(90, this.media * 5)) { this.px = dx; this.py = dy; this.tp = t; return; }
    this.media += (m - this.media) * .2; this.gira(dx, dy);
  }
}
