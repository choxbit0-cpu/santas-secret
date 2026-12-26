/** Every checkpoint as a chapter. The third entry is what the player would be carrying, for a chapter in a finished shift that has no save of its own. */
const bag = (papers = [], ...slots) => ({ slots: slots.map(([id, n = 1]) => ({ id, n })), papers }), ALL = ['steam', 'shaft'], CORDS = ['bench1', 'bench2'], OUT = ['w', 'n', 'e'];
export const SHIFTS = ['Orientation', 'Missing Inventory', 'The Night Shift', 'Restricted Access', 'Christmas Eve'];
export const CHAPTERS = {
  1: [['start', 'First day'], ['order3', 'An order for himself', { made: 2, dents: 0, wrong: 0, caught: 0 }], ['blackout', 'Lights out', { made: 3, dents: 0, wrong: 0, caught: 0 }], ['fuse', 'The spare fuse', { made: 3, dents: 0, wrong: 0, caught: 0 }]],
  2: [['start', 'Five beds'], ['stock', 'Stock check', { pockets: bag(['rules'], ['mint', 2]) }], ['watch', 'The watch room', { pockets: bag(['rules'], ['mint', 3]) }], ['night', 'His rounds', { pockets: bag(['rules', 'pipnote'], ['mint', 2], ['gloves'], ['key'], ['soldier', 2]) }], ['cage', 'The ledger', { pockets: bag(['rules', 'pipnote'], ['mint', 1], ['gloves']) }]],
  3: [['start', 'Nights'], ['present', 'The wrong present', {}], ['works', 'Behind the flaps', { pockets: bag(['wren'], ['bigkey']) }], ['rounds', 'Number Two', { pockets: bag(['wren'], ['bigkey']) }], ['chase', 'The press line', { stats: { fixed: ALL }, pockets: bag(['wren'], ['bigkey']) }], ['home', 'Twenty days', { stats: { loop: 0 } }]],
  4: [['start', 'Rule five'], ['down', 'The red door', {}], ['power', 'One click, one second', { stats: { plugs: ['lamps'] }, pockets: bag([], ['mint', 2]) }], ['list', 'The seventh bed', { stats: { plugs: ['rec'], taken: ['m1'] }, pockets: bag(['naughty'], ['mint', 2]) }], ['bench', 'Bench Four', { stats: { plugs: CORDS, taken: ['m1'] }, pockets: bag(['naughty'], ['mint', 2]) }], ['chase', 'The letter hatch', { stats: { plugs: CORDS, taken: ['m1'] }, pockets: bag(['naughty'], ['mint', 1]) }]],
  5: [['start', 'One last order'], ['lock', 'Lockdown', {}], ['office', 'His office', { stats: { pulled: OUT } }], ['dock', 'Behind the clock', { stats: { pulled: OUT, met: true }, pockets: bag(['annual']) }], ['storm', 'Whiteout', { stats: { pulled: OUT, met: true }, pockets: bag(['annual']) }], ['gate', 'As far as he goes', { stats: { pulled: OUT, met: true, handle: true }, pockets: bag(['annual']) }], ['hunt', 'Midnight', { stats: { pulled: OUT, met: true, handle: true }, pockets: bag(['annual']) }]],
};
/** The chapters of a shift, each with whether it can be played yet. */
export function chapters(store, no) {
  const P = store.progress, M = store.marks, s = store.save, L = CHAPTERS[no], done = no < P.open || (no === 5 && P.ends?.length > 0), at = s?.shift === no ? L.findIndex(c => c[0] === s.id) : -1;
  return L.map(([id, name, data], i) => ({ id, name, data: no === 1 ? data : { stats: {}, pockets: null, ...data }, open: (i === 0 && no <= P.open) || done || i <= at || !!M[no + ':' + id] }));
}
