---
title: "TON wallet security: 7 rules to avoid phishing and losing GRAM"
lead: "A practical checklist for spotting fake websites, checking signing requests and protecting access to your wallet."
date: 2027-01-02T06:18:00Z
category: guides
cover_emoji: "🔐"
cover_image: "/images/blog/ton-wallet-security-phishing.webp"
read_time: 5
meta_description: "A practical checklist for spotting fake websites, checking signing requests and protecting access to your wallet."
published: true
---

A self-custodial crypto wallet lets you control your coins directly. But a deceptive link or a careless signature can lead to financial loss. These seven habits apply when using any application on TON.

## 1. Keep your recovery phrase offline

A recovery phrase can restore the keys to a self-custodial wallet. It may contain 12 or 24 words, depending on the wallet type. Never send it through Telegram, enter it on a website that claims to verify your wallet, or keep a screenshot of it. Write it down and keep it somewhere secure. Your public wallet address can be shared to receive transfers; your recovery phrase cannot.

## 2. Check the website address, not just its appearance

Phishing pages can imitate familiar logos, colors and interfaces. A single changed letter in a domain can go unnoticed. Open services from a verified bookmark rather than a random ad, a stranger's message or an unfamiliar QR code.

## 3. Distinguish connecting from signing

TON Connect lets an application request a wallet connection without obtaining its private keys. A connected application may separately ask you to sign data or approve a transaction. Inspect each request. Decline anything you did not intend to authorize.

## 4. Verify the recipient, amount and fee

Before approving a transfer, check the network, the full recipient address, the asset, the amount and the purpose of the request. Do not rely only on the first and last characters of an address. The network fee and the amount sent are distinct; the displayed estimate may differ from the final cost.

## 5. Be wary of unexpected tokens and bonuses

An unexpected token or NFT in your wallet history does not mean you are entitled to a reward. Avoid links in its description and do not sign requests to activate or claim a prize. Guaranteed profit claims and demands to pay first to receive a payout are serious warning signs.

## 6. Check activity in a blockchain explorer

Wallet history is convenient, but inspecting the transaction status, addresses and asset movements in a TON explorer is useful as well. A successful transaction establishes that an operation executed, not that the recipient is reliable. See our [guide to checking smart contracts and GRAM fees](/en/blog/ton-contract-check-gram-fees.html).

## 7. Know what to do if you suspect a compromise

Reject unfamiliar requests and disconnect suspicious applications. If someone else obtains your recovery phrase, disconnecting applications does not remove the risk. Create a new wallet with a new phrase on a trusted device and, if safe to do so, move any remaining assets. Do not trust anyone who claims they can reverse a confirmed transfer for a fee.

## A quick checklist before signing

- I opened a verified website myself.
- I understand exactly what I am approving.
- I checked the recipient address, amount and network.
- Nobody is rushing me or promising guaranteed returns.
- I can decline if something feels wrong.

Wallet security does not eliminate a project's financial risks. Payouts in matrix projects, including TonForce, depend on payments from participants, and the entire amount contributed may be lost. Even open source code does not guarantee recovery of funds.

## Sources

- [How TON wallets work](https://docs.ton.org/contracts/standard/wallets/how-it-works)
- [TON wallet mnemonics](https://docs.ton.org/contracts/standard/wallets/mnemonics)
- [TON Connect security concepts](https://docs.ton.org/applications/ton-connect/core-concepts)
- [TON blockchain explorers](https://docs.ton.org/onboarding/explorers)
