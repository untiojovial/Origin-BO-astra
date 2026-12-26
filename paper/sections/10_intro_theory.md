# Introduction

An editor turns eight spaces into nine. The final text is the same whether the user pressed the space bar at the start of the run, in the middle or at the end. A tokenizer that sees only the text must choose one segmentation of the nine spaces, and that single choice has to serve every history that could have produced it. How much of the previous tokenization can it keep?

The question matters wherever token boundaries carry information that outlives one call to the tokenizer: maps from tokens to byte offsets, annotations attached to token spans, incremental indexes, and caches keyed by token positions. In these settings a token is useful only if it still denotes the same bytes after an edit. We call this property *origin stability* and measure its failure by the number $D$ of old bytes whose token does not survive in place [@vandeursen1993origin uses "origin" in the same sense for term rewriting].

Runs of a repeated symbol are the hard case. Leading indentation in source code is the everyday instance. Inside a run, every insertion point yields the same text, so a deterministic, stateless tokenizer cannot know which side of the run kept its position. Local anchoring methods treat periodic regions as an exception for the same reason [@kempa2019synchronizing; @cormode2007moves; @muthitacharoen2001lbfs], and for byte-pair encoding the deterministic consequence (an unbounded ripple when a self-pair is effective) was characterized recently [@nidhogg2026ripple]. This paper quantifies the cost and asks what can be done about it.

**Contributions.**

1. An elementary incompatibility lemma: for any two insertion points $i \le j$ in a run, $D(i) + D(j)$ is at least the number of grouped bytes between them (Section 3). It holds for every vocabulary and every deterministic stateless segmenter, and extends to runs inside text, to block insertions of $L$ bytes (only tokens longer than $L$ conflict) and to any law of the cursor.
2. A simultaneous frontier between compression and origin stability. At $c$ tokens per byte with tokens of at most $b$ bytes, the mean, worst case, quantiles and tails of $D/n$ are bounded below by explicit functions of $\alpha = (bc-1)/(b-1)$, and a two-anchored-ends policy attains all of them except at the single point $t = 0$, which we characterize (Section 4).
3. The price of information about the cursor. With $\log_2 M$ bits of side information per transition the frontier scales by $1/M$; after a reduction this is scalar quantization. We show that the gain survives a session of edits only if the system keeps a non-canonical state, and that with state and the cursor an $O(b)$ loss per edit is possible, against $\Theta(n)$ without them (Section 5).
4. A pre-registered external evaluation on code from 242 public projects, separated by family, with controls at equal token counts and at equal compute, and an incremental index that verifies offsets against full reconstruction (Section 6). Negative results are reported as such.

All statements are checked by code in the accompanying repository: three independent implementations of $D$, exhaustive enumeration for small $n$, and fixed-seed random tests.

# Model

Let $x = a^n$ consist of $n$ copies of one byte. The insertion points (gaps) are $k = 0, \dots, n$; inserting $a$ after $k$ bytes always yields $y = a^{n+1}$. A segmentation is a partition into half-open intervals of positive length. A deterministic stateless tokenizer fixes a segmentation $P$ of $x$ and a segmentation $Q$ of $y$; $Q$ cannot depend on $k$.

The insertion maps old byte $p$ to $\mu_k(p) = p$ if $p < k$ and to $p + 1$ otherwise. An old token $I \in P$ *survives* when $\mu_k(I) \in Q$, and

$$D(k) = \sum_{I \in P} |I| \cdot [\mu_k(I) \notin Q].$$

Two facts are immediate. (O1) If the gap lies strictly inside $I$, the image is not an interval and $I$ is lost. (O2) A token entirely before the gap must reappear unshifted, one entirely after it shifted by one; a token that merely touches the gap is on one side.

$D$ is not the edit distance between ID sequences. With $P = (4,4)$ and $Q = (4,1,4)$ the ID sequences differ by one insertion for every history, while $D$ is $0$ at the central gap and $4$ everywhere else. Stability of ID sequences under prefix changes [@lester2024compressed; @nidhogg2026ripple] is therefore a different quantity. $D$ also says nothing by itself about model quality, latency or cache reuse.

