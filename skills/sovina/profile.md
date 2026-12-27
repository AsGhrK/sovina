# sovina profile (Claude Code only)

Takes the `Artifact` tool definition out of this project's requests. Where the tool is loaded that is about 10,000 tokens per request in Claude Code 2.1.358 and 20,000 in 2.1.268 (both measured with the desktop app's environment). A plain headless terminal in 2.1.268 and 2.1.358 did not load it, so there the profile saves nothing. The cost: publishing artifacts stops working in this project. Design sync keeps working.

1. There is something to save only if `Artifact` is one of the tools loaded for you. If you have no such tool, or only its name in a deferred list, say there is nothing to gain here and stop.
2. Say the cost in one line, show this, and wait for a yes:

   ```json
   {"permissions": {"deny": ["Artifact"]}}
   ```

3. Merge it into the project's `.claude/settings.json`. Keep everything already there and only add the entry to `permissions.deny`. If the file is not valid JSON, stop and say so.
4. Say that it applies from the next session, and that `sovina perfil off` undoes it.

Add deny entries only. Never add an allow rule or change another setting.

## sovina perfil off / profile off

Remove `Artifact` from `permissions.deny` in the project's `.claude/settings.json`. Also remove `DesignSync` if it is there: earlier versions of this profile added it. Keep every other entry, and say that it applies from the next session.
