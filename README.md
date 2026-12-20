# **SafariGemma — Medina**

**Connecting people beyond language and connectivity barriers.**

Offline, on-device multilingual communication.

An offline-first mobile application that enables two people speaking different languages to communicate naturally using text and voice.

![Offline-first](https://img.shields.io/badge/Offline--first-2ea043?style=flat-square)
![On-device AI](https://img.shields.io/badge/On--device_AI-2ea043?style=flat-square)
![Text & Voice](https://img.shields.io/badge/Text_%26_Voice-555555?style=flat-square)
![Multilingual](https://img.shields.io/badge/Multilingual-555555?style=flat-square)

Medina is the first application of [SafariGemma — Safari Njema](#about-safarigemma), an independent research and engineering initiative advancing multilingual and multimodal AI for African languages.

> *Different languages. No barriers. One conversation.*

## Why Medina?

Medina is named after, and inspired by, a person the founder met in Kigali, Rwanda.

While in Kigali, the founder struggled to communicate with motorcycle taxi (*moto*) drivers. Most spoke primarily Kinyarwanda and very little English, while the founder spoke English and Swahili. Simple things such as agreeing on a destination or a fare became difficult.

Then he met **Medina**, who stepped in to bridge the gap. She used Meta AI on WhatsApp to translate between English and Kinyarwanda so that the two of them could talk. It worked, but only while the internet did. When mobile data was unreliable, she had to keep switching airplane mode on and off to reconnect, and the conversation stalled each time.

That raised a simple question:

> **Why should two people standing next to each other need an internet connection to understand one another?**

Medina, the app, is our answer: translation, speech recognition and speech synthesis that run on the phone itself, so a conversation across languages never depends on a signal.

### The problem in short

| Challenge | What we saw in Kigali |
| --- | --- |
| Language barrier | Kinyarwanda-speaking moto drivers and an English/Swahili-speaking visitor had little common language |
| Connectivity dependence | Cloud translation (Meta AI on WhatsApp) stopped working whenever data dropped |
| Friction | Repeatedly toggling airplane mode just to keep a conversation going |
| Opportunity | On-device models that work anywhere, with no internet and no data cost |

## Planned capabilities

- Text translation between languages, on device
- Speech recognition (ASR) and speech synthesis (TTS), on device
- Bidirectional voice-to-voice conversation between two people
- Model and language-pack management, so additional languages can be added without redesigning the app
- Full functionality with no internet connection

## First MVP

**English ↔ Kinyarwanda**, delivered as a native Android starter application with local inference.

## Target languages

| Language | Code |
| --- | --- |
| Kiswahili | `swh` |
| Kinyarwanda | `kin` |
| isiZulu | `zul` |
| Dholuo | `luo` |
| Akan (Asante Twi, Akuapem Twi, Fante) | `aka` |

English (`eng`) serves as the bridging language.

## Project status

Medina is in its initial research, architecture and development phase. Capabilities and language coverage listed here are research objectives until they are implemented and independently evaluated, including by native speakers. SafariGemma is not officially affiliated with Google, DeepMind or any other organization.

## About SafariGemma

SafariGemma — Safari Njema is a research and engineering initiative combining multilingual NLP, speech recognition, speech synthesis, machine translation, language reasoning and efficient on-device inference. Its mission is to develop, evaluate and deploy culturally grounded, resource-efficient AI models and applications that understand and communicate naturally in African languages through text and speech.

## Branches

| Branch | Purpose |
| --- | --- |
| `main` | Stable releases |
| `dev` | Integration of reviewed work |
| `safarinjema-medina` | Medina offline-first mobile application |
| `safarinjema-amanda` | Amanda (scope to be defined) |
| `safarinjema-nsikele` | Nsikele (scope to be defined) |

## Our approach

Build openly. Evaluate rigorously. Respect linguistic diversity. Design for accessibility. Optimize for the devices people actually own.
