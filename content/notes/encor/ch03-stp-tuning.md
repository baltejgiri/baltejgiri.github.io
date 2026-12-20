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
- `root primary` runs once and writes a number. It doesn't keep watching for a better switch.

## Which protection goes where

| Feature | Goes on | What happens |
|---|---|---|
| **Root guard** | Ports facing switches that must never be root | Blocks on a better BPDU, recovers by itself |
| **PortFast** | User and server ports | Forwards right away |
| **BPDU guard** | PortFast ports | Any BPDU puts the port in err-disabled |
| **Loop guard** | Root and alternate ports | Blocks when BPDUs stop, recovers by itself |
| **UDLD** | Fibre links, both ends | Finds one-way links |
| **BPDU filter** | Almost nowhere | Stops BPDUs, which can hide a loop |

## Choosing which link blocks

| Knob | Set it on |
|---|---|
| **Cost** | The switch choosing its path |
| **Port priority** | The **upstream** switch |

## Commands

```cisco
spanning-tree vlan 10,20 priority 0
spanning-tree portfast default
spanning-tree portfast bpduguard default
spanning-tree loopguard default
!
interface gi1/0/4
 spanning-tree guard root
```

```cisco
show spanning-tree inconsistentports
show interfaces status
show errdisable recovery
show udld neighbors
```

{{< callout type="warning" >}}
Don't put root guard on a port that might be your path to the root. If the main link fails, the backup path gets blocked too.
{{< /callout >}}

Labs: [root placement](https://github.com/baltejgiri/project-encor/tree/main/labs/day22), [root guard and BPDU guard](https://github.com/baltejgiri/project-encor/tree/main/labs/day23)

Source: *ENCOR 350-401 Official Cert Guide*, 2nd edition, chapter 3
