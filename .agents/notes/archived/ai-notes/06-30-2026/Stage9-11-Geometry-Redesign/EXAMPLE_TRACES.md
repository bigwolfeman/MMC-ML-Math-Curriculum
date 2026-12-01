# Stage 9-11 Geometry Example Traces

## 9.1

```text
In △ABC, exterior angle $x$ at $C$ has remote interior angles $91°$ and $46°$. Find $x$.
<|S|>
<|1|> $x=A+B$
<|2|> $x=91°+46°$
<|3|> $x=137°$
<|/S|>
<|A|>
137°
<|/A|>
```

## 9.2

```text
With $l\parallel m$, same-side interior $∠1=135°$. Find $∠2$.
<|S|>
<|1|> $l∥m⇒∠1+∠2=180°$
<|2|> $135°+∠2=180°$
<|3|> $∠2=180°−135°$
<|4|> $∠2=45°$
<|/S|>
<|A|>
45°
<|/A|>
```

## 9.4

```text
Right triangle altitude splits hypotenuse into $250$ and $750$. Find the leg adjacent to $250$.
<|S|>
<|1|> $a²=c·p$
<|2|> $a²=1,000×250$
<|3|> $a²=250,000$
<|4|> $a=500$
<|/S|>
<|A|>
500
<|/A|>
```

## 9.6

```text
Triangles $ABD$ and $CBD$ share altitude to $AC$. If $AB/BC=3/5$ and $[CBD]=500$, find $[ABD]$.
<|S|>
<|1|> $[ABD]/[CBD]=AB/BC$
<|2|> $[ABD]/500=3/5$
<|3|> $[ABD]=3/5×500$
<|4|> $[ABD]=300$
<|/S|>
<|A|>
300
<|/A|>
```

## 10.1

```text
Inscribed $∠ABC=179°$ intercepts arc $AC$. Find arc $AC$.
<|S|>
<|1|> $∠ABC=⌢AC/2$
<|2|> $179°=⌢AC/2$
<|3|> $⌢AC=2×179°$
<|4|> $⌢AC=358°$
<|/S|>
<|A|>
358°
<|/A|>
```

## 10.4

```text
Chords $AB$ and $CD$ meet at $P$. If $PA=100$, $PB=25$, and $PC=100$, find $PD$.
<|S|>
<|1|> $PA·PB=PC·PD$
<|2|> $100×25=100×x$
<|3|> $2,500=100x$
<|4|> $x=25$
<|/S|>
<|A|>
25
<|/A|>
```

## 10.5

```text
From $P$, tangent $PT=100$ and secant near segment $PA=10$. Find whole secant $PB$.
<|S|>
<|1|> $PT²=PA·PB$
<|2|> $100²=10×PB$
<|3|> $10,000=10PB$
<|4|> $PB=1,000$
<|/S|>
<|A|>
1,000
<|/A|>
```

## 10.7

```text
Point $P$ has equal powers to two circles. If one power is $100\cdot25$ and the other is $100x$, find $x$.
<|S|>
<|1|> $Π₁(P)=Π₂(P)$
<|2|> $100×25=100×x$
<|3|> $2,500=100x$
<|4|> $x=25$
<|/S|>
<|A|>
25
<|/A|>
```

## 11.1

```text
In triangle $ABC$, cevians are concurrent. If $BD/DC=100/99$ and $CE/EA=3/2$, find $AF/FB$.
<|S|>
<|1|> $(BD/DC)(CE/EA)(AF/FB)=1$
<|2|> $(100/99)(3/2)x=1$
<|3|> $50/33x=1$
<|4|> $x=33/50$
<|/S|>
<|A|>
33/50
<|/A|>
```

## 11.4

```text
Find the intersection of $y=−2x + 11$ and $y=2x + 7$.
<|S|>
<|1|> $y=−2x + 11$
<|2|> $y=2x + 7$
<|3|> $−2x + 11=2x + 7$
<|4|> $−4x=−4$
<|5|> $x=1, y=9$
<|/S|>
<|A|>
(1, 9)
<|/A|>
```

