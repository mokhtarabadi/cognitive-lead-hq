---
tags: [opencode_config, proxy, warp, magicdns, tailscale, ipv6, openchamber, blowsh]
---

# WARP MagicDNS proxy is now the active egress (2026-12-06)

Status: superseded by opencode_config/all_proxies_disabled (2026-12-08); historical record preserved.

Manager order 2026-12-06: switch all proxy consumers from the Psiphon HTTP endpoint to WARP using ONE MagicDNS URL, and keep Psiphon deployed but untouched (service and config unchanged, EgressRegion DE, HTTP 18118 / SOCKS 11080 still listening on tailscale0 but unused). Supersedes the active-consumer part of opencode_config/shared_http_proxy_endpoint and opencode_config/proxy_client_settings_and_egress; those remain accurate as the Psiphon deployment record.

## Canonical endpoint
    http://warp-exit-mihomo.tail1b6fb6.ts.net:7890
Use the hostname everywhere, never a literal IP: one variable holds one URL, and the client picks the address family per connection. Do not split into IPv4/IPv6 literals and do not add a dual-stack forwarder.

## DNS reality verified on this client
Tailscale DNS enabled; MagicDNS enabled tailnet-wide with suffix tail1b6fb6.ts.net. getaddrinfo returns only A=100.74.8.111; there is NO AAAA record here, so curl -6 to the proxy hostname fails. The WARP tunnel itself can still return IPv6 exit addresses: Cloudflare traces showed both ip=104.28.211.192 and ip=2a09:bac1:27e0:48::40e:5, all loc=FR, and blowsh fetch_web reported warp=on. So IPv6 egress works through the proxy even though the connection to the proxy is IPv4. If an AAAA appears later, no config change is needed.

## Active consumers (all switched)
- ~/.config/openchamber/startup.env: HTTP_PROXY/HTTPS_PROXY/http_proxy/https_proxy = http://warp-exit-mihomo.tail1b6fb6.ts.net:7890; NO_PROXY/no_proxy = 127.0.0.1,localhost,::1. Takes effect only after the Manager runs: systemctl --user restart openchamber.service.
- ~/.config/opencode/.env: ZEN_BRIDGE_HTTP(S)_PROXY, BRAIN_HTTP(S)_PROXY, and all http_proxy/https_proxy variants point at the same URL; no_proxy/NO_PROXY = 127.0.0.1,localhost,::1; ZEN_BRIDGE_NO_PROXY = localhost,127.0.0.1,::1. Services restarted: mcp-brain.service and zen-bridge.service.
- ~/.gradle/gradle.properties: systemProp.http.proxyHost and systemProp.https.proxyHost = warp-exit-mihomo.tail1b6fb6.ts.net, proxyPort 7890, nonProxyHosts localhost|127.0.0.1|::1. SOCKS alternative comment uses same host/7890.
- ~/.m2/settings.xml: both proxy blocks host=warp-exit-mihomo.tail1b6fb6.ts.net port=7890, nonProxyHosts unchanged.
- blowsh-singleton: PROXY_TYPE=http, PROXY_HOST=warp-exit-mihomo.tail1b6fb6.ts.net, PROXY_PORT=7890, PROXY_BYPASS=localhost,127.0.0.1. Recreated with --network host and MCP_HOST=127.0.0.1 (bridge cannot resolve/reach the MagicDNS proxy reliably); image ghcr.io/mokhtarabadi/blowsh-mcp:latest, restart unless-stopped, volume browsh-profile-proxy:/data/browsh-profile:z, all other env preserved.

## Verification done
Host curl -x the MagicDNS URL -> loc=FR; container Node request via the same proxy -> loc=FR; blowsh fetch_web -> warp=on loc=FR with axios/1.19.0; brain_turn smoke -> WARP_BRAIN_OK. Psiphon service still active and config unchanged (verify with systemctl --user is-active psiphon.service and grep EgressRegion).

## Caveats
The WARP exit country is not controlled here: traces returned FR. If a specific country is needed, that is a decision on the WARP exit side, not on these client configs. Keep loopback bypasses so local service traffic stays direct. No repo files changed for this switch.