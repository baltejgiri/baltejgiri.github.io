---
title: "VLAN Trunks and EtherChannel"
linkTitle: "Ch 5: EtherChannel"
description: "VTP, DTP and why to turn it off, then how to bundle links with LACP and find out why a bundle won't come up."
weight: 5
date: 2026-12-20T05:00:00-08:00
tags: [ccnp, encor, etherchannel, vlans]
categories: [Networking, CCNP]
blogPost: true
---

*CCNP ENCOR 350-401, Official Cert Guide chapter 5*

## In short

- **VTP** copies VLANs between switches, and it can wipe them out too.
- **DTP** negotiates trunks. Set both ends by hand and turn it off.
- **EtherChannel** makes several links look like one. Use **LACP**, because static mode doesn't notice bad links.

## Will it form?

| Type | Works | Doesn't |
|---|---|---|
| **DTP trunk** | Desirable with auto | Auto with auto |
| **LACP** | Active with active or passive | Passive with passive |
| **PAgP** | Desirable with desirable or auto | Auto with auto |
| **Static** | On with on | On with anything else |

Members must match: Layer 2 or 3, access or trunk, native VLAN, allowed VLANs, speed and duplex.

## Reading show etherchannel summary

| Flag | Meaning |
|---|---|
| `SU` / `RU` | Layer 2 / Layer 3 bundle, working |
| `P` | Member is in the bundle |
| `s` | Suspended, usually a mismatch |
| `I` | On its own, no LACP heard |
| `H` | Hot standby |

## Load balancing

One flow always uses the same link, so one file copy won't go faster. Use 2, 4 or 8 links to share evenly.

## Commands

```cisco
interface range gi1/0/1-2
 switchport mode trunk
 switchport nonegotiate
 channel-group 1 mode active
```

```cisco
show etherchannel summary
show lacp neighbor
show etherchannel load-balance
show vtp status
```

{{< callout type="error" >}}
Reset the VTP revision before you add a used switch. If its revision is higher, the others copy its VLAN list and delete what it doesn't have. Changing the VTP domain name resets it to 0.
{{< /callout >}}

Labs: [collapsed core](https://github.com/baltejgiri/project-encor/tree/main/labs/day17), [VTP, DTP and EtherChannel tickets](https://github.com/baltejgiri/project-encor/tree/main/labs/day12)

Source: *ENCOR 350-401 Official Cert Guide*, 2nd edition, chapter 5
