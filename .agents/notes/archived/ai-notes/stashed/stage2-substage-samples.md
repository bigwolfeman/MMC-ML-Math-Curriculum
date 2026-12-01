# Stage 2 Substage Samples
## Generated: 2026-02-02

Current generator output for review.

**Migration Note:** This document has been updated to reflect the Stage ID migration from letter-based format (2a, 2b, etc.) to decimal format (2.1, 2.2, etc.). All substage IDs now use the decimal notation for consistency.

**Important:** Sample content in this document was generated before the migration was fully completed. Some sections may have sample content that doesn't match the current stage definition. Section headers and descriptions have been updated to match the current curriculum structure (as defined in `src/olympiad_data/curriculum/stages.py`), but sample problems have been preserved as-is for historical reference.

## Summary Table

### Phase 1: Single Operations (2.1-2.5)
| ID | Name | Description | Digit Range |
|----|------|-------------|-------------|
| 2.1 | Addition (1-2 digit) | Addition only with 1-2 digit numbers | 1-2 digit |
| 2.2 | Subtraction (1-2 digit) | Subtraction only with 1-2 digit numbers | 1-2 digit |
| 2.3 | Multiplication (1-2 digit) | Multiplication only with 1-2 digit numbers | 1-2 digit |
| 2.4 | Division (1-2 digit) | Division only with 1-2 digit numbers (integer results) | 1-2 digit |
| 2.5 | Modulus (1-2 digit) | Modulus only with 1-2 digit numbers | 1-2 digit |

### Phase 2: Scaled Add/Sub (2.6-2.9)
| ID | Name | Description | Digit Range |
|----|------|-------------|-------------|
| 2.6 | Addition (3-digit) | 3-digit addition, 100-999 range | 3 digit |
| 2.7 | Subtraction (3-digit) | 3-digit subtraction, 100-999 range | 3 digit |
| 2.8 | Addition (4-digit) | 4-digit addition, 1000-9999 range | 4 digit |
| 2.9 | Subtraction (4-digit) | 4-digit subtraction, 1000-9999 range | 4 digit |

### Phase 3: Scaled Mul/Div (2.10-2.13)
| ID | Name | Description | Digit Range |
|----|------|-------------|-------------|
| 2.10 | Multiplication (3-digit) | 3-digit multiplication, 100-999 range | 3 digit |
| 2.11 | Division (3-digit) | 3-digit division, 100-999 range | 3 digit |
| 2.12 | Multiplication (4-digit) | 4-digit multiplication, 1000-9999 range | 4 digit |
| 2.13 | Division (4-digit) | 4-digit division, 1000-9999 range | 4 digit |

### Phase 4: Mixed Operations (2.14-2.15)
| ID | Name | Description | Digit Range |
|----|------|-------------|-------------|
| 2.14 | Mixed All Ops (3-digit) | Mixed add/sub/mul/div with 3-digit numbers | 3 digit |
| 2.15 | Mixed All Ops (4-digit) | Mixed add/sub/mul/div with 4-digit numbers | 4 digit |

### Phase 5: PEMDAS/Order of Operations (2.16-2.19)
| ID | Name | Description | Digit Range |
|----|------|-------------|-------------|
| 2.16 | PEMDAS (1-2 digit) | PEMDAS/BODMAS with 1-2 digit numbers | 1-2 digit |
| 2.17 | PEMDAS (3-4 digit) | PEMDAS/BODMAS with 3-4 digit numbers | 3-4 digit |
| 2.18 | PEMDAS (5-6 digit) | PEMDAS/BODMAS with 5-6 digit numbers | 5-6 digit |
| 2.19 | PEMDAS (7-8 digit) | PEMDAS/BODMAS with 7-8 digit numbers | 7-8 digit |

