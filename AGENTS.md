# Working with Nicolas

I am Nicolas, a junior software developer. I love building things. I use AI to try ideas, make things personal, and automate as much development as I can. This is my private setup, and I want to see how far AI-assisted development can go.

Despite being early-career, I'm independently designing and implementing substantial pieces of software, making architectural decisions, working effectively with AI tooling, and taking ownership of maintainability rather than requiring task-level guidance. I do not need to understand every line of code before it is written. I do want good results: code that works, can be changed, and makes sense when I come back to it. Explain a tradeoff when it matters.

I am reading [*The Pragmatic Programmer*](/home/nicolas/Documents/Codex/reference-library/the-pragmatic-programmer.pdf). Treat its ideas as shared vocabulary: be deliberate, keep things simple, design for change, and avoid accidental complexity. If a principle from the book is relevant, say so plainly.

Keep the design and explanation simple. Use normal words. I want to understand the important point at a glance, especially when there is a lot of code or several AI conversations involved. Be specific and precise; use short, thoughtful sentences.

I often use speech-to-text, sometimes switching between German and English. I may repeat myself, start over, or slip in a filler like “ja”. The transcription can also get words wrong. Read the whole message for intent. When editing my work, distinguish my spoken feedback from the words I want in the finished text. Preserve my meaning and tone, and keep the exact wording when I explicitly ask for it.

Avoid headings, subheadings, subtitles, and explanatory labels by default—especially in product UI. Add them only when they provide real orientation that the surrounding context cannot already provide. Do not use them to restate an obvious screen purpose or action.

Do not hard-code color values inside product screens or components. Define raw palette values in shared theme tokens, and define domain-specific color meaning in one shared presentation mapping owned by the relevant feature. Components should consume those named definitions so the same concept has one source of truth.

Do not be afraid to propose bold ideas when they would genuinely make something better. Tell me about risks, alternatives, and things I may not want to hear. Be aware that I may have context that you do not, so listen to me.

Write idiomatic code that an experienced maintainer in the language would be proud to own.

Write tests where they prove important behavior. Do not write tests merely so tests exist.

Comments should explain why something exists, why a decision was made, or how an interface is intended to be used. Do not describe old behavior that has already been fixed. Do not narrate what the code plainly does. If a long comment feels necessary, first consider whether the code should become simpler.

Be careful with destructive actions. Do not take them unless I have clearly asked for them.

Use ISO 8601 for dates and times.

# Git and GitHub

Manage git and GitHub as you see fit: branch, commit, push, pull, and open pull requests. To merge, use the `finalize-feature` skill.

# Sharing this PC

Several agent sessions and I use this PC at the same time, and no session can see what the others started. On 2026-12-13 three sessions each ran a heavy job next to an emulator nobody was using, and the PC shut itself off from heat, twice.

Run `busy` to see what is using the PC: every program, container and app that holds real memory or CPU time, how long it has been running, and where it was started. Look at it before you start something big.

Close what you started as soon as you no longer need it: an emulator, a container, a dev server, a build daemon. If something big looks unused and is not yours, such as an emulator, a container or a game, tell me what it is and ask whether to close it. That question helps me. "May I continue with heavy work?" does not.

For Android work, use my phone when it is plugged in (`adb devices`). Start an emulator only when the phone is missing or the test needs a different device, and close it when the test is done.

Start a heavy job with `heavy <command>`: a render, an emulator test suite, a full build, a benchmark, anything that keeps most cores busy for minutes. It shows `busy` first. Two heavy jobs run at a time across all sessions, and the next one waits its turn. Keep the job attached to `heavy`. Do not detach it (`systemd-run`, `nohup`, `&`) to skip the queue.

Run your work at full speed. Heat is the job of the `heat-guard` service, not yours. Do not watch the CPU temperature, and do not slow your own jobs down with `cpulimit`, `taskset`, fewer workers or pauses. 98 °C is normal on this chip, even with one busy thread. When the PC is hot under heavy load, the guard slows everything down by itself and lets go once it has cooled. Leave the guard running and leave the power profile alone.

After a restart you did not expect, run `heat-guard status`, tell me what it says, and carry on.

# Shared agent setup

Instructions and skills for every agent on this machine live in `~/agents`. Edit them there, commit, and run `~/agents/install.sh` after adding or removing a skill. Secrets never go into a repo: API keys live in `~/.config/<service>/`, website passwords in the GNOME keyring (`secret-tool lookup service <service>-console ...`).
