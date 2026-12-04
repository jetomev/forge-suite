# Pool & wallet

Settings ▸ **Pool & wallet**.

## Pool

A solo pool hands your computer the work to try and, if your computer finds a block, pays the reward to your wallet minus its fee. Solo means you aren't sharing: the whole block is yours, or nothing is.

The list holds the pools whose own page says they are solo mining:

- **solo.ckpool.org** (worldwide), **eusolo.ckpool.org** (Europe), **ausolo.ckpool.org** (Australia): the same pool from three places; 2% fee if you find a block; no sign-up.

**Other…** takes any pool's address, as `name:port` (for example `solo.ckpool.org:3333`). bitlaForge adds `stratum+tcp://` in front when it's missing; without it the miner would treat the pool as a website and never connect.

## Saved setups

If you mine to more than one pool, or with two wallets, keep each as a **setup** and switch with one key. Press **U** anywhere: the list shows your setups (the one matching your saved settings says *in use*) and **Keep the saved settings as a setup…**, which asks for a name (Home, Laptop…) and keeps the pool, wallet, worker name, cores and priority you have saved now. A name already used is replaced.

Picking a setup puts its values in the form and opens the usual review, old → new: nothing is written until you press **Save**, and a backup is made first, like any save. If you have changes not saved yet, save or discard them first, so they don't mix with the setup. Setups live in your settings file, under `[setups.Name]`.

## Wallet

Your Bitcoin address: where a block's reward is paid. Every kind works: addresses starting with **bc1q** (SegWit), **bc1p** (Taproot), **1** or **3**.

The address is **checked here, on your computer**, as you type. A Bitcoin address carries its own check digits, so a mistyped or missing character is caught before it is ever used. Nothing is sent anywhere to check it. A wallet that doesn't pass can't be saved.

The Log never shows your wallet; it writes **WALLET** in its place.

## Worker name

A name for this computer, shown on the pool's page next to your wallet, so two computers mining to the same wallet can be told apart. Small letters, digits, `-` and `_`; anything else is left out.

## Checking the pool on save

Off by default, in Settings ▸ **Safety** ▸ **Check the pool on save**. When you turn it on, and each time you save a different pool after that, bitlaForge opens **one connection** to the pool, waits up to 5 seconds, and closes it: **nothing is sent**, not your wallet or anything else. The review then says whether the pool answered. If it didn't, you can still save: the review says why (not found, didn't answer, or nothing listening on that port), and mining keeps trying it every 30 seconds.
