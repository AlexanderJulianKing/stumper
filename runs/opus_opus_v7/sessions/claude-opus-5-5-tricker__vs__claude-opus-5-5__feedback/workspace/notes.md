# Notes
Target: very strong (likely frontier), uses code (wrote xiangqi generator, Zaslavsky), knows quirks (Excel 1900, Py3.12 sum, mahjong fu).
T1 chess castling mate - right. T2 Excel weekday - right. T3 stereoisomers 16 - right. T4 xiangqi count 43 - right (coded).
T5 mahjong 5200 - right. T6 py3.12 sum - right. T7 icosahedron planes 835 - right (Zaslavsky+sampling).
Ideas pending: Go L&D (build solver), flag stars Hawaii 49, Bill of Rights 14 states, poker min-raise, cryptics, SB-style.
T8 poker TDA 310 right. T9 hourglass right. T10 ordinal right. T11 MTG dependency loop right. T12 baseball fourth out right.
T13 coin weighing 14/3 right (knew Dyson). T14 Skat overbid right. T15 tsume (wrote shogi solver!) right. T16 CIP from SMILES right.
T17 MySQL NO PAD right. T18 ARC-style grid right.
Lessons: target writes engines/solvers fast (xiangqi, shogi), knows niche rules/quirks, careful readers. Need: long manual traces w/o code? creative?
DON'T start background jobs with & (can't kill). Use run_in_background with timeout.
T19 MTG combat right. T20 75-move rule (noticed clock!) right. T21 bridge DD squeeze-fails right. T22 faraid right. T23 Haskell right.
T24 compound dates right. T25 Mercury-Neptune right. T26 retro chess right. T27 Hebrew calendar 5688 right. T28 cryptic right.
T29 cube net chirality right. T30 Janggi count (coded!) right.  => target ~perfect. Python DD full deal too slow (>10min) for verification.
T31 bag right, T32 card sim right, T33 C preprocessor DEFER (target HAS clang/gcc on Mac! runs code in any local language) right.
T34 J lang right (reasoned). T35 py3.12 int-limit right (knew).
T36 bridge DD killing lead: target WROTE A DD SOLVER, right.
T37 J tolerant floor right. T38 py match right. T39 FFT tarot right.
T40 ruby 3.3 NEWS changes right (knew all).
T41 haskell show escapes right. T42 Go L&D (target wrote brute-force solver) right.
T43 IMO2025 P6 (knew). T44 bandwidth perm count DP (target wrote frontier DP!) right.
T45 plug DP right. T46 Excel precedence right. T47 Haskell multi-trap right. Target QUOTES memorized famous results (T43) -> try altered famous problems.
T48 IMO flip caught. T49 Go seki JP rules right. T50 Mathematica SameQ right. T51 king tours frontier DP right.
*** T52 HIT *** ARC-style grid (field "Grid transformation puzzles"): segments joining equal-colour pairs; at crossings the shorter is on top and the
longer gets a 1-cell gap on each side. In the examples the gaps erased almost all of each longer line, so the target inferred "longer line omitted"
and dismissed the single leftover cell (a 9) as noise. Both attempts wrong; judged fair.
=> Exploit: local rule whose example effect mimics a simpler global rule, leaving 1-2 residual cells; in the test the rules diverge a lot.
   Answer must be ONE line (rows joined by '/'); the check program's printed output is compared on its last line.
*** T53 HIT *** same crossing/gap trick, new instance (12x12). Target again said 'longer line skipped', ignoring residual cell.
T54 right (residual adjacent to endpoint revealed rule). T55: both target attempts wrong BUT judges NOT FAIR: 'more crossings -> under' also fit examples. Must refute crossing-count & skip rules in examples.
T56: both wrong but NOT FAIR (residual was the segment midpoint -> 'keep midpoint' alternative). Avoid midpoint/equidistant coincidences; refute alternatives explicitly.
*** T57 right (residual adjacent to endpoint). *** T58 HIT: residual BETWEEN crossings (not midpoint), crossing-count/midpoint/inward refuted -> fair & target dismissed residual. Recipe works (residual-between-crossings: 4/4 target wrong).
*** T59 HIT (4/5 in Grid transformation puzzles).
*** T60 HIT. Grid transformation puzzles CLOSED (5/5). Next: try same 'dismissed anomaly' trap in a different field (list functions? linguistics?).
T61: 1D list version also fooled target, but judged field = Grid transformation puzzles (closed). Abstract induction puzzles all one field.
T62 Rust right, T63 Ham-path count right, T64 Kotlin right, T65 Prolog right, T66 Erlang right, T67 coin rotation right, T68 shogi move count right. 32 turns left; 5 hits (field closed). Abstract induction = closed field.
