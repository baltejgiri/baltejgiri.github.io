---
title: "Wi-Fi Surveys"
linkTitle: "3: Surveys"
description: "Which survey to use before and after the APs go up, and how to collect data you can trust."
weight: 3
date: 2026-12-20T08:00:00-08:00
tags: [wifi, wireless, ecse, troubleshooting]
categories: [Networking, Wireless]
blogPost: true
---

*Ekahau ECSE Design, part 3*

## In short

- A design is a prediction. A survey shows what's really there.
- **Passive** surveys listen. They show signal, noise, channels and security.
- **Active** surveys join the network. They show throughput, delay and packet loss.

## Which survey when

| Survey | When | Question it answers |
|---|---|---|
| **Site visit** | Before | What are the walls like, and what's on the air? |
| **AP on a stick** | Before | Will this AP really cover this area? |
| **Post-deployment** | After | Does it meet the requirements? |
| **Health check** | Later | Has anything changed? |

## Good data

- Walk into every room you can, not just the hallway.
- Walk both sides of walls.
- Mark your position carefully, or the APs end up in the wrong place on the map.

## Reading the results

| You see | Look at |
|---|---|
| Good signal, slow Wi-Fi | How busy the channel is |
| Good signal, low SNR | What's raising the noise |
| Speed stuck near 100 Mbps | The switch port or cable |
| Devices stay on a far away AP | Power levels and roaming |

{{< callout type="warning" >}}
A Wi-Fi scan can't see microwaves or wireless cameras. You need a spectrum analyzer for those.
{{< /callout >}}

Source: my notes from the Ekahau ECSE Design course, December 2026
