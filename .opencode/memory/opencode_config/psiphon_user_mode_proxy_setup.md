---
tags: [opencode_config, proxy, psiphon, systemd, openchamber, blowsh, tailscale]
---

# Psiphon user-mode proxy setup (FR device, US egress, LAN 18118/11080) - reusable install record

Manager order 2026-12-06: deploy the backup zip psiphon-deploy-backup-20261205.zip (sha256 5d008a1bebe44969fb83462ace8b5a70c0d07b093674dc857f6d08ec2e161f56, from personal Telegram account, chat with +989039721134) as a systemd USER service, then point OpenChamber, blowsh, Brain and zen-bridge at its HTTP proxy. Endpoint: http://100.110.156.89:18118 (HTTP only for consumers; SOCKS 11080 also served). See also opencode_config/shared_http_proxy_endpoint.

## Official binary (do not store the binary in memory; download from here)
- Release-candidate binaries repo (verified 2026-12-06): https://github.com/Psiphon-Labs/psiphon-tunnel-core-binaries - Linux build is under the linux/ folder on master: https://github.com/Psiphon-Labs/psiphon-tunnel-core-binaries/tree/master/linux
- Official library releases: https://github.com/Psiphon-Labs/psiphon-tunnel-core/releases ; source: https://github.com/Psiphon-Labs/psiphon-tunnel-core
- Installed copy: /home/mohammad/.local/bin/psiphon-tunnel-core, ELF x86-64 statically linked, 10618004 bytes, sha256 1bc1bffba94284562e3387e45be184ccfc9edbd753da6f9d058d4c9c167e3cfb (from the backup zip, whose SETUP.MD cites Psiphon-Labs build f58f61c2c1, 2026-12-04). chmod +x after copy.
- Cached state (not stored in memory): /home/mohammad/.local/share/psiphon/ca.psiphon.PsiphonTunnel.tunnel-core/ (remote_server_list, datastore/psiphon.boltdb, osl/osl-registry.cached) copied from the zip state/ tree; on a fresh install the first run re-downloads it, taking 30-120s.

## Live paths
- Binary: /home/mohammad/.local/bin/psiphon-tunnel-core
- Config: /home/mohammad/.config/psiphon/psiphon.config
- DataRoot: /home/mohammad/.local/share/psiphon
- Unit: /home/mohammad/.config/systemd/user/psiphon.service (WantedBy=default.target; enable linger with: loginctl enable-linger mohammad)

## Full systemd user unit (verbatim, /home/mohammad/.config/systemd/user/psiphon.service)
    [Unit]
    Description=Psiphon tunnel user mode FR device US egress
    After=network-online.target
    Wants=network-online.target
    
    [Service]
    Type=simple
    ExecStart=/home/mohammad/.local/bin/psiphon-tunnel-core -config /home/mohammad/.config/psiphon/psiphon.config -formatNotices
    Restart=always
    RestartSec=5
    LimitNOFILE=1048576
    
    [Install]
    WantedBy=default.target