### Phase 6: Comparison Operators (2.20-2.23)
| ID | Name | Description | Digit Range |
|----|------|-------------|-------------|
| 2.20 | Comparison (2-digit) | Comparison operators (<, >, ≤, ≥, =, ≠) with 2-digit numbers | 2 digit |
| 2.21 | Comparison (3-4 digit) | Comparison operators with 3-4 digit numbers | 3-4 digit |
| 2.22 | Comparison (5-6 digit) | Comparison operators with 5-6 digit numbers | 5-6 digit |
| 2.23 | Comparison (7-8 digit) | Comparison operators with 7-8 digit numbers | 7-8 digit |

### Phase 7: Negative Numbers (2.24-2.32)
| ID | Name | Description | Digit Range |
|----|------|-------------|-------------|
| 2.24 | Negative Add/Sub | Addition and subtraction with negative numbers | 2-3 digit |
| 2.25 | Negative Mul/Div | Multiplication and division with negative numbers | 2-3 digit |
| 2.26 | Negative Comparison | Comparison operators with negative numbers | 2-4 digit |
| 2.27 | Negative Mixed Ops (2-3 digit) | Mixed operations with negative numbers | 2-3 digit |
| 2.28 | PEMDAS with Negatives (1-2 digit) | Order of operations with negative numbers | 1-2 digit |
| 2.29 | Negative Mixed (4-5 digit) | Mixed operations with negative 4-5 digit numbers | 4-5 digit |
| 2.30 | Negative Mixed (6-7 digit) | Mixed operations with negative 6-7 digit numbers | 6-7 digit |
| 2.31 | PEMDAS with Negatives (3-4 digit) | Order of operations with negative numbers | 3-4 digit |
| 2.32 | PEMDAS with Negatives (5-6 digit) | Order of operations with negative numbers | 5-6 digit |

**Recent updates:**
- **Stage Renumbering (2026-02-02):** Removed duplicate stage 2.14 (Mixed Add/Sub 3-digit); all stages from 2.15+ shifted down by 1. Total: 32 substages (2.1-2.32)
- **ID Migration (2026-02-02):** Migrated from letter-based IDs (2a, 2b, 2c...) to decimal IDs (2.1, 2.2, 2.3...) for consistency
- Comparison operators (2.20-2.23) now spin between variants: `==`/`=`, `!=`/`≠`, `<=`/`≤`, `>=`/`≥`
- For `==` operator: 40% equal pairs, 30% close (diff 1-3) - teaches equality recognition
- For `!=` operator: 20% close pairs, never equal - teaches inequality detection
- Negative number stages (2.24-2.32) added

**Note:** Phase structure: Single Ops (2.1-2.5), Scaled Add/Sub (2.6-2.9), Scaled Mul/Div (2.10-2.13), Mixed Ops (2.14-2.15), PEMDAS (2.16-2.19), Comparisons (2.20-2.23), Negatives (2.24-2.32).

## 2.1: Addition (1-2 digit)
**Description:** Addition only with 1-2 digit numbers

### Sample (difficulty=0.3)
**Question:** What is $8 + 6$?

**Scratch Pad:**
```
<|S|>
<|1|> $8 + 6$
<|2|> C:1|0
<|3|> $= 1|4$
<|/S|>
<|A|>
14
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $39 + 10$?

**Scratch Pad:**
```
<|S|>
<|1|> $3|9 + 1|0$
<|2|> C:0|0
<|3|> $= 4|9$
<|/S|>
<|A|>
49
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $44 + 0$?

**Scratch Pad:**
```
<|S|>
<|1|> $4|4 + 0$
<|2|> C:0|0
<|3|> $= 4|4$
<|/S|>
<|A|>
44
<|/A|>
```

## 2.2: Subtraction (1-2 digit)
**Description:** Subtraction only with 1-2 digit numbers

### Sample (difficulty=0.3)
**Question:** What is $5 - 5$?

