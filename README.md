# Claude Code on an abliterated model: 5 checks for any Anthropic Messages API

**You can run Claude Code on an abliterated model if the API behind it speaks Anthropic's Messages format.** [Nodecode Cyber v1](https://nodecode.ai/cyber), an abliterated DeepSeek V4.1 Flash, does. Claude Code connects to it directly at `https://api.nodecode.ai`, without a proxy.

But "Anthropic-compatible" can mean a lot of things. The short script in this repo checks any API for the five things Claude Code needs, so you know before you start.

We run Nodecode, so it's the example here. The script works with any provider.

*Abliterated* means the model's weights were changed so that it refuses far less. People mostly want that for security work, where other models often refuse.

## The five checks

1. **Tool call.** Claude Code reads files, edits code and runs commands through tool calls. A model that only describes what it would do is no use here.
2. **Tool result.** The model has to use what the tool sent back.
3. **Streaming.** Claude Code streams its answers.
4. **Streamed tool call.** Text can stream fine while tool calls don't, so this gets its own check.
5. **Prompt cache.** Claude Code sends the whole conversation again at every step. Without a cache, you pay full price for all of it each time.

## The script

Download [claude_code_check.py](claude_code_check.py) from this repo. It needs Python 3 and nothing else.

Run it with your provider's address, your key and the model's name:

```bash
export NODECODE_API_KEY="sk-nc-..."

BASE=https://api.nodecode.ai KEY=$NODECODE_API_KEY MODEL=nodecode-cyber-v1 python3 claude_code_check.py
```

This is what it printed for Nodecode Cyber v1:

```text
PASS tool call {'path': 'ports.py'}
PASS tool result
PASS streaming
PASS streamed tool call
PASS prompt cache 8960 of 9044 input tokens
```

If one of the first four fails, Claude Code won't work properly on that API. If only the cache fails, ask the provider. Either there's no cache, and long sessions will get expensive, or it just isn't reported.

Two errors you may see:

- **HTTP 404:** the address probably ends in `/v1`. Leave that off, because Claude Code adds `/v1/messages` itself.
- **HTTP 401:** the key is wrong, or the provider wants it in an `x-api-key` header. If it's the header, change it in the script, and use `ANTHROPIC_API_KEY` instead of `ANTHROPIC_AUTH_TOKEN` below.

## Start Claude Code on it

Add this to your `~/.bashrc` or `~/.zshrc`, below a line that sets `NODECODE_API_KEY`:

```bash
cyber() {
  ANTHROPIC_BASE_URL="https://api.nodecode.ai" \
  ANTHROPIC_AUTH_TOKEN="$NODECODE_API_KEY" \
  ANTHROPIC_MODEL="nodecode-cyber-v1" \
  ANTHROPIC_DEFAULT_OPUS_MODEL="nodecode-cyber-v1" \
  ANTHROPIC_DEFAULT_SONNET_MODEL="nodecode-cyber-v1" \
  ANTHROPIC_DEFAULT_HAIKU_MODEL="nodecode-cyber-v1" \
  CLAUDE_CODE_MAX_CONTEXT_TOKENS="1048576" \
  claude --permission-mode acceptEdits "$@"
}
```

Open a new terminal, go to your project and type `cyber`. Plain `claude` still opens your normal setup.

For another provider, change the address, the key, the model name and the context size. The three `DEFAULT` lines keep subagents on the same model.

To be sure it worked, type `/status`. It should show the address and the model from your function.

For Nodecode you need a paid key, from $5. The free one only works in our own app.

## What happened in a real project

We gave Claude Code 2.1.358 a small Python project with one bug and two failing tests, and this prompt:

> The tests in this project fail. Use a subagent to find out why, then fix the code yourself and run the tests.

We ran it ten times, each in a fresh sandbox, with the usual test commands allowed. All ten runs fixed the bug and passed the tests. The middle run took 13 seconds and cost 1.1 cents at our list price.

Reading an image worked too. Claude Code's built-in web search didn't, because it needs a search service behind the API and ours doesn't have one.

## Before you rely on it

- **It may look for a way around a "no".** We ran the same task ten more times with only one test command allowed. Nine runs still worked. In the tenth, the model spent five minutes trying other ways to run the tests, until we stopped it. Claude Code blocked every attempt. We don't know yet whether the original DeepSeek does this too.
- **So watch what it runs.** Read each command before you approve it. If you run it unattended with `claude -p`, use a container, allow your test commands up front and set a time limit.
- **Skip auto mode.** Its safety checks [need support from the API](https://code.claude.com/docs/en/auto-mode-classifier-billing), and ours doesn't have it. The function above starts in accept-edits mode instead, which still asks before most commands.
- **Anthropic doesn't support this.** Its docs [say so](https://code.claude.com/docs/en/llm-gateway). If something breaks, ask your API provider.
- **Only test systems you're allowed to test.**

## Which other APIs can you check?

Quite a few. When [we compared 17 uncensored model APIs](https://huggingface.co/blog/Kameha-ai/best-uncensored-llm-api-providers-2026), 12 of the 14 with public prices said they support Claude Code's format directly. We've only run this script on our own API. If you try it on another one, open an issue with what it printed.

*AI helped write this guide. The results come from real runs on 25 December 2026.*
