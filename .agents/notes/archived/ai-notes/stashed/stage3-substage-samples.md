# Stage 3 Substage Samples
## Generated: 2026-02-02

Current generator output for review.

**Symbol Usage:** Scratchpads use UTF-8 symbols (x, /, -), not LaTeX commands.
Fractions use inline notation `a/b` for simplicity.

## Summary Table

### Phase 1: Foundation (3.1-3.4)
| ID | Name | Description | Denominator Range |
|----|------|-------------|-------------------|
| 3.1 | Same Denom Add/Sub | Addition and subtraction with same denominators | 2-10 |
| 3.2 | Different Denom Add/Sub | Addition and subtraction with different denominators (find LCD) | 2-10 |
| 3.3 | Fraction Multiplication | Multiply fractions, simplify result | 2-10 |
| 3.4 | Fraction Division | Flip and multiply, simplify result | 2-10 |

### Phase 2: Mixed Numbers (3.5-3.6)
| ID | Name | Description | Denominator Range |
|----|------|-------------|-------------------|
| 3.5 | Mixed Number Add/Sub | Convert to improper, operate, convert back | 2-10 |
| 3.6 | Mixed Number Mul/Div | Convert to improper, operate, convert back | 2-10 |

### Phase 3: Scaled Denominators (3.7-3.10)
| ID | Name | Description | Denominator Range |
|----|------|-------------|-------------------|
| 3.7 | 2-Digit Denom Add/Sub | Addition/subtraction with 2-digit denominators | 10-99 |
| 3.8 | 2-Digit Denom Mul/Div | Multiplication/division with 2-digit denominators | 10-99 |
| 3.9 | 3-Digit Denom Add/Sub | Addition/subtraction with 3-digit denominators | 100-999 |
| 3.10 | 3-Digit Denom Mul/Div | Multiplication/division with 3-digit denominators | 100-999 |

### Phase 4: Comparison/Multi-Step/Convert (3.11-3.13)
| ID | Name | Description | Denominator Range |
|----|------|-------------|-------------------|
| 3.11 | Fraction Comparison | Compare fractions using cross-multiplication | 2-99 |
| 3.12 | Multi-Step Fractions | PEMDAS with multiple fraction operations | 2-50 |
| 3.13 | Fraction to Decimal | Convert fractions to decimal (bar notation for repeating) | 2-100 |

### Phase 5: Negatives (3.14.1-3.14.4)
| ID | Name | Description | Denominator Range |
|----|------|-------------|-------------------|
| 3.14.1 | Negative Frac Add/Sub | Addition/subtraction with negative fractions | 2-20 |
| 3.14.2 | Negative Frac Mul/Div | Multiplication/division with sign rules | 2-20 |
| 3.14.3 | Negative Frac Mixed | All operations with negative fractions | 2-50 |
| 3.14.4 | Negative Frac Compare | Comparison with negative fractions | 2-50 |

**Total: 17 substages**

---

## 3.1: Same Denom Add/Sub
**Description:** Addition and subtraction with same denominators. Proper fractions only (numerator < denominator).
**Registry:** `fraction_same_denom_add_sub`

### Sample (difficulty=0.3)
**Question:** What is $\frac{2}{3} + \frac{1}{3}$?

**Scratch Pad:**
```
<|S|>
<|1|> 2/3 + 1/3
<|2|> = (2 + 1)/3
<|3|> = 3/3
<|4|> gcd(3, 3) = 3
<|5|> = 1
<|/S|>
<|A|>
1
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $1/5 + \frac{4}{5}$?

**Scratch Pad:**
```
<|S|>
<|1|> 1/5 + 4/5
<|2|> = (1 + 4)/5
<|3|> = 5/5
<|4|> gcd(5, 5) = 5
<|5|> = 1
<|/S|>
<|A|>
1
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $\frac{7}{9} - \frac{7}{9}$?

**Scratch Pad:**
```
<|S|>
<|1|> 7/9 - 7/9
<|2|> = (7 - 7)/9
<|3|> = 0/9
<|/S|>
<|A|>
0
<|/A|>
```

---

## 3.2: Different Denom Add/Sub
**Description:** Addition and subtraction with different denominators. Find LCD, convert, operate.
**Registry:** `fraction_diff_denom_add_sub`

