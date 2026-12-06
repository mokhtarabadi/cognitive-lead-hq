---
tags: [opencode_config, proxy, gradle, maven, psiphon, telegram, egress]
---

# Final proxy consumer settings and egress decision (2026-12-06)

Manager order 2026-12-06 (ad-hoc ops, no task file): use the fastest tested Psiphon egress region, explicitly excluding FR and GB; point global Gradle and Maven at the new proxy; restore the Telegram MCP timeout after a 30s download_media failure.

## Egress decision
Final EgressRegion in /home/mohammad/.config/psiphon/psiphon.config is DE, with DeviceRegion FR and ListenInterface tailscale0, HTTP 18118 / SOCKS 11080. Measured 25 MB speeds: DE 32.4, IT 30.3, CH 28.8, FR 26.9 (excluded), GB 18.2 (excluded), NL 18.2, CA 5.4, US 4.1, SG 3.5 Mbps. Speeds vary per Psiphon node; a later DE run measured 7.7 Mbps, so treat these as samples, not guarantees. EgressRegion is best-effort; verify with a Cloudflare trace. Contact: opencode_config/psiphon_user_mode_proxy_setup for the full unit/config and official binary link.

## Global Gradle proxy (outside repo): /home/mohammad/.gradle/gradle.properties
    systemProp.http.proxyHost=100.110.156.89
    systemProp.http.proxyPort=18118
    systemProp.https.proxyHost=100.110.156.89
    systemProp.https.proxyPort=18118
    systemProp.http.nonProxyHosts=localhost|127.0.0.1|::1
    systemProp.https.nonProxyHosts=localhost|127.0.0.1|::1
The commented SOCKS5 alternative lines use the same host and 18118 (HTTP endpoint, not SOCKS). Keep loopback in nonProxyHosts so local builds stay direct.

## Global Maven proxy (outside repo): /home/mohammad/.m2/settings.xml
Two <proxy> entries, id http-proxy and https-proxy, both active=true, host=100.110.156.89, port=18118, nonProxyHosts=localhost|127.0.0.1|::1. Protocol http and https respectively.

## Telegram MCP timeout fix
An 11 MB download_media from the personal account failed with "Request timed out" at 30s. The live ~/.config/opencode/opencode.json had mcp.servers.telegram.timeout = {catalog:30000, execution:30000}, a regression against archived task 0371-mcp-timeout-tuning which set 300000. Restored to {catalog:300000, execution:300000}. Repo LLM.txt had the stale 30000 in its prose (line 288) and JSON example (line 336); docs/telegram-setup.md:129,166 and LLM.txt:828 checklist already said 300000, so the repo is now consistent. OpenCode watches config files, so no service restart is required for the client timeout. A direct MCP HTTP call with a longer budget downloaded the 11 MB zip successfully, confirming the timeout was the only blocker.

## Verification commands
    grep -nE 'EgressRegion|LocalHttpProxyPort|LocalSocksProxyPort' ~/.config/psiphon/psiphon.config
    curl -sS -x http://100.110.156.89:18118 https://www.cloudflare.com/cdn-cgi/trace | grep -E '^(ip|loc)='
    grep -n 'proxyHost|proxyPort' ~/.gradle/gradle.properties
    grep -n '<host>|<port>' ~/.m2/settings.xml
    python3 -c 'import json;print(json.load(open("/home/mohammad/.config/opencode/opencode.json"))["mcp"]["servers"]["telegram"]["timeout"])'