## Full psiphon.config (verbatim deployed file)
    {
      "DataRootDirectory": "/home/mohammad/.local/share/psiphon",
      "DeviceRegion": "FR",
      "EgressRegion": "US",
      "MigrateDataStoreDirectory": "/home/mohammad/.local/share/psiphon",
      "ListenInterface": "tailscale0",
      "LocalSocksProxyPort": 11080,
      "NetworkID": "949F2E962ED7A9165B81E977A3B4758B",
      "ObfuscatedServerListRootURLs": [
        {
          "OnlyAfterAttempts": 0,
          "SkipVerify": false,
          "URL": "aHR0cHM6Ly9zMy5hbWF6b25hd3MuY29tL3BzaXBob24vd2ViL21qcjQtcDIzci1wdXdsL29zbA=="
        },
        {
          "OnlyAfterAttempts": 2,
          "SkipVerify": true,
          "URL": "aHR0cHM6Ly93d3cuc3lzdGVtc2FmYXJpdW5pdmVyc2l0eWRlYnQuY29tL3dlYi9tanI0LXAyM3ItcHV3bC9vc2w="
        },
        {
          "OnlyAfterAttempts": 2,
          "SkipVerify": true,
          "URL": "aHR0cHM6Ly93d3cueHlkaWFtb25kZGJleHBlcnQuY29tL3dlYi9tanI0LXAyM3ItcHV3bC9vc2w="
        },
        {
          "OnlyAfterAttempts": 2,
          "SkipVerify": true,
          "URL": "aHR0cHM6Ly93d3cuYmxvZ3NmbWNhbmNlcmNpdGl6ZW4uY29tL3dlYi9tanI0LXAyM3ItcHV3bC9vc2w="
        }
      ],
      "PropagationChannelId": "92AACC5BABE0944C",
      "RemoteServerListSignaturePublicKey": "MIICIDANBgkqhkiG9w0BAQEFAAOCAg0AMIICCAKCAgEAt7Ls+/39r+T6zNW7GiVpJfzq/xvL9SBH5rIFnk0RXYEYavax3WS6HOD35eTAqn8AniOwiH+DOkvgSKF2caqk/y1dfq47Pdymtwzp9ikpB1C5OfAysXzBiwVJlCdajBKvBZDerV1cMvRzCKvKwRmvDmHgphQQ7WfXIGbRbmmk6opMBh3roE42KcotLFtqp0RRwLtcBRNtCdsrVsjiI1Lqz/lH+T61sGjSjQ3CHMuZYSQJZo/KrvzgQXpkaCTdbObxHqb6/+i1qaVOfEsvjoiyzTxJADvSytVtcTjijhPEV6XskJVHE1Zgl+7rATr/pDQkw6DPCNBS1+Y6fy7GstZALQXwEDN/qhQI9kWkHijT8ns+i1vGg00Mk/6J75arLhqcodWsdeG/M/moWgqQAnlZAGVtJI1OgeF5fsPpXu4kctOfuZlGjVZXQNW34aOzm8r8S0eVZitPlbhcPiR4gT/aSMz/wd8lZlzZYsje/Jr8u/YtlwjjreZrGRmG8KMOzukV3lLmMppXFMvl4bxv6YFEmIuTsOhbLTwFgh7KYNjodLj/LsqRVfwz31PgWQFTEPICV7GCvgVlPRxnofqKSjgTWI4mxDhBpVcATvaoBl1L/6WLbFvBsoAUBItWwctO2xalKxF5szhGm8lccoc5MZr8kfE0uxMgsxz4er68iCID+rsCAQM=",
      "RemoteServerListURLs": [
        {
          "OnlyAfterAttempts": 0,
          "SkipVerify": false,
          "URL": "aHR0cHM6Ly9zMy5hbWF6b25hd3MuY29tL3BzaXBob24vd2ViL21qcjQtcDIzci1wdXdsL3NlcnZlcl9saXN0X2NvbXByZXNzZWQ="
        },
        {
          "OnlyAfterAttempts": 2,
          "SkipVerify": true,
          "URL": "aHR0cHM6Ly93d3cuc3lzdGVtc2FmYXJpdW5pdmVyc2l0eWRlYnQuY29tL3dlYi9tanI0LXAyM3ItcHV3bC9vc2w="
        },
        {
          "OnlyAfterAttempts": 2,
          "SkipVerify": true,
          "URL": "aHR0cHM6Ly93d3cueHlkaWFtb25kZGJleHBlcnQuY29tL3dlYi9tanI0LXAyM3ItcHV3bC9vc2w="
        },
        {
          "OnlyAfterAttempts": 2,
          "SkipVerify": true,
          "URL": "aHR0cHM6Ly93d3cuYmxvZ3NmbWNhbmNlcmNpdGl6ZW4uY29tL3dlYi9tanI0LXAyM3ItcHV3bC9vc2w="
        }
      ],
      "ServerEntrySignaturePublicKey": "sHuUVTWaRyh5pZwy4UguSgkwmBe0EHtJJkoF5WrxmvA=",
      "SponsorId": "1BC527D3D09985CF",
      "UpgradeDownloadClientVersionHeader": "x-amz-meta-psiphon-client-version",
      "UpgradeDownloadURLs": [
        {
          "OnlyAfterAttempts": 0,
          "SkipVerify": false,
          "URL": "aHR0cHM6Ly9zMy5hbWF6b25hd3MuY29tL3BzaXBob24vd2ViL21qcjQtcDIzci1wdXdsL3BzaXBob24zLmV4ZS51cGdyYWRl"
        },
        {
          "OnlyAfterAttempts": 2,
          "SkipVerify": true,
          "URL": "aHR0cHM6Ly93d3cuc3lzdGVtc2FmYXJpdW5pdmVyc2l0eWRlYnQuY29tL3dlYi9tanI0LXAyM3ItcHV3bC9vc2w="
        },
        {
          "OnlyAfterAttempts": 2,
          "SkipVerify": true,
          "URL": "aHR0cHM6Ly93d3cueHlkaWFtb25kZGJleHBlcnQuY29tL3dlYi9tanI0LXAyM3ItcHV3bA=="
        },
        {
          "OnlyAfterAttempts": 2,
          "SkipVerify": true,
          "URL": "aHR0cHM6Ly93d3cuYmxvZ3NmbWNhbmNlcmNpdGl6ZW4uY29tL3dlYi9tanI0LXAyM3ItcHV3bA=="
        }
      ],
      "UpstreamProxyUrl": "",
      "UseIndistinguishableTLS": true,
      "LocalHttpProxyPort": 18118
    }