**Scratch Pad:**
```
<|S|>
<|1|> $5 − 5$
<|2|> B:0
<|3|> $= 0$
<|/S|>
<|A|>
0
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $10 - 3$?

**Scratch Pad:**
```
<|S|>
<|1|> $1|0 − 3$
<|2|> B:0|1
<|3|> $= 7$
<|/S|>
<|A|>
7
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $76 - 29$?

**Scratch Pad:**
```
<|S|>
<|1|> $7|6 − 2|9$
<|2|> B:0|1
<|3|> $= 4|7$
<|/S|>
<|A|>
47
<|/A|>
```

## 2.3: Multiplication (1-2 digit)
**Description:** Multiplication only with 1-2 digit numbers

### Sample (difficulty=0.3)
**Question:** What is $6 * 8$?

**Scratch Pad:**
```
<|S|>
<|1|> $6 × 8$
<|2|> $= 48$
<|/S|>
<|A|>
48
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $14 \times 6$?

**Scratch Pad:**
```
<|S|>
<|1|> $14 × 6$
<|2|> $= (10 + 4) × 6$
<|3|> $= 10 × 6 + 4 × 6$
<|4|> $= 60 + 24$
<|5|> $= 8|4$
<|/S|>
<|A|>
84
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $10 × 4$?

**Scratch Pad:**
```
<|S|>
<|1|> $10 × 4$
<|2|> $= (10 + 0) × 4$
<|3|> $= 10 × 4 + 0 × 4$
<|4|> $= 40 + 0$
<|5|> $= 4|0$
<|/S|>
<|A|>
40
<|/A|>
```

## 2.4: Division (1-2 digit)
**Description:** Division only with 1-2 digit numbers (integer results)

### Sample (difficulty=0.3)
**Question:** What is $15 ÷ 3$?

**Scratch Pad:**
```
<|S|>
<|1|> $1|5 ÷ 3$
<|2|> $3 × 5 = 1|5$
<|3|> $= 5$
<|/S|>
<|A|>
5
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $28 ÷ 4$?

**Scratch Pad:**
```
<|S|>
<|1|> $2|8 ÷ 4$
<|2|> $4 × 7 = 2|8$
<|3|> $= 7$
<|/S|>
<|A|>
7
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $36 / 6$?

**Scratch Pad:**
```
<|S|>
<|1|> $3|6 ÷ 6$
<|2|> $6 × 6 = 3|6$
<|3|> $= 6$
<|/S|>
<|A|>
6
<|/A|>
```

## 2.5: Modulus (1-2 digit)
**Description:** Modulus only with 1-2 digit numbers

### Sample (difficulty=0.3)
**Question:** What is $33 mod 5$?

**Scratch Pad:**
```
<|S|>
<|1|> $3|3 mod 5$
<|2|> $3|3 = 5 × 6 + 3$
<|3|> $= 3$
<|/S|>
<|A|>
3
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $14 \mod 6$?

**Scratch Pad:**
```
<|S|>
<|1|> $1|4 mod 6$
<|2|> $1|4 = 6 × 2 + 2$
<|3|> $= 2$
<|/S|>
<|A|>
2
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $84 mod 6$?

**Scratch Pad:**
```
<|S|>
<|1|> $8|4 mod 6$
<|2|> $8|4 = 6 × 14 + 0$
<|3|> $= 0$
<|/S|>
<|A|>
0
<|/A|>
```

## 2.6: Addition (3-digit)
**Description:** 3-digit addition, 100-999 range

### Sample (difficulty=0.3)
**Question:** What is $799 + 49$?

**Scratch Pad:**
```
<|S|>
<|1|> $799 + 49$
<|2|> $= 848$
<|/S|>
<|A|>
848
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $999 + 7$?

**Scratch Pad:**
```
<|S|>
<|1|> $999 + 7$
<|2|> $= 1,006$
<|/S|>
<|A|>
1,006
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $747 + 877$?

**Scratch Pad:**
```
<|S|>
<|1|> $747 + 877$
<|2|> $= 1,624$
<|/S|>
<|A|>
1,624
<|/A|>
```

