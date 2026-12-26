import { Game } from './core/Game.js';
const g = new Game(document.getElementById('view'));
if (import.meta.env.DEV || new URLSearchParams(location.search).has('debug')) window.__ss = g;
g.init().catch(e => { console.error(e); g.menu.failed('The workshop could not open. ' + (e.message || e)); });
