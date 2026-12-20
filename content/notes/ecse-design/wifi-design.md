---
title: "Designing Wi-Fi for the People Using It"
linkTitle: "2: Wi-Fi design"
description: "Turn what people need into signal, capacity and channel numbers before placing a single AP."
weight: 2
date: 2026-12-20T07:00:00-08:00
tags: [wifi, wireless, ecse, design]
categories: [Networking, Wireless]
blogPost: true
---

*Ekahau ECSE Design, part 2*

## In short

- Start with what people need to do. The RF numbers come after that.
- Design for the **weakest device that matters**.
- Check **coverage and capacity** separately.

## Ask first

- What is the Wi-Fi for, and which areas count?
- How many people and devices, and how old are they?
- What are the walls made of, and where can APs go?
- If one AP fails, does it still have to work?

## Common targets for voice and video

| What | Target |
|---|---|
| Signal from the best AP | -67 dBm or stronger |
| Signal from the second AP | -67 dBm or stronger |
| SNR | 25 dB or more |
| APs overlapping on the same channel | As few as possible |

These are starting points. Check what your own devices and vendor ask for.

## Different places

| Place | What's different |
|---|---|
| **Office** | Signal and roaming matter most |
| **Warehouse** | Tall racks block the signal, so directional antennas help |
| **Lecture hall** | Capacity first. More APs, low power, narrow channels. |
| **Several floors** | Signal goes through floors too |

{{< callout type="warning" >}}
Check the floor plan scale against the longest distance you can measure. If it's wrong, everything after it is wrong.
{{< /callout >}}

Source: my notes from the Ekahau ECSE Design course, December 2026
