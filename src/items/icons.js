/** Photographs item models into data URLs with the game's own renderer. */
import * as THREE from 'three';
export function drawIcons(g, items, S = 160) {
  const gl = g.r.gl, scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(26, 1, .01, 10), rt = new THREE.WebGLRenderTarget(S, S, { samples: 4 }), out = {}, env = g.areas.stores.mat.env.value, keep = env.clone(); env.setRGB(1.5, 1.4, 1.25); scene.environment = g.r.scene.environment;
  const k = new THREE.DirectionalLight('#ffe2b8', 3.2); k.position.set(-1, 1.6, 1.4); const f = new THREE.DirectionalLight('#8fb0ff', .9); f.position.set(1.5, .3, -.6); scene.add(k, f); const px = new Uint8Array(S * S * 4), c = document.createElement('canvas'); c.width = c.height = S; const x = c.getContext('2d');
  for (const [id, I] of Object.entries(items)) {
    const o = g.areas.stores.make(I.model[0], 1); o.position.set(0, 0, 0); o.rotation.y = -.55; if (id === 'gloves') o.rotation.x = 1.1; scene.add(o); o.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(o), m = b.getCenter(new THREE.Vector3()), r = b.getSize(new THREE.Vector3()).length() / 2; cam.position.copy(m).add(new THREE.Vector3(0, .35, 1).normalize().multiplyScalar(r / Math.sin(.21))); cam.lookAt(m);
    gl.setRenderTarget(rt); gl.setClearColor(0, 0); gl.clear(); gl.render(scene, cam); gl.readRenderTargetPixels(rt, 0, 0, S, S, px); gl.setRenderTarget(null); scene.remove(o); const d = x.createImageData(S, S); for (let q = 0; q < px.length; q++) if (q % 4 < 3) px[q] = 255 * Math.pow(px[q] / 255, 1 / 2.2); for (let j = 0; j < S; j++) d.data.set(px.subarray((S - 1 - j) * S * 4, (S - j) * S * 4), j * S * 4); x.putImageData(d, 0, 0); out[id] = c.toDataURL();
  }
  env.copy(keep); rt.dispose(); return out;
}
