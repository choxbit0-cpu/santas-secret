# Santa's Secret

A first-person horror game that runs in a web browser. You are Wren, the new elf in a cosy toy factory. There is one rule: never open the red door.

**Contains jump scares, blood and flashing lights.** Jump scares and flashing lights can each be switched off in Settings.

## Play

Download `SantasSecret.html` and open it in Edge or Chrome on a computer. It is the whole game in one file and works offline. Headphones help.

The microphone is optional. If you allow it, the monsters hear you when you talk near them. Your voice never leaves your computer.

| Key | Does |
| --- | --- |
| W A S D | Walk |
| Shift | Run |
| Q (hold) | Look behind you while being chased |
| C | Crouch |
| E | Use |
| F | Torch |
| R | Wind the torch |
| G or right mouse | Throw a bauble |
| 1 2 | Answer when somebody asks you something |
| Tab | Pockets |

## Work on it

```
npm install
npm run dev      # http://localhost:5180
npm run single   # builds SantasSecret.html
```

The models are made by scripts in `tools/blender` and need Blender to rebuild. Built ones are already in `public/assets`. How it all fits together is in [docs/DESIGN.md](docs/DESIGN.md).

Made with three.js, Blender and Claude Code.