We write $s$ for the number of single-byte tokens of $P$, $m = n - s$ for the number of *grouped* bytes, and $u(k)$ for the number of grouped bytes before gap $k$. Unless stated otherwise the gap $K$ is uniform on $\{0, \dots, n\}$.

# Two incompatible histories

**Lemma 1.** For all gaps $i \le j$, $D(i) + D(j) \ge u(j) - u(i)$.

*Proof.* Let $p$ be a grouped byte with $i \le p < j$, in the token $I = [a, b)$ with $b - a \ge 2$. If either gap lies strictly inside $I$, $I$ is lost there (O1). Otherwise $a \ge i$ and $b \le j$, so surviving at $i$ requires $[a+1, b+1) \in Q$ and surviving at $j$ requires $[a, b) \in Q$. The two intervals overlap because $b - a \ge 2$, and a partition cannot contain both. So $p$ is counted in $D(i)$ or in $D(j)$. $\square$

Single-byte tokens are exempt: $[p, p+1)$ and $[p+1, p+2)$ do not overlap. This is the room a policy has.

**Corollary 2.** For every integer $r \ge 0$, $\#\{k : D(k) \le r\} \le \min(n+1,\; s + 2r + 1)$. Consequently, for uniform $K$,
$$\Pr[D > r] \ge \frac{\max(0, m - 2r)}{n+1}, \qquad \mathbb{E}[D] \ge \frac{\lfloor (m+1)^2/4 \rfloor}{n+1}, \qquad \max_k D(k) \ge \lceil m/2 \rceil.$$

*Proof.* By Lemma 1, gaps with $D \le r$ have $u$ values in an interval of length $2r$, hence at most $2r + 1$ values; the gaps sharing one value are separated only by single-byte tokens, which add at most $s$ gaps in total. The mean is the sum of the tail bounds over $r \ge 0$. $\square$

For $n \le 8$ the exhaustive minimum of $\sum_k D(k)$ over all pairs $(P, Q)$ exceeds $(n+1)$ times the mean bound by at most 5 bytes, so the bound is tight up to $O(1/n)$ there.

**Extensions.** (i) *Runs inside text.* For $x = L\,a^n R$ only the $n+1$ gaps of the run produce the same edited text; counting only run bytes, Lemma 1 holds verbatim, with $u$ counting run bytes whose token has length at least two even if the token leaves the run. (ii) *Block insertions.* Inserting $L$ identical bytes, $D(i) + D(j)$ is at least the number of bytes between $i$ and $j$ in tokens longer than $L$, because $I$ and $I + L$ overlap exactly when $|I| > L$. A soft tab inserts four spaces at a multiple of four, so a segmentation of the indentation into aligned tokens of at most four spaces loses nothing under it. (iii) *Any cursor law.* With $F(p) = \Pr[K \le p]$,
$$\mathbb{E}[D] \ge \sum_{p \text{ grouped}} \min\{F(p),\, 1 - F(p)\},$$
since a grouped byte whose token is kept unshifted is lost whenever $K \le p$, and one kept shifted is lost whenever $K > p$. Dropping the $s$ largest weights gives a bound that depends only on $s$; for uniform $K$ it coincides exactly with Corollary 2 (checked for all $n < 90$). The weights are largest where the cursor is least predictable, which is where single-byte tokens belong; when the cursor always writes at the end of the run, all weights vanish and a left-greedy segmentation loses nothing.

# The compression budget and a policy that meets it

Compression enters through the single-byte tokens. If all tokens have at most $b$ bytes and a segmentation of $n$ bytes uses $T$ tokens, of which $s$ are single bytes, then $n \le s + b(T - s)$.