### Sample (difficulty=0.3)
**Question:** What is $\frac{1}{2} + \frac{1}{4}$?

**Scratch Pad:**
```
<|S|>
<|1|> 1/2 + 1/4
<|2|> lcm(2, 4) = 4
<|3|> 1/2 = (1 x 2)/(2 x 2) = 2/4
<|4|> 1/4 = (1 x 1)/(4 x 1) = 1/4
<|5|> = 2/4 + 1/4
<|6|> = (2 + 1)/4
<|7|> = 3/4
<|/S|>
<|A|>
3/4
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $\frac{2}{4} + \frac{1}{2}$?

**Scratch Pad:**
```
<|S|>
<|1|> 2/4 + 1/2
<|2|> lcm(4, 2) = 4
<|3|> 2/4 = (2 x 1)/(4 x 1) = 2/4
<|4|> 1/2 = (1 x 2)/(2 x 2) = 2/4
<|5|> = 2/4 + 2/4
<|6|> = (2 + 2)/4
<|7|> = 4/4
<|8|> gcd(4, 4) = 4
<|9|> = 1
<|/S|>
<|A|>
1
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $\frac{7}{8} - \frac{7}{9}$?

**Scratch Pad:**
```
<|S|>
<|1|> 7/8 - 7/9
<|2|> lcm(8, 9) = 72
<|3|> 7/8 = (7 x 9)/(8 x 9) = 63/72
<|4|> 7/9 = (7 x 8)/(9 x 8) = 56/72
<|5|> = 63/72 - 56/72
<|6|> = (63 - 56)/72
<|7|> = 7/72
<|/S|>
<|A|>
7/72
<|/A|>
```

---

## 3.3: Fraction Multiplication
**Description:** Multiply numerators and denominators, simplify result.
**Registry:** `fraction_multiplication_v2`

### Sample (difficulty=0.3)
**Question:** What is $\frac{1}{2} * \frac{1}{2}$?

**Scratch Pad:**
```
<|S|>
<|1|> 1/2 x 1/2
<|2|> = (1 x 1)/(2 x 2)
<|3|> = 1/4
<|/S|>
<|A|>
1/4
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $1/2 \times \frac{2}{4}$?

**Scratch Pad:**
```
<|S|>
<|1|> 1/2 x 2/4
<|2|> = (1 x 2)/(2 x 4)
<|3|> = 2/8
<|4|> gcd(2, 8) = 2
<|5|> = (2 / 2)/(8 / 2)
<|6|> = 1/4
<|/S|>
<|A|>
1/4
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $4/8 * \frac{4}{6}$?

**Scratch Pad:**
```
<|S|>
<|1|> 4/8 x 4/6
<|2|> = (4 x 4)/(8 x 6)
<|3|> = 16/48
<|4|> gcd(16, 48) = 16
<|5|> = (16 / 16)/(48 / 16)
<|6|> = 1/3
<|/S|>
<|A|>
1/3
<|/A|>
```

---

## 3.4: Fraction Division
**Description:** Flip the divisor and multiply.
**Registry:** `fraction_division_v2`

### Sample (difficulty=0.3)
**Question:** What is $\frac{1}{2} / \frac{1}{2}$?

**Scratch Pad:**
```
<|S|>
<|1|> 1/2 / 1/2
<|2|> = 1/2 x 2
<|3|> = (1 x 2)/(2 x 1)
<|4|> = 2/2
<|5|> gcd(2, 2) = 2
<|6|> = (2 / 2)/(2 / 2)
<|7|> = 1
<|/S|>
<|A|>
1
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $1/2 \div \frac{2}{4}$?

**Scratch Pad:**
```
<|S|>
<|1|> 1/2 / 2/4
<|2|> = 1/2 x 4/2
<|3|> = (1 x 4)/(2 x 2)
<|4|> = 4/4
<|5|> gcd(4, 4) = 4
<|6|> = (4 / 4)/(4 / 4)
<|7|> = 1
<|/S|>
<|A|>
1
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $4/8 / \frac{4}{6}$?

**Scratch Pad:**
```
<|S|>
<|1|> 4/8 / 4/6
<|2|> = 4/8 x 6/4
<|3|> = (4 x 6)/(8 x 4)
<|4|> = 24/32
<|5|> gcd(24, 32) = 8
<|6|> = (24 / 8)/(32 / 8)
<|7|> = 3/4
<|/S|>
<|A|>
3/4
<|/A|>
```

