# Santa's Secret

A first-person horror game that runs in a web browser. You are Wren, the new elf in a cosy toy factory. There is one rule: never open the red door.

**Contains jump scares, blood and flashing lights.** Jump scares and flashing lights can each be switched off in Settings.

## Play

Download `SantasSecret.html` and open it in Edge or Chrome on a computer. It is the whole game in one file and works offline. Headphones help.

It starts out friendly. It does not stay that way.

- New here? Press **Learn to play**. The practice round shows you how to move, sneak, hide and find your way about, and nothing in it can hurt you.
- What to do next is written at the top left. The gold star shows where. You can turn it off in Settings, and H still shows it for a few seconds.
- Esc pauses and lists what you have done so far.
- Some doors are locked. The key is in a drawer nearby.
- If Santa catches you, you may wake up under the red door. Find the key and get back up the stairs.

The microphone is optional. If you allow it, the monsters hear you when you talk near them.

## Say something

In a recent Chrome the game can follow whole sentences, once you press "Teach them English" on the microphone page (Chrome downloads a language pack for it). Elsewhere you teach it eight phrases in your own voice. Things worth trying:

- "Where is Santa?"
- "He didn't get me yet." He takes that personally.
- "Merry Christmas", "I'm sorry" or "Do you want a cookie?" when he is close.
- "I like burgers." Then wait.
- Anything at all to Marnie, Tobias or Pip.

Your voice never leaves your computer. If the browser can only understand speech by sending it to a server, the game does not use it.

| Key | Does |
| --- | --- |
| W A S D | Walk |
| Shift | Run |
| Q (hold) | Look behind you while being chased |
| C | Crouch |
| Space | Jump, or climb over something low |
| E | Use |
| F | Torch |
| R | Wind the torch |
| G or right mouse | Throw a bauble |
| 1 2 | Answer when somebody asks you something |
| Tab | Pockets |
| H | Show where to go, if the gold star is off |
| Esc | Pause, and see your to-do list |

## Work on it

```
npm install
npm run dev      # http://localhost:5180
npm run single   # builds SantasSecret.html
```

The models are made by scripts in `tools/blender` and need Blender to rebuild. Built ones are already in `public/assets`. How it all fits together is in [docs/DESIGN.md](docs/DESIGN.md).

The voices are recordings of [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M), an open text-to-speech model (Apache 2.0). After changing a spoken line, record it again:

```
node tools/voices/lines.mjs > lines.json      # every line, and who says it
node record.mjs lines.json takes              # in a folder with kokoro-js and the model
node tools/voices/pack.mjs takes <browser>    # needs npm run dev running
```

A line without a recording is spoken by the synthesiser in `src/audio/speech.js`, so nothing goes silent.

Made with three.js, Blender, Kokoro and Claude Code.