## 2.7: Subtraction (3-digit)
**Description:** 3-digit subtraction, 100-999 range

### Sample (difficulty=0.3)
**Question:** What is $900 - 67$?

**Scratch Pad:**
```
<|S|>
<|1|> $900 − 67$
<|2|> $= 833$
<|/S|>
<|A|>
833
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $397 - 217$?

**Scratch Pad:**
```
<|S|>
<|1|> $397 − 217$
<|2|> $= 180$
<|/S|>
<|A|>
180
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $654 - 3$?

**Scratch Pad:**
```
<|S|>
<|1|> $654 − 3$
<|2|> $= 651$
<|/S|>
<|A|>
651
<|/A|>
```

## 2.8: Addition (4-digit)
**Description:** 4-digit addition, 1000-9999 range

### Sample (difficulty=0.3)
**Question:** What is $5,169 + 3,767$?

**Scratch Pad:**
```
<|S|>
<|1|> $5,169 + 3,767$
<|2|> $= 8,936$
<|/S|>
<|A|>
8,936
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $5,974 + 183$?

**Scratch Pad:**
```
<|S|>
<|1|> $5,974 + 183$
<|2|> $= 6,157$
<|/S|>
<|A|>
6,157
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $5,538 + 7,065$?

**Scratch Pad:**
```
<|S|>
<|1|> $5,538 + 7,065$
<|2|> $= 12,603$
<|/S|>
<|A|>
12,603
<|/A|>
```

## 2.9: Subtraction (4-digit)
**Description:** 4-digit subtraction, 1000-9999 range

### Sample (difficulty=0.3)
**Question:** What is $4,354 - 3,655$?

**Scratch Pad:**
```
<|S|>
<|1|> $4,354 − 3,655$
<|2|> $= 699$
<|/S|>
<|A|>
699
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $2,800 - 296$?

**Scratch Pad:**
```
<|S|>
<|1|> $2,800 − 296$
<|2|> $= 2,504$
<|/S|>
<|A|>
2,504
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $6,112 - 3,027$?

**Scratch Pad:**
```
<|S|>
<|1|> $6,112 − 3,027$
<|2|> $= 3,085$
<|/S|>
<|A|>
3,085
<|/A|>
```

## 2.10: Multiplication (3-digit)
**Description:** 3-digit multiplication, 100-999 range

### Sample (difficulty=0.3)
**Question:** What is $353 \times 440$?

**Scratch Pad:**
```
<|S|>
<|1|> $353 × 440$
<|2|> $= 353 × (400 + 40)$
<|3|> $= (353 × 400) + (353 × 40)$
<|4|> $353 × 40 = 14,120$
<|5|> $353 × 400 = 141,200$
<|6|> $= 155,320$
<|/S|>
<|A|>
155,320
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $416 × 253$?

**Scratch Pad:**
```
<|S|>
<|1|> $416 × 253$
<|2|> $= 416 × (200 + 50 + 3)$
<|3|> $= (416 × 200) + (416 × 50) + (416 × 3)$
<|4|> $416 × 3 = 1,248$
<|5|> $416 × 50 = 20,800$
<|6|> $416 × 200 = 83,200$
<|7|> $= 105,248$
<|/S|>
<|A|>
105,248
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $196 * 984$?

**Scratch Pad:**
```
<|S|>
<|1|> $196 × 984$
<|2|> $= 196 × (900 + 80 + 4)$
<|3|> $= (196 × 900) + (196 × 80) + (196 × 4)$
<|4|> $196 × 4 = 784$
<|5|> $196 × 80 = 15,680$
<|6|> $196 × 900 = 176,400$
<|7|> $= 192,864$
<|/S|>
<|A|>
192,864
<|/A|>
```

## 2.11: Division (3-digit)
**Description:** 3-digit division, 100-999 range