---

## 3.5: Mixed Number Add/Sub
**Description:** Convert mixed numbers to improper fractions, find LCD, operate, convert back.
**Registry:** `mixed_number_add_sub`

### Sample (difficulty=0.3)
**Question:** What is $1\frac{1}{4} + 2\frac{1}{3}$?

**Scratch Pad:**
```
<|S|>
<|1|> 1 1/4 + 2 1/3
<|2|> 1 1/4 = (1 x 4 + 1)/4 = 5/4
<|3|> 2 1/3 = (2 x 3 + 1)/3 = 7/3
<|4|> lcm(4, 3) = 12
<|5|> 5/4 = 15/12
<|6|> 7/3 = 28/12
<|7|> = (15 + 28)/12 = 43/12
<|8|> 43 / 12 = 3 R 7
<|9|> = 3 7/12
<|/S|>
<|A|>
3 7/12
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $3\frac{1}{2} + 3\frac{1}{2}$?

**Scratch Pad:**
```
<|S|>
<|1|> 3 1/2 + 3 1/2
<|2|> 3 1/2 = (3 x 2 + 1)/2 = 7/2
<|3|> 3 1/2 = (3 x 2 + 1)/2 = 7/2
<|4|> = (7 + 7)/2 = 7
<|5|> 7 / 1 = 7 R 0
<|6|> = 7
<|/S|>
<|A|>
7
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $8\frac{4}{8} - 1\frac{2}{10}$?

**Scratch Pad:**
```
<|S|>
<|1|> 8 4/8 - 1 2/10
<|2|> 8 4/8 = (8 x 8 + 4)/8 = 68/8
<|3|> 1 2/10 = (1 x 10 + 2)/10 = 12/10
<|4|> lcm(8, 10) = 40
<|5|> 68/8 = 340/40
<|6|> 12/10 = 48/40
<|7|> = (340 - 48)/40 = 73/10
<|8|> 73 / 10 = 7 R 3
<|9|> = 7 3/10
<|/S|>
<|A|>
7 3/10
<|/A|>
```

---

## 3.6: Mixed Number Mul/Div
**Description:** Convert mixed numbers to improper fractions, multiply or divide, convert back.
**Registry:** `mixed_number_mul_div`

### Sample (difficulty=0.3)
**Question:** What is $1\frac{1}{4} * 2\frac{1}{3}$?

**Scratch Pad:**
```
<|S|>
<|1|> 1 1/4 x 2 1/3
<|2|> 1 1/4 = (1 x 4 + 1)/4 = 5/4
<|3|> 2 1/3 = (2 x 3 + 1)/3 = 7/3
<|4|> = 5/4 x 7/3
<|5|> = (5 x 7)/(4 x 3)
<|6|> = 35/12
<|7|> 35 / 12 = 2 R 11
<|8|> = 2 11/12
<|/S|>
<|A|>
2 11/12
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $3\frac{1}{2} \times 3\frac{1}{2}$?

**Scratch Pad:**
```
<|S|>
<|1|> 3 1/2 x 3 1/2
<|2|> 3 1/2 = (3 x 2 + 1)/2 = 7/2
<|3|> 3 1/2 = (3 x 2 + 1)/2 = 7/2
<|4|> = 7/2 x 7/2
<|5|> = (7 x 7)/(2 x 2)
<|6|> = 49/4
<|7|> 49 / 4 = 12 R 1
<|8|> = 12 1/4
<|/S|>
<|A|>
12 1/4
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $8\frac{4}{8} \div 1\frac{2}{10}$?

**Scratch Pad:**
```
<|S|>
<|1|> 8 4/8 / 1 2/10
<|2|> 8 4/8 = (8 x 8 + 4)/8 = 68/8
<|3|> 1 2/10 = (1 x 10 + 2)/10 = 12/10
<|4|> = 68/8 x 10/12
<|5|> = (68 x 10)/(8 x 12)
<|6|> = 85/12
<|7|> 85 / 12 = 7 R 1
<|8|> = 7 1/12
<|/S|>
<|A|>
7 1/12
<|/A|>
```

---

## 3.7: 2-Digit Denom Add/Sub
**Description:** Addition and subtraction with 2-digit (10-99) denominators.
**Registry:** `fraction_2digit_denom_add_sub`

