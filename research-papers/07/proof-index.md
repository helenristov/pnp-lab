# LockLab 07 · Coq declaration index

Use this index with [LockLab07Execution.v](LockLab07Execution/LockLab07Execution.v). Line numbers refer to this exact file. The report column gives the order of the corresponding Print Assumptions result in the [checker log](LockLab07Execution/results/coq.log). A blank cell means the command was not issued separately for that declaration. The checker processed the entire unit.

For the final implication, start with the [ExecutionBridge module](#executionbridge). See the [review guide](CHECKS.md) for the relation between this proof and actual solver calls.

## Modules

[GraphProof](#graphproof) | [ExtendProof](#extendproof) | [LockLabRepair](#locklabrepair) | [NativeRewrite](#nativerewrite) | [LockLabControl](#locklabcontrol) | [Joined](#joined) | [SourceDispatch](#sourcedispatch) | [TraversalRefinement](#traversalrefinement) | [RewriteRef](#rewriteref) | [WitnessRef](#witnessref) | [SourceLink](#sourcelink) | [NegativeApi](#negativeapi) | [NegativeRank](#negativerank) | [NegativeInitial](#negativeinitial) | [NegativeReduce](#negativereduce) | [NegativeExtend](#negativeextend) | [NegativeRepair](#negativerepair) | [NegativeSearch](#negativesearch) | [FallbackUnsat](#fallbackunsat) | [MemoryLink](#memorylink) | [PairLink](#pairlink) | [EngineLink](#enginelink) | [PackingLink](#packinglink) | [ReturnLink](#returnlink) | [ReduceLink](#reducelink) | [ExtendLink](#extendlink) | [SearchLink](#searchlink) | [AdapterLink](#adapterlink) | [ProductionLink](#productionlink) | [WitnessPath](#witnesspath) | [WitnessAdapter](#witnessadapter) | [WitnessPacked](#witnesspacked) | [WitnessReg](#witnessreg) | [WitnessRun](#witnessrun) | [ByteBridge](#bytebridge) | [LoaderBridge](#loaderbridge) | [ExtractBridge](#extractbridge) | [RankBridge](#rankbridge) | [RepairBridge](#repairbridge) | [StackBridge](#stackbridge) | [AdapterBridge](#adapterbridge) | [SolveBridge](#solvebridge) | [ExecutionBridge](#executionbridge)

## GraphProof

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `lt_then_le` | Lemma | [15](LockLab07Execution/LockLab07Execution.v#L15) |  |
| `le_then_lt` | Lemma | [21](LockLab07Execution/LockLab07Execution.v#L21) |  |
| `compare_total` | Lemma | [27](LockLab07Execution/LockLab07Execution.v#L27) |  |
| `compare_reverse` | Lemma | [38](LockLab07Execution/LockLab07Execution.v#L38) |  |
| `flipped` | Lemma | [51](LockLab07Execution/LockLab07Execution.v#L51) |  |
| `edge_true` | Lemma | [68](LockLab07Execution/LockLab07Execution.v#L68) |  |
| `path_true` | Lemma | [79](LockLab07Execution/LockLab07Execution.v#L79) |  |
| `base_forbids_conflict` | Theorem | [93](LockLab07Execution/LockLab07Execution.v#L93) |  |
| `polarity` | Lemma | [103](LockLab07Execution/LockLab07Execution.v#L103) |  |
| `order_gives_model` | Theorem | [110](LockLab07Execution/LockLab07Execution.v#L110) |  |
| `base_equivalence` | Theorem | [124](LockLab07Execution/LockLab07Execution.v#L124) | 1 |
| `input_implies_base` | Theorem | [148](LockLab07Execution/LockLab07Execution.v#L148) |  |
| `coverage_iff` | Theorem | [158](LockLab07Execution/LockLab07Execution.v#L158) | 2 |
| `certified_sat` | Theorem | [186](LockLab07Execution/LockLab07Execution.v#L186) | 3 |
| `certified_unsat` | Theorem | [192](LockLab07Execution/LockLab07Execution.v#L192) | 4 |

## ExtendProof

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `fits_compatible` | Lemma | [226](LockLab07Execution/LockLab07Execution.v#L226) |  |
| `fits_merge` | Lemma | [232](LockLab07Execution/LockLab07Execution.v#L232) |  |
| `fits_bit` | Lemma | [246](LockLab07Execution/LockLab07Execution.v#L246) |  |
| `dot_sum` | Lemma | [276](LockLab07Execution/LockLab07Execution.v#L276) |  |
| `dot_substitute` | Lemma | [285](LockLab07Execution/LockLab07Execution.v#L285) |  |
| `dot_zero` | Lemma | [298](LockLab07Execution/LockLab07Execution.v#L298) |  |
| `dot_singleton` | Lemma | [305](LockLab07Execution/LockLab07Execution.v#L305) |  |
| `row_sound` | Lemma | [343](LockLab07Execution/LockLab07Execution.v#L343) | 5 |
| `force_sound` | Lemma | [360](LockLab07Execution/LockLab07Execution.v#L360) | 6 |
| `dead_sound` | Lemma | [377](LockLab07Execution/LockLab07Execution.v#L377) | 7 |
| `propagation_exact` | Theorem | [397](LockLab07Execution/LockLab07Execution.v#L397) | 8 |
| `extension_exact` | Theorem | [420](LockLab07Execution/LockLab07Execution.v#L420) | 9 |

## LockLabRepair

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `refutation_sound` | Lemma | [468](LockLab07Execution/LockLab07Execution.v#L468) | 10 |
| `clauses_survive` | Lemma | [490](LockLab07Execution/LockLab07Execution.v#L490) | 11 |
| `guarded_images` | Theorem | [534](LockLab07Execution/LockLab07Execution.v#L534) | 12 |
| `commit_preserves_existence` | Theorem | [561](LockLab07Execution/LockLab07Execution.v#L561) | 13 |
| `chain_preserves_existence` | Theorem | [584](LockLab07Execution/LockLab07Execution.v#L584) | 14 |

## NativeRewrite

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `opp_value` | Lemma | [636](LockLab07Execution/LockLab07Execution.v#L636) |  |
| `unique_in` | Lemma | [639](LockLab07Execution/LockLab07Execution.v#L639) |  |
| `dropped` | Lemma | [642](LockLab07Execution/LockLab07Execution.v#L642) |  |
| `map_value` | Lemma | [652](LockLab07Execution/LockLab07Execution.v#L652) |  |
| `map_row` | Lemma | [659](LockLab07Execution/LockLab07Execution.v#L659) |  |
| `expansion_identity` | Theorem | [671](LockLab07Execution/LockLab07Execution.v#L671) | 15 |
| `copied` | Lemma | [692](LockLab07Execution/LockLab07Execution.v#L692) | 16 |
| `triple` | Lemma | [700](LockLab07Execution/LockLab07Execution.v#L700) |  |
| `resolved` | Lemma | [711](LockLab07Execution/LockLab07Execution.v#L711) | 17 |
| `edge_sound` | Lemma | [723](LockLab07Execution/LockLab07Execution.v#L723) | 18 |
| `path_sound` | Lemma | [737](LockLab07Execution/LockLab07Execution.v#L737) | 19 |
| `conflicting_paths` | Theorem | [747](LockLab07Execution/LockLab07Execution.v#L747) | 20 |
| `original_projects` | Theorem | [762](LockLab07Execution/LockLab07Execution.v#L762) | 21 |
| `rewrite_correct` | Theorem | [773](LockLab07Execution/LockLab07Execution.v#L773) | 22 |

## LockLabControl

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `retain_by_repair` | Lemma | [816](LockLab07Execution/LockLab07Execution.v#L816) | 23 |
| `retain_correct` | Lemma | [828](LockLab07Execution/LockLab07Execution.v#L828) |  |
| `drop_rank` | Lemma | [841](LockLab07Execution/LockLab07Execution.v#L841) | 24 |
| `search_total` | Theorem | [894](LockLab07Execution/LockLab07Execution.v#L894) | 25 |
| `full_solve_under_contracts` | Theorem | [954](LockLab07Execution/LockLab07Execution.v#L954) | 26 |

## Joined

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `trace_exact` | Lemma | [1017](LockLab07Execution/LockLab07Execution.v#L1017) | 27 |
| `trials_cover` | Lemma | [1031](LockLab07Execution/LockLab07Execution.v#L1031) | 28 |
| `children_valid` | Lemma | [1054](LockLab07Execution/LockLab07Execution.v#L1054) |  |
| `evidence_valid` | Theorem | [1088](LockLab07Execution/LockLab07Execution.v#L1088) | 29 |
| `gate_correct` | Lemma | [1135](LockLab07Execution/LockLab07Execution.v#L1135) | 30 |
| `prepared_correct` | Lemma | [1156](LockLab07Execution/LockLab07Execution.v#L1156) | 31 |
| `composition` | Theorem | [1168](LockLab07Execution/LockLab07Execution.v#L1168) | 32 |

## SourceDispatch

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `checker_exact` | Theorem | [1294](LockLab07Execution/LockLab07Execution.v#L1294) | 33 |
| `validation_exact` | Theorem | [1303](LockLab07Execution/LockLab07Execution.v#L1303) | 34 |
| `wrapper_exact` | Theorem | [1328](LockLab07Execution/LockLab07Execution.v#L1328) | 35 |
| `within_limits` | Theorem | [1342](LockLab07Execution/LockLab07Execution.v#L1342) | 36 |
| `answer_origin` | Theorem | [1353](LockLab07Execution/LockLab07Execution.v#L1353) | 37 |
| `decision_transfer` | Theorem | [1365](LockLab07Execution/LockLab07Execution.v#L1365) | 38 |

## TraversalRefinement

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `chain` | Lemma | [1404](LockLab07Execution/LockLab07Execution.v#L1404) |  |
| `enter` | Lemma | [1434](LockLab07Execution/LockLab07Execution.v#L1434) |  |
| `retire` | Lemma | [1463](LockLab07Execution/LockLab07Execution.v#L1463) |  |
| `first_sound` | Theorem | [1475](LockLab07Execution/LockLab07Execution.v#L1475) | 39 |
| `flood_sound` | Lemma | [1513](LockLab07Execution/LockLab07Execution.v#L1513) | 40 |
| `extend_valid` | Lemma | [1550](LockLab07Execution/LockLab07Execution.v#L1550) |  |
| `seed_in` | Lemma | [1577](LockLab07Execution/LockLab07Execution.v#L1577) |  |
| `reverse_sound` | Theorem | [1582](LockLab07Execution/LockLab07Execution.v#L1582) | 41 |
| `lower_le` | Lemma | [1608](LockLab07Execution/LockLab07Execution.v#L1608) |  |
| `ranks_from_events` | Theorem | [1622](LockLab07Execution/LockLab07Execution.v#L1622) | 42 |
| `traversal_binary` | Theorem | [1640](LockLab07Execution/LockLab07Execution.v#L1640) | 43 |
| `gate_sat` | Theorem | [1659](LockLab07Execution/LockLab07Execution.v#L1659) | 44 |
| `gate_unsat` | Theorem | [1675](LockLab07Execution/LockLab07Execution.v#L1675) | 45 |

## RewriteRef

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `parent_true` | Lemma | [1712](LockLab07Execution/LockLab07Execution.v#L1712) |  |
| `made_sound` | Lemma | [1719](LockLab07Execution/LockLab07Execution.v#L1719) | 46 |
| `mirror` | Lemma | [1736](LockLab07Execution/LockLab07Execution.v#L1736) |  |
| `reverse` | Lemma | [1738](LockLab07Execution/LockLab07Execution.v#L1738) |  |
| `graph_edge` | Lemma | [1740](LockLab07Execution/LockLab07Execution.v#L1740) | 47 |
| `keeps` | Lemma | [1755](LockLab07Execution/LockLab07Execution.v#L1755) |  |
| `grow_paths` | Lemma | [1787](LockLab07Execution/LockLab07Execution.v#L1787) |  |
| `keep_seen` | Lemma | [1794](LockLab07Execution/LockLab07Execution.v#L1794) |  |
| `mark` | Lemma | [1799](LockLab07Execution/LockLab07Execution.v#L1799) |  |
| `invariant` | Theorem | [1807](LockLab07Execution/LockLab07Execution.v#L1807) | 48 |
| `mismatch_unsat` | Theorem | [1844](LockLab07Execution/LockLab07Execution.v#L1844) | 49 |
| `traced_paths` | Theorem | [1862](LockLab07Execution/LockLab07Execution.v#L1862) | 50 |
| `traced_rewrite` | Theorem | [1870](LockLab07Execution/LockLab07Execution.v#L1870) | 51 |

## WitnessRef

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `sign_agrees` | Lemma | [1891](LockLab07Execution/LockLab07Execution.v#L1891) |  |
| `empty_spec` | Lemma | [1897](LockLab07Execution/LockLab07Execution.v#L1897) |  |
| `at_lit` | Lemma | [1914](LockLab07Execution/LockLab07Execution.v#L1914) |  |
| `to_graph` | Lemma | [1920](LockLab07Execution/LockLab07Execution.v#L1920) |  |
| `from_graph` | Lemma | [1938](LockLab07Execution/LockLab07Execution.v#L1938) |  |
| `graph_original` | Theorem | [1963](LockLab07Execution/LockLab07Execution.v#L1963) | 52 |
| `py_value` | Lemma | [1973](LockLab07Execution/LockLab07Execution.v#L1973) |  |
| `py_check` | Theorem | [1977](LockLab07Execution/LockLab07Execution.v#L1977) | 53 |
| `packed_row` | Lemma | [1995](LockLab07Execution/LockLab07Execution.v#L1995) | 54 |
| `packed_list` | Theorem | [2011](LockLab07Execution/LockLab07Execution.v#L2011) | 55 |
| `prepare_identity` | Theorem | [2025](LockLab07Execution/LockLab07Execution.v#L2025) | 56 |
| `prepare_rewrite` | Theorem | [2031](LockLab07Execution/LockLab07Execution.v#L2031) | 57 |
| `scan_correct` | Lemma | [2047](LockLab07Execution/LockLab07Execution.v#L2047) |  |
| `scan_prefix` | Lemma | [2056](LockLab07Execution/LockLab07Execution.v#L2056) |  |
| `accepted_key` | Theorem | [2062](LockLab07Execution/LockLab07Execution.v#L2062) | 58 |
| `expanded_key` | Theorem | [2069](LockLab07Execution/LockLab07Execution.v#L2069) | 59 |

## SourceLink

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `transport` | Lemma | [2117](LockLab07Execution/LockLab07Execution.v#L2117) | 60 |
| `wrapper_handoff` | Theorem | [2125](LockLab07Execution/LockLab07Execution.v#L2125) | 61 |

## NegativeApi

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `all_paths` | Lemma | [2241](LockLab07Execution/LockLab07Execution.v#L2241) | 62 |
| `code_origin` | Theorem | [2244](LockLab07Execution/LockLab07Execution.v#L2244) | 63 |
| `integer_contract` | Theorem | [2254](LockLab07Execution/LockLab07Execution.v#L2254) | 64 |
| `unsat_origin` | Theorem | [2257](LockLab07Execution/LockLab07Execution.v#L2257) | 65 |
| `no_false_negative` | Theorem | [2266](LockLab07Execution/LockLab07Execution.v#L2266) | 66 |

## NegativeRank

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `scan_exact` | Lemma | [2309](LockLab07Execution/LockLab07Execution.v#L2309) | 67 |
| `order_exact` | Lemma | [2343](LockLab07Execution/LockLab07Execution.v#L2343) |  |
| `rank_exact` | Theorem | [2359](LockLab07Execution/LockLab07Execution.v#L2359) | 68 |
| `fresh` | Theorem | [2374](LockLab07Execution/LockLab07Execution.v#L2374) | 69 |
| `count_bound` | Theorem | [2382](LockLab07Execution/LockLab07Execution.v#L2382) | 70 |
| `used_closed` | Theorem | [2399](LockLab07Execution/LockLab07Execution.v#L2399) | 71 |
| `zero_remainder` | Theorem | [2409](LockLab07Execution/LockLab07Execution.v#L2409) |  |
| `observed` | Lemma | [2418](LockLab07Execution/LockLab07Execution.v#L2418) |  |
| `zero_fill` | Lemma | [2428](LockLab07Execution/LockLab07Execution.v#L2428) | 72 |
| `rejection` | Theorem | [2445](LockLab07Execution/LockLab07Execution.v#L2445) | 73 |

## NegativeInitial

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `bit_dot` | Lemma | [2479](LockLab07Execution/LockLab07Execution.v#L2479) |  |
| `mask_dot` | Lemma | [2484](LockLab07Execution/LockLab07Execution.v#L2484) |  |
| `matching` | Lemma | [2495](LockLab07Execution/LockLab07Execution.v#L2495) |  |
| `member` | Lemma | [2507](LockLab07Execution/LockLab07Execution.v#L2507) |  |
| `append_one` | Lemma | [2514](LockLab07Execution/LockLab07Execution.v#L2514) |  |
| `witnessed` | Lemma | [2521](LockLab07Execution/LockLab07Execution.v#L2521) |  |
| `no_forbidden` | Lemma | [2541](LockLab07Execution/LockLab07Execution.v#L2541) | 74 |
| `parity_group` | Theorem | [2562](LockLab07Execution/LockLab07Execution.v#L2562) | 75 |
| `table_origin` | Lemma | [2583](LockLab07Execution/LockLab07Execution.v#L2583) |  |
| `table_parents` | Theorem | [2591](LockLab07Execution/LockLab07Execution.v#L2591) | 76 |
| `resolved` | Theorem | [2606](LockLab07Execution/LockLab07Execution.v#L2606) |  |
| `extract_sound` | Theorem | [2625](LockLab07Execution/LockLab07Execution.v#L2625) | 77 |
| `impossible_sound` | Lemma | [2649](LockLab07Execution/LockLab07Execution.v#L2649) | 78 |
| `one_failed` | Lemma | [2660](LockLab07Execution/LockLab07Execution.v#L2660) | 79 |
| `pairpass` | Theorem | [2684](LockLab07Execution/LockLab07Execution.v#L2684) | 80 |

## NegativeReduce

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `same` | Lemma | [2721](LockLab07Execution/LockLab07Execution.v#L2721) |  |
| `other` | Lemma | [2723](LockLab07Execution/LockLab07Execution.v#L2723) |  |
| `insert_sound` | Lemma | [2769](LockLab07Execution/LockLab07Execution.v#L2769) | 81 |
| `build_sound` | Lemma | [2787](LockLab07Execution/LockLab07Execution.v#L2787) | 82 |
| `delta_sum` | Lemma | [2808](LockLab07Execution/LockLab07Execution.v#L2808) |  |
| `single` | Lemma | [2814](LockLab07Execution/LockLab07Execution.v#L2814) |  |
| `fold_sound` | Lemma | [2824](LockLab07Execution/LockLab07Execution.v#L2824) | 83 |
| `vanish` | Lemma | [2841](LockLab07Execution/LockLab07Execution.v#L2841) |  |
| `initial_exact` | Lemma | [2853](LockLab07Execution/LockLab07Execution.v#L2853) |  |
| `tail_spec` | Lemma | [2860](LockLab07Execution/LockLab07Execution.v#L2860) |  |
| `affine` | Lemma | [2873](LockLab07Execution/LockLab07Execution.v#L2873) | 84 |
| `sweep_step` | Lemma | [2913](LockLab07Execution/LockLab07Execution.v#L2913) | 85 |
| `sweep_sound` | Lemma | [2963](LockLab07Execution/LockLab07Execution.v#L2963) | 86 |
| `whole` | Lemma | [2987](LockLab07Execution/LockLab07Execution.v#L2987) |  |
| `reduce_sound` | Theorem | [3001](LockLab07Execution/LockLab07Execution.v#L3001) | 87 |
| `reduce_bounds` | Theorem | [3011](LockLab07Execution/LockLab07Execution.v#L3011) | 88 |
| `reduce_fresh` | Theorem | [3017](LockLab07Execution/LockLab07Execution.v#L3017) | 89 |

## NegativeExtend

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `conflict_dead` | Lemma | [3071](LockLab07Execution/LockLab07Execution.v#L3071) |  |
| `merge_exact` | Lemma | [3081](LockLab07Execution/LockLab07Execution.v#L3081) | 90 |
| `rem_true` | Lemma | [3100](LockLab07Execution/LockLab07Execution.v#L3100) |  |
| `force_keeps` | Lemma | [3111](LockLab07Execution/LockLab07Execution.v#L3111) |  |
| `force_back` | Lemma | [3129](LockLab07Execution/LockLab07Execution.v#L3129) |  |
| `scan_keeps` | Lemma | [3171](LockLab07Execution/LockLab07Execution.v#L3171) | 91 |
| `drain_keeps` | Lemma | [3186](LockLab07Execution/LockLab07Execution.v#L3186) | 92 |
| `extend_keeps` | Theorem | [3196](LockLab07Execution/LockLab07Execution.v#L3196) | 93 |
| `scan_back` | Lemma | [3213](LockLab07Execution/LockLab07Execution.v#L3213) |  |
| `drain_back` | Lemma | [3225](LockLab07Execution/LockLab07Execution.v#L3225) |  |
| `run_back` | Lemma | [3235](LockLab07Execution/LockLab07Execution.v#L3235) |  |
| `extend_back` | Theorem | [3249](LockLab07Execution/LockLab07Execution.v#L3249) | 94 |
| `bits_of` | Lemma | [3253](LockLab07Execution/LockLab07Execution.v#L3253) |  |
| `extend_sub` | Theorem | [3266](LockLab07Execution/LockLab07Execution.v#L3266) | 95 |
| `only_neq` | Lemma | [3286](LockLab07Execution/LockLab07Execution.v#L3286) |  |
| `units_keep_from` | Lemma | [3292](LockLab07Execution/LockLab07Execution.v#L3292) |  |
| `units_keep` | Theorem | [3321](LockLab07Execution/LockLab07Execution.v#L3321) | 96 |
| `watch_from_rows` | Theorem | [3338](LockLab07Execution/LockLab07Execution.v#L3338) | 97 |
| `request_projection` | Lemma | [3352](LockLab07Execution/LockLab07Execution.v#L3352) | 98 |
| `canonical_writes` | Lemma | [3363](LockLab07Execution/LockLab07Execution.v#L3363) | 99 |

## NegativeRepair

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `sub_refl` | Lemma | [3393](LockLab07Execution/LockLab07Execution.v#L3393) |  |
| `trans` | Lemma | [3395](LockLab07Execution/LockLab07Execution.v#L3395) |  |
| `picked` | Lemma | [3399](LockLab07Execution/LockLab07Execution.v#L3399) |  |
| `pick_fit` | Lemma | [3401](LockLab07Execution/LockLab07Execution.v#L3401) |  |
| `refute_excludes` | Lemma | [3447](LockLab07Execution/LockLab07Execution.v#L3447) | 100 |
| `failure_preimage` | Lemma | [3470](LockLab07Execution/LockLab07Execution.v#L3470) | 101 |
| `passed_preserves` | Lemma | [3488](LockLab07Execution/LockLab07Execution.v#L3488) |  |
| `scan_preserves` | Lemma | [3511](LockLab07Execution/LockLab07Execution.v#L3511) | 102 |
| `keeps_bits` | Lemma | [3531](LockLab07Execution/LockLab07Execution.v#L3531) | 103 |
| `hits_target` | Lemma | [3542](LockLab07Execution/LockLab07Execution.v#L3542) | 104 |
| `repair_image` | Theorem | [3564](LockLab07Execution/LockLab07Execution.v#L3564) | 105 |
| `fresh_from_extensions` | Lemma | [3600](LockLab07Execution/LockLab07Execution.v#L3600) | 106 |
| `try_retains` | Theorem | [3612](LockLab07Execution/LockLab07Execution.v#L3612) | 107 |
| `try_preserves` | Theorem | [3619](LockLab07Execution/LockLab07Execution.v#L3619) | 108 |

## NegativeSearch

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `dot_bit` | Lemma | [3682](LockLab07Execution/LockLab07Execution.v#L3682) |  |
| `ask_fits` | Lemma | [3688](LockLab07Execution/LockLab07Execution.v#L3688) |  |
| `append_db` | Lemma | [3693](LockLab07Execution/LockLab07Execution.v#L3693) |  |
| `narrower` | Lemma | [3722](LockLab07Execution/LockLab07Execution.v#L3722) |  |
| `trial_choice` | Lemma | [3726](LockLab07Execution/LockLab07Execution.v#L3726) | 109 |
| `trials_cover` | Lemma | [3734](LockLab07Execution/LockLab07Execution.v#L3734) | 110 |
| `new_links` | Lemma | [3747](LockLab07Execution/LockLab07Execution.v#L3747) | 111 |
| `request_preserves` | Lemma | [3759](LockLab07Execution/LockLab07Execution.v#L3759) |  |
| `iter_local` | Lemma | [3791](LockLab07Execution/LockLab07Execution.v#L3791) |  |
| `iter_preserves` | Lemma | [3793](LockLab07Execution/LockLab07Execution.v#L3793) | 112 |
| `sibling_isolation` | Theorem | [3821](LockLab07Execution/LockLab07Execution.v#L3821) | 113 |
| `reject_empty` | Theorem | [3830](LockLab07Execution/LockLab07Execution.v#L3830) | 114 |

## FallbackUnsat

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `logical_rows` | Lemma | [3870](LockLab07Execution/LockLab07Execution.v#L3870) |  |
| `prefix` | Lemma | [3883](LockLab07Execution/LockLab07Execution.v#L3883) |  |
| `extract_back` | Lemma | [3889](LockLab07Execution/LockLab07Execution.v#L3889) |  |
| `extract_scope` | Lemma | [3898](LockLab07Execution/LockLab07Execution.v#L3898) | 115 |
| `call_preserves` | Lemma | [3910](LockLab07Execution/LockLab07Execution.v#L3910) | 116 |
| `call_fixed` | Lemma | [3920](LockLab07Execution/LockLab07Execution.v#L3920) |  |
| `back` | Lemma | [3925](LockLab07Execution/LockLab07Execution.v#L3925) |  |
| `call_frame` | Lemma | [3927](LockLab07Execution/LockLab07Execution.v#L3927) |  |
| `no_end` | Lemma | [3934](LockLab07Execution/LockLab07Execution.v#L3934) |  |
| `commitment` | Lemma | [3943](LockLab07Execution/LockLab07Execution.v#L3943) | 117 |
| `search_excludes` | Theorem | [3959](LockLab07Execution/LockLab07Execution.v#L3959) | 118 |
| `probe_trial` | Lemma | [3971](LockLab07Execution/LockLab07Execution.v#L3971) |  |
| `side_failed` | Lemma | [3981](LockLab07Execution/LockLab07Execution.v#L3981) |  |
| `matched_trace` | Lemma | [4000](LockLab07Execution/LockLab07Execution.v#L4000) | 119 |
| `after_excludes` | Lemma | [4018](LockLab07Execution/LockLab07Execution.v#L4018) | 120 |
| `solve_excludes` | Theorem | [4044](LockLab07Execution/LockLab07Execution.v#L4044) | 121 |
| `reply_excludes` | Lemma | [4069](LockLab07Execution/LockLab07Execution.v#L4069) | 122 |
| `no_false_unsat` | Theorem | [4091](LockLab07Execution/LockLab07Execution.v#L4091) | 123 |
| `uniform_exclusion` | Theorem | [4104](LockLab07Execution/LockLab07Execution.v#L4104) | 124 |

## MemoryLink

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `row2_bits` | Lemma | [4141](LockLab07Execution/LockLab07Execution.v#L4141) |  |
| `append_bounded` | Lemma | [4148](LockLab07Execution/LockLab07Execution.v#L4148) |  |
| `row2_bounded` | Lemma | [4154](LockLab07Execution/LockLab07Execution.v#L4154) |  |
| `table` | Lemma | [4171](LockLab07Execution/LockLab07Execution.v#L4171) |  |
| `slots_bounded` | Lemma | [4178](LockLab07Execution/LockLab07Execution.v#L4178) |  |
| `extraction` | Theorem | [4204](LockLab07Execution/LockLab07Execution.v#L4204) | 125 |
| `registered_larger` | Lemma | [4225](LockLab07Execution/LockLab07Execution.v#L4225) |  |
| `reuse` | Lemma | [4232](LockLab07Execution/LockLab07Execution.v#L4232) | 126 |
| `refute_map` | Lemma | [4245](LockLab07Execution/LockLab07Execution.v#L4245) |  |
| `scan_map` | Lemma | [4251](LockLab07Execution/LockLab07Execution.v#L4251) |  |
| `repair_map` | Lemma | [4262](LockLab07Execution/LockLab07Execution.v#L4262) |  |
| `attempt_map` | Lemma | [4271](LockLab07Execution/LockLab07Execution.v#L4271) | 127 |

## PairLink

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `simulation` | Lemma | [4334](LockLab07Execution/LockLab07Execution.v#L4334) | 128 |

## EngineLink

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `tail` | Lemma | [4418](LockLab07Execution/LockLab07Execution.v#L4418) |  |
| `pair_loop` | Lemma | [4424](LockLab07Execution/LockLab07Execution.v#L4424) | 129 |
| `after` | Lemma | [4436](LockLab07Execution/LockLab07Execution.v#L4436) |  |
| `layout` | Lemma | [4445](LockLab07Execution/LockLab07Execution.v#L4445) |  |
| `solve_refines` | Theorem | [4447](LockLab07Execution/LockLab07Execution.v#L4447) | 130 |

## PackingLink

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `plane_tag` | Lemma | [4483](LockLab07Execution/LockLab07Execution.v#L4483) |  |
| `plane_next` | Lemma | [4488](LockLab07Execution/LockLab07Execution.v#L4488) |  |
| `plane_less` | Lemma | [4495](LockLab07Execution/LockLab07Execution.v#L4495) |  |
| `plane_key` | Lemma | [4502](LockLab07Execution/LockLab07Execution.v#L4502) |  |
| `unique_slot` | Lemma | [4521](LockLab07Execution/LockLab07Execution.v#L4521) | 131 |
| `set_get` | Lemma | [4538](LockLab07Execution/LockLab07Execution.v#L4538) |  |
| `set_other` | Lemma | [4545](LockLab07Execution/LockLab07Execution.v#L4545) |  |
| `push_refines` | Lemma | [4567](LockLab07Execution/LockLab07Execution.v#L4567) | 132 |
| `put_clean` | Lemma | [4585](LockLab07Execution/LockLab07Execution.v#L4585) |  |
| `put_cell` | Lemma | [4592](LockLab07Execution/LockLab07Execution.v#L4592) |  |
| `accumulate` | Lemma | [4603](LockLab07Execution/LockLab07Execution.v#L4603) | 133 |
| `equivalent` | Lemma | [4622](LockLab07Execution/LockLab07Execution.v#L4622) | 134 |
| `row_frame` | Lemma | [4632](LockLab07Execution/LockLab07Execution.v#L4632) |  |
| `loc` | Lemma | [4650](LockLab07Execution/LockLab07Execution.v#L4650) |  |
| `export_reads` | Lemma | [4657](LockLab07Execution/LockLab07Execution.v#L4657) |  |
| `export_other` | Lemma | [4668](LockLab07Execution/LockLab07Execution.v#L4668) |  |
| `emit_exact` | Lemma | [4691](LockLab07Execution/LockLab07Execution.v#L4691) |  |
| `emit_frame` | Lemma | [4698](LockLab07Execution/LockLab07Execution.v#L4698) |  |
| `earlier` | Lemma | [4705](LockLab07Execution/LockLab07Execution.v#L4705) | 135 |
| `reads` | Lemma | [4714](LockLab07Execution/LockLab07Execution.v#L4714) | 136 |
| `in_range` | Lemma | [4740](LockLab07Execution/LockLab07Execution.v#L4740) |  |
| `packed` | Theorem | [4769](LockLab07Execution/LockLab07Execution.v#L4769) | 137 |
| `bounded` | Theorem | [4775](LockLab07Execution/LockLab07Execution.v#L4775) | 138 |

## ReturnLink

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `step_simulates` | Lemma | [4823](LockLab07Execution/LockLab07Execution.v#L4823) | 139 |
| `python_agrees` | Lemma | [5152](LockLab07Execution/LockLab07Execution.v#L5152) | 140 |
| `member_in` | Lemma | [5159](LockLab07Execution/LockLab07Execution.v#L5159) |  |
| `certificate_checked` | Theorem | [5171](LockLab07Execution/LockLab07Execution.v#L5171) | 141 |
| `any_prefix` | Theorem | [5182](LockLab07Execution/LockLab07Execution.v#L5182) | 142 |
| `public_trace` | Theorem | [5203](LockLab07Execution/LockLab07Execution.v#L5203) | 143 |
| `public_unsat` | Theorem | [5219](LockLab07Execution/LockLab07Execution.v#L5219) | 144 |

## ReduceLink

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `index_spec` | Lemma | [5256](LockLab07Execution/LockLab07Execution.v#L5256) | 145 |
| `no_index` | Lemma | [5286](LockLab07Execution/LockLab07Execution.v#L5286) |  |
| `top_at` | Lemma | [5291](LockLab07Execution/LockLab07Execution.v#L5291) |  |
| `low_at` | Lemma | [5297](LockLab07Execution/LockLab07Execution.v#L5297) |  |
| `empty_is_zero` | Lemma | [5305](LockLab07Execution/LockLab07Execution.v#L5305) |  |
| `sum_bound` | Lemma | [5312](LockLab07Execution/LockLab07Execution.v#L5312) |  |
| `drop_bound` | Lemma | [5318](LockLab07Execution/LockLab07Execution.v#L5318) |  |
| `reset_ok` | Lemma | [5335](LockLab07Execution/LockLab07Execution.v#L5335) |  |
| `high_bound` | Lemma | [5337](LockLab07Execution/LockLab07Execution.v#L5337) |  |
| `mark_ok` | Lemma | [5342](LockLab07Execution/LockLab07Execution.v#L5342) | 146 |
| `high_nonzero` | Lemma | [5369](LockLab07Execution/LockLab07Execution.v#L5369) |  |
| `insert_trace` | Lemma | [5376](LockLab07Execution/LockLab07Execution.v#L5376) | 147 |
| `parity_dot` | Lemma | [5415](LockLab07Execution/LockLab07Execution.v#L5415) |  |
| `build_trace` | Lemma | [5429](LockLab07Execution/LockLab07Execution.v#L5429) | 148 |
| `mark_correspond` | Lemma | [5447](LockLab07Execution/LockLab07Execution.v#L5447) |  |
| `marks_bound` | Lemma | [5452](LockLab07Execution/LockLab07Execution.v#L5452) |  |
| `same_low` | Lemma | [5460](LockLab07Execution/LockLab07Execution.v#L5460) |  |
| `same_xor` | Lemma | [5465](LockLab07Execution/LockLab07Execution.v#L5465) |  |
| `fold_trace` | Lemma | [5475](LockLab07Execution/LockLab07Execution.v#L5475) | 149 |
| `slots` | Lemma | [5497](LockLab07Execution/LockLab07Execution.v#L5497) |  |
| `coeff_put` | Lemma | [5504](LockLab07Execution/LockLab07Execution.v#L5504) |  |
| `remove_subset` | Lemma | [5512](LockLab07Execution/LockLab07Execution.v#L5512) |  |
| `start_fold` | Lemma | [5518](LockLab07Execution/LockLab07Execution.v#L5518) |  |
| `sweep_trace` | Lemma | [5551](LockLab07Execution/LockLab07Execution.v#L5551) | 150 |
| `refines` | Theorem | [5591](LockLab07Execution/LockLab07Execution.v#L5591) | 151 |
| `insert_returns` | Lemma | [5610](LockLab07Execution/LockLab07Execution.v#L5610) |  |
| `build_returns` | Lemma | [5639](LockLab07Execution/LockLab07Execution.v#L5639) |  |
| `enough_init` | Lemma | [5655](LockLab07Execution/LockLab07Execution.v#L5655) |  |
| `low_lt` | Lemma | [5657](LockLab07Execution/LockLab07Execution.v#L5657) |  |
| `at_end` | Lemma | [5662](LockLab07Execution/LockLab07Execution.v#L5662) |  |
| `advance` | Lemma | [5667](LockLab07Execution/LockLab07Execution.v#L5667) |  |
| `fold_returns` | Lemma | [5680](LockLab07Execution/LockLab07Execution.v#L5680) |  |
| `sweep_returns` | Lemma | [5690](LockLab07Execution/LockLab07Execution.v#L5690) |  |
| `complete` | Theorem | [5702](LockLab07Execution/LockLab07Execution.v#L5702) | 152 |

## ExtendLink

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `represented` | Lemma | [5741](LockLab07Execution/LockLab07Execution.v#L5741) |  |
| `as_request` | Lemma | [5743](LockLab07Execution/LockLab07Execution.v#L5743) |  |
| `unmasked` | Lemma | [5745](LockLab07Execution/LockLab07Execution.v#L5745) | 153 |
| `same_on` | Lemma | [5751](LockLab07Execution/LockLab07Execution.v#L5751) |  |
| `read_raw` | Lemma | [5771](LockLab07Execution/LockLab07Execution.v#L5771) |  |
| `merge_bits` | Lemma | [5777](LockLab07Execution/LockLab07Execution.v#L5777) | 154 |
| `row_bits` | Lemma | [5802](LockLab07Execution/LockLab07Execution.v#L5802) | 155 |
| `addr_step` | Lemma | [5821](LockLab07Execution/LockLab07Execution.v#L5821) |  |
| `addr_equal` | Lemma | [5826](LockLab07Execution/LockLab07Execution.v#L5826) | 156 |
| `pushes_ok` | Lemma | [5847](LockLab07Execution/LockLab07Execution.v#L5847) |  |
| `load_view` | Lemma | [5856](LockLab07Execution/LockLab07Execution.v#L5856) | 157 |
| `count_one` | Lemma | [5876](LockLab07Execution/LockLab07Execution.v#L5876) |  |
| `count_more` | Lemma | [5885](LockLab07Execution/LockLab07Execution.v#L5885) |  |
| `scan_refines` | Lemma | [5909](LockLab07Execution/LockLab07Execution.v#L5909) | 158 |
| `clears` | Lemma | [5954](LockLab07Execution/LockLab07Execution.v#L5954) |  |
| `pending_refines` | Lemma | [5962](LockLab07Execution/LockLab07Execution.v#L5962) | 159 |
| `round_refines` | Lemma | [5981](LockLab07Execution/LockLab07Execution.v#L5981) |  |
| `execute_refines` | Theorem | [6008](LockLab07Execution/LockLab07Execution.v#L6008) | 160 |
| `call_refines` | Theorem | [6038](LockLab07Execution/LockLab07Execution.v#L6038) | 161 |
| `unit_bits` | Lemma | [6062](LockLab07Execution/LockLab07Execution.v#L6062) |  |
| `unit_loop` | Lemma | [6088](LockLab07Execution/LockLab07Execution.v#L6088) | 162 |
| `units_refine` | Theorem | [6113](LockLab07Execution/LockLab07Execution.v#L6113) | 163 |

## SearchLink

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `stored_known` | Lemma | [6158](LockLab07Execution/LockLab07Execution.v#L6158) |  |
| `both_info` | Lemma | [6163](LockLab07Execution/LockLab07Execution.v#L6163) |  |
| `same_common` | Lemma | [6172](LockLab07Execution/LockLab07Execution.v#L6172) | 164 |
| `union_bit` | Lemma | [6179](LockLab07Execution/LockLab07Execution.v#L6179) | 165 |
| `link_origin` | Lemma | [6185](LockLab07Execution/LockLab07Execution.v#L6185) | 166 |
| `adds_sound` | Lemma | [6207](LockLab07Execution/LockLab07Execution.v#L6207) | 167 |
| `successful` | Lemma | [6308](LockLab07Execution/LockLab07Execution.v#L6308) |  |
| `skipped` | Lemma | [6315](LockLab07Execution/LockLab07Execution.v#L6315) |  |
| `advance` | Lemma | [6321](LockLab07Execution/LockLab07Execution.v#L6321) |  |
| `erase_walk` | Theorem | [6329](LockLab07Execution/LockLab07Execution.v#L6329) | 168 |
| `cap_valid` | Lemma | [6358](LockLab07Execution/LockLab07Execution.v#L6358) |  |
| `probe_summary` | Lemma | [6365](LockLab07Execution/LockLab07Execution.v#L6365) | 169 |
| `round_summary` | Theorem | [6379](LockLab07Execution/LockLab07Execution.v#L6379) | 170 |
| `erase_run` | Theorem | [6392](LockLab07Execution/LockLab07Execution.v#L6392) |  |
| `negative_refines` | Theorem | [6406](LockLab07Execution/LockLab07Execution.v#L6406) | 171 |
| `negative_run` | Theorem | [6411](LockLab07Execution/LockLab07Execution.v#L6411) | 172 |

## AdapterLink

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `pads` | Lemma | [6455](LockLab07Execution/LockLab07Execution.v#L6455) |  |
| `without_case` | Lemma | [6466](LockLab07Execution/LockLab07Execution.v#L6466) |  |
| `pair_made` | Lemma | [6472](LockLab07Execution/LockLab07Execution.v#L6472) | 173 |
| `origins` | Theorem | [6511](LockLab07Execution/LockLab07Execution.v#L6511) | 174 |
| `endpoint_spec` | Lemma | [6534](LockLab07Execution/LockLab07Execution.v#L6534) |  |
| `graph_spec` | Lemma | [6542](LockLab07Execution/LockLab07Execution.v#L6542) | 175 |
| `sign` | Lemma | [6554](LockLab07Execution/LockLab07Execution.v#L6554) |  |
| `recorded` | Lemma | [6580](LockLab07Execution/LockLab07Execution.v#L6580) |  |
| `defined` | Lemma | [6582](LockLab07Execution/LockLab07Execution.v#L6582) |  |
| `advance` | Lemma | [6615](LockLab07Execution/LockLab07Execution.v#L6615) |  |
| `stack_trace` | Theorem | [6627](LockLab07Execution/LockLab07Execution.v#L6627) | 176 |
| `gather_app` | Lemma | [6702](LockLab07Execution/LockLab07Execution.v#L6702) |  |
| `insert_end` | Lemma | [6708](LockLab07Execution/LockLab07Execution.v#L6708) |  |
| `dictionary` | Theorem | [6719](LockLab07Execution/LockLab07Execution.v#L6719) | 177 |
| `sign_row` | Lemma | [6733](LockLab07Execution/LockLab07Execution.v#L6733) |  |
| `emitted` | Theorem | [6739](LockLab07Execution/LockLab07Execution.v#L6739) | 178 |
| `no_missing_lookup` | Theorem | [6747](LockLab07Execution/LockLab07Execution.v#L6747) | 179 |
| `fallback` | Theorem | [6769](LockLab07Execution/LockLab07Execution.v#L6769) | 180 |

## ProductionLink

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `call_ok` | Lemma | [6813](LockLab07Execution/LockLab07Execution.v#L6813) | 181 |
| `exit_ok` | Lemma | [6820](LockLab07Execution/LockLab07Execution.v#L6820) |  |
| `commit_ok` | Lemma | [6829](LockLab07Execution/LockLab07Execution.v#L6829) | 182 |
| `search_ok` | Lemma | [6837](LockLab07Execution/LockLab07Execution.v#L6837) | 183 |
| `engine_corresponds` | Theorem | [6849](LockLab07Execution/LockLab07Execution.v#L6849) | 184 |
| `observer` | Lemma | [6868](LockLab07Execution/LockLab07Execution.v#L6868) | 185 |
| `ordinary` | Lemma | [6884](LockLab07Execution/LockLab07Execution.v#L6884) |  |
| `backend_corresponds` | Theorem | [6889](LockLab07Execution/LockLab07Execution.v#L6889) | 186 |
| `correspondence` | Theorem | [6919](LockLab07Execution/LockLab07Execution.v#L6919) | 187 |
| `sound_after_decline` | Theorem | [6928](LockLab07Execution/LockLab07Execution.v#L6928) | 188 |

## WitnessPath

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `address_number` | Lemma | [7041](LockLab07Execution/LockLab07Execution.v#L7041) |  |
| `same_pc` | Lemma | [7043](LockLab07Execution/LockLab07Execution.v#L7043) |  |
| `tick_step` | Lemma | [7060](LockLab07Execution/LockLab07Execution.v#L7060) | 189 |
| `follow_reaches` | Lemma | [7081](LockLab07Execution/LockLab07Execution.v#L7081) | 190 |
| `computed` | Lemma | [7106](LockLab07Execution/LockLab07Execution.v#L7106) | 191 |
| `unsat_reachable` | Theorem | [7109](LockLab07Execution/LockLab07Execution.v#L7109) | 192 |

## WitnessAdapter

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `unchanged` | Theorem | [7131](LockLab07Execution/LockLab07Execution.v#L7131) | 193 |

## WitnessPacked

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `fields` | Lemma | [7179](LockLab07Execution/LockLab07Execution.v#L7179) |  |
| `three` | Lemma | [7194](LockLab07Execution/LockLab07Execution.v#L7194) |  |
| `split_row` | Lemma | [7211](LockLab07Execution/LockLab07Execution.v#L7211) |  |
| `normalized` | Lemma | [7215](LockLab07Execution/LockLab07Execution.v#L7215) |  |
| `sample_pack` | Theorem | [7224](LockLab07Execution/LockLab07Execution.v#L7224) | 194 |

## WitnessReg

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `fresh` | Lemma | [7270](LockLab07Execution/LockLab07Execution.v#L7270) |  |
| `units` | Lemma | [7297](LockLab07Execution/LockLab07Execution.v#L7297) | 195 |
| `load` | Lemma | [7316](LockLab07Execution/LockLab07Execution.v#L7316) |  |
| `known` | Lemma | [7327](LockLab07Execution/LockLab07Execution.v#L7327) |  |
| `stored` | Lemma | [7332](LockLab07Execution/LockLab07Execution.v#L7332) |  |
| `bad` | Lemma | [7342](LockLab07Execution/LockLab07Execution.v#L7342) | 196 |

## WitnessRun

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `written` | Lemma | [7383](LockLab07Execution/LockLab07Execution.v#L7383) |  |
| `one_call` | Lemma | [7390](LockLab07Execution/LockLab07Execution.v#L7390) | 197 |
| `sample_backend` | Lemma | [7418](LockLab07Execution/LockLab07Execution.v#L7418) |  |
| `inhabited` | Theorem | [7427](LockLab07Execution/LockLab07Execution.v#L7427) | 198 |
| `through_model` | Corollary | [7446](LockLab07Execution/LockLab07Execution.v#L7446) | 199 |

## ByteBridge

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `unifiedStep0` | Lemma | [7595](LockLab07Execution/LockLab07Execution.v#L7595) |  |
| `unifiedStep1` | Lemma | [7599](LockLab07Execution/LockLab07Execution.v#L7599) |  |
| `unifiedStep2` | Lemma | [7603](LockLab07Execution/LockLab07Execution.v#L7603) |  |
| `nativeStep0` | Lemma | [7607](LockLab07Execution/LockLab07Execution.v#L7607) |  |
| `nativeStep1` | Lemma | [7611](LockLab07Execution/LockLab07Execution.v#L7611) |  |
| `nativeStep2` | Lemma | [7615](LockLab07Execution/LockLab07Execution.v#L7615) |  |
| `compute_path` | Theorem | [7619](LockLab07Execution/LockLab07Execution.v#L7619) | 200 |
| `route_limit` | Lemma | [7646](LockLab07Execution/LockLab07Execution.v#L7646) |  |
| `routing` | Theorem | [7648](LockLab07Execution/LockLab07Execution.v#L7648) |  |
| `exact_run` | Theorem | [7651](LockLab07Execution/LockLab07Execution.v#L7651) | 201 |
| `bounds` | Theorem | [7668](LockLab07Execution/LockLab07Execution.v#L7668) | 202 |
| `forwarded` | Theorem | [7671](LockLab07Execution/LockLab07Execution.v#L7671) | 203 |

## LoaderBridge

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `checked` | Theorem | [7818](LockLab07Execution/LockLab07Execution.v#L7818) | 204 |
| `compatible` | Lemma | [7820](LockLab07Execution/LockLab07Execution.v#L7820) |  |
| `nextprefix` | Lemma | [7871](LockLab07Execution/LockLab07Execution.v#L7871) |  |
| `preserve` | Lemma | [7876](LockLab07Execution/LockLab07Execution.v#L7876) |  |
| `status_preserved` | Lemma | [7894](LockLab07Execution/LockLab07Execution.v#L7894) |  |
| `exact_path` | Theorem | [7905](LockLab07Execution/LockLab07Execution.v#L7905) | 205 |
| `every_unsat` | Theorem | [7915](LockLab07Execution/LockLab07Execution.v#L7915) | 206 |
| `readback_from` | Lemma | [7927](LockLab07Execution/LockLab07Execution.v#L7927) |  |
| `readback_exact` | Theorem | [7934](LockLab07Execution/LockLab07Execution.v#L7934) | 207 |
| `blocks` | Lemma | [7970](LockLab07Execution/LockLab07Execution.v#L7970) | 208 |
| `consume_ok` | Lemma | [7990](LockLab07Execution/LockLab07Execution.v#L7990) |  |
| `execute_block` | Lemma | [7999](LockLab07Execution/LockLab07Execution.v#L7999) |  |
| `test_reached` | Theorem | [8016](LockLab07Execution/LockLab07Execution.v#L8016) | 209 |
| `false_reachable` | Theorem | [8031](LockLab07Execution/LockLab07Execution.v#L8031) | 210 |

## ExtractBridge

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `unique` | Lemma | [8084](LockLab07Execution/LockLab07Execution.v#L8084) |  |
| `updated` | Lemma | [8089](LockLab07Execution/LockLab07Execution.v#L8089) |  |
| `no_high_bits` | Lemma | [8101](LockLab07Execution/LockLab07Execution.v#L8101) | 211 |
| `hit` | Lemma | [8113](LockLab07Execution/LockLab07Execution.v#L8113) |  |
| `covering` | Lemma | [8118](LockLab07Execution/LockLab07Execution.v#L8118) | 213 |
| `active` | Lemma | [8131](LockLab07Execution/LockLab07Execution.v#L8131) |  |
| `support_xor` | Lemma | [8143](LockLab07Execution/LockLab07Execution.v#L8143) | 212 |
| `unpack` | Lemma | [8155](LockLab07Execution/LockLab07Execution.v#L8155) |  |
| `adjacent` | Lemma | [8168](LockLab07Execution/LockLab07Execution.v#L8168) |  |
| `pair_hits` | Lemma | [8175](LockLab07Execution/LockLab07Execution.v#L8175) | 214 |
| `reads` | Lemma | [8194](LockLab07Execution/LockLab07Execution.v#L8194) | 215 |
| `push_ok` | Lemma | [8204](LockLab07Execution/LockLab07Execution.v#L8204) |  |
| `older` | Lemma | [8226](LockLab07Execution/LockLab07Execution.v#L8226) |  |
| `emit_ok` | Lemma | [8233](LockLab07Execution/LockLab07Execution.v#L8233) | 216 |
| `prefix_emit` | Lemma | [8273](LockLab07Execution/LockLab07Execution.v#L8273) |  |
| `triples_ok` | Lemma | [8282](LockLab07Execution/LockLab07Execution.v#L8282) | 217 |
| `extraction` | Theorem | [8298](LockLab07Execution/LockLab07Execution.v#L8298) | 218 |

## RankBridge

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `nz` | Lemma | [8352](LockLab07Execution/LockLab07Execution.v#L8352) |  |
| `off` | Lemma | [8358](LockLab07Execution/LockLab07Execution.v#L8358) |  |
| `rejected` | Lemma | [8362](LockLab07Execution/LockLab07Execution.v#L8362) | 219 |
| `register` | Lemma | [8377](LockLab07Execution/LockLab07Execution.v#L8377) |  |
| `used_range` | Lemma | [8387](LockLab07Execution/LockLab07Execution.v#L8387) |  |
| `closed_case` | Theorem | [8397](LockLab07Execution/LockLab07Execution.v#L8397) | 220 |
| `xor_on` | Lemma | [8410](LockLab07Execution/LockLab07Execution.v#L8410) |  |
| `hit_ok` | Lemma | [8414](LockLab07Execution/LockLab07Execution.v#L8414) |  |
| `rest_ok` | Lemma | [8431](LockLab07Execution/LockLab07Execution.v#L8431) |  |
| `scan` | Lemma | [8440](LockLab07Execution/LockLab07Execution.v#L8440) |  |
| `active_ok` | Lemma | [8467](LockLab07Execution/LockLab07Execution.v#L8467) | 221 |
| `drops_one` | Lemma | [8479](LockLab07Execution/LockLab07Execution.v#L8479) | 222 |
| `writes` | Theorem | [8497](LockLab07Execution/LockLab07Execution.v#L8497) | 223 |
| `ranked` | Theorem | [8509](LockLab07Execution/LockLab07Execution.v#L8509) | 224 |
| `in_bounds` | Theorem | [8515](LockLab07Execution/LockLab07Execution.v#L8515) | 225 |
| `length_bound` | Theorem | [8522](LockLab07Execution/LockLab07Execution.v#L8522) | 226 |
| `positions` | Lemma | [8527](LockLab07Execution/LockLab07Execution.v#L8527) |  |
| `pop_count` | Theorem | [8535](LockLab07Execution/LockLab07Execution.v#L8535) | 227 |
| `rank_zero` | Lemma | [8545](LockLab07Execution/LockLab07Execution.v#L8545) |  |
| `stops` | Theorem | [8556](LockLab07Execution/LockLab07Execution.v#L8556) | 229 |
| `stop_after_loop` | Theorem | [8574](LockLab07Execution/LockLab07Execution.v#L8574) | 228 |

## RepairBridge

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `detected` | Lemma | [8607](LockLab07Execution/LockLab07Execution.v#L8607) |  |
| `absent` | Lemma | [8612](LockLab07Execution/LockLab07Execution.v#L8612) |  |
| `requested` | Lemma | [8646](LockLab07Execution/LockLab07Execution.v#L8646) |  |
| `opposite` | Lemma | [8652](LockLab07Execution/LockLab07Execution.v#L8652) |  |
| `preimage` | Lemma | [8658](LockLab07Execution/LockLab07Execution.v#L8658) | 230 |
| `free` | Lemma | [8664](LockLab07Execution/LockLab07Execution.v#L8664) |  |
| `callback` | Lemma | [8681](LockLab07Execution/LockLab07Execution.v#L8681) |  |
| `both_sides` | Lemma | [8703](LockLab07Execution/LockLab07Execution.v#L8703) | 231 |
| `xor_neq` | Lemma | [8719](LockLab07Execution/LockLab07Execution.v#L8719) |  |
| `checked` | Lemma | [8721](LockLab07Execution/LockLab07Execution.v#L8721) | 232 |
| `all_rows` | Lemma | [8757](LockLab07Execution/LockLab07Execution.v#L8757) | 233 |
| `direct_ok` | Lemma | [8773](LockLab07Execution/LockLab07Execution.v#L8773) |  |
| `half` | Lemma | [8796](LockLab07Execution/LockLab07Execution.v#L8796) |  |
| `guard_ok` | Lemma | [8811](LockLab07Execution/LockLab07Execution.v#L8811) | 234 |
| `trees` | Lemma | [8830](LockLab07Execution/LockLab07Execution.v#L8830) | 235 |
| `write_refines` | Theorem | [8845](LockLab07Execution/LockLab07Execution.v#L8845) |  |
| `commits` | Theorem | [8857](LockLab07Execution/LockLab07Execution.v#L8857) | 236 |

## StackBridge

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `put_trace` | Lemma | [8911](LockLab07Execution/LockLab07Execution.v#L8911) | 237 |
| `observed` | Lemma | [8927](LockLab07Execution/LockLab07Execution.v#L8927) | 238 |
| `win` | Lemma | [9028](LockLab07Execution/LockLab07Execution.v#L9028) |  |
| `compose` | Lemma | [9032](LockLab07Execution/LockLab07Execution.v#L9032) | 239 |
| `step_back` | Lemma | [9055](LockLab07Execution/LockLab07Execution.v#L9055) | 240 |
| `backwards` | Theorem | [9087](LockLab07Execution/LockLab07Execution.v#L9087) | 241 |
| `refines_with` | Theorem | [9093](LockLab07Execution/LockLab07Execution.v#L9093) | 242 |
| `refines` | Theorem | [9107](LockLab07Execution/LockLab07Execution.v#L9107) | 243 |

## AdapterBridge

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `written` | Lemma | [9136](LockLab07Execution/LockLab07Execution.v#L9136) |  |
| `range` | Theorem | [9144](LockLab07Execution/LockLab07Execution.v#L9144) | 244 |
| `unambiguous` | Lemma | [9164](LockLab07Execution/LockLab07Execution.v#L9164) | 245 |
| `projected` | Lemma | [9176](LockLab07Execution/LockLab07Execution.v#L9176) |  |
| `valid_row` | Lemma | [9189](LockLab07Execution/LockLab07Execution.v#L9189) |  |
| `normal` | Theorem | [9203](LockLab07Execution/LockLab07Execution.v#L9203) | 246 |

## SolveBridge

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `same_ok` | Lemma | [9464](LockLab07Execution/LockLab07Execution.v#L9464) |  |
| `checked` | Theorem | [9496](LockLab07Execution/LockLab07Execution.v#L9496) | 247 |
| `count_by_positions` | Lemma | [9503](LockLab07Execution/LockLab07Execution.v#L9503) |  |
| `pop` | Lemma | [9514](LockLab07Execution/LockLab07Execution.v#L9514) | 248 |
| `bitcount` | Lemma | [9619](LockLab07Execution/LockLab07Execution.v#L9619) |  |
| `backward` | Lemma | [9621](LockLab07Execution/LockLab07Execution.v#L9621) | 249 |
| `path_ok` | Lemma | [9668](LockLab07Execution/LockLab07Execution.v#L9668) |  |
| `from_entry` | Theorem | [9675](LockLab07Execution/LockLab07Execution.v#L9675) | 250 |

## ExecutionBridge

| Declaration | Kind | Line | Report |
| --- | --- | ---: | ---: |
| `recursive` | Lemma | [9713](LockLab07Execution/LockLab07Execution.v#L9713) | 251 |
| `engine` | Theorem | [9725](LockLab07Execution/LockLab07Execution.v#L9725) | 252 |
| `written` | Theorem | [9745](LockLab07Execution/LockLab07Execution.v#L9745) | 253 |
| `can_write` | Lemma | [9752](LockLab07Execution/LockLab07Execution.v#L9752) |  |
| `service_refines` | Theorem | [9763](LockLab07Execution/LockLab07Execution.v#L9763) | 254 |
| `widen` | Lemma | [9785](LockLab07Execution/LockLab07Execution.v#L9785) |  |
| `backend` | Lemma | [9795](LockLab07Execution/LockLab07Execution.v#L9795) | 255 |
| `selection` | Lemma | [9808](LockLab07Execution/LockLab07Execution.v#L9808) |  |
| `projected` | Theorem | [9820](LockLab07Execution/LockLab07Execution.v#L9820) | 256 |
| `no_false_unsat` | Theorem | [9837](LockLab07Execution/LockLab07Execution.v#L9837) | 257 |
