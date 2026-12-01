# Stage 7/8 Example Traces

Generated after the Stage 7/8 redesign on 2026-06-30.

## 7.1 Strategic Substitution

```text
Solve $(x − 9)² − 11(x − 9) = 0$.
<|S|>
<|1|> $u = x − 9$
<|2|> $u² − 11u = 0$
<|3|> $(u)(u − 11) = 0$
<|4|> $u = 0, 11$
<|5|> $x − 9 = 0, 11$
<|6|> $x = 9, 20$
<|/S|>
<|A|>
x = 9, 20
<|/A|>
```

## 7.2 Hidden Factorization

```text
Solve $(x + 100)(x − 99) = 9(x + 100)$.
<|S|>
<|1|> $(x + 100)(x − 99) − 9(x + 100) = 0$
<|2|> $(x + 100)(x − 99 − 9) = 0$
<|3|> $(x + 100)(x − 108) = 0$
<|4|> $x = −100, 108$
<|/S|>
<|A|>
x = −100, 108
<|/A|>
```

## 7.3 Symmetric Expressions

```text
If $x + y = 19$ and $xy = 60$, compute $x² + y²$.
<|S|>
<|1|> $s = x + y = 19, p = xy = 60$
<|2|> $x² + y² = s² − 2p$
<|3|> $x² + y² = (19)² − 2(60) = 241$
<|/S|>
<|A|>
241
<|/A|>
```

## 7.4 Vieta Root Transformations

```text
Let $α,β$ be roots of $x² − 169 = 0$. Find the monic equation with roots $1/(α − 6)$ and $1/(β − 6)$.
<|S|>
<|1|> $s = α + β = 0, p = αβ = −169$
<|2|> $d = (α − 6)(β − 6) = p − 6s + 36$
<|3|> $d = −133$
<|4|> $s' = 1/(α − 6) + 1/(β − 6) = (s − 12)/d = 12/133$
<|5|> $p' = 1/d = −1/133$
<|6|> $z² − 12/133z − 1/133 = 0$
<|/S|>
<|A|>
z² − 12/133z − 1/133 = 0
<|/A|>
```

## 7.5 Bounding Inequalities

```text
Find the minimum of $x² + 2x + 1$.
<|S|>
<|1|> $x² + 2x + 1 = (x + 1)² + 0$
<|2|> $(x + 1)² ≥ 0$
<|3|> $x² + 2x + 1 ≥ 0$
<|4|> $x = −1 → 0$
<|/S|>
<|A|>
min = 0 at x = −1
<|/A|>
```

## 7.6 Parameter Case Splits

```text
Solve for $x$ by parameter $m$: $(m + 10)x = 100(m + 10)$.
<|S|>
<|1|> $m + 10 = 0 → m = −10$
<|2|> $m ≠ −10 → x = 100$
<|3|> $m = −10 → 0 = 0 → x ∈ ℝ$
<|4|> $m ≠ −10: x = 100; m = −10: x ∈ ℝ$
<|/S|>
<|A|>
m ≠ −10: x = 100; m = −10: x ∈ ℝ
<|/A|>
```

## 7.7 Functional Equations

```text
For $n∈ℤ_{≥0}$, $f(0)=0$, $f(x+y)=f(x)+f(y)+100xy$, and $f(1)=1,000$, compute $f(1,000)$.
<|S|>
<|1|> $f(n+1) = f(n) + f(1) + 100n$
<|2|> $f(n+1) − f(n) = 1,000 + 100n$
<|3|> $f(1,000) = 1,000(1,000) + 100(0 + 1 + ⋯ + 999)$
<|4|> $0 + 1 + ⋯ + 999 = 1,000(999)/2 = 499,500$
<|5|> $f(1,000) = 50,950,000$
<|/S|>
<|A|>
50,950,000
<|/A|>
```

## 8.1 Residue Class Cases

```text
Find the possible residues of $n^2 \pmod{8}$.
<|S|>
<|1|> $n \equiv 0,1,\ldots,7 \pmod{8}$
<|2|> $0^2\equiv0, 1^2\equiv1, 2^2\equiv4, 3^2\equiv1, 4^2\equiv0, 5^2\equiv1, 6^2\equiv4, 7^2\equiv1 \pmod{8}$
<|3|> $n^2 \pmod{8} \in \{0, 1, 4\}$
<|4|> $\text{possible residues}=\{0, 1, 4\}$
<|/S|>
<|A|>
\{0, 1, 4\}
<|/A|>
```

## 8.2 Modular Contradiction

```text
Show that $x^2+y^2=255$ has no integer solutions.
<|S|>
<|1|> $x^2,y^2 \equiv 0 \text{ or } 1 \pmod{4}$
<|2|> $x^2+y^2 \equiv 0,1,\text{ or }2 \pmod{4}$
<|3|> $255 \equiv 3 \pmod{4}$
<|4|> $3 \notin \{0,1,2\}$
<|/S|>
<|A|>
no integer solutions
<|/A|>
```

## 8.3 GCD Euclidean Structure

```text
If $n \equiv 1 \pmod{4}$, find $\gcd(n+48, n+52)$.
<|S|>
<|1|> $g=\gcd(n+48,n+52)$
<|2|> $g\mid (n+52)-(n+48)=4$
<|3|> $n+48 \equiv 49 \pmod{4}$
<|4|> $g=\gcd(49,4)=1$
<|/S|>
<|A|>
1
<|/A|>
```

## 8.4 Prime Valuations

```text
Decide whether $5^25$ divides $75^1\cdot171,875^4$.
<|S|>
<|1|> $v_5(75)=2,\ v_5(171,875)=6$
<|2|> $v_5(A^rB^s)=r v_5(A)+s v_5(B)$
<|3|> $v_5= 1(2)+4(6)=26$
<|4|> $26 \ge 25$
<|5|> $5^25\mid N:\ yes$
<|/S|>
<|A|>
yes
<|/A|>
```

## 8.5 Divisibility Constraints

```text
Find $n \pmod{24}$ if $24\mid 10(n-23)$.
<|S|>
<|1|> $g=\gcd(10,24)=2$
<|2|> $24\mid 10(n-23) \Rightarrow 12\mid n-23$
<|3|> $n\equiv 23 \pmod{12}$
<|4|> $n \pmod{24}\in \{11, 23\}$
<|/S|>
<|A|>
\{11, 23\}
<|/A|>
```

## 8.6 Diophantine Families

```text
Solve in integers: $6x+999y=30$.
<|S|>
<|1|> $\gcd(6,999)=3,\ 3\mid 30$
<|2|> $6(-166)+999(1)=3$
<|3|> $(x_0,y_0)=10(-166,1)=(-1,660,10)$
<|4|> $x=-1,660+333t,\ y=10-2t$
<|5|> $t\in\mathbb{Z}$
<|/S|>
<|A|>
x = -1,660 + 333t, y = 10 - 2t
<|/A|>
```

## 8.7 Pythagorean Parametrization

```text
For primitive triple $(51,140,149)$, recover $(m,n)$.
<|S|>
<|1|> $c+a_o=2m^2,\ c-a_o=2n^2$
<|2|> $149+51=200=2(10)^2$
<|3|> $149-51=98=2(7)^2$
<|4|> $(m,n)=(10,7)$
<|/S|>
<|A|>
m = 10, n = 7
<|/A|>
```
