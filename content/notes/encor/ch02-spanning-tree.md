---
title: "Spanning Tree Protocol (STP and RSTP)"
linkTitle: "Ch 2: STP and RSTP"
description: "How switches pick a root, which ports block, and why RSTP recovers so much faster than classic STP."
weight: 2
date: 2026-12-20T02:00:00-08:00
tags: [ccnp, encor, spanning-tree]
categories: [Networking, CCNP]
blogPost: true
---

*CCNP ENCOR 350-401, Official Cert Guide chapter 2*

## In short

- Layer 2 frames have no TTL, so a loop never ends by itself. STP **blocks** the extra links.
- The lowest **bridge ID** (priority + VLAN + MAC) becomes the root. Set it yourself, or an old switch may win.
- Classic STP takes **30 to 50 seconds** to recover. RSTP uses a handshake, so it's almost instant.

## Picking the root port

Lowest wins. Stop at the first difference.

1. Path cost to the root
2. Neighbour's priority
3. Neighbour's MAC
4. Neighbour's port priority
5. Neighbour's port number

| Link | Short cost | Long cost |
|---|---|---|
| 100 Mbps | 19 | 200,000 |
| 1 Gbps | 4 | 20,000 |
| 10 Gbps | 2 | 2,000 |
| 100 Gbps | 1 | 200 |

## Recovery time

| Failure | Classic STP |
|---|---|
| Root port down, blocked port on the same switch | 30 s |
| Root port down, blocked port on another switch | 50 s |
| Link stays up but BPDUs stop | 50 s |

RSTP notices missing BPDUs after 3 hellos, which is 6 seconds.

## RSTP states and roles

| State | Learns MACs | Forwards |
|---|---|---|
| Discarding | No | No |
| Learning | Yes | No |
| Forwarding | Yes | Yes |

**Root** port goes towards the root. **Designated** port goes away from it. **Alternate** is the spare path to the root, and **backup** is a spare link on the same segment.

## Commands

```cisco
spanning-tree mode rapid-pvst
show spanning-tree root
show spanning-tree vlan 10 detail
show spanning-tree interface gi1/0/1 detail
```

{{< callout type="warning" >}}
A PC port still waits about 30 seconds with RSTP, unless you turn on PortFast. See [chapter 3](/notes/encor/ch03-stp-tuning/).
{{< /callout >}}

Labs: [building the tree](https://github.com/baltejgiri/project-encor/tree/main/labs/day18), [failures](https://github.com/baltejgiri/project-encor/tree/main/labs/day19), [RSTP](https://github.com/baltejgiri/project-encor/tree/main/labs/day20)

Source: *ENCOR 350-401 Official Cert Guide*, 2nd edition, chapter 2
