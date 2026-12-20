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

## VTP

Create a VLAN once on a server and every client in the same domain gets it, over trunk links.

| Mode | Creates VLANs | Applies updates | Passes updates on |
|---|---|---|---|
| **Server** | Yes | Yes | Yes |
| **Client** | No | Yes | Yes |
| **Transparent** | Local only | No | Yes |
| **Off** | Local only | No | No |

| Version | VLANs | Who can change them |
|---|---|---|
| **1** (default) and **2** | 1 to 1005 | Any server |
| **3** | 1 to 4094 | Only the **primary** server |

| Message | When | Has |
|---|---|---|
| **Summary** | Every 300 s, and after a change | Domain and revision number, no VLANs |
| **Subset** | After a change | The VLANs themselves |
| **Client request** | When a switch hears a higher revision | Asks for the subset |

```cisco
vtp domain CAMPUS
vtp version 3
vtp mode server
vtp password <password>
```

`vtp primary` is typed in exec mode, not config mode. Check it all with `show vtp status`.

{{< callout type="error" >}}
Reset the VTP revision before you add a used switch. If its revision is higher, the others copy its VLAN list and delete what it doesn't have. Changing the VTP domain name resets it to 0.
{{< /callout >}}

## DTP

| Mode | What it does |
|---|---|
| **Trunk** | Always a trunk, and still sends DTP |
| **Dynamic desirable** | Asks to become a trunk |
| **Dynamic auto** | Only answers. The Catalyst default. |

Every mix makes a trunk except **auto with auto**, because nobody asks. The VTP domain has to match as well, or DTP won't work.

To turn it off, use `switchport mode trunk` with `switchport nonegotiate`. Then `show interfaces gi1/0/1 switchport` says **Negotiation of Trunking: Off**.

## EtherChannel

Add a second cable between two switches and spanning tree blocks it. Bundle them, and spanning tree sees one link. You get more bandwidth, and losing one cable doesn't change the topology. It works for access, trunk and routed ports.

| | Starts it | Only answers | Won't form |
|---|---|---|---|
| **LACP** (open standard) | Active | Passive | Passive with passive |
| **PAgP** (Cisco) | Desirable | Auto | Auto with auto |
| **Static** | On | | On with anything but on |

Static has no health check. If something between the switches fails but the ports stay up, traffic keeps going into the dead link. LACP and PAgP notice and drop that member.

With PAgP between two Cisco switches, add `non-silent` so the port waits to hear PAgP first.

```cisco
interface range gi1/0/1-2
 switchport mode trunk
 switchport nonegotiate
 channel-group 1 mode active
!
interface port-channel 1
 switchport trunk allowed vlan 10,20,99
```

For a Layer 3 bundle, put `no switchport` on the members first. After that, make changes on the port-channel, not on the members.

## Reading show etherchannel summary

| Flag | On | Meaning |
|---|---|---|
| `SU` / `RU` | Bundle | Layer 2 / Layer 3, working |
| `SD` / `RD` | Bundle | Down |
| `M` | Bundle | Not enough links up (min-links) |
| `P` | Member | In the bundle |
| `s` | Member | Suspended, usually a mismatch |
| `I` | Member | On its own, no LACP heard |
| `H` | Member | Hot standby |
| `w` | Member | Waiting to join |

## LACP extras

| Option | Command | What it does |
|---|---|---|
| **Fast rate** | `lacp rate fast` (member) | A packet every 1 s instead of 30, so a bad link is out in 3 s instead of 90. Set both ends. |
| **Minimum links** | `port-channel min-links 2` (port-channel) | Bundle goes down if fewer are up |
| **Maximum links** | `lacp max-bundle 2` (port-channel) | Extra links wait as hot standby |
| **System priority** | `lacp system-priority 1` (global) | Lower wins. That switch picks the active links. |
| **Port priority** | `lacp port-priority 1` (member) | Lower wins. Then the lower port number. |

PAgP has none of these. The bundle needs only one working link by default.

## When it won't come up

Check these on every member, on both switches:

- Same type and mode: Layer 2 or 3, access or trunk
- Same native VLAN and allowed VLANs
- Same speed and duplex, and the same MTU on Layer 3 links
- Same load interval and storm control
- All links go between the same two devices
- The modes work together, with at least one side active or desirable
- LACP or PAgP packets are going both ways. If only Sent goes up, look at the cable or the other end.

## Load balancing

The switch runs a **hash** on the header fields, not packet by packet. One flow always uses the same link, so one file copy won't go faster.

- Pick the fields with `port-channel load-balance src-dst-ip`, or use MACs or ports.
- Towards a router, don't use MACs. The router's MAC is always the same, so everything lands on one link.
- Use 2, 4 or 8 links. Three won't share evenly.

## Commands

| To see | Command |
|---|---|
| Bundles and members | `show etherchannel summary` |
| Bundle bandwidth and members | `show interfaces port-channel 1` |
| Everything about each member, with its load | `show etherchannel port` |
| The other side | `show lacp neighbor detail`, `show pagp neighbor` |
| LACP rate (F or S) | `show lacp internal` |
| Our own LACP ID | `show lacp sys-id` |
| Packets sent and received | `show lacp counters`, `show pagp counters` |
| The hash in use | `show etherchannel load-balance` |

## Labs

[collapsed core build](https://github.com/baltejgiri/project-encor/tree/main/ch05-etherchannel/collapsed-core), [VTP, DTP and EtherChannel tickets](https://github.com/baltejgiri/project-encor/tree/main/ch05-etherchannel/vtp-dtp-etherchannel-tickets), [two-tier campus](https://github.com/baltejgiri/project-encor/tree/main/ch05-etherchannel/two-tier-campus)

Source: *ENCOR 350-401 Official Cert Guide*, 2nd edition, chapter 5
