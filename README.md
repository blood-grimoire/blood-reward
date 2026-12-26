<p align="center"><img src="assets/logo.png" alt="Blood Reward" width="280"></p>

# Blood Reward

**Status:** ✅ CAST — built and verified 2026-12-25
**Stance:** Open — Local. **Capabilities:** the first-party `pkg/http` package's declared set (`Clock`, `Fs`, `Net`, `Process`, `Random`, `Scheduler`) plus this spell's own `Fs` reads and `Stdio`, the `Clock`, and `Stdio`.
**Writing:** the Ledger writing (Batch D). This chapter speaks to COM-03, COM-06, COM-07, and COM-11. No COM gate is marked passed by this chapter; the battery stands 0/12.

Evaluate Balance Reward eligibility from ledger facts. **The spell reports; it never claims.** One `account_info` read; the AccountRoot reward fields (RewardAccumulator, RewardLgrFirst, RewardLgrLast, RewardTime — the Balance Adjustments statistics in the Xahau documentation) reported as found, with the verdict the facts earn. No code path builds, prepares, or submits a ClaimReward transaction: the claim build waits for a separate signing ruling that does not exist. **The spell never signs. The spell never submits.**

## Protocol

```
$ blood_reward fixtures/policy-lab.txt rJDxdW4oex8KsgPbb3bBSd9XwYWGrCCAJR http://127.0.0.1:8922/
REWARD account=rJDxdW4oex8KsgPbb3bBSd9XwYWGrCCAJR balance_drops=1001100000 opted_in=false reward_accumulator=absent reward_lgr_first=absent reward_lgr_last=absent reward_time=absent ledgers_since_first=absent verdict=not_opted_in
WITNESS node=http://127.0.0.1:8922/ ledger_index=15247645 retrieved_unix=1798261799 validated=true
```

The full verdict set and the failure modes stand in [SPELL.md](SPELL.md) and in the source header of `main.blood`.

## Proof tier

The Blood binary's tier is the **fixture tier**: the Mock carries the recorded Pulse account capture. The **live tier stands in the cross-check**: reward.py reads the court's four Xahau testnet accounts from the live node over HTTPS — all four stand not_opted_in, as found; a not-eligible verdict on real facts is valid evidence and stands unmanufactured. The spell speaks no https (pkg/tls is unaudited), and the chapter claims no live run for the binary.

## Caller

`reward.py` is the independent cross-check. It ports the spell's work to Python and runs the Blood binary against the lab double, against denying and proxy routes, and reads the live Xahau testnet itself where the chapter claims a live tier.

- `python3 reward.py check` — every line must read AGREE

## Receipts (2026-12-25)

- `blood check` ok · `blood lint` 0 findings · `blood test` **3 of 3**
- Binary: `blood_reward`, 1,832,448 bytes, native ELF
- Lab run: Blood Mock served the recorded Pulse account capture (taken from the live node 2026-12-25) and the spell rendered its facts and verdict whole
- L2 battery: **1 shape refusal** (malformed account) — **zero reached the Mock**, counted by the tallying proxy; the positive control through the same proxy passed
- Live reads (cross-check, HTTPS): Pulse, Ribcage, Transfusion, and Bloodbank each read from the live node and rendered — all four verdict=not_opted_in, as found
- Cross-check: `reward.py check` — **AGREE** on all 8 cases

## The law

Blood is an early pre-alpha language. Nothing in this org touches keys, payments, or production systems. Every spell declares its reach in its own source, and the compiler enforces the declaration. A manifest describes intent. Only the compiler, the execution environment, and independent tests enforce it.

*Agents bound by Blood.*
