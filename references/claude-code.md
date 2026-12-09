# Install Secure Read in Claude Code

## Server or SSH

Work on the server that runs `claude` and use the OS account that launches it. For one repository, use `<repo>/.claude/skills/secure-read/`. For all projects of that server account, use `~/.claude/skills/secure-read/` on the server. When using a desktop client connected over SSH, the remote filesystem supplies these paths.

## Local computer

For one repository, use `<repo>/.claude/skills/secure-read/`. For all projects of your local user, use `~/.claude/skills/secure-read/` on Linux or macOS, or `$env:USERPROFILE\.claude\skills\secure-read` in native Windows PowerShell. When running Claude Code inside WSL, use the WSL account's Linux home.

## Desktop app

Open the **Code** tab in Claude Desktop and start a local session for the target project. The same personal and project paths apply on Windows, macOS, and Linux. If the session runs over SSH or in WSL, use the corresponding remote or Linux home instead. In a new session, invoke `/secure-read` and run the [behavior check](../README.md#quick-behavior-check).

See [Claude Desktop skills](https://code.claude.com/docs/en/desktop#use-skills).

## Verify the installed copy

Follow the [archive checks](../README.md#get-and-verify-the-complete-package) and copy the whole folder into your chosen scope. Start `claude` there, check `/skills`, and invoke `/secure-read`. If another copy has the same name, verify which scope supplied it before the [behavior check](../README.md#quick-behavior-check).

An Anthropic-hosted cloud session is a separate environment. Use the supported account or repository delivery path and verify it there before relying on it.

See the [Claude Code skills guide](https://code.claude.com/docs/en/skills#where-skills-live).