### Sample (difficulty=0.3)
**Question:** What is $4/10 + \frac{17}{13}$?

**Scratch Pad:**
```
<|S|>
<|1|> 4/10 + 17/13
<|2|> lcm(10, 13) = 130
<|3|> 4/10 = (4 x 13)/(10 x 13) = 52/130
<|4|> 17/13 = (17 x 10)/(13 x 10) = 170/130
<|5|> = 52/130 + 170/130
<|6|> = (52 + 170)/130
<|7|> = 222/130
<|8|> gcd(222, 130) = 2
<|9|> = 111/65
<|/S|>
<|A|>
111/65
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $89/20 + \frac{7}{15}$?

**Scratch Pad:**
```
<|S|>
<|1|> 89/20 + 7/15
<|2|> lcm(20, 15) = 60
<|3|> 89/20 = (89 x 3)/(20 x 3) = 267/60
<|4|> 7/15 = (7 x 4)/(15 x 4) = 28/60
<|5|> = 267/60 + 28/60
<|6|> = (267 + 28)/60
<|7|> = 295/60
<|8|> gcd(295, 60) = 5
<|9|> = 59/12
<|/S|>
<|A|>
59/12
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $42/49 - 17/22$?

**Scratch Pad:**
```
<|S|>
<|1|> 42/49 - 17/22
<|2|> lcm(49, 22) = 1078
<|3|> 42/49 = (42 x 22)/(49 x 22) = 924/1078
<|4|> 17/22 = (17 x 49)/(22 x 49) = 833/1078
<|5|> = 924/1078 - 833/1078
<|6|> = (924 - 833)/1078
<|7|> = 91/1078
<|8|> gcd(91, 1078) = 7
<|9|> = 13/154
<|/S|>
<|A|>
13/154
<|/A|>
```

---

## 3.8: 2-Digit Denom Mul/Div
**Description:** Multiplication and division with 2-digit (10-99) denominators.
**Registry:** `fraction_2digit_denom_mul_div`

### Sample (difficulty=0.3)
**Question:** What is $\frac{9}{10} \times \frac{8}{13}$?

**Scratch Pad:**
```
<|S|>
<|1|> 9/10 x 8/13
<|2|> = (9 x 8)/(10 x 13)
<|3|> = 72/130
<|4|> gcd(72, 130) = 2
<|5|> = (72 / 2)/(130 / 2)
<|6|> = 36/65
<|/S|>
<|A|>
36/65
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $\frac{6}{20} \times \frac{27}{36}$?

**Scratch Pad:**
```
<|S|>
<|1|> 6/20 x 27/36
<|2|> = (6 x 27)/(20 x 36)
<|3|> = 162/720
<|4|> gcd(162, 720) = 18
<|5|> = (162 / 18)/(720 / 18)
<|6|> = 9/40
<|/S|>
<|A|>
9/40
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $\frac{28}{49} \div 42/44$?

**Scratch Pad:**
```
<|S|>
<|1|> 28/49 / 42/44
<|2|> = 28/49 x 44/42
<|3|> = (28 x 44)/(49 x 42)
<|4|> = 1232/2058
<|5|> gcd(1232, 2058) = 14
<|6|> = (1232 / 14)/(2058 / 14)
<|7|> = 88/147
<|/S|>
<|A|>
88/147
<|/A|>
```

---

## 3.9: 3-Digit Denom Add/Sub
**Description:** Addition and subtraction with 3-digit (100-999) denominators.
**Registry:** `fraction_3digit_denom_add_sub`

### Sample (difficulty=0.3)
**Question:** What is $32/103 + \frac{181}{128}$?

**Scratch Pad:**
```
<|S|>
<|1|> 32/103 + 181/128
<|2|> lcm(103, 128) = 13184
<|3|> 32/103 = (32 x 128)/(103 x 128) = 4096/13184
<|4|> 181/128 = (181 x 103)/(128 x 103) = 18643/13184
<|5|> = 4096/13184 + 18643/13184
<|6|> = (4096 + 18643)/13184
<|7|> = 22739/13184
<|/S|>
<|A|>
22739/13184
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $1017/237 + \frac{98}{155}$?

**Scratch Pad:**
```
<|S|>
<|1|> 1017/237 + 98/155
<|2|> lcm(237, 155) = 36735
<|3|> 1017/237 = (1017 x 155)/(237 x 155) = 157635/36735
<|4|> 98/155 = (98 x 237)/(155 x 237) = 23226/36735
<|5|> = 157635/36735 + 23226/36735
<|6|> = (157635 + 23226)/36735
<|7|> = 180861/36735
<|8|> gcd(180861, 36735) = 3
<|9|> = 60287/12245
<|/S|>
<|A|>
60287/12245
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $\frac{664}{694} - 203/220$?

