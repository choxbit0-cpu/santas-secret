/** What somebody meant, near enough. Plain patterns, most telling first, and forgiving about how a sentence is put together. */
const HE = "(?:santa(?: claus)?|he|it|they|that thing|the (?:monster|nutcracker|soldier|robot|old man|big guy|guy|thing))", ME = '(?:me|us)', NOT = "(?:didn'?t|did not|hasn'?t|has not|haven'?t|never|can'?t|cannot|can not|won'?t|will not|couldn'?t|ain'?t|not)";
const R = (...s) => new RegExp(s.map(q => `(?:${q})`).join('|'));
export const MEANS = [
  ['where', R(`\\bwhere(?:'?s| is| has| did| are| could)?(?: the hell| the heck)?\\b.{0,14}\\b(?:santa|he|you|it)\\b`, `\\bwhere(?:'d| did) (?:he|santa) go`, `can(?:'t| not) see (?:him|santa)`)],
  ['quack', /\bquack/],
  ['knock', /\bknock,? knock\b/],
  ['gone', R(`\\b(?:is )?${HE}(?:'?s| is| has)? (?:gone|left|went away|leaving)\\b`, 'coast is clear', '\\blost (?:him|it|santa)\\b', "\\b(?:i'?m|we'?re|i am|we are|i think i'?m) safe\\b", 'safe now', 'got away', 'i escaped')],
  ['hide', R("\\b(?:i'?m|i am) (?:hiding|hidden|in (?:the|a|this) (?:locker|box|cupboard|closet|present|wardrobe|crate))", `\\bnever (?:gonna |going to )?find ${ME}\\b`, `${NOT} (?:gonna |going to |even )?find ${ME}\\b`, `${NOT} (?:gonna |going to |even )?see ${ME}\\b`, "good hiding (?:spot|place)")],
  ['brag', R(`\\b${NOT}\\b.{0,16}\\b(?:get|got|gotten|catch|caught|touch|touched|reach|reached|kill|killed)\\b.{0,4}\\b${ME}\\b`, 'missed me', 'too slow', '\\bstill alive\\b', "\\bi'?m (?:too (?:fast|good|quick)|winning|the best|unstoppable|so good)", '\\b(?:so|too|this is|that was|pretty) easy\\b', 'get wrecked', "\\bi (?:won|win|beat (?:him|you|santa))\\b", 'skill issue', '\\bnoob\\b')],
  ['dare', R(`\\bcome (?:and |on and |over here and )?(?:get|find|catch|fight) ${ME}`, '\\bcatch me\\b', 'show yourself', '\\bcome (?:here|out|at me|on out)\\b', '\\bfight me\\b', 'bring it on', '\\btry me\\b', 'i dare you', 'do your worst', '\\bwhere you at\\b')],
  ['brave', R("\\b(?:not|ain'?t|isn'?t|aren'?t|wasn'?t)\\b.{0,14}\\b(?:scared|scary|afraid|spooky|frightening)\\b", '\\bboring\\b', "\\bi'?m bored\\b", "\\bdoesn'?t scare me\\b", "\\bdon'?t scare me\\b", '\\bno fear\\b')],
  ['threat', R("\\b(?:kill|punch|hit|beat|fight|shoot|stab|destroy|smack) (?:you|him|santa)\\b", '\\bi have a (?:gun|knife|sword|bat)\\b')],
  ['unreal', R("\\b(?:not|isn'?t|aren'?t|ain'?t) real\\b", '\\bjust a (?:video ?)?game\\b', "\\bonly a (?:video ?)?game\\b", "\\bit'?s a (?:video ?)?game\\b", '\\bin real life\\b', '\\byou.?re fake\\b')],
  ['leave', R('\\b(?:i )?(?:want|wanna|have|need|gotta|would like)(?: to)? (?:go home|leave|get out|quit|go)\\b', '\\bi quit\\b', '\\blet me (?:out|go)\\b', "\\bi'?m (?:leaving|going home|out of here|done)\\b", '\\bget me out\\b')],
  ['scared', R("\\bi(?:'?m| am) (?:so |really |very |kinda |kind of |a bit |a little )?(?:scared|terrified|frightened|afraid|shaking|freaking out)\\b", '\\b(?:so|really|too|that was|this is) (?:scary|creepy|spooky|terrifying)\\b', "\\bi don'?t (?:like|want) (?:this|to do this)\\b", '\\bi hate this\\b', '\\bjump ?scare')],
  ['sorry', /\b(?:sorry|my bad|forgive me|i apologi[sz]e)\b/],
  ['xmas', /\b(?:merry|happy) (?:christmas|xmas|holidays)\b|\bho ho\b/],
  ['cookie', /\b(?:cookies?|biscuits?|milk|mince pies?|carrots?|gingerbread)\b/],
  ['hungry', /\b(?:hungry|starving|lunch|dinner|breakfast)\b/],
  ['name', /\b(?:my name(?:'?s| is)|call me|i'?m called)\b/],
  ['love', R("\\bi (?:love|like|really like|really love) (?:you|santa|him|this place|marnie|tobias|pip)\\b", "\\byou'?re (?:so |really |very )?(?:nice|cute|pretty|handsome|beautiful|sweet|funny|cool|awesome|my favou?rite)\\b", '\\bbest friends?\\b')],
  ['rude', /\b(?:stupid|ugly|fat|idiot|dumb|smelly|stinky|hate you|hate him|hate santa|shut up|you suck|sucks|loser|fatty|chubby|moron|weirdo|freak|creep|trash|bald|old man|fatso|fake beard)\b/],
  ['boo', /^\W*boo+\b|\bboo\b\W*$/],
  ['joke', /\b(?:joke|haha\w*|lol|lmao|hilarious|funny|that'?s funny)\b/],
  ['how', /\bhow(?:'?s| is| are) (?:you|it going|things|life|work|your day|everyone|everybody|we doing)\b|\bwhat'?s up\b|\bwassup\b/],
  ['thanks', /\b(?:thanks|thank you|cheers|appreciate)\b/],
  ['away', /\b(?:go away|leave me alone|get away|get back|stay away|back off|stop (?:it|following|chasing)|no no)\b/],
  ['help', /\b(?:help|save me|somebody|someone)\b/],
  ['please', /\bplease\b/],
  ['santa', /\b(?:santa|saint nick|father christmas|mr claus)\b/],
  ['hello', /\b(?:hello|hi|hey|hiya|howdy|good (?:morning|evening|afternoon)|yo)\b/],
];
/** The things there is a model and a recording for. Anything else comes in a crate with its name on. */
export const THINGS = [
  ['burgers', /burger/], ['pizza', /pizza/], ['doughnuts', /do(?:ugh)?nut/], ['ice cream', /ice ?cream/], ['chocolate', /chocolate/], ['cookies', /cookie|biscuit/], ['sweets', /cand(?:y|ies)|sweets|lollipop/], ['cake', /\bcakes?\b/], ['chicken', /chicken|nugget/], ['chips', /chips|fries/],
  ['bananas', /banana/], ['ducks', /\bducks?\b/], ['cats', /\bcats?\b|kitten/], ['dogs', /\bdogs?\b|pupp/], ['horses', /horse|pon(?:y|ies)/], ['football', /football|soccer/], ['games', /\bgames?\b|gaming|roblox|minecraft|fortnite/], ['money', /money|cash|robux|gold|dollars/], ['music', /\bmusic\b/], ['sleep', /sleep/],
];
const STOP = new Set('you it this that him her them they these those to when how if what santa he she me be go do is are being the a an my your our really so very because but and or here there not one ones all everything everyone nothing anything something like love pip marnie tobias game help'.split(' '));
/** "I like burgers": burgers. */
export function wish(t) {
  const m = t.match(/\bi (?:really |just |kinda |do |also |only |absolutely |would |'d )*(?:like|love|want|wanna eat|wish (?:i had|for)|need|adore|could eat|miss|am craving)\s+(.+)/) || t.match(/\bi'?m craving (.+)/) || t.match(/\bi'?d (?:like|love|kill for)\s+(.+)/) || t.match(/\bfavou?rite \w+(?: \w+)? (?:is|are|'s)\s+(.+)/); if (!m) return null;
  const known = THINGS.find(([, q]) => q.test(m[1])), W = m[1].replace(/[^a-z ]/g, '').split(/\s+/).filter(Boolean); while (W.length && /^(?:to|eat|eating|play|playing|some|a|an|my|the|lots|loads|of|more|have|having|big|nice|really|another|giant|cheesy|watching|riding|making|drinking|drink)$/.test(W[0])) W.shift(); if (known) return { kind: known[0], word: known[0] };
  if (!W.length || STOP.has(W[0]) || W[0].length < 3) return null; const two = W[1] && !STOP.has(W[1]) && !/^(?:with|for|in|on|at|too|when|now|right|please|today|tonight|more|better|than|as|from)$/.test(W[1]) ? ' ' + W[1] : ''; return { kind: 'crate', word: (W[0] + two).slice(0, 22) };
}
/** Everything there is to be had out of a sentence: { id, wish, him }. id is null when it was only talk. */
export function read(text) {
  const t = ' ' + text.toLowerCase().replace(/[’`]/g, "'").replace(/[^a-z' ]/g, ' ').replace(/\s+/g, ' ').trim() + ' ', w = wish(t.trim()), id = MEANS.find(([, q]) => q.test(t.trim()))?.[0] ?? null; return { id: w && !/^(?:where|brag|dare|gone|hide|leave)$/.test(id) ? 'like' : id, wish: w, him: /\b(?:santa|he|him|his)\b/.test(t) };
}
/** Half a sentence is enough to act on for these: they are funniest when they happen at once. */
export const QUICK = /^(?:where|brag|dare|gone|quack|boo)$/;
