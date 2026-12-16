---
layout: post
title: "Letting Claude check its own work: a preview for every branch on a £20 VM"
categories: [ai]
tags: [mcp, agents, claude, deployment, postgres, jollyes]
series: ai-in-production
series_label: "closing the loop"
---
*My side projects all deploy to one £20-a-year VM, and an MCP lets Claude read their logs and databases. So when I was sure I'd lost Alaska, Claude checked production rather than take my word for it.*

<div class="tldr" markdown="1">
**TL;DR**

- Twenty side projects have run on one £20-a-year VM, and fourteen are on it now. To start one, I create a private GitHub repo and set one secret.
- An MCP in front of the VM hands Claude a starter repo in my house style. Claude fills it in and pushes, CI deploys it with a Postgres already connected, and every branch gets its own live preview link.
- The MCP also has three read-only tools: deploy status, container logs and SQL against the live database. So, Claude can push, check, fix and push again without me in the middle.
- That loop found why a sequencing job had fallen from a hundred runs to only five every ten minutes, and showed that I hadn't lost Alaska after all.
- We work the same way at Jollyes. Claude has MCPs for our codebase wiki, our sales and stock data and the store systems, so it can check its answers against what's live.
</div>

{% include series.html %}

I came back to my turn in Frontlines, a Risk-style game and one of my side projects, and the recap said *"Your lines held, no territory lost"*, but I was sure I'd lost Alaska.

So, I told the AI agent. It ran SQL against the game's production database and compared the board at the end of my last turn with the board at the start of this one. I still had Alaska: the numbers I'd read as armies in the combat log were dice rolls. But I had lost Greenland and Northwest Territory while I was away, so the recap was wrong too. It was taking its "before" board from the middle of a turn. Claude fixed that, added a test, deployed, and ran the same query to check.

I didn't have to add logging and wait for it to happen again. Here's the set-up that lets Claude do that autonomously.

## From localhost to a preview link

I'd made plenty of toy apps with Claude, and they all lived at `localhost:3000`.[^local] What I wanted was to track my run training live and tinker on the go, at (almost) no cost in time or servers. The IaC (infrastructure as code) we have at Jollyes[^vadim], and a talk at TDR, got me to build my own version.

It's a personal convention on a £20-a-year VM[^vm], with an MCP in front. To try a new idea I create a private GitHub repo and set one signing secret, and that's my manual work done. Claude asks the MCP for a starter repo in my house style (`scaffold_repo`), fills in the app and pushes. CI builds the images, and a small Node agent on the VM pulls them and starts the app, with a Postgres already wired in. Every branch gets its own live preview URL, which I can click through and Claude can too.

The MCP also holds the how-to guide, so Claude can work out why a deploy failed. When I made one repo public, its deploys stopped with "workflow not found". The guide had the reason: the deploy workflow lives in a private repo, and GitHub only lets other private repos call it.

<details markdown="1">
<summary><strong>Aside: what the deploy agent on the VM does</strong></summary>

The VM never builds anything. CI builds the images, pushes them to GHCR tagged with the commit, and sends a signed `POST /deploy`. A small Node agent on the box turns the branch name into a hostname, renders a compose file, provisions the stack's Postgres and runs `docker compose up -d`.

```
git push fix-nav
      │
      ▼
GitHub Actions: build web + api images → GHCR :sha
      │  HMAC-signed POST /deploy {repo, branch, sha, manifest}
      ▼
VM agent: render compose → provision Postgres → docker compose up -d → register host
      │
      ▼
Caddy: per-host TLS → https://fix-nav.quiz.preview.matthew-johnston.com
```
{: data-alt="Deploy flow: a git push of the branch fix-nav. GitHub Actions builds the web and api images and pushes them to GHCR tagged with the commit. An HMAC-signed POST to /deploy reaches the VM agent, which renders a compose file, provisions Postgres, runs docker compose up -d and registers the host. Caddy serves it with its own TLS certificate at https://fix-nav.quiz.preview.matthew-johnston.com"}

One `preview.yaml` per repo says which branches are throwaway previews and which are pinned:

| Tier | Trigger | Lifetime | Auth |
|---|---|---|---|
| Preview | any branch push | ephemeral | splash cookie |
| Staging | push `stage` | pinned | splash cookie |
| Prod | push `main` | pinned | optional |

</details>

The MCP is wired into Claude.ai with the [token-in-the-URL trick](/authenticating-mcps/), so the same tools work from the web app, the phone and Claude Code.

## Three tools that only read

Three of the MCP's tools do the checking:

- `deploy_status` polls a deploy until the containers are healthy.
- `get_preview_logs` tails the stack's container logs.
- `query_db` runs read-only SQL against the stack's Postgres, production included.

With those, Claude pushes, CI deploys, Claude reads the logs or the database, fixes what it finds, and pushes again. Before, I used to find myself going back and forth, pushing logs to Claude by hand.

## A hundred runs falling to only five every ten minutes

The sequencing sweep was another app on the box. It streamed public *Arabidopsis* RNA-seq runs and triaged the reads that didn't map to the host genome (another post to write). One evening the numbers on its dashboard froze, so I asked Claude to have a look.

It queried the database first. Rows were still arriving, so the thing wasn't dead, but throughput had fallen from about a hundred runs to only five every ten minutes. Then it tailed the logs and found two bugs:

- I'd renamed a set and left one `${done.size}` behind in a log line, so the index refiller threw on every cycle.
- Worse, a cluster of heavy runs from one study were timing out at five minutes and being retried three times each, on two workers.

Claude fixed both, pushed, waited for the deploy to go green, and tailed the logs again to confirm the throughput was back.

## Keeping it read-only

There's no `deploy` and no `teardown` tool in the MCP. Deploying happens in CI when Claude pushes, signed with a secret the MCP never sees. There are three secrets, and the agent gets the weakest:

| Secret | Gates | Power |
|---|---|---|
| Deploy secret | CI → `/deploy`, `/teardown` | full control |
| MCP secret | every MCP tool | read only |
| Cookie secret | the browser splash (for humans) | login only |

`query_db` can reach production, so I wanted to be sure it could only read. Checking that the SQL starts with `SELECT` isn't enough. The app's database user is the Postgres superuser, which can do things like `COPY ... TO PROGRAM` (run a command on the box). So, `query_db` logs in as a separate user that can only run `SELECT`, in a read-only transaction with a five-second timeout. That key can only read, so I was happy to paste it into a connector URL.

## The same at Jollyes

We work the same way at Jollyes, against a much bigger estate.

When I asked how a linked pack/single SKU flows through our systems, Claude searched the [estate wiki](/digesting-a-codebase-before-a-model-reads-it/) over its MCP and fanned out across the repos. Then it checked its answer against live allocation and stock data through the [SQL MCP](/stateful-retail-analyst-mcp/) and the point-of-sale APIs. The [customer fingerprints](/customer-fingerprints-20-characters/) were validated the same way, with real loyalty numbers and real baskets: does this customer's page look right?

A store also reported that its Uber Eats receipts had stopped printing. Our cloud print service logs to Betterstack, so Claude checked: ten Uber orders that week, ten tickets printed within seconds, and the printer reporting healthy. The problem was somewhere else in the store's process.

## Closing

Writing the code with Claude was the first step. Letting it check its own work in the real, running system, and go again, has been the bigger one, because it stops me being the blocker and allows rapid cycles of development and improvement.

It's also been enormous fun! Twenty stacks have run on that one VM, all built this way, and fourteen are on it now: the run training tracker I wanted in the first place, [a coffee-shop map](/visualising-data-science/), a few MCPs, [parkrun pacers](/how-parkrun-pacers-is-built/), and the racing cars I'll write up next. None of them needed more than one secret set in GitHub.

[^local]: As in the [r/ProgrammerHumor exchange](https://www.reddit.com/r/ProgrammerHumor/comments/1f49gqx/withaieveryonewillbeaprogrammer/) ([archived](https://web.archive.org/web/20250516162240/https://www.reddit.com/r/ProgrammerHumor/comments/1f49gqx/withaieveryonewillbeaprogrammer/)): "anyone can be an engineer now", "i literally built something in minutes", "show me", `http://localhost:3000/`.
[^vadim]: Thanks to Vadim Baranovsky, who built it.
[^vm]: A [VPS from up-network.ch](https://up-network.ch/services/vps-hosting), with two cores and 4 GB of memory.
