---
tags: [opencode_config, proxy, openchamber, blowsh, gradle, maven]
---

# All client proxies disabled again — direct egress (2026-12-08)

Manager order 2026-12-08: disable every proxy again. The mihomo HTTP proxy on 100.92.154.49:8118 is no longer used by any client.

Commented out (values kept for easy re-enable):
- ~/.config/openchamber/startup.env: HTTP_PROXY, HTTPS_PROXY, http_proxy, https_proxy (were http://100.92.154.49:8118).
- ~/.config/opencode/.env: ZEN_BRIDGE_HTTP(S)_PROXY, BRAIN_HTTP(S)_PROXY, HTTP_PROXY, HTTPS_PROXY, http_proxy, https_proxy (were http://100.92.154.49:8118).
- ~/.gradle/gradle.properties: systemProp.http(s).proxyHost/proxyPort (were 100.92.154.49:8118).
- ~/.m2/settings.xml: whole <proxies> block wrapped in an XML comment.

blowsh-singleton recreated with PROXY_TYPE=none only; host network, MCP_HOST=127.0.0.1, restart unless-stopped, volume browsh-profile-proxy:/data/browsh-profile:z preserved.

Services restarted: mcp-brain, zen-bridge, blowsh-singleton, openchamber (last). Verify: no uncommented proxy assignments in the four configs; plain curl and blowsh fetch_web both show the host IP 194.76.154.73 with warp=off.