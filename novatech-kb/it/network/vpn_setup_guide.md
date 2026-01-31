# VPN Setup Guide

**Document ID:** IT-NET-001
**Last Updated:** March 2024
**Owner:** IT Operations
**Applies To:** All Employees

---

## Overview

NovaTech uses Cisco AnyConnect VPN for secure remote access to internal resources. This guide covers installation, configuration, and troubleshooting.

---

## When to Use VPN

### Required

- Accessing internal applications (intranet, wiki)
- Connecting to development environments
- Working on public WiFi (airports, coffee shops)
- Accessing sensitive systems

### Not Required

- Using SaaS applications (Google Workspace, Slack, Salesforce)
- Working from home on trusted network
- General internet browsing

---

## Installation

### macOS

1. **Download from Self Service**
   - Open Jamf Self Service
   - Search for "Cisco AnyConnect"
   - Click Install

2. **Or download directly**
   - Go to https://vpn.novatech.com
   - Login with Okta credentials
   - Download macOS client

### Windows

1. **Download from Company Portal**
   - Open Company Portal
   - Search for "Cisco AnyConnect"
   - Click Install

2. **Or download directly**
   - Go to https://vpn.novatech.com
   - Login with Okta credentials
   - Download Windows client

### Linux

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install openconnect

# Or use the official client
# Download from https://vpn.novatech.com
```

---

## Configuration

### Connection Settings

| Setting | Value |
|---------|-------|
| VPN Server | vpn.novatech.com |
| Protocol | SSL/TLS |
| Port | 443 |
| Authentication | Okta SSO |

### First-Time Setup

1. Open Cisco AnyConnect
2. Enter server: `vpn.novatech.com`
3. Click Connect
4. Complete Okta login (SSO)
5. Approve MFA prompt
6. Connected!

---

## Connecting

### Standard Connection

1. Open Cisco AnyConnect
2. Select "NovaTech VPN" from dropdown
3. Click Connect
4. Complete Okta authentication
5. Approve MFA (Okta Verify push or code)

### Split Tunnel vs. Full Tunnel

| Mode | Description | Use Case |
|------|-------------|----------|
| Split Tunnel | Only internal traffic through VPN | Default, recommended |
| Full Tunnel | All traffic through VPN | High-security work |

**Default:** Split tunnel (automatically configured)

---

## Access Levels

### Standard VPN

Available to all employees:
- Internal wiki and documentation
- Internal tools and dashboards
- Development environments
- Non-production databases

### Engineering VPN

Additional access for engineering:
- Production monitoring
- Log aggregation
- Internal APIs

### Privileged VPN

Requires approval:
- Production database access
- Infrastructure management
- Security tools

---

## Troubleshooting

### Common Issues

#### "Connection Failed"

1. Check internet connectivity
2. Try a different network
3. Restart AnyConnect client
4. Clear DNS cache:
   - macOS: `sudo dscacheutil -flushcache`
   - Windows: `ipconfig /flushdns`

#### "Authentication Failed"

1. Verify Okta credentials
2. Check MFA device
3. Try web login at vpn.novatech.com
4. Contact IT if password reset needed

#### Slow Connection

1. Check your internet speed
2. Try full tunnel mode
3. Connect to nearest VPN server
4. Disconnect other VPN clients

#### DNS Issues

If internal sites don't resolve:
1. Disconnect and reconnect VPN
2. Verify VPN is connected (check icon)
3. Try accessing by IP if known
4. Contact IT support

### Connection Status

Check VPN status:
- **Connected:** Green shield icon
- **Disconnected:** Gray icon
- **Connecting:** Spinning icon

---

## Best Practices

### Security

- Always use VPN on public WiFi
- Don't share VPN credentials
- Disconnect when not in use
- Report any unusual prompts

### Performance

- Use split tunnel when possible
- Avoid large file transfers over VPN
- Use regional VPN endpoint
- Disconnect for video calls if experiencing issues

### Compliance

- VPN usage is logged for security
- Acceptable use policy applies
- No personal use of VPN
- Report any security concerns

---

## Mobile VPN

### iOS

1. Download Cisco AnyConnect from App Store
2. Add connection: vpn.novatech.com
3. Connect and authenticate with Okta

### Android

1. Download Cisco AnyConnect from Play Store
2. Add connection: vpn.novatech.com
3. Connect and authenticate with Okta

---

## Regional Endpoints

For better performance, connect to the nearest endpoint:

| Region | Server | Use Case |
|--------|--------|----------|
| Americas | vpn.novatech.com | US, Canada, Latin America |
| Europe | vpn-eu.novatech.com | UK, EU |
| Asia-Pacific | vpn-ap.novatech.com | Asia, Australia |

---

## Emergency Access

If VPN is unavailable:

1. **Check status:** status.novatech.com
2. **Alternative access:** Web portal for critical apps
3. **IT Support:** it-help@novatech.com
4. **Emergency:** +1-512-555-4357

---

## Contact

- **IT Help Desk:** it-help@novatech.com
- **Slack:** #it-help
- **Emergency:** +1-512-555-4357

---

*Related Documents: Security Policies (IT-SEC-001), Remote Work Guidelines (HR-RW-003), Acceptable Use Policy (IT-SEC-005)*
