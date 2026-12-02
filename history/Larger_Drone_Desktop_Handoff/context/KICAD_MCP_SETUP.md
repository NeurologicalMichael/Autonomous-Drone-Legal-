# Receiving-agent setup task

Primary download: **https://github.com/mixelpixx/KiCAD-MCP-Server**.
Instructions: **https://github.com/mixelpixx/KiCAD-MCP-Server/blob/stable/README.md**.
Official KiCad: **https://www.kicad.org/download/**.

The upstream recommends the `stable` branch for released code. Its documented build uses Node/npm and Python; `pcbnew` must be available to the server's interpreter. macOS instructions use KiCad's bundled Python. Windows has an automated setup script. Consult current OS instructions after inspecting the checkout. The macOS script targets **Claude Desktop**, so adapt registration to the actual receiving client instead of blindly editing another app's settings. [Upstream instructions](https://github.com/mixelpixx/KiCAD-MCP-Server/blob/stable/README.md).

For a new install directory, start with:

```sh
git clone --branch stable https://github.com/mixelpixx/KiCAD-MCP-Server.git
```

The agent should discover prerequisites and paths, inspect scripts, build/install in isolation, back up and merge the actual MCP client configuration, and record the commit and versions. Verify importing `pcbnew`, server startup, tool discovery, and read-only PCB access. The bundled source is KiCad **10.0**, so test compatibility with 10-format files. Do not downgrade the board or install KiCad 9 just because an example command uses it. Never close another agent's applications to reload a configuration.

No installed server, client registration, server commit, or successful connection is claimed by this handoff. This document is a task for the receiving desktop, not an already-executed setup script.
