/** Where each thing on the to-do list is, and what a new player would need to be told about it. By area, since two rooms can both have a Bench 4.
 *  [what the objective says, places to try in order, plain words, { aside, near }]
 *  A place is the id of an interaction ('fuse-*' is the nearest of several), a point [x, y, z], or a function of the game returning either.
 *  No places at all means the star stays away on purpose. aside: a detour, so the job before it is not finished. near: a search, so the star
 *  only brings you this close and then leaves you to it. low: on hands and knees if that is quicker, for when he cannot follow. */
const LOOK = 'Open them with E until you find the key', RUN = 'Hold Shift to run';
export const WAY = {
  factory: [
    [/^Show Santa/, ['hands'], 'Move the mouse to look at him, then press E'],
    [/^Clock in/, ['clock', [-12.75, -2.3, 1.05]], 'W A S D to walk. Follow the gold star and press E'],
    [/^(Go to Bench 4|Build order|Take them back|Build the last)/, ['bench', [1, -1.25, .85]], 'Press E at the bench, then make the toy on the card'],
    [/^Go (back )?to your bench/, ['card', 'bench', [1, -1.6, .9]]],
    [/^Fetch black hands/, ['box', [-2, 1.25, .85]], 'Press E to pick things up'],
    [/^Find a light/, ['torch', [1.8, -1.45, .72]]],
    [/^(Restore the power|Fit the fuse|Pull the lever)/, ['breaker', [12.75, -5.15, 1.2]], 'F for the torch. Hold R to wind it up'],
    [/^Get a spare fuse/, ['fuse', [-4.72, -1.38, .69]], 'If you see him, keep the torch on him'],
    [/^Mend the Wrap/, ['panel-wrap'], 'Press E to open the panel'],
    [/^Climb through the flaps/, ['flaps', [12.55, 0, .95]]],
    [/^Go to bed/, []],
    [/^Open the red door/, ['push', 'red', [12.8, 6.55, 1.05]]],
    [/^(Get out of the hall|Try the stairs|Get up the stairs)/, ['stairs', 'stair', [4.9, -8.1, 1.1]], 'Stay out of his sight. Crouch with C'],
    [/^Pull the alarm fuses/, ['fuse-*'], 'He hears each one, so move as soon as it’s out'],
    [/^Pull the main breaker/, ['breaker', [12.75, -5.15, 1.2]]],
    [/^Get to (Pip|the presents)/, [[-6.6, 6.0, .8]]],
    [/^Run him down/, [], 'Keep the torch on him and keep away. It wears him out'],
    [/^(Start the wrapping|Again)/, ['press*'], 'Stand at the red lever. Pull it when he reaches over'],
    [/^RUN/, [[12.5, 6.2, 1.1]]], [/^Stay away/, []], [/^Let them out/, ['open']], [/^Go home/, ['home']],
  ],
  stores: [
    [/^Get your things/, ['things', [-12.55, 2.62, .5]]],
    [/^(Report to|Unlock) the stores/, ['lock-stores', 'door-stores', [.1, 0, 1]]],
    [/^Find the stores key/, ['dr-*'], LOOK, { aside: true }],
    [/^Count lot/, ['count'], 'Press E at the shelf, set the number with Q and E, then click'],
    [/^Two drums short/, ['ret'], 'Take both of them'], [/^Put the drums/, ['fill']],
    [/^Find the missing bear/, [[11.0, 1.0, .8]], 'It’s somewhere at the far end', { near: 3 }], [/^Put the bear/, ['bearback']],
    [/^Go to the watch room/, ['door-booth', [-9.6, -2.2, 1]]], [/^Sit down/, ['sit', [-11.75, -3.2, .8]], 'Press E to change the picture'],
    [/^Find a light/, ['torch', [-12.28, -4.1, .74]]],
    [/^Use the key on the records/, ['unlock', [8.4, -7.37, 1.05]], 'Crouch with C to be quiet. Hide in a present if he’s close'],
    [/^Read the big book/, ['ledger', [10.6, -8.5, .8]]],
    [/^Get out through the torn/, [[11.6, -5.2, .7]], 'Hold C and go under the wire', { low: true }], [/^Reach the hole/, [[-3.4, 7.6, .5]], RUN + '. Crouch under the shelves with C', { low: true }], [/^Block the hole/, ['chest']],
    [/^Get up/, []], [/^Out, by the double/, [[-3.6, 0, 1.1]]], [/^The factory door/, [[-12.5, 0, 1.1]]],
  ],
  works: [
    [/^Find out what/, ['panel-reclaim', [-5, -1.3, 1]], 'Press E to open the panel'], [/^See what the machine/, [[-8.3, -1.9, .9]], '', { near: 1.8 }],
    [/^Find the shutter key/, ['dr-*'], LOOK, { aside: true }], [/^Unlock the shutter/, ['lock-*']], [/^Follow the knocking/, ['lock-*', 'grate', [10.5, 0, .2]]],
    [/^Get the line running/, ['panel-*'], 'Hide in a locker if it comes near. Keep still'], [/^Mend the governor/, ['panel-steam']], [/^Mend the line shaft/, ['panel-shaft']], [/^Throw the main/, ['switch', [12.72, 2.5, 1.2]]],
    [/^Get out along/, [[-9.3, -7.3, 1]], RUN], [/^Drop the hammer/, ['hlever', [-12, -8.4, 1.1]], 'Hold the lever. Pull it when it’s underneath'], [/^Go back through/, ['home', [-12.7, 0, .95]]],
  ],
  basement: [
    [/^(Find the power|Get the dynamo)/, ['panel-dynamo', [6.5, 5.6, 1]], 'F for the torch. Hold R to wind it up'],
    [/^Send the current/, ['board', [4.35, 7.7, 1.4]], 'Drag a plug into a socket'],
    [/^Get into the records/, [g => g.board.state.rec ? 'list' : 'board', [2.3, 7.2, 1.1]], 'The shutter needs the current. Then go in'],
    [/^Find a second cord/, ['cord']], [/^Put both cords/, ['board', [4.35, 7.7, 1.4]], 'Drag both plugs into Bench 4'], [/^Go to Bench 4/, [[-4, -3.4, 1.1]]],
    [/^Find another way/, ['hatch', [-9.23, -6.3, .55]]], [/^Crawl through/, [[-10.4, -6.3, .45]]], [/^Push the picture/, ['out', [-11, -1.45, 1.1]]],
    [/^Run. West/, [[-5.7, 6.3, 1.1]], RUN], [/^Through the shutter/, [[-3.4, 6.3, 1.1]], RUN], [/^Follow him/, [[6.4, 4.9, 1.1]]],
    [/^Get back to the guard/, [[11.4, 4.2, 1.1]]], [/^Pull the hoist/, ['hoist', [12, 4.35, 1.1]]], [/^Go back up/, [[11.2, 7.6, 1.2]]],
    [/^Get out before he/, [g => g.pockets.count('sackkey') ? 'lock-sack' : 'dr-*'], 'Open the drawers with E until you find the key, then unlock the shutter'], [/^Get to the stairs/, [[11.2, 7.2, 1.2]], 'Crouch with C and stay out of his sight'],
    [/^(The door at the end|This is the same)/, [[-11, -1.7, 1.1]]], [/^On your left/, [[-4.5, -2.3, 1.1]]],
  ],
  office: [
    [/^Get inside/, ['door', [10.4, -4.5, 1.1]]], [/^Find another way/, [[3.6, 3.4, 1.4]], 'Have a look round. There’s a book on the desk', { near: 3 }],
    [/^Read the winding/, ['book', [6.55, .5, 1.2]]], [/^Set the clock/, ['clockH', [3.6, 4.0, 1.7]], 'The time’s in the winding book. Look at a hand and press E'], [/^Go through the clock/, [[3.6, 5.4, 1]]],
    [/^Hide/, [], 'Crouch under the desk, or get in the wardrobe. He says where he’ll look'],
    [/^(Keep going|Open the dock|Get the door up)/, ['crank', [-11.93, 2.55, 1.15]]], [/^Crawl out/, [[-12.4, 0, .4]]],
  ],
  yard: [
    [/^Follow the rope$/, [[.3, 9.4, 1.1]]], [/^Find something to turn/, ['handle', [-.6, 13, 1.5]]], [/^Get out through the hole/, [[-2.3, 12.1, .5]], 'Crouch with C'],
    [/^Follow the (other )?rope to/, [[-19.0, -2.0, 1.2]], 'Walking by the rope is faster'], [/^Open the gate/, ['winch', [-20.75, -4.45, 1.05]]], [/^Go$/, [[-24, -2, 1.2]]], [/^The road/, ['back', [-21.4, -2, 1.1]]],
  ],
  home: [[/^See what is under/, ['gift', [-.02, 4.5, .3]]], [/^See who/, [[3.4, 3.5, 1.2]]], [/^Find what is/, ['bed', [6.6, 7, .5]]], [/^Walk$/, []]],
};
