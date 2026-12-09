# Install Secure Read in Codex CLI

## Server or SSH

Work on the server that runs `codex` and use the same OS account that launches it. For one repository, place the reviewed folder at `<repo>/.agents/skills/secure-read/`. For all projects of that server account, use `~/.agents/skills/secure-read/` on the server. In a container, use a persistent directory visible to the Codex process.

## Local computer

For one repository, use `<repo>/.agents/skills/secure-read/`. For all projects of your local user, use `~/.agents/skills/secure-read/` on Linux or macOS, or `$env:USERPROFILE\.agents\skills\secure-read` in native Windows PowerShell. When using Codex inside WSL, use the WSL account's Linux home and run Codex there.

## Desktop app

Open Codex mode in the ChatGPT desktop app and choose a local workspace in the target project. The same personal and project paths apply on Windows, macOS, and Linux. If the Windows app uses WSL, place the folder in the selected Linux distribution. For an SSH workspace, install it on the remote host. In a new chat, select `$secure-read` and run the [behavior check](../README.md#quick-behavior-check).

See [Codex desktop environments](https://learn.chatgpt.com/docs/environments/modes).

## Verify the installed copy

Follow the [archive checks](../README.md#get-and-verify-the-complete-package) and copy the whole folder into your chosen scope. Launch `codex` in that scope. Open `/skills` and select Secure Read, or include `$secure-read` in the prompt. If several copies are offered, verify the intended path before using it. Complete the [behavior check](../README.md#quick-behavior-check) with the loaded copy.

See the [Codex skills guide](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills).