**Theorem 3.** Let $\limsup_n T_n / n \le c$ with $1/b \le c \le 1$, and let $\alpha = (bc - 1)/(b - 1)$. Then $\limsup s_n/n \le \alpha$ and, for uniform $K$,

| normalized risk | lower bound on the liminf | $b = 8$, $c = 1/8$ |
|---|---|---|
| $\mathbb{E}[D]/n$ | $(1-\alpha)^2/4$ | 0.25 |
| $\max_k D/n$ | $(1-\alpha)/2$ | 0.50 |
| quantile $Q(q)/n$ | $\max(0, q - \alpha)/2$ | 0.475 ($q = 0.95$) |
| $\Pr[D/n > t]$, $t \ge 0$ | $\max(0, 1 - \alpha - 2t)$ | 0.60 ($t = 0.2$) |

*Proof.* $s \le (bT - n)/(b - 1)$; insert $m/n \ge 1 - s/n$ into Corollary 2. $\square$

To attain the frontier it suffices to have tokens $a$ and $a^b$. Let $h_n = b \lfloor (1-\alpha) n / (2b) \rfloor$ and segment $a^n$ into $b$-blocks on $[0, h_n)$ and on $[n - h_n, n)$ with single bytes between them.

**Theorem 4.** $h_{n+1} - h_n \in \{0, b\}$ and $T_n/n \to c$. If $h_{n+1} = h_n = h$, then $D(k) = b\lceil (h-k)/b \rceil$ for $k \le h$, $D(k) = 0$ on the literal centre, and symmetrically on the right; when $h$ jumps, $D$ grows by at most $2b$. In all cases $|D(k) - d_n(k)| < 4b$, where $d_n(k) = \max\{0, (1-\alpha)n/2 - k, k - (1+\alpha)n/2\}$.

*Proof.* Blocks before the gap keep their anchors; blocks after it would need shifted images, which $Q$ does not contain on the edited side; single bytes reappear shifted inside the new centre; the opposite blocks reappear shifted. A jump of $h$ leaves at most $2b$ old single bytes without an image. Rounding to blocks and $h_n$ versus $(1-\alpha)n/2$ each cost less than $b$. $\square$

The limiting profile (Figure 1) has mean $(1-\alpha)^2/4$, maximum $(1-\alpha)/2$ and no atom at positive levels, so the construction attains every bound of Theorem 3 for $t > 0$ and $q > \alpha$. Figure 2 shows the mean bound against the compression rate together with the construction at $n = 4096$.

![Loss profile of the two-anchored-ends policy ($b = 8$, $n = 512$; thin, measured) against the limit $d(t)$ (thick).](figures/fig_profiles.png){width=80%}

**Proposition 5 (the point $t = 0$).** If $D_n(k) = 0$ for some $k$, every old token survives and the inserted byte is a token of its own, so $T_{n+1} = T_n + 1$. Hence if $\limsup T_n/n < 1$, then $\Pr[D_n > 0] = 1$ for infinitely many $n$, for every deterministic family. The construction attains $\liminf \Pr[D_n > 0] = 1 - \alpha$ along the lengths where $h$ does not jump; the limsup is 1. The mass $\alpha$ of the limit profile at zero therefore does not mean that a fraction $\alpha$ of edits are free at every length.

![Mean-loss frontier against tokens per byte for $b = 8$ with $M = 1, 2, 4$ options (Section 5), and the two-anchored-ends policy at $n = 4096$ for eight values of $\alpha$.](figures/fig_frontier.png){width=80%}

# The price of one bit

Suppose a selector that knows the gap may choose among $M$ fixed segmentations $Q_1, \dots, Q_M$ of $y$, and let $D^*(k) = \min_j D_j(k)$.

**Theorem 6.** $\#\{k : D^*(k) \le r\} \le \min(n+1, s + M(2r+1))$. In the regime of Theorem 3 the mean, worst case, quantiles and tails scale to $(1-\alpha)^2/(4M)$, $(1-\alpha)/(2M)$, $\max(0, q-\alpha)/(2M)$ and $\max(0, 1-\alpha-2Mt)$, and these are attained.