## Key semantics and pitfalls (learned live)
- DeviceRegion=FR is the requested client region; EgressRegion=US requests a US exit (best-effort, verify by trace). On this host the handshake still reported ClientRegion CY (geo by ASN) while ConnectedServerRegion was US and traces returned loc=US.
- ListenInterface takes an interface NAME, not an IP: tailscale0 bound 100.110.156.89:18118 and :11080 correctly, the IP string 100.110.156.89 crash-looped the process, and any binds 0.0.0.0 (all interfaces - avoid on a LAN-exposed host).
- One process serves both ports from the one config. Ports listen immediately but requests fail with no active tunnels until the first tunnel is up (30-120s).
- No UFW rule was needed for host/container use as verified 2026-12-06; the unauthenticated LAN proxy is reachable by any tailnet peer - restrict via Tailscale ACL/host firewall if that matters.

## Consumer wiring (the switch on top of this setup)
- OpenChamber: /home/mohammad/.config/openchamber/startup.env set HTTP_PROXY/HTTPS_PROXY/http_proxy/https_proxy=http://100.110.156.89:18118, NO_PROXY/no_proxy=127.0.0.1,localhost,::1. The unit loads it via EnvironmentFile=-/home/mohammad/.config/openchamber/startup.env. Take effect only after: systemctl --user restart openchamber.service (Manager runs this; it ends the session).
- Brain + zen-bridge: /home/mohammad/.config/opencode/.env set ZEN_BRIDGE_HTTP(S)_PROXY, BRAIN_HTTP(S)_PROXY and http_proxy/https_proxy/HTTP_PROXY/HTTPS_PROXY=http://100.110.156.89:18118, NO_PROXY/no_proxy=127.0.0.1,localhost,::1 (old ,100.74.8.111 removed). Effect: systemctl --user restart mcp-brain.service zen-bridge.service.
- blowsh: recreate blowsh-singleton (ghcr.io/mokhtarabadi/blowsh-mcp:latest, --restart unless-stopped, volume browsh-profile-proxy:/data/browsh-profile:z, all previous non-proxy env preserved) with PROXY_TYPE=http PROXY_HOST=100.110.156.89 PROXY_PORT=18118 PROXY_BYPASS=localhost,127.0.0.1 and --network host + MCP_HOST=127.0.0.1, because a bridge-network container cannot reach the tailscale-bound listener (SO_BINDTODEVICE drops bridge traffic; host-mode + loopback MCP keeps port 8107 off the LAN). First fetch after recreate can time out once while Browsh spawns; restart the container once and retry.

## Reinstall checklist
1. Download psiphon-tunnel-core from the official repo above (linux/), install to ~/.local/bin/psiphon-tunnel-core, chmod +x, verify sha256 if reusing the exact build.
2. mkdir -p ~/.local/bin ~/.config/psiphon ~/.local/share/psiphon ~/.config/systemd/user
3. Write the config exactly as above to ~/.config/psiphon/psiphon.config.
4. Write the unit exactly as above to ~/.config/systemd/user/psiphon.service.
5. systemctl --user daemon-reload; loginctl enable-linger mohammad; systemctl --user enable --now psiphon.service; wait 30-120s.
6. Wire consumers as above and restart mcp-brain + zen-bridge; tell the Manager to restart openchamber.service.

## Verify (smoke test)
    systemctl --user is-active psiphon.service   # expect: active
    ss -tlnp | grep -E '18118|11080'             # expect: 100.110.156.89:18118 and :11080 LISTEN
    curl -sS -x http://100.110.156.89:18118 https://www.cloudflare.com/cdn-cgi/trace | grep -E '^(ip|loc)='   # expect loc=US
    curl -sS --socks5-hostname 100.110.156.89:11080 https://www.cloudflare.com/cdn-cgi/trace | grep -E '^(ip|loc)='   # expect loc=US
    journalctl --user -u psiphon.service --no-pager -n 20 | grep -E 'Tunnels|ConnectedServerRegion'   # expect count 1 and US