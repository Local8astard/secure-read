# Install Secure Read in Hermes Agent

1. Choose the Hermes instance and profile you want to use. For a stock installation the default home is normally `~/.hermes`, and a named profile lives under `~/.hermes/profiles/<profile>`. Use the effective `HERMES_HOME` of the selected runtime when the deployment sets a different home. In a container, use the persistent volume that provides that runtime's home.
2. Follow the [archive checks](../README.md#get-and-verify-the-complete-package). Copy the complete verified `secure-read` folder to `<HERMES_HOME>/skills/`, with `SKILL.md` directly under `secure-read/`. Stop if a copy already exists.
3. For the default profile run `hermes skills list`. For a named profile run `hermes -p <profile> skills list`, replacing `<profile>` with its name. Confirm that `secure-read` is listed and enabled. Start a fresh session in the same profile and invoke `/secure-read` when available, or ask it to open the installed `secure-read` skill by name.
4. Run the [behavior check](../README.md#quick-behavior-check). In a shared or managed deployment, verify the specific profile you use. A second copy or project skill with the same name can affect which copy loads.

See the [Hermes skills guide](https://hermes-agent.nousresearch.com/docs/user-guide/features/skills) and [profile commands](https://hermes-agent.nousresearch.com/docs/reference/profile-commands).