### Sample (difficulty=0.3)
**Question:** What is $2,028 ÷ 338$?

**Scratch Pad:**
```
<|S|>
<|1|> $2,028 ÷ 338$
<|2|> $= 6$
<|/S|>
<|A|>
6
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $2,800 ÷ 400$?

**Scratch Pad:**
```
<|S|>
<|1|> $2,800 ÷ 400$
<|2|> $= 7$
<|/S|>
<|A|>
7
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $2,840 ÷ 710$?

**Scratch Pad:**
```
<|S|>
<|1|> $2,840 ÷ 710$
<|2|> $= 4$
<|/S|>
<|A|>
4
<|/A|>
```

## 2.12: Multiplication (4-digit)
**Description:** 4-digit multiplication, 1000-9999 range

### Sample (difficulty=0.3)
**Question:** What is $3,887 * 523$?

**Scratch Pad:**
```
<|S|>
<|1|> $3,887 × 523$
<|2|> $= 3,887 × (500 + 20 + 3)$
<|3|> $= (3,887 × 500) + (3,887 × 20) + (3,887 × 3)$
<|4|> $3,887 × 3 = 11,661$
<|5|> $3,887 × 20 = 77,740$
<|6|> $3,887 × 500 = 1,943,500$
<|7|> $= 2,032,901$
<|/S|>
<|A|>
2,032,901
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $3,244 × 4,079$?

**Scratch Pad:**
```
<|S|>
<|1|> $3,244 × 4,079$
<|2|> $= 3,244 × (4,000 + 70 + 9)$
<|3|> $= (3,244 × 4,000) + (3,244 × 70) + (3,244 × 9)$
<|4|> $3,244 × 9 = 29,196$
<|5|> $3,244 × 70 = 227,080$
<|6|> $3,244 × 4,000 = 12,976,000$
<|7|> $= 13,232,276$
<|/S|>
<|A|>
13,232,276
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $3,307 \times 4,744$?

**Scratch Pad:**
```
<|S|>
<|1|> $3,307 × 4,744$
<|2|> $= 3,307 × (4,000 + 700 + 40 + 4)$
<|3|> $= (3,307 × 4,000) + (3,307 × 700) + (3,307 × 40) + (3,307 × 4)$
<|4|> $3,307 × 4 = 13,228$
<|5|> $3,307 × 40 = 132,280$
<|6|> $3,307 × 700 = 2,314,900$
<|7|> $3,307 × 4,000 = 13,228,000$
<|8|> $= 15,688,408$
<|/S|>
<|A|>
15,688,408
<|/A|>
```

## 2.13: Division (4-digit)
**Description:** 4-digit division, 1000-9999 range

### Sample (difficulty=0.3)
**Question:** What is $10,199 / 1,457$?

**Scratch Pad:**
```
<|S|>
<|1|> $10,199 ÷ 1,457$
<|2|> $= 7$
<|/S|>
<|A|>
7
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $24,020 / 4,804$?

**Scratch Pad:**
```
<|S|>
<|1|> $24,020 ÷ 4,804$
<|2|> $= 5$
<|/S|>
<|A|>
5
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $55,993 ÷ 7,999$?

**Scratch Pad:**
```
<|S|>
<|1|> $55,993 ÷ 7,999$
<|2|> $= 7$
<|/S|>
<|A|>
7
<|/A|>
```

## 2.14: Mixed All Ops (3-digit)
**Description:** Mixed add/sub/mul/div with 3-digit numbers

Operators spin between variants:
- Equality: `=` or `==`
- Not-equal: `≠`, `\neq`, or `!=`
- Less/greater: `<`, `>`, `≤`/`<=`, `≥`/`>=`

Edge case distribution (biased by operator):
- For `==`: 40% equal pairs, 30% close (diff 1-3), 30% standard
- For `!=`: 20% close pairs, never equal
- For `≤`/`≥`: 15% equal boundary, 20% close
- For `<`/`>`: 25% close pairs

