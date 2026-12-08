---
tags: [opencode_config, proxy, mihomo, tailscale]
---

# Active proxy is mihomo HTTP on 100.92.154.49:8118 (2026-12-07)

Status: superseded by opencode_config/all_proxies_disabled (2026-12-08); historical record preserved.

Manager correction 2026-12-07: the machine Tailscale IP is 100.92.154.49 (the 100.110.156.89 address used earlier is stale and unreachable). All proxy consumers now use http://100.92.154.49:8118 served by mihomo (listens on *:8118). Verified live trace loc=US.

Active consumers:
- ~/.config/openchamber/startup.env: HTTP_PROXY/HTTPS_PROXY/http_proxy/https_proxy = http://100.92.154.49:8118.
- ~/.config/opencode/.env: ZEN_BRIDGE_HTTP(S)_PROXY, BRAIN_HTTP(S)_PROXY and all http_proxy/https_proxy variants = http://100.92.154.49:8118.
- ~/.gradle/gradle.properties: systemProp.http(s).proxyHost=100.92.154.49, proxyPort=8118.
- ~/.m2/settings.xml: both proxy blocks host=100.92.154.49 port=8118.
- blowsh-singleton: PROXY_TYPE=http, PROXY_HOST=100.92.154.49, PROXY_PORT=8118, PROXY_BYPASS=localhost,127.0.0.1 (--network host, MCP_HOST=127.0.0.1).

Services restarted: mcp-brain, zen-bridge, blowsh-singleton, openchamber (last). Loopback bypass kept everywhere.