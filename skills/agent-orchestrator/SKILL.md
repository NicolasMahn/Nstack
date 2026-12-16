---
name: agent-orchestrator
description: Pick the model for a job and hand the work to it. Covers Claude and Codex subagents, the local models on this PC, and OpenRouter for images and for writing in a voice. Use when work is worth splitting across agents, when choosing a model for a subagent, when an image has to be generated, or when a social media post or a character's lines have to be written.
---

# Agent orchestrator

Split work only when the parts are truly independent. Give each agent one clear task and the files it owns. You keep the final decision, the integration, and the check that it works. Do not delegate an explanation or a small change.

For a code change, work in stages: tests for the behavior that matters, then the change that makes them pass, then the docs and comments it made wrong. For work across components, agree on the interface first and give each component or shared file one owner. Before calling it done, check the seams: data shape, error handling, lifecycle, compatibility.

## Models

The scores are Nicolas's rough routing signals. Clarity means how easy the model's work is to follow: simple code and plain explanations.

| Model | Provider | Intelligence | Clarity | Use it for |
|---|---|---:|---:|---|
| Fable | Claude | 9.5 | 9 | Decisions where the answer is unclear |
| Neon | Antigravity | 9 | 9.5 | Its exact strengths are still to be discovered |
| Opus | Claude | 9 | 8.5 | All code generation |

For grunt work, use Haiku or Luna. Use Astra for reviews as specified in `council-loop`; do not use it for other work. Do not use Sonnet: it costs too much for what it can do.

Take the newest version of a model, and look its ID up instead of writing one from memory — except where a skill pins a specific version on purpose (`gpt-6.3-astra` in `council-loop`, `kimi-k2-0905` below). Match the effort to the task. Run a review with the `council-loop` skill.

## Reaching a model

- **Your own provider:** your native subagent tool.
- **The other provider, or when the effort level matters:** `delegate_task` in T3 Code.

The other agent does not see this conversation. Write a brief with the goal, the files it owns, the constraints, and what done means. Check the diff and run the tests yourself before you accept its work.

In T3 Code:

- There is no read-only switch. For a review or a plan, write "Do not edit files" in the brief and check `git status` afterwards.
- `isolation: "worktree"` starts from the last commit, so commit first.
- Leave `serviceTier` at its default unless Nicolas asks for speed.
- The result names the provider, model and options that really ran. Check them.
- Neon runs on the provider `antigravity`, which uses Nicolas's Google AI Pro plan. Its effort option is `thought_level`. The plan's allowance is small, so spend it on the job at hand. If the provider says it is not signed in, Nicolas has to run `agy` once.

## Local models

Nicolas's PC serves open models through one gateway, [local_llm](https://github.com/NicolasMahn/local_llm). They cost only electricity and nothing goes to a third party. They are far weaker than the models above. Never give them coding or judgment work.

Use them for many small independent items (summaries, extraction, classification), for data that should stay private, and for speech, pictures and video. Send the requests in parallel: one at a time wastes most of the machine.

The gateway's address and key are in `~/.config/local-llm/account.env`: `LOCAL_LLM_URL` and `LOCAL_LLM_ADMIN_KEY`. Load the file in the command that needs them, and never write the values into a file tracked by git. The API is OpenAI-compatible at `$LOCAL_LLM_URL/v1` (Anthropic clients: `$LOCAL_LLM_URL`).

Many models are installed and only a few run at a time. The README of local_llm says what each is good at. The same key lists, starts and stops them:

```sh
. ~/.config/local-llm/account.env
curl -H "x-api-key: $LOCAL_LLM_ADMIN_KEY" "$LOCAL_LLM_URL/admin/models"
curl -X POST -H "x-api-key: $LOCAL_LLM_ADMIN_KEY" "$LOCAL_LLM_URL/admin/models/NAME/start"
curl -X POST -H "x-api-key: $LOCAL_LLM_ADMIN_KEY" "$LOCAL_LLM_URL/admin/models/NAME/stop"
```