**Scratch Pad:**
```
<|S|>
<|1|> 664/694 - 203/220
<|2|> lcm(694, 220) = 76340
<|3|> 664/694 = (664 x 110)/(694 x 110) = 73040/76340
<|4|> 203/220 = (203 x 347)/(220 x 347) = 70441/76340
<|5|> = 73040/76340 - 70441/76340
<|6|> = (73040 - 70441)/76340
<|7|> = 2599/76340
<|/S|>
<|A|>
2599/76340
<|/A|>
```

---

## 3.10: 3-Digit Denom Mul/Div
**Description:** Multiplication and division with 3-digit (100-999) denominators.
**Registry:** `fraction_3digit_denom_mul_div`

### Sample (difficulty=0.3)
**Question:** What is $\frac{48}{103} \times \frac{16}{135}$?

**Scratch Pad:**
```
<|S|>
<|1|> 48/103 x 16/135
<|2|> = (48 x 16)/(103 x 135)
<|3|> = 768/13905
<|4|> gcd(768, 13905) = 3
<|5|> = (768 / 3)/(13905 / 3)
<|6|> = 256/4635
<|/S|>
<|A|>
256/4635
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $\frac{6}{237} \times 18/308$?

**Scratch Pad:**
```
<|S|>
<|1|> 6/237 x 18/308
<|2|> = (6 x 18)/(237 x 308)
<|3|> = 108/72996
<|4|> gcd(108, 72996) = 12
<|5|> = (108 / 12)/(72996 / 12)
<|6|> = 9/6083
<|/S|>
<|A|>
9/6083
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $\frac{30}{694} / \frac{25}{422}$?

**Scratch Pad:**
```
<|S|>
<|1|> 30/694 / 25/422
<|2|> = 30/694 x 422/25
<|3|> = (30 x 422)/(694 x 25)
<|4|> = 12660/17350
<|5|> gcd(12660, 17350) = 10
<|6|> = (12660 / 10)/(17350 / 10)
<|7|> = 1266/1735
<|/S|>
<|A|>
1266/1735
<|/A|>
```

---

## 3.11: Fraction Comparison
**Description:** Compare fractions using cross-multiplication. Answer states the relationship (<, >, =).
**Registry:** `fraction_comparison`

### Sample (difficulty=0.3)
**Question:** Compare $\frac{1}{25}$ and $\frac{6}{8}$?

**Scratch Pad:**
```
<|S|>
<|1|> 1/25 ? 6/8
<|2|> 1 × 8 = 8
<|3|> 25 × 6 = 150
<|4|> 8 < 150
<|5|> 1/25 < 6/8
<|/S|>
<|A|>
1/25 < 6/8
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** Compare $\frac{1}{6}$ and $7/13$?

**Scratch Pad:**
```
<|S|>
<|1|> 1/6 ? 7/13
<|2|> 1 × 13 = 13
<|3|> 6 × 7 = 42
<|4|> 13 < 42
<|5|> 1/6 < 7/13
<|/S|>
<|A|>
1/6 < 7/13
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** Compare $\frac{60}{97}$ and $\frac{28}{59}$?

**Scratch Pad:**
```
<|S|>
<|1|> 60/97 ? 28/59
<|2|> 60 × 59 = 3540
<|3|> 97 × 28 = 2716
<|4|> 3540 > 2716
<|5|> 60/97 > 28/59
<|/S|>
<|A|>
60/97 > 28/59
<|/A|>
```

---

## 3.12: Multi-Step Fractions
**Description:** PEMDAS with multiple fraction operations (2-4 operations).
**Registry:** `fraction_multistep`

### Sample (difficulty=0.3)
**Question:** What is $1/5 + \frac{4}{10} + \frac{3}{9}$?