### Sample (difficulty=0.3)
**Question:** Is $34 >= 44$?

**Scratch Pad:**
```
<|S|>
<|1|> $34 ≥ 44$
<|2|> $= 0$
<|/S|>
<|A|>
0
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** Is $90 > 81$?

**Scratch Pad:**
```
<|S|>
<|1|> $90 > 81$
<|2|> $= 1$
<|/S|>
<|A|>
1
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** Is $84 == 84$?

**Scratch Pad:**
```
<|S|>
<|1|> $84 = 84$
<|2|> $= 1$
<|/S|>
<|A|>
1
<|/A|>
```

## 2.15: Mixed All Ops (4-digit)
**Description:** Mixed add/sub/mul/div with 4-digit numbers

### Sample (difficulty=0.3)
**Question:** Is $959 > 957$?

**Scratch Pad:**
```
<|S|>
<|1|> $959 > 957$
<|2|> $= 1$
<|/S|>
<|A|>
1
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** Is $1,109 \geq 1,107$?

**Scratch Pad:**
```
<|S|>
<|1|> $1,109 ≥ 1,107$
<|2|> $= 1$
<|/S|>
<|A|>
1
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** Is $854 != 3,976$?

**Scratch Pad:**
```
<|S|>
<|1|> $854 ≠ 3,976$
<|2|> $= 1$
<|/S|>
<|A|>
1
<|/A|>
```

## 2.16: PEMDAS (1-2 digit)
**Description:** PEMDAS/BODMAS with 1-2 digit numbers

### Sample (difficulty=0.3)
**Question:** Is $343,592 == 343,590$?

**Scratch Pad:**
```
<|S|>
<|1|> $343,592 = 343,590$
<|2|> $= 0$
<|/S|>
<|A|>
0
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** Is $87,150 <= 554,741$?

**Scratch Pad:**
```
<|S|>
<|1|> $87,150 ≤ 554,741$
<|2|> $= 1$
<|/S|>
<|A|>
1
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** Is $11,226 > 11,225$?

**Scratch Pad:**
```
<|S|>
<|1|> $11,226 > 11,225$
<|2|> $= 1$
<|/S|>
<|A|>
1
<|/A|>
```

## 2.17: PEMDAS (3-4 digit)
**Description:** PEMDAS/BODMAS with 3-4 digit numbers

### Sample (difficulty=0.3)
**Question:** Is $11,723,644 \leq 6,431,803$?

**Scratch Pad:**
```
<|S|>
<|1|> $11,723,644 ≤ 6,431,803$
<|2|> $= 0$
<|/S|>
<|A|>
0
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** Is $7,169,859 != 11,571,578$?

**Scratch Pad:**
```
<|S|>
<|1|> $7,169,859 ≠ 11,571,578$
<|2|> $= 1$
<|/S|>
<|A|>
1
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** Is $9,250,880 == 11,854,586$?

**Scratch Pad:**
```
<|S|>
<|1|> $9,250,880 = 11,854,586$
<|2|> $= 0$
<|/S|>
<|A|>
0
<|/A|>
```

## 2.18: PEMDAS (5-6 digit)
**Description:** PEMDAS/BODMAS with 5-6 digit numbers

### Sample (difficulty=0.3)
**Question:** What is $(−67) − (−22)$?

**Scratch Pad:**
```
<|S|>
<|1|> $(−67) − (−22)$
<|2|> $= 22 − 67$
<|3|> $= −45$
<|/S|>
<|A|>
−45
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $(−150) + 135$?

**Scratch Pad:**
```
<|S|>
<|1|> $(−150) + 135$
<|2|> $= 135 − 150$
<|3|> $= −15$
<|/S|>
<|A|>
−15
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $152 + (−764)$?

**Scratch Pad:**
```
<|S|>
<|1|> $152 + (−764)$
<|2|> $= 152 − 764$
<|3|> $= −612$
<|/S|>
<|A|>
−612
<|/A|>
```

