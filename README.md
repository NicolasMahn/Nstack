# Nstack

**Agent skills for getting work finished without watching it.** You say "finalize" and walk away. The agent tests the change, has three models from three companies review it, and merges it. It stops for you only when there is something a person should decide.

Works in Claude Code, Codex and Antigravity, and uses [T3 Code](https://github.com/pingdotgg/t3code) features where they exist. Largely inspired by [tstack](https://github.com/t3dotgg/tstack) by Theo Browne.

## Skills

| Skill | Say | What it does |
|---|---|---|
| `finalize` | "finalize" | Takes a change to a tested, reviewed pull request. Merges fixes, holds additions you have not seen. |
| `council-loop` | "council", "loop" | Three models from three companies review a change in rounds until all approve. |
| `modernize` | "modernize" | Rebases an old pull request and says honestly whether it should still exist. This one is Theo's, almost unchanged. |
| `catch-up` | "catch up" | Gets you back into an old thread: clears out work that is no longer needed, or brings it up to date and says where it stands. Theo's, fitted to this stack. |
| `agent-orchestrator` | (automatic) | Says which model gets which job, and how to hand work to Claude, Codex, local models and OpenRouter. |
| `hetzner` | (automatic) | Manages a Hetzner account with the `hcloud` CLI, and asks before anything that deletes or costs money. |
| `crash-review` | (automatic) | Finds out why my own PC crashed and keeps it from happening again. Needs the services in this repo. |

## The idea

> Fixes go through. Additions wait for a person.

A model is good at making a broken thing work. It is bad at deciding what a product should have. It finds a good reason for every addition, and a product gets worse one reasonable addition at a time.

So `finalize` splits work in two. A fix merges on its own, also a visible one, like a button that is too small to hit. Anything the product did not have before is built, tested and reviewed, and then held until you have seen it. If you already saw it working before you said "finalize", it merges too.

```mermaid
flowchart TD
    A["You: finalize"] --> B["Finish the change"]
    B --> C["Prove it works"]
    C --> D["Council review: three models, three companies"]
    D --> E["Pull request, checks green"]
    E --> F{"Does it add something you have not seen?"}
    F -->|"No"| G["Merge, clean up, settle the thread"]
    F -->|"Yes"| H["Hold, and show before and after"]
    H --> I{"Do we want this?"}
    I -->|"Yes"| G
```

A fix ends quietly: merged, branch deleted, thread closed. A held addition ends with a message like this one:

> **New: a rest timer on the workout screen.** It starts when you finish a set.
>
> *before.png · after.png*
>
> Held because it adds something new to the screen. Tested on the emulator, approved by the council in 2 rounds, checks green.
>
> Do we want this?

## Install

```bash
git clone https://github.com/NicolasMahn/Nstack
cp -R Nstack/skills/* ~/.claude/skills/        # Claude Code
cp -R Nstack/skills/* ~/.agents/skills/        # Codex
cp -R Nstack/skills/* ~/.gemini/config/skills/ # Antigravity
```

You need an authenticated [GitHub CLI](https://cli.github.com). `council-loop` needs a harness that can run a model from another provider as a subagent. T3 Code does this with `delegate_task`.

## Make it yours

The skills are written for me. They say "Nicolas" and name my chosen models, including Astra, Opus, and Neon. Change both. `agent-orchestrator` holds my own scores for the models and points at my [local model gateway](https://github.com/NicolasMahn/local_llm). Put in yours.

[AGENTS.md](AGENTS.md) is the instruction file every agent on my machine reads. It is here as an example, not as something to install. So do not run `install.sh` unless you want my whole setup: it links `AGENTS.md`, the skills, and the tools in `bin/` into the places Claude Code, Codex and Antigravity read, and that makes my instructions yours. It also starts the user services in `systemd/`, which are written for my PC.

`hetzner` reads the API token from `~/.config/hetzner/api-token` and the account's private details from `~/.config/hetzner/account.env`. `agent-orchestrator` reads the address and key of the local model gateway from `~/.config/local-llm/account.env`. Nothing private is in this repo.

[MIT](LICENSE)