**Scratch Pad:**
```
<|S|>
<|1|> 1/5 + 4/10 + 3/9
<|2|> = 1/5 + 2/5 = 3/5
<|3|> = 3/5 + 1/3 -> 9/15 + 5/15 = 14/15
<|/S|>
<|A|>
14/15
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $2/3 + \frac{2}{4} \div \frac{2}{10}$?

**Scratch Pad:**
```
<|S|>
<|1|> 2/3 + 2/4 / 2/10
<|2|> 1/2 / 1/5 = 1/2 x 5/1 = 5/2
<|3|> = 2/3 + 5/2 -> 4/6 + 15/6 = 19/6
<|/S|>
<|A|>
19/6
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $\frac{29}{49} + 14/31 * 21/26 \div 3/4$?

**Scratch Pad:**
```
<|S|>
<|1|> 29/49 + 14/31 x 21/26 / 3/4
<|2|> 14/31 x 21/26 = (14 x 21)/(31 x 26) = 147/403
<|3|> 147/403 / 3/4 = 147/403 x 4/3 = 196/403
<|4|> = 29/49 + 196/403 -> 11687/19747 + 9604/19747 = 21291/19747
<|/S|>
<|A|>
21291/19747
<|/A|>
```

---

## 3.13: Fraction to Decimal
**Description:** Convert fractions to decimal representation. Uses bar notation for repeating decimals.
**Registry:** `fraction_to_decimal`

### Sample (difficulty=0.3)
**Question:** Convert $1/2$ to decimal?

**Scratch Pad:**
```
<|S|>
<|1|> 1/2 -> decimal
<|2|> 1 / 2 = 0.5
<|/S|>
<|A|>
0.5
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** Convert $1/2$ to decimal?

**Scratch Pad:**
```
<|S|>
<|1|> 1/2 -> decimal
<|2|> 1 / 2 = 0.5
<|/S|>
<|A|>
0.5
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** Convert $28/41$ to decimal?

**Scratch Pad:**
```
<|S|>
<|1|> 28/41 -> decimal
<|2|> 28 / 41 = 0.68292 (repeating)
<|/S|>
<|A|>
0.68292 (repeating)
<|/A|>
```

---

## 3.14.1: Negative Frac Add/Sub
**Description:** Addition and subtraction with negative fractions.
**Registry:** `negative_fraction_add_sub_3_14_1`

### Sample (difficulty=0.3)
**Question:** What is $(-\frac{1}{3}) + \frac{2}{3}$?

**Scratch Pad:**
```
<|S|>
<|1|> -1/3 + 2/3
<|2|> = -1/3 + 2/3
<|3|> = (-1 + 2)/3
<|4|> = 1/3
<|/S|>
<|A|>
1/3
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $\frac{1}{2} - (-\frac{1}{2})$?

**Scratch Pad:**
```
<|S|>
<|1|> 1/2 - -1/2
<|2|> = 1/2 - -1/2
<|3|> = (1 - -1)/2
<|4|> = 2/2
<|5|> gcd(2, 2) = 2
<|6|> = 1
<|/S|>
<|A|>
1
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $(-\frac{7}{16}) + (-7/16)$?

**Scratch Pad:**
```
<|S|>
<|1|> -7/16 + -7/16
<|2|> = -7/16 + -7/16
<|3|> = (-7 + -7)/16
<|4|> = -14/16
<|5|> gcd(14, 16) = 2
<|6|> = -7/8
<|/S|>
<|A|>
-7/8
<|/A|>
```

---

## 3.14.2: Negative Frac Mul/Div
**Description:** Multiplication and division with negative fractions. Sign rules: (-) x (-) = (+), (-) x (+) = (-).
**Registry:** `negative_fraction_mul_div_3_14_2`

### Sample (difficulty=0.3)
**Question:** What is $(-\frac{1}{2}) \times 3/3$?

**Scratch Pad:**
```
<|S|>
<|1|> -1/2 x 3/3
<|2|> (-) x (+) = (-)
<|3|> = (1 x 3)/(2 x 3)
<|4|> = -3/6
<|5|> gcd(3, 6) = 3
<|6|> = -1/2
<|/S|>
<|A|>
-1/2
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $(-1/6) \times 2/8$?

**Scratch Pad:**
```
<|S|>
<|1|> -1/6 x 2/8
<|2|> (-) x (+) = (-)
<|3|> = (1 x 2)/(6 x 8)
<|4|> = -2/48
<|5|> gcd(2, 48) = 2
<|6|> = -1/24
<|/S|>
<|A|>
-1/24
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $(-\frac{12}{9}) \times (-\frac{8}{8})$?