A start answers `202` at once and then takes minutes. The list shows when the model is `live`, or in `failed_job` why it did not start. When it does not fit in memory, use a model that is already running. Stop only a model you started: Nicolas may be using the others.

Called through the API, a model sees only what is in the request. To let one read files and use tools, run it through Pi: in T3 Code, `delegate_task` with the provider `pi`. Pi may need to be configured on the fly, because it offers only the local models listed in `~/.pi/agent/models.json`. Add the one you need there. T3 Code picks the change up within about five minutes.

## OpenRouter

OpenRouter costs real money. Use it for images and for writing in a voice (below). Use it for other text only when the other provider cannot be reached and an outside view is the point of the task. Spend without asking, in proportion to the task and the balance.

Run `python3 scripts/openrouter.py status` first. It prints the balance, the current model IDs with prices, and the commands for an image or a consultation. It needs `OPENROUTER_API_KEY` in the environment. If the key is missing, say so and go on without OpenRouter.

For images, draft with the newest Gemini Flash image model, then render the chosen direction once with the newest GPT image model. Look at the result before you use it.

### Writing in a voice

Kimi K2 writes any text that has to sound like a person or a character: a social media post, or the lines a character speaks. The models in the table write clearly, and that is the problem here: their posts read like a fact sheet or like an ad.

A capable frontier agent (Fable or Opus) steers Kimi and does not write the text itself:

- **Brief it.** Say who is speaking and how they talk, give the true facts it may use, show what was rejected before and why, and ask for three different takes. Add a text Nicolas already accepted as the example of the voice.
- **Check every line for truth.** Kimi writes claims that sound right and are not.
- **Show the takes as Kimi wrote them.** Name what is false or missing next to them. Change only what is false, and do not smooth the rest into your own voice.

Reach it with `delegate_task`, provider `pi`, and tell it to write only: no commands, no files. Use `openrouter/moonshotai/kimi-k2-0905`. This exact version is the one: Nicolas finds it very good at this kind of writing and the newer Kimi models (K2.5, K2.6, K3, the Thinking variant) not. Do not move to a newer one because it is newer, and do not offer to.

On 2026-12-16 OpenRouter served no Kimi K2 any more: `kimi-k2-0905`, `kimi-k2` and `kimi-k2-thinking` all answered that no provider serves the model. Look once whether a Kimi K2 is back. If none is, the original Fable writes instead (`claude-fable-5` on the Claude provider), briefed and checked the same way. Nicolas chose this fallback; a newer Kimi is never it.

Keep the brief lean. Give it the text to improve, one model text for the tone, and the task in a sentence or two. A long brief with a persona and a list of options steers it away from what was asked: told it was free in perspective, it wrote in the first person where a third-person documentary was wanted.

## Google's web tools

Nicolas's Google AI Pro plan includes tools that exist only as web pages. Use them through T3 Code's browser, which is signed in to his Google account. They cost nothing beyond the plan, within its allowance.

| Tool | Address | What it makes |
|---|---|---|
| Gemini app | `gemini.google.com/app` | Images, video, music and Deep Research reports. Pick the tool in the "+" menu next to the prompt |
| Flow | `flow.google.com` | Video and images, on monthly credits |
| AI Studio | `aistudio.google.com` | Speech, and trying a model by hand |

Images in the Gemini app are tested. The other tools open signed in and are untested; music failed on its first two tries with Gemini's own error.

- T3 Code's browser draws a page only when a screenshot is taken. After a click, take a `preview_snapshot` with `save: true` before you look for what the click opened.
- Save a result with its download button. `preview_status` then lists the file's path under `downloads`. Copy the file to where it belongs before you close the tab: closing the tab deletes it.
- Each request leaves a chat in Nicolas's Gemini history. Say in the handoff which ones you made.

## Handoff

Say which agents, local models and OpenRouter calls you used, and what they cost.
