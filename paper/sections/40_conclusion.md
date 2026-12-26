# Conclusion

Forgetting the cursor has a price that grows with the length of the run: any deterministic stateless segmentation of $n$ repeated bytes loses on average at least about $(1-\alpha)^2 n/4$ bytes per insertion, where $\alpha$ is the share of single-byte tokens that the compression budget allows, and a policy with two anchored ends and a literal centre meets this bound. A few bits about the cursor divide the price for one edit but do not survive a session unless the system keeps state, and with state the price drops to $O(b)$. In real code, the simplest policy that follows from the theory, isolating the indentation and centring its tokens, cut the loss by a quarter relative to a left-greedy layout with the same tokens and halved it relative to whole-line BPE, at a cost of 5% more tokens; a dynamic program added 3%, inside the margin we had fixed in advance; and the Bayesian search was beaten by a one-bit sweep. Where the cursor is known, it should be used.

# Disclosure

The analysis code, experiments and this draft were prepared with an AI coding assistant (Claude Code) working in the author's repository; every number is produced by scripts in that repository, and the statements labelled as theorems have complete proofs there. Authorship, venue and licence decisions remain with the author.
