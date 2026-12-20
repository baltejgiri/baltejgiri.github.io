---
title: "STP Tuning and Protection"
linkTitle: "Ch 3: STP tuning"
description: "Put the root where you want it, then keep it there with root guard, BPDU guard, loop guard and UDLD."
weight: 3
date: 2026-12-20T03:00:00-08:00
tags: [ccnp, encor, spanning-tree]
categories: [Networking, CCNP]
blogPost: true
---

*CCNP ENCOR 350-401, Official Cert Guide chapter 3*

## In short

- Choose the root yourself. Use priority **0** on the main one and **4096** on the backup.
- **PortFast with BPDU guard** goes on every user port.
- Cost is set on the switch choosing its path. Port priority is set on the **upstream** switch.

## Placing the root

Put it in the core or distribution, usually where Layer 2 meets Layer 3, with the backup next to it. Keep the hops to the furthest switch low, and pick a switch that can handle the traffic.

| Command | What you get |
|---|---|
| `spanning-tree vlan 10 priority 0` | Exactly that number, 0 to 61440 in steps of 4096 |
| `spanning-tree vlan 10 root primary` | 24576, or lower if it needs to beat the current root |
| `spanning-tree vlan 10 root secondary` | 28672 |

Add `diameter <hops>` to tune the timers for the size of the network. Only the root needs it, because the timers travel in its BPDUs.

{{< callout type="info" >}}
`root primary` runs once and writes a number. It doesn't keep watching for a better switch, so a new one at a lower priority still takes over.
{{< /callout >}}

## Choosing which link blocks

| Knob | Set it on | Use it when |
|---|---|---|
| **Cost** | The switch choosing its path | You want a different uplink. Lower is better. |
| **Port priority** | The upstream switch | There are two links between the same two switches. Default 128, lower is better. |

- Leave out `vlan` and the change applies to every VLAN on the port.
- A cost change can move the blocked port to a **different switch**, because that switch now advertises a better path. Check both ends.
- Port priority shows as `128.5`, which is priority and port number.

## What a loop looks like

High CPU, low memory, everything slow, and the same MAC jumping between ports:

```text
%SW_MATM-4-MACFLAP_NOTIF: Host ... in vlan 1 is flapping between port Gi1/0/3 and port Gi1/0/2
```

Usual causes are spanning tree turned off, a load balancer using one MAC on several ports, a virtual switch joining two ports, or someone plugging in a small switch or hub. When you see it, check spanning tree on every switch with that VLAN.

## Which protection goes where

| Feature | Goes on | What happens |
|---|---|---|
| **Root guard** | Designated ports facing switches that must never be root | Blocks on a better BPDU (root inconsistent), recovers by itself |
| **PortFast** | User and server ports | Forwards right away and sends no TCNs |
| **BPDU guard** | PortFast ports | Any BPDU puts the port in err-disabled |
| **Loop guard** | Root and alternate ports | Blocks when BPDUs stop (loop inconsistent), recovers by itself |
| **UDLD** | Fibre links, both ends | Finds one-way links |
| **BPDU filter** | Almost nowhere | Stops BPDUs, which can hide a loop |

{{< callout type="warning" >}}
Don't put root guard on a port that might be your path to the root. If the main link fails, the backup path gets blocked too.
{{< /callout >}}

## PortFast and BPDU guard

- PortFast skips listening and learning, which helps DHCP and PXE boot.
- If a PortFast port hears a BPDU, it goes back to being a normal port. BPDU guard goes further and shuts it.
- A trunk to one server needs `spanning-tree portfast trunk`.
- An err-disabled port stays down until you fix it, or until recovery is on. Recovery checks every **300 seconds** by default. If the switch is still plugged in, the port goes straight back down.

## BPDU filter

| Set | What it does |
|---|---|
| **Globally** | PortFast ports send about 10 BPDUs when they come up, then stop. They still react if one comes in. |
| **On the port** | Sends nothing at all, so a loop can go unseen |

## One-way links

Fibre has one strand each way. If one breaks, the port can stay up while BPDUs stop arriving. The switch then thinks the path is gone and opens its blocked port, and that makes a loop.

- **Loop guard** keeps the port blocked when BPDUs stop. Don't use it on PortFast ports.
- **UDLD** checks the fibre itself. Each side sends its ID and expects the other side to echo it.

| UDLD mode | If there's no answer |
|---|---|
| **Normal** | Marks the link undetermined and leaves it up |
| **Aggressive** | Tries 8 more times, 1 second apart, then err-disables the port |

## Commands

```cisco
! whole switch
spanning-tree portfast default
spanning-tree portfast bpduguard default
spanning-tree loopguard default
errdisable recovery cause bpduguard
errdisable recovery interval 300
udld enable
!
! port facing a switch that must never be root
interface gi1/0/4
 spanning-tree guard root
!
! steering
interface gi1/0/1
 spanning-tree vlan 10 cost 1
interface gi1/0/6
 spanning-tree vlan 10 port-priority 64
```

The per-port versions are `spanning-tree portfast`, `spanning-tree bpduguard enable`, `spanning-tree guard loop` and `udld port aggressive`. `udld enable` covers fibre ports only.

| To see | Command |
|---|---|
| Ports blocked by root or loop guard | `show spanning-tree inconsistentports` |
| Err-disabled ports | `show interfaces status` |
| Recovery causes and time left | `show errdisable recovery` |
| PortFast, guard and filter on a port | `show spanning-tree interface gi1/0/2 detail` |
| One-way link check | `show udld neighbors` (should say Bidirectional) |

## Labs

[root placement](https://github.com/baltejgiri/project-encor/tree/main/ch03-stp-tuning/root-placement), [root guard and BPDU guard](https://github.com/baltejgiri/project-encor/tree/main/ch03-stp-tuning/root-guard-and-bpdu-guard), [best practice build](https://github.com/baltejgiri/project-encor/tree/main/ch03-stp-tuning/best-practice)

Source: *ENCOR 350-401 Official Cert Guide*, 2nd edition, chapter 3
