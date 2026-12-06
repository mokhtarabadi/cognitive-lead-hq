---
tags: [opencode_config, proxy, psiphon, openchamber, blowsh]
---

# Shared HTTP egress proxy moved to Psiphon user-mode endpoint (2026-12-06)

Supersedes: opencode_config/shared_http_proxy_endpoint (100.74.8.111:7890). Manager order 2026-12-06: all proxy consumers use the locally deployed Psiphon HTTP proxy at http://100.110.156.89:18118 (HTTP only; SOCKS 11080 is not used by these consumers). OpenChamber reads it from ~/.config/openchamber/startup.env, zen-bridge and Brain from ~/.config/opencode/.env, and blowsh receives PROXY_TYPE=http with PROXY_HOST=100.110.156.89 and PROXY_PORT=18118. Keep loopback addresses in NO_PROXY/PROXY_BYPASS so local service traffic stays direct; do not add the proxy IP to the bypass list. blowsh runs with --network host because a bridge container cannot reach the tailscale-bound listener (SO_BINDTODEVICE); its MCP_HOST stays 127.0.0.1 so the MCP port is not exposed on the LAN.