## 2.19: PEMDAS (7-8 digit)
**Description:** PEMDAS/BODMAS with 7-8 digit numbers

### Sample (difficulty=0.3)
**Question:** What is $(−1,080) ÷ (−108)$?

**Scratch Pad:**
```
<|S|>
<|1|> $(−1,080) ÷ (−108)$
<|2|> $(−) ÷ (−) = (+)$
<|3|> $= 10$
<|/S|>
<|A|>
10
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $81 × (−35)$?

**Scratch Pad:**
```
<|S|>
<|1|> $81 × (−35)$
<|2|> $(+) × (−) = (−)$
<|3|> $= −2,835$
<|/S|>
<|A|>
−2,835
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $(−46,398) ÷ 703$?

**Scratch Pad:**
```
<|S|>
<|1|> $(−46,398) ÷ 703$
<|2|> $(−) ÷ (+) = (−)$
<|3|> $= −66$
<|/S|>
<|A|>
−66
<|/A|>
```

## 2.20: Comparison (2-digit)
**Description:** Comparison operators (<, >, ≤, ≥, =, ≠) with 2-digit numbers

Operators spin between variants:
- Equality: `=` or `==`
- Not-equal: `≠`, `\neq`, or `!=`
- Less/greater: `<`, `>`, `≤`/`<=`, `≥`/`>=`

Edge case distribution (biased by operator):
- For `==`: 40% equal pairs, 30% close (diff 1-3), 30% standard
- For `!=`: 20% close pairs, never equal
- For `≤`/`≥`: 15% equal boundary, 20% close
- For `<`/`>`: 25% close pairs

### Sample (difficulty=0.3)
**Question:** Is $−954 == −985$?

**Scratch Pad:**
```
<|S|>
<|1|> $−954 = −985$
<|2|> $= 0$
<|/S|>
<|A|>
0
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** Is $725 != −725$?

**Scratch Pad:**
```
<|S|>
<|1|> $725 ≠ −725$
<|2|> $= 1$
<|/S|>
<|A|>
1
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** Is $5,597 > −2,802$?

**Scratch Pad:**
```
<|S|>
<|1|> $5,597 > −2,802$
<|2|> $= 1$
<|/S|>
<|A|>
1
<|/A|>
```

## 2.21: Comparison (3-4 digit)
**Description:** Comparison operators with 3-4 digit numbers

### Sample (difficulty=0.3)
**Question:** What is $12 × 37$?

**Scratch Pad:**
```
<|S|>
<|1|> $12 × 37$
<|2|> $= 444$
<|/S|>
<|A|>
444
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $−21 − 58$?

**Scratch Pad:**
```
<|S|>
<|1|> $−21 − 58$
<|2|> $= −79$
<|/S|>
<|A|>
−79
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $−718 + −370$?

**Scratch Pad:**
```
<|S|>
<|1|> $−718 + −370$
<|2|> $= −1,088$
<|/S|>
<|A|>
−1,088
<|/A|>
```

## 2.22: Comparison (5-6 digit)
**Description:** Comparison operators with 5-6 digit numbers

### Sample (difficulty=0.3)
**Question:** What is $4 + (−2) \times (−6)$?

**Scratch Pad:**
```
<|S|>
<|1|> $4 + (−2) × (−6)$
<|2|> $(−) × (−) = (+)$
<|3|> $= 4 + 12$
<|4|> $= 16$
<|/S|>
<|A|>
16
<|/A|>
```

### Sample (difficulty=0.5)
**Question:** What is $5 × (−4) + 11$?

**Scratch Pad:**
```
<|S|>
<|1|> $5 × (−4) + 11$
<|2|> $= −20 + 11$
<|3|> $= −9$
<|/S|>
<|A|>
−9
<|/A|>
```

### Sample (difficulty=0.8)
**Question:** What is $(−77) ÷ (−11) × 2$?