*Proof.* Each $Q_j$ covers at most $2r+1$ values of $u$ (Corollary 2); the union covers at most $M(2r+1)$, and single bytes add at most $s$ gaps once. For attainment, use $b$-blocks with the single bytes in one run and let option $j$ insert a single-byte token at $u = (2j+1)m/(2M)$. The run of single bytes shares one value of $u$ and must sit at a quantization centre. $\square$

After the reduction to the coordinate $u$, the problem is $M$-level scalar quantization of a uniform variable under absolute error, whose optimum $1/(4M)$ is classical [@gersho1992vq]; the contribution is the reduction. One bit halves the bound, and a reader that must rebuild the IDs from text needs $\lceil \log_2 M \rceil$ bits per transition [compare advice models, @emek2011advice]. Our first construction for $s > 0$ left the single-byte run at $u = m/2$, a cell boundary for even $M$; it missed the bound by a factor of 1.7 and the tests caught it.

**One transition is not a session.** The bound above fixes the old segmentation. In a session, the old segmentation of the next edit is whatever this edit produced.

**Proposition 7.** Let $P_n, P_{n+1}$ be canonical, $Q$ any segmentation of $y$, and $R(Q, P_{n+1})$ the bytes of $Q$-tokens that are not tokens of $P_{n+1}$. Then $D_{P_n \to Q}(k) + R(Q, P_{n+1}) \ge D_{P_n \to P_{n+1}}(k)$ for every $k$.

So side information helps only if the system keeps the non-canonical segmentation; it then becomes stateful, and a reader needs the index of every edit to rebuild the IDs. With state and full knowledge of the cursor the picture changes completely.

**Proposition 8.** If the system keeps any segmentation $P$ of $a^n$ with $T$ tokens and chooses $Q$ knowing $k$, then $\mathbb{E}[D] \ge \sum_{I \in P} |I|(|I|-1)/(n+1) \ge (n^2/T - n)/(n+1)$, with equality for the rule that splits the crossed token around a new single byte. A B-tree-like rule that keeps token lengths in $[\lceil b/2 \rceil, b]$ loses at most one token per edit.

The interior bound is $O(1/c)$ per edit, independent of $n$. In simulated sessions in which a run doubles from $n_0 \in \{64, 256, 1024\}$ bytes under uniform insertions (Figure 3), the B-tree rule loses 6.0 bytes per edit at 0.175 tokens per byte, while the best canonical policy loses about $0.25\,n$. This is the price of forgetting the cursor: $\Theta(n)$ without it, $\Theta(n/M)$ with $\log_2 M$ bits for one transition, and $O(b)$ with the cursor and a kept state.

![Mean loss per edit in sessions where a run doubles in length (8 seeds, $b = 8$). Canonical policies pay a constant fraction of the run; the stateful B-tree rule pays a constant.](figures/fig_sessions.png){width=80%}

# Finite programs

For a finite set of widths the pilot chose one segmentation per width from a menu (left-greedy prefix and mirrored suffix at every cut, for caps 1 to 16) by a layered dynamic program,
$$F_{n+1}(y) = \min_x\, F_n(x) + w_n\big(\mathbb{E}[D(x \to y)] + \lambda |x|\big).$$
Because the objective is a sum over adjacent widths, the recursion is exact within the menu. It is not optimal among all tokenizers. A per-transition *oracle* is also exact: for a fixed old segmentation and any law of $K$, the expected number of preserved bytes is additive over the tokens of $Q$, since a new token $[i, j)$ can be the unshifted image of $[i, j)$ (valid when $K \ge j$) or the shifted image of $[i-1, j-1)$ (valid when $K \le i - 1$), never both if it has two or more bytes. The oracle is a relaxation: the best $Q$ for one transition need not be the $P$ of the next. Both programs were re-implemented independently and checked against exhaustive enumeration.
