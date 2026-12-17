from fingerprint import counts, findings, slack_message
base = open("data/baseline.log").read().splitlines()
cur = open("data/current.log").read().splitlines()
print(f"{len(base) + len(cur)} lines -> {len(counts(base) | counts(cur))} templates\n")
print(slack_message(findings(base, cur), "checkout-service"))