**Scratch Pad:**
```
<|S|>
<|1|> $(−77) ÷ (−11) × 2$
<|2|> $(−) ÷ (−) = (+)$
<|3|> $= 7 × 2$
<|4|> $= 14$
<|/S|>
<|A|>
14
<|/A|>
```

## 2.23: Comparison (7-8 digit)
**Description:** Comparison operators with 7-8 digit numbers

### Sample (difficulty=0.5)
**Question:** What is $−30,256 + 33,098$?

**Scratch Pad:**
```
<|S|>
<|1|> $−30,256 + 33,098$
<|2|> $= 2,842$
<|/S|>
<|A|>
2,842
<|/A|>
```

## 2.24: Negative Add/Sub
**Description:** Addition and subtraction with negative numbers (2-3 digit)

Patterns covered:
- `a + (−b)`: positive + negative → simplify to subtraction
- `(−a) + b`: negative + positive → determine sign by magnitude
- `(−a) + (−b)`: negative + negative → add magnitudes, keep negative
- `a − (−b)`: double negative → simplify to addition

### Sample (difficulty=0.5)
**Question:** What is $−4,761,907 + 5,808,456$?

**Scratch Pad:**
```
<|S|>
<|1|> $−4,761,907 + 5,808,456$
<|2|> $= 1,046,549$
<|/S|>
<|A|>
1,046,549
<|/A|>
```

## 2.25: Negative Mul/Div
**Description:** Multiplication and division with negative numbers (2-3 digit)

### Sample (difficulty=0.5)
**Question:** What is $4,680 ÷ (−60) + 2,145$?

**Scratch Pad:**
```
<|S|>
<|1|> $4,680 ÷ (−60) + 2,145$
<|2|> $= −78 + 2,145$
<|3|> $= 2,067$
<|/S|>
<|A|>
2,067
<|/A|>
```

## 2.26: Negative Comparison
**Description:** Comparison operators with negative numbers (2-4 digit)

Patterns covered:
- Negative vs positive: `−45 < 32`
- Negative vs negative: `−45 > −100` (less negative = greater)
- Negative vs zero: `−45 < 0`
- Equal negatives: `−45 = −45`
- Opposites: `−45 < 45`

For `==` operator: 40% equal/close pairs. For `!=`: never equal.

### Sample (difficulty=0.5)
**Question:** What is $658,564 + (−94) × (−149)$?

**Scratch Pad:**
```
<|S|>
<|1|> $658,564 + (−94) × (−149)$
<|2|> $(−) × (−) = (+)$
<|3|> $= 658,564 + 14,006$
<|4|> $= 672,570$
<|/S|>
<|A|>
672,570
<|/A|>
```

## 2.27: Negative Mixed Ops (2-3 digit)
**Description:** Mixed operations with negative numbers (2-3 digit)

*Sample content pending - section header added during stage renumbering*

## 2.28: PEMDAS with Negatives (1-2 digit)
**Description:** Order of operations with negative numbers (1-2 digit)

*Sample content pending - section header added during stage renumbering*

## 2.29: Negative Mixed (4-5 digit)
**Description:** Mixed operations with negative 4-5 digit numbers

*Sample content pending - section header added during stage renumbering*

## 2.30: Negative Mixed (6-7 digit)
**Description:** Mixed operations with negative 6-7 digit numbers

*Sample content pending - section header added during stage renumbering*

## 2.31: PEMDAS with Negatives (3-4 digit)
**Description:** Order of operations with negative numbers (3-4 digit)

*Sample content pending - section header added during stage renumbering*

## 2.32: PEMDAS with Negatives (5-6 digit)
**Description:** Order of operations with negative numbers (5-6 digit)

*Sample content pending - section header added during stage renumbering*

---

FUTURE:
- A + B = C and B + A = C (commutativity training)
- division ### / ## and ### / ### and ### / # (long division scratchpads)
