---
tags: [telegram-sync, workflows]
---

# Telegram Sync Workflow Constraints (Cognitive Lead HQ)

## Topic Scoping (MANDATORY)

Live `telegram-sync.json` records `chat_id: -1003993323129`, `topic_id: 458`, and `account: "work"`. That topic is the ONLY channel to sync for the project.

NEVER fetch or scan group-wide history. Forum topics are reply threads: a message belongs to topic T if its `reply_to_message_id` chain terminates at T's root service message (`MessageActionTopicCreate`).

Sync confirmations MUST be posted as `telegram_reply_to_message` on the SOURCE message inside its own topic. NEVER post confirmations to General or as standalone messages.

## Flood-Wait Handling

Bulk Telegram sends trigger `FloodWaitError` (about 287s initial). Retrying before the window expires EXTENDS the penalty (observed 466s). Protocol: send one message, verify, wait 30-60s between sends. On FloodWaitError, sleep the FULL demanded duration plus buffer before any retry.

## Outgoing Message Formatting (MANDATORY)

Every reply or notification sent through the Telegram MCP MUST follow `telegram-sync/message-formatting-contract` and the `telegram-suite` skill: `parse_mode: "HTML"`, escaped `&` `<` `>` inside `<pre>`/`<code>`, no triple-backtick fences, no `*emphasis*`, Persian without U+200C ZWNJ, about 3800-char budget with split parts, and topic targeting through `reply_to_message` only.

## State File Semantics

`last_processed_message_id` is a global watermark for the chat. After each cycle set it to the highest observed id and backfill `processed_ids` for the whole range so skipped messages are not refetched. `sync_registry[<msg_id>]` stores `{task_file, gh_issue, type}`. Task files may later be archived, so check `tasks/archive/` when the backlog path no longer exists.

## Kanban Reality Check

`tasks/backlog|in-progress|qa` dirs can be absent after archiving sweeps. Create them with `mkdir -p` before `git mv`. `git mv` fails if the destination dir does not exist.
