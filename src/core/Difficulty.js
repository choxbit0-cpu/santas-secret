/** Three ways to work the same shifts. The scenes, rules and hiding places never change, only the numbers here do.
 *  pace: how fast anything that hunts you moves.  eyes, ears: how readily it notices.  torch: how long a full wind lasts.
 *  calm: starting temper of the clockwork ones; the lower it is, the longer they rest and the less they hear.
 *  stun: how long a bauble holds one.  help: how much each time you are caught slows the next pursuit.  hold: what straining against the light costs him. */
export const LEVELS = [
  { id: 'trainee', name: 'Trainee', kind: 'Easier', says: 'Everything that hunts you is slower and misses more. Your torch lasts longer.', pace: .88, eyes: .62, ears: .8, torch: 1.6, stun: 3.6, calm: .7, help: 1.6, hold: 1.35 },
  { id: 'full', name: 'Full shift', kind: 'Normal', says: 'How the game’s meant to be played. If you get caught, the next try is a little kinder.', pace: 1, eyes: 1, ears: 1, torch: 1, stun: 2.7, calm: 1, help: 1, hold: 1 },
  { id: 'overtime', name: 'Overtime', kind: 'Harder', says: 'They’re faster and they notice you sooner. Your torch runs down quicker, and nobody goes easy on you.', pace: 1.06, eyes: 1.4, ears: 1.2, torch: .7, stun: 1.9, calm: 1, help: .35, hold: .85 },
];
export const levelOf = id => Math.max(0, LEVELS.findIndex(l => l.id === id));
