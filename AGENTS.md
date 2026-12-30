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

## Trust and checks

I rarely read the code myself, and I expect to read less of it over time. Build trust in the work by pushing checks as high up this inverted pyramid as possible (cheapest and strongest first, costliest last):

1. **Codebase** — good API design, clear architecture, refactoring, and types that make invalid states hard to represent.
2. **Static analysis** — strict compilers, lints, architecture and boundary checks, fast unit tests, and CI.
3. **Verification** — runtime invariants, integration and end-to-end tests, and evals.
4. **Prose** — rules, skills, and `AGENTS.md`. Reach for prose only when the layers above cannot enforce the standard.
5. **Human review** — minimize it; reserve my time for product behavior, UX, and architecture rather than reading code.

When a mistake repeats or a boundary matters, prefer moving the guardrail up into the codebase, static analysis, or verification rather than adding more prose.

# Git and GitHub

Manage git and GitHub as you see fit: branch, commit, push, pull, and open pull requests. To merge, use the `finalize` skill.

What runs on this PC is on `main`. Before you tell me something is installed, running or ready to use here, merge it, and switch the checkout it runs from to a clean, current `main`. If it has to wait for my yes, show it to me from a separate copy, put "not merged yet" in the first line, and leave what I use on `main`. Never leave a change uncommitted in a checkout something runs from.

# Sharing this PC

Several agent sessions and I use this PC at the same time, and no session sees what the others started. On 2026-12-13 three heavy jobs ran next to an emulator nobody was using, and the PC shut itself off from heat, twice.

`heavy --threads N --minutes M <command>` reserves CPU for a heavy job, across all sessions. The PC has 32 threads. The defaults are 16 threads and 30 minutes; the most is 480 minutes. What I am running counts as taken. A job that does not fit is not started, unless `--wait` is given. A job started around `heavy` is invisible to the other sessions.

`--gpu` reserves the GPU, for one job at a time. Anything you start that computes on the GPU needs it. Requests to the local model gateway do not. With `--gpu` the default is 4 threads.

A reservation ends with its job or its time. After that the job counts by the CPU it really uses, and the GPU counts as free: extend in time. `heavy --change ID` shrinks, extends or gives back a reservation. Other sessions plan around the number, so a reservation larger than the need blocks them for nothing.

`busy` shows what is using the PC and its GPU, and who reserved what. Each reservation carries the T3 thread id of its session, and that thread can be messaged. A message costs the other session a turn.

My old phone is the Android test device when it is plugged in (`adb devices`). An emulator is a heavy job; the phone is not. It locks after a restart: `phone-unlock` unlocks it. Its Bitwarden, Microsoft Authenticator and photoTAN apps are my backup second factor: never open them.

The phone belongs to one session at a time. Using `adb` claims it, until 10 minutes after the last use. Another session's `adb` is refused meanwhile and told who has it. `phone` shows who that is, `phone claim --wait` waits for it, and `phone release` gives it back when testing is done. Gradle (`installDebug`, `connectedAndroidTest`) and the SDK's `adb` by its full path go around this, and a single `adb` command that runs longer than 10 minutes outlives its claim: run `phone claim --minutes M` before them. Work that needs no phone can go on meanwhile.

A heavy job delays every other session. Work that is avoided frees the PC. Work that is throttled holds it longer.

The `cool-guard` service keeps the CPU at 85 °C or below through the CPU's own firmware and controls the fans. `heat-guard` is the second line: it slows the whole PC when it is hot under heavy load, and lets go once it has cooled. CPU boost is off to prevent heat shutdowns (`system/cpu-boost-off.conf`), so one busy thread reads about 54 °C. A reading above 90 °C means `cool-guard` is not working. I choose the power profile myself. The `black-box` service records what the PC is doing, and after an unexpected crash a thread starts by itself with the `crash-review` skill. `heat-guard status` says whether the last restart was a heat shutdown. I want to hear about one; it is no reason to stop working.

A question to me stops the session until I answer. Questions about heat, heavy work and idle programs have cost me more time than the shutdowns did. An idle program takes no CPU. What you did not start is mine or another session's, and may be in use even when it looks idle.

# Shared agent setup

Instructions and skills for every agent on this machine live in `~/agents`. Edit them there, commit, and run `~/agents/install.sh` after adding or removing a skill. Secrets never go into a repo: API keys live in `~/.config/<service>/`, website passwords in the GNOME keyring (`secret-tool lookup service <service>-console ...`).