**Scratch Pad:**
```
<|S|>
<|1|> -12/9 x -8/8
<|2|> (-) x (-) = (+)
<|3|> = (12 x 8)/(9 x 8)
<|4|> = 96/72
<|5|> gcd(96, 72) = 24
<|6|> = 4/3
<|/S|>
<|A|>
4/3
<|/A|>
```

---

## 3.14.3: Negative Frac Mixed
**Description:** All four operations with negative fractions, PEMDAS applies.
**Registry:** `negative_fraction_mixed_3_14_3`

### Sample (difficulty=0.3)
**Question:** What is $\frac{4}{2} \div (-\frac{8}{9}) + (-\frac{4}{19})$?

**Scratch Pad:**
```
<|S|>
<|1|> 4/2 / -8/9 + -4/19
<|2|> 4/2 / -8/9 = -9/4
<|3|> -9/4 + -4/19 = -187/76
<|4|> = -187/76
<|/S|>
<|A|>
-187/76
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $(-\frac{2}{10}) \times (-\frac{14}{10}) \times 2/14$?

**Scratch Pad:**
```
<|S|>
<|1|> -2/10 x -14/10 x 2/14
<|2|> (-) x (-) = (+)
<|3|> -2/10 x -14/10 = 7/25
<|4|> 7/25 x 2/14 = 1/25
<|5|> = 1/25
<|/S|>
<|A|>
1/25
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $48/30 + \frac{28}{26} + 42/4 \div (-\frac{34}{9})$?

**Scratch Pad:**
```
<|S|>
<|1|> 48/30 + 28/26 + 42/4 / -34/9
<|2|> 42/4 / -34/9 = -189/68
<|3|> 48/30 + 28/26 = 174/65
<|4|> 174/65 + -189/68 = -453/4420
<|5|> = -453/4420
<|/S|>
<|A|>
-453/4420
<|/A|>
```

---

## 3.14.4: Negative Frac Compare
**Description:** Comparison of fractions including negative values. (+) > (-) always. For two negatives, the one closer to zero is greater. Answer states the relationship.
**Registry:** `negative_fraction_compare_3_14_4`

### Sample (difficulty=0.3)
**Question:** Compare $(-\frac{4}{2})$ and $\frac{9}{9}$?

**Scratch Pad:**
```
<|S|>
<|1|> −4/2 ? 9/9
<|2|> (−) < (+)
<|3|> −4/2 < 9/9
<|/S|>
<|A|>
−4/2 < 9/9
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** Compare $(-\frac{2}{10})$ and $(-3/15)$?

**Scratch Pad:**
```
<|S|>
<|1|> −2/10 ? −3/15
<|2|> |2| × 15 = 30
<|3|> 10 × |3| = 30
<|4|> 30 = 30 → (−) reverses
<|5|> −2/10 = −3/15
<|/S|>
<|A|>
−2/10 = −3/15
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** Compare $\frac{48}{30}$ and $(-\frac{30}{29})$?

**Scratch Pad:**
```
<|S|>
<|1|> 48/30 ? −30/29
<|2|> (+) > (−)
<|3|> 48/30 > −30/29
<|/S|>
<|A|>
48/30 > −30/29
<|/A|>
```

---

## Notes

**Edge Cases to Weight:**
| Edge Case | Example | Target Weight |
|-----------|---------|---------------|
| Result simplifies | 6/8 -> 3/4 | 15% |
| Result is whole number | 4/4 -> 1 | 10% |
| Zero numerator | 0/5 = 0 | 5% |
| Unit fractions | 1/n operations | 10% |
| LCD is product | LCM(3,5)=15 | 10% |
| LCD has common factor | LCM(4,6)=12 | 15% |

**Symbol Conventions:**
- Multiplication: `x` in scratchpads
- Division: `/` in scratchpads
- Subtraction: `-` in scratchpads
- Bar notation for repeating decimals: e.g., `0.3` with overline

---

*Generated from Stage 3 generators using seed 42 (diff 0.3), seed 123 (diff 0.5), seed 456 (diff 0.8)*
