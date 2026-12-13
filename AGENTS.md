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

Reserve CPU for a heavy job with `heavy --threads N --minutes M <command>`: a render, an emulator, an emulator test suite, a full build, a benchmark, anything that keeps several threads busy for minutes. N is how many of the 32 threads the job keeps busy; without it, 16. M is how long you expect to need them; without it, 30, and at most 480. The job starts if that many threads are free. What other sessions reserved counts, and so does what the PC is doing anyway, such as my browser or a local model. So a render and an emulator do not start on top of each other, even while one of them is still starting. Keep the job attached to `heavy`. Do not detach it (`systemd-run`, `nohup`, `&`) to get around the reservation.

A reservation ends when its job ends or its time is up, whichever comes first. A job whose time is up runs on and counts only by the CPU it really uses. Keep your reservation true while it lasts: `heavy --change ID --threads N --minutes M` shrinks or extends it, and `--threads 0` gives it back. Give threads back when you can do without them for a while, for example while your emulator sits idle and you work on something else.

If your job does not fit, `heavy` does not start it and says who holds what. Decide for yourself: ask for fewer threads and size the job to match, run it again with `--wait`, or, if a reservation looks unused, ask its session whether it still needs it. The session id is in the list; in T3 Code, send that thread one message. Say what you want to run and how many threads you need. When another session asks you this, act first: change your reservation, or close what you no longer need. Then send one reply saying what you freed, or until when you need it. Do not discuss it further.

Work that is not heavy needs no reservation. For Android work, use my phone when it is plugged in (`adb devices`): that is not heavy. Start an emulator only when the phone is missing or the test needs a different device, and close it when the test is done.

Before you start a heavy job, look for a way to get the same result with less work, and keep looking while it runs. Run only the tests your change touches. Build only what changed. Reuse a cache or a daemon that is already warm. Render a short or small draft before the full render. Be inventive here. Slowing a job down does not count: a throttled job does the same work and holds the PC longer.

Run `busy` to see what is using the PC and what is reserved. Close what you started as soon as you no longer need it: an emulator, a container, a dev server, a build daemon. Leave alone what is not yours. Something that sits idle takes no CPU, so do not ask me about it. Ask me to close something only when your job cannot run otherwise, for example because memory is short. Do not ask me whether you may start or continue heavy work either. That is what the reservation is for.

Heat is the job of the `heat-guard` service, not yours. Do not watch the CPU temperature, and do not slow a job down because of it. 98 °C is normal on this chip, even with one busy thread. When the PC is hot under heavy load, the guard slows everything down by itself and lets go once it has cooled. Leave the guard running and leave the power profile alone.

After a restart you did not expect, run `heat-guard status`, tell me what it says, and carry on.

# Shared agent setup

Instructions and skills for every agent on this machine live in `~/agents`. Edit them there, commit, and run `~/agents/install.sh` after adding or removing a skill. Secrets never go into a repo: API keys live in `~/.config/<service>/`, website passwords in the GNOME keyring (`secret-tool lookup service <service>-console ...`).