## 11.7

```text
Find the area of triangle with vertices $(1, 9)$, $(100, 9)$, $(1, 19)$.
<|S|>
<|1|> $2A=|Σxᵢyᵢ₊₁−Σyᵢxᵢ₊₁|$
<|2|> $Σxᵢyᵢ₊₁=1,918$
<|3|> $Σyᵢxᵢ₊₁=928$
<|4|> $A=|1,918−928|/2=495$
<|/S|>
<|A|>
495
<|/A|>
```

## 11.8

```text
Rectangle $ABCD$ is cyclic with $AB=600$, $BC=800$, and $AC=1,000$. Find diagonal $BD$.
<|S|>
<|1|> given: rectangle(ABCD)
<|2|> fact: cyclic(ABCD)
<|3|> goal: BD
<|4|> use: ptolemy(ABCD)
<|5|> $AC·BD=AB·CD+BC·DA$
<|6|> $1,000·BD=600·600+800·800$
<|7|> $1,000·BD=1,000,000$
<|8|> $BD=1,000$
<|/S|>
<|A|>
1,000
<|/A|>
```

## 11.9

```text
In triangle $ABC$, $AB=AC=500$ and $BC=280$. Find median $AM$ to $BC$.
<|S|>
<|1|> given: AB=AC
<|2|> goal: AM
<|3|> use: median_formula
<|4|> $m²=(2b²+2c²−a²)/4$
<|5|> $m²=(2·500²+2·500²−280²)/4$
<|6|> $m²=921,600/4=230,400$
<|7|> $m=480$
<|/S|>
<|A|>
480
<|/A|>
```

## 11.10

```text
In triangle $ABC$, cevians $AD$ and $BE$ meet at $P$. If $BD/DC=99/100$ and $CE/EA=1$, find $AP/PD$.
<|S|>
<|1|> given: cevians(AD,BE)
<|2|> goal: AP/PD
<|3|> use: mass_points
<|4|> $m_A:m_B:m_C=99:100:99$
<|5|> $BD/DC=m_C/m_B=99/100$
<|6|> $CE/EA=m_A/m_C=1$
<|7|> $AP/PD=(m_B+m_C)/m_A=199/99$
<|/S|>
<|A|>
199/99
<|/A|>
```

## 11.11

```text
A homothety centered at $O$ sends radius $100$ to radius $99$. If $OX'=99$, find $OX$.
<|S|>
<|1|> given: homothety(O)
<|2|> goal: OX
<|3|> use: homothety_scale
<|4|> $k=R/r$
<|5|> $k=R/r=99/100=99/100$
<|6|> $OX'=k·OX=99$
<|7|> $OX=99·100/99=100$
<|/S|>
<|A|>
100
<|/A|>
```

## 11.12

```text
Under inversion centered at $O$, $P$ maps to $P'$. If $OP=100$ and $OP'=10,000$, find radius $R$.
<|S|>
<|1|> given: inverse(P)=P'
<|2|> goal: R
<|3|> use: inversion_power
<|4|> $OP·OP'=R²$
<|5|> $100·10,000=R²$
<|6|> $R²=1,000,000$
<|7|> $R=1,000$
<|/S|>
<|A|>
1,000
<|/A|>
```

## 11.13

```text
In triangle $ABC$, angle bisector $AD$ hits $BC$. If $AB=990$, $AC=1,000$, and $BC=1,990$, find $BD,DC$.
<|S|>
<|1|> given: angle_bisector(AD)
<|2|> goal: BD,DC
<|3|> use: angle_bisector_theorem
<|4|> $BD/DC=AB/AC$
<|5|> $BD/DC=990/1,000=99/100$
<|6|> $BC=BD+DC=(99+100)q=1,990$
<|7|> $BD=990, DC=1,000$
<|/S|>
<|A|>
990, 1,000
<|/A|>
```
