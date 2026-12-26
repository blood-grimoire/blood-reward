# Blood Reward — the spell

**Status:** Cast

## Purpose

The spell reads one account's Balance Reward facts from the ledger — one `account_info` read — and reports the eligibility verdict those facts earn. The eligibility rule is sourced from the Xahau documentation's "Balance Adjustments" page and its ClaimReward transaction page: opting in is itself a ClaimReward transaction; a successful opt-in starts the account's average-balance statistics, which stand on the AccountRoot as RewardAccumulator, RewardLgrFirst, RewardLgrLast, and RewardTime (the field names stand in blood-xrpl's fields_xahau.blood, generated from the Xahau definitions). An AccountRoot carrying none of these fields has not opted in: nothing has accrued and nothing can be claimed. An AccountRoot carrying them is opted in and accruing.

## The law of this spell

Reward reports; it never claims. No code path in this spell builds, prepares, or submits a ClaimReward transaction: the claim build waits for a separate signing ruling that does not exist, and this spell does not grow one in the meantime. The boundary stands here, in the source header of main.blood, and in spell.yaml's prohibited list. The spell never signs and holds no keys.

## Stance

- **Stance:** Open — Local.
- **Declared capabilities:** the first-party `pkg/http` package declares Clock, Fs, Net, Process, Random, and Scheduler. This spell's own source adds an Fs read of the policy file, the Clock for the witness line,, and Stdio. The declared set is wide because the package's set is wide. The fact is reported, not hidden.
- **Stated plainly:** the spell reads only the files named in its arguments and queries only the node the policy admits. Those are disciplines of this spell's code. The capability grant itself is the wide one above, and no narrower grant is claimed.

## Protocol

Usage: `blood_reward <policy-file> <account> [node-url]`. The node defaults to `http://xahau-test.net:51234/`, the Xahau testnet node in a plain-HTTP form. The verdict set stands in the source header of `main.blood`, and the protocol block in README.md shows a real run.

- Exit 0 on a rendered verdict.
- Exit 1 on a Gate denial, a node error, or a transport failure.
- Exit 2 on a shape, policy, or usage error, before any wire contact.

## The rendering

- The facts render as found: balance in drops, opted_in from the presence of the reward fields, each reward field's value or the word `absent`, and ledgers_since_first computed from the response's ledger_index less RewardLgrFirst.
- The verdict is the one the facts earn: `not_opted_in`, or `opted_in_accruing`. A not-eligible verdict on real facts is a valid verdict and stands as found; the spell never manufactures an eligible one.
- The witness line names the node, the response's ledger_index, the retrieval time, and the validated flag.

## Limits

One request per run. The response limit is 1,048,576 bytes, the house ceiling, enforced at the wire by `pkg/http`. The request timeout is 20 seconds. Plain HTTP only: `pkg/tls` stays unaudited and unused.

## Failure modes

- A denied node earns no wire contact.
- A malformed account earns its shape error with no wire contact and no policy judgement.
- A node error renders in the node's own word.
- An undecodable reply earns `bad_response`. The spell never renders a partial result as if it were whole.

## Proof tier

The Blood binary's tier is the **fixture tier**: the court's Mock carries the recorded Pulse account capture from the live node, and the spell renders its verdict from it. The **live tier stands in the cross-check**: reward.py reads the court's four Xahau testnet accounts (Pulse, Ribcage, Transfusion, Bloodbank) from the live node over HTTPS and renders each — all four stand not_opted_in, as found. The spell itself speaks no https, so no live claim is made for the binary; the chapter states the split in the open.

## Communion battery

This spell speaks to COM-03 (destination policy), COM-06 (resource limits), COM-07 (response validation), and COM-11 (execution evidence). This chapter marks no COM gate passed. The battery stands 0/12 until a dedicated qualification run.
