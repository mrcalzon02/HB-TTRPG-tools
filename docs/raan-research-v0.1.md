# Recursive Angular Association Networks (RAAN)

## Research status and origin

Foundational research record v0.1 — 2026-12-06 (Alaska). Origin: owner discussion inspired by The Action Lab, “This Pile of Sticks Reveals a Strange Truth About AI” (2026-12-05), particularly the supplied transcript at 6:03–10:23. The owner proposed nested cosines, tangential associations, cosine tree maps of cross-associated words, a tiny independent editing/training engine, and trading dimensional breadth for relational depth. RAAN (Recursive Angular Association Networks) is a provisional name. This is a research specification, not a validated trained model, a novelty claim, or a measured performance advantage.

Owner clarification: the concept applies to models generally, but available hardware necessitates smaller, deeper relational datasets AND neural networking rather than wider ones. RAAN is not a rejection of neural networks. The objective is compact trainable neural components operating over deep sparse relational structures; minimize width, resident memory and per-step computation while selectively increasing useful depth.

## 1. Hypothesis: dimensional breadth versus relational depth

A concept is a node, a compact vector and a potential local reference frame. A relationship is first-class trainable data, not only implicit similarity. Paths can be learned, composed, compared or rejected. Investigate whether low-dimensional embeddings, typed sparse connections and deeper conditional neural transformations provide a better accuracy/resource trade-off than wide dense representations under the same storage, memory and compute budget.

Distinguish vector dimension d, mean outgoing degree b, traversal depth h, neural hidden width w, neural layer count l, number of shared recurrent applications t, and number of learned parameters P. These quantities are not interchangeable. Deeper traversal need not require a separately parameterized neural layer for every step: shared compact operators can be applied repeatedly, with bounded state, gated recurrence and skip/residual connections. Compare this with small independently parameterized deep networks. Depth is limited by latency, error accumulation and training stability, not merely available storage.

The geometric motivation is near-orthogonality. For independent uniform unit vectors in R^d, E[a·b]=0 and Var(a·b)=1/d. Trained embeddings need not follow this distribution. An embedding dimension is not the total parameter count of a language model. Transformer inference includes learned projections, attention and logits, not just cosine nearest-neighbor lookup. Greater depth does not automatically create new information or intelligence.

## 2. Direct angular mathematics

For nonzero vectors A and B, define a=A/||A||, b=B/||B||:

    C(A,B) = (A·B)/(||A|| ||B||) = a·b = cos(theta)
    theta = acos(clamp(C,-1,1))

The signed cosine lies in [-1,1], angle in [0,pi]. Compute radians, optionally display degrees. Zero vectors are undefined; reject or mark them. Use adequate accumulation precision even with compact storage. Cosine is symmetric but semantic relations can be directed, typed, asymmetric, contextual and contradictory. Similarity is not logical implication or calibrated probability. Preserve type, evidence, source, context and weight separately.

## 3. Nested cosines and second-order profiles

Choose a shared ordered set of m anchor concepts U=(u_1,...,u_m). Build a relationship vector R_x^(1)=(C(x,u_1),...,C(x,u_m)). Then compare entire profiles:

    C_1(x,y) = C(x,y)
    R_x^(k) = (C_k(x,u_1),...,C_k(x,u_m))
    C_(k+1)(x,y) = cosine(R_x^(k),R_y^(k))

Profiles compare patterns of association instead of individual angles. Common anchors, order, version, frame and missing-value masks are required. Missing is not zero. Experiment with typed features, contextual channels and learned projections. Preserve base vectors and intermediate layers. Recursing cos(cos(theta)) on one scalar is not the intended operation and tends to lose distinctions.

Illustrative profiles in order [mammal,predator,domestic,fur,hunting]:

    cat   = [0.92,0.78,0.95,0.91,0.79]
    dog   = [0.94,0.62,0.96,0.88,0.48]
    tiger = [0.93,0.97,0.08,0.92,0.95]

These numbers are invented test illustrations, not measurements. For unit embedding rows E, the full Gram matrix G=EE^T has rank at most d; row-profile similarities are normalized versions of G^2. Pure repeated Gram transforms cannot add independent facts, and repeated squaring may amplify dominant modes. Independent typed topology, observations and learned transformations may contribute new structure. Measure spectral concentration, hubness, variance and oversmoothing. Use sparse/anchor-based profiles, never materialize a full vocabulary-square matrix in the tiny engine.

## 4. Tangential associations and local orientation

For unit vectors a,b:

    c = a·b
    T_a(b) = b - c*a
    a·T_a(b) = 0
    ||T_a(b)|| = sqrt(1-c^2) = sin(theta)
    b = c*a + T_a(b)

The residual preserves magnitude and direction of difference. The unit residual u=T/||T|| is undefined at c=±1; the scalar tangent ratio sin(theta)/cos(theta) is undefined at c=0. Retain both components, use atan2 for angles where appropriate, and do not substitute scalar tangent for the full residual.

Two unit concepts b,z each having cosine 0.6 to a can have different mutual similarities:

    b·z = 0.36 + 0.64*cos(phi)

phi is the angle between their residual directions. At phi=0,45,90,135,180 degrees the mutual similarities are approximately 1.00,0.81,0.36,-0.09,-0.28. In general b·z = c_b*c_z + sqrt(1-c_b^2)*sqrt(1-c_z^2)*(u_b·u_z). Identical primary association magnitudes can conceal different secondary orientations. Test residual similarity for distinction, analogy and polysemy. Different local reference frames require explicit alignment/transport; do not compare incompatible tangent coordinates. Compute residuals on demand first, to avoid a dense per-edge vector budget.

## 5. Cosine trees and cross-associated words

Use a tree as an exploratory view of a sparse directed multigraph with shared descendants, typed lateral connections and cycles. Do not duplicate concepts just because multiple paths reach them. Words, senses and concepts are distinct identities.

    CAT
      biology -> feline -> tiger
              -> anatomy -> claws
      behavior -> hunting -> claws
               -> pet -> dog

Cross-links, such as tiger→hunting or dog→claws, are schematic and require evidence and correct types. Store stable concept ID, label/aliases, sense/domain, compact vector, optional profile, metadata and version. Edge records include target, direction, type, strength, evidence/confidence, context gate, lock and provenance reference; derive angle and residual from vectors where possible. Separate compact hot numeric records from optional cold metadata. Distinguish direct learned, manually entered, imported and inferred relationships. Multiple typed edges between the same nodes are permissible.

Useful graph layers: L0 original vectors; L1 direct cosine; L2 nested association profiles; L3 tangential decomposition; L4 cross-branch traversal; L5 context weighting; L6 predictive inference. These are logical stages, not mandatory separately parameterized neural layers.

## 6. Depth, selective traversal and path learning

An unpruned b-ary traversal has b^h length-h sequences: b=8, h=6 yields 262,144 sequences. They are not distinct facts or nodes; cycles and overlap are normal. The engine constructs only useful paths using bounded beam/search, context-dependent branching, relation composition rules, cycle/visited handling, max expansions and depth, and explicit abstention. Retain independent path evidence rather than merging every signal into one tiny vector (oversquashing).

Candidate path-scoring baseline: for positive normalized support weights w_i, log(score)=sum(log(max(epsilon,w_i)))-lambda*h, with explicit context and relation compatibility gates. Compare against alternative aggregators and small learned rankers. A path score is not a probability without calibration.

Examples: submarine→underwater→hostile environment→environmental isolation; spacecraft→outer space→hostile environment→environmental isolation. Shared life support, navigation and pressure-differential needs; a submerged submarine generally faces higher outside pressure whereas a pressurized crewed spacecraft contains higher inside pressure. Analogies preserve divergences. Iron (metal)→electrical conductor; iron (nutrient)→biological metabolism; iron (appliance)→clothing maintenance. Context/sense selection prevents conflation.

Proposed depth budgets: reflexive 1–2, contextual 3–4, analytical 5–8, exploratory 9–16, experimental 16+. Use actual node-expansion limits. Train typed complete paths with positive, negative, reversed, contradictory and invalid examples. Do not infer transitivity for arbitrary similarity edges. Record trace and provenance, compare competing paths and abstain when unsupported.

## 7. Compact deep neural architecture

Native graph operations and neural learning are complementary. The initial architecture should support a small encoder or token/sense lookup, narrow trainable relation transforms, a compact context/routing gate, a recurrent or shared-weight residual update for each selected traversal step, a path ranker and task-specific readout. Preserve explicit edge/path evidence alongside learned state. Train local operators or short bounded unrolls, then evaluate longer inference depths; compare truncated versus full backpropagation where the hardware budget permits. Explore curriculum by increasing path depth as shallow tasks stabilize.

Illustrative shared update (not a selected or tested architecture):

    q_(t+1) = normalize(q_t + g(q_t,e_t,context) * F_r(q_t,v_next))
    F_r = small shared trainable operator for relation r
    g = bounded context/evidence gate

Normalize only nonzero states; separately retain evidence and visited paths. A dense d×d transform has d^2 weights, so a 32-dimensional shared transform contains 1,024 weights (before biases); a separate transform at every hop or for every edge multiplies cost. Compare shared, diagonal, low-rank and relation-family operators, shallow wide versus deep narrow networks, and pure non-neural graph baselines. Avoid uncontrolled width growth, per-edge dense matrices, large activation tapes and unnecessary resident modules. Monitor gradient stability, error accumulation, over-smoothing, over-squashing, catastrophic forgetting and inference latency. Smaller network width does not imply a smaller total model if graph and training-state overhead dominates.

Local hardware limits are design constraints; no particular machine benchmark or measured capability is assumed. Prefer CPU-first, offline, streamed batches, compact numeric arrays, bounded caches, memory mapping and checkpointing. Optional hardware acceleration or distributed workers must not be prerequisites.

## 8. Less-than-one-gigabyte budget

Owner requirement: lightweight modular editor/trainer and tiny trainable association trees, less than one gigabyte. Adopt conservative initial engineering caps: serialized package <1,000,000,000 bytes AND measured peak process training memory <1,000,000,000 bytes, including active working buffers, runtime and indexes. These are design targets, not measured achievements. Distinguish disk, resident memory, training memory and inference memory. Target minimal model <1 MB, small model 1–10 MB, general module 50–250 MB, maximum initial package <1 GB; no mandatory GPU.

Illustrative raw storage (N concepts, d vector coordinates, b mean outgoing edges, m optional profile coordinates):

    vectors  = 2*N*d  (FP16)
    hot edges = 16*N*b (assumed 16-byte record)
    profiles = 2*N*m  (FP16, optional)

At N=100,000 and d=1024, flat FP16 embedding storage is 204.8 MB / 102.4 million coordinates. At d=64, b=32 the alternative has 12.8 MB / 6.4 million coordinates plus 51.2 MB edges = 64 MB raw; 16-fold fewer embedding coordinates and 3.2-fold fewer raw bytes under these assumptions. Optional m=64 profiles add 12.8 MB. This is not an equal-capability comparison or a count of total trainable parameters. Count neural weights, optimizer state, gradient/activation buffers, vocabulary, row offsets, relation types, provenance and metadata separately.

Initial fixture N=1000,d=32,b=16: 64,000 vector bytes +256,000 edge bytes + optional128,000 profile bytes (m=64) =448,000 bytes before overhead. Actual packed record sizes and package/RSS must be measured. Use sparse adjacency/CSR, bounded buffers and incremental checkpoints. Explicitly stop/pause on cap violations. Test FP32 reference, FP16 storage and optional quantization; report numerical error and actual training working memory.

## 9. Independent model workbench and training engine

Modules with stable replaceable interfaces: angular kernel (cosine, nested profiles, residuals); sparse graph/storage kernel; incremental association trainer; compact neural operator trainer; context and routing engine; bounded inference; concept/relationship editor; graph/geometry visualization; evaluation and model versioning; optional import/alignment and LCI adapters. Standalone from-empty training, no required pretrained LLM, PyTorch, CUDA, network or cloud. Prototype in Python/NumPy using lightweight storage; a Rust/native optimization is optional after measurement. GUI is independent of math and package format.

Training modes: streamed text/context co-occurrence, explicit typed instruction, contrastive examples, recursive association profiles, path composition, corrective updates, optional imported embeddings, isolated model evolution. Candidate pair objective L=(cosine(A,B)-target_AB)^2; use meaningful bounded targets, negative examples, normalization/regularization to avoid collapse. Train direction/context/path objectives independently or jointly, compare ablations. Deterministic seed, train/validation/test split, bounded minibatches, checkpoint/resume, and reproducible evaluation required.

Editor: create/search/edit/delete concepts and senses with dependency preview, coordinates, weights, directions, typed edges, cross-links, profiles, context and provenance; freeze selected values/relationships; inspect base and derived geometry. Distinguish a frozen edge record from a frozen geometric constraint: modifying adjacent vectors can change cosine even if an edge score is locked. Report inconsistent lock constraints. Version snapshots, fork, diff, rollback, compare on identical tests; evaluate mutated revisions in isolated bounded runs before promotion. Display actual angles and residuals; 2D/3D projections do not necessarily preserve high-dimensional angles.

## 10. Portable association modules

Proposed format: versioned manifest, module IDs/dimensions/precision, stable vocabulary and sense IDs, relation dictionary, anchor identities and coordinate frame, compact vector/edge arrays, optional profiles/neural operators, cold evidence/locks, training state and integrity hashes, parent lineage and benchmark receipts. Treat inputs as untrusted data; validate shapes, sizes, finite values, references and hashes before allocating or loading. Do not execute code embedded in model packages.

Independently train/load/unload/merge domain modules. Illustrative, not measured: core language 32 MB, mathematics 8 MB, physics 12 MB, programming 24 MB, mechanical engineering 16 MB, personality/behavior 4 MB =96 MB before overhead. Share anchors or explicitly align and validate independently trained frames; equal dimensionality is not sufficient. Keep cross-module links versioned and preserve distinct senses.

Optional LCI worker adapter: distribute bounded independent training/evaluation tasks, report corpus/seed, package/checkpoint hashes, resource usage, versions and verifiable evaluation receipts to master; only reviewed validated revisions are merged. The standalone engine must work without LCI. No integration implemented here.

## 11. Experimental matrix and falsification

A. Mathematical fixtures: cosine bounds, scale invariance, zero-vector policy, orthogonality/reconstruction, tangent degeneracy, equal-cosine/different-residual example, anchor alignment/missing masks, FP32/64 reference and near-orthogonality as d grows.

B. Equal-budget breadth/depth sweep: d=16,32,64,128 (wide 256/1024 comparators where feasible); b=4,8,16,32,64; h=1,2,4,8,16; narrow neural widths and shared recurrence vs unshared layers, matched package bytes, peak memory and compute. Compare flat dense cosine, low-dimensional cosine, sparse graph only, nested profiles, tangent scoring, path composition, compact neural-only model and combined RAAN. Random/shuffled anchors and edges, depth ablations. Separate neural depth from graph depth; report actual parameter counts and operations. Never assume narrower is better in advance.

C. Task tests: known-ground-truth synthetic graphs then versioned real corpora; held-out semantic retrieval, analogy, polysemy, typed multi-hop queries, path correctness, contextual contrast, contradiction and abstention. Use same data, splits, seeds and resource budgets; prevent graph/test leakage. Record recall/precision@k, MRR, held-out accuracy, calibration when applicable, unsupported inference, node expansions, package size, peak RSS, training time, latency percentiles and variability. Test multiple seeds.

D. Editor and portability: locks, local corrections, unintended regressions, incremental retention, fork/diff/rollback, restart equivalence, malformed-package rejection, offline execution, module alignment and selective loading. Quantify actual hardware resource use. Later test optional worker receipts.

Falsify or limit the claim if depth fails to compensate for low d at equal resources, gains disappear with simpler/shuffled baselines, metadata or activations erase memory benefits, latency/instability exceeds budget, or unsupported inferences outweigh accuracy gains. Report negative and null outcomes. More paths are not proof of more knowledge. A successful associative system is not automatically a coherent language generator.

## 12. Staged implementation plan

0.1 — native model format, numerical kernel, deterministic 1000-concept fixture. 0.2 — sparse typed graph and concept/edge editor API. 0.3 — incremental CPU trainer and compact neural baseline, checkpoint/resume and measured hard budgets. 0.4 — interactive geometry and graph viewer, revision comparison. 0.5 — nested cosine and tangential training ablations. 0.6 — bounded recursive inference and learned path/compact shared neural operators. 0.7 — portable modules, import, merging and frame alignment. 0.8 — isolated evolution/regression testing. 0.9 — optional LCI worker integration. 1.0 — reproducibly benchmarked standalone engine with agreed limits.

Start small, measure before escalating. No working engine, runtime test, trained model or benchmark is represented by this documentation milestone. A future generative layer must independently demonstrate language comprehension, syntax and coherent token generation.

## 13. Provenance, limitations and literature leads

Primary inspiration: The Action Lab, “This Pile of Sticks Reveals a Strange Truth About AI,” 2026-12-05, supplied transcript. It describes high-dimensional near-orthogonality, cosine similarity, the Platonic Representation Hypothesis and cross-model Germany/France activation transfer (Berlin/Paris). Its cited research leads are Stanford's “Plato's Key” and “Proving and Improving the Platonic Representation Hypothesis with JEPAs” (https://arxiv.org/abs/2610.39302). Prior discussion reported cross-model transfer 41% vs within-model 55%, chained transfer retaining 99% of direct accuracy, and 256 components retaining 74%. These figures are preserved as unverified discussion notes; check the original definitions/paper before relying on them. Shared geometry does not establish all models are identical or intelligence must plateau.

Related research leads: second-order distributional similarity / “Uncovering Divergent Linguistic Information in Word Embeddings” (2018); Poincaré embeddings/hyperbolic hierarchies (2017); RotatE complex rotations for knowledge graphs (2019); path-compositional knowledge-graph reasoning (2015); GNN oversmoothing and oversquashing. Verify literature before formal publication. Conventional vector identities are not novel mathematics; the proposed combination and resource/accuracy trade-off require testing.

Open questions: optimal anchors, residual transport and compact neural operators; maximum useful depth; topology information beyond embeddings; best accuracy/size/latency trade-off; coherence of editable locks and incrementally trained modules; confidence/evidence calibration. Preserve this baseline; append dated experiment records, including negative outcomes.

## Experiment ledger (2026-12-06)

- [RAAN-0001 — executable geometry and compact neural relation network](raan/experiment-0001.md). Executed synthetic baseline; 4D concept coordinates, shared nonlinear operators with 56/108/212 parameters, tested through 16 hops. Includes the failed narrow model, exact graph control, trained weights and reproduction command. [Results JSON](raan/experiment-0001-results.json) · [Source](../scripts/raan/experiment-0001.mjs).
- [RAAN-0002 — reverse traversal, cross-matching and internal refeed](raan/experiment-0002.md). Owner's hypothesis: reverse associative inference and internal consistency loops may be principal strengths. Executed synthetic comparison: 108-parameter network recovers 78.91% of 16-hop origins by direct reverse traversal, 94.14% after top-4 forward replay, 96.88% with combined cycle scoring; known-vector snapping reaches 100%. Includes ambiguity, contradiction and tree-search controls; no semantic or hardware claim. [Results JSON](raan/experiment-0002-results.json) · [Source](../scripts/raan/experiment-0002.mjs).
- [RAAN-0003 — synthetic width, rotating multipliers, truncation and second-stage inverses](raan/experiment-0003.md). Executed 64-dimensional/8-wide shared-core tests: disjoint windows recover all input energy; a 64-parameter structured transform has rank 64 and fits its structured teacher, but fails the arbitrary dense teacher; reversible coupling reconstructs the retained state after 64 stages. Includes negative controls, explicit resource boundaries and literature precedents. [Results JSON](raan/experiment-0003-results.json) · [Source](../scripts/raan/experiment-0003.mjs).
- [RAAN-0004 — non-uniform topological gradient routing and node lifecycle](raan/experiment-0004.md). Executed five-seed, eight-active-node A/B/A synthetic comparison of static masks, random and gradient-based regrowth, loss-based culling and archived coefficient restoration. Gradient routing improves final error; archive restoration has mixed effects. [Results JSON](raan/experiment-0004-results.json) · [Source](../scripts/raan/experiment-0004.mjs).
- [RAAN-0005 — amplitude-driven decay, magnification and dynamic retopologization](raan/experiment-0005.md). Executed five-seed synthetic two-active-node comparison of raw amplitude masks, context-specific loss utility, and bounded calibrated gains. Rare-node retention improves under utility selection; gains adapt to shifted signal strengths. Distinguishes transient routing from persistent graph evolution; no hardware claim. [Results JSON](raan/experiment-0005-results.json) · [Source](../scripts/raan/experiment-0005.mjs).
- [RAAN-0006 — standard trainable association network and isolated topology/gain campaign](raan/experiment-0006.md). Executed 13 variants × five seeds, disjoint held-out edges and A/B/A task switches. Controls at six, eight and 12 hidden units; gradient masks, decay, magnification, static and negative-only culling, regrowth, archived restoration. Reports unfavorable results, active/update/probe costs and path accuracy. [Results JSON](raan/experiment-0006-results.json) · [Source](../scripts/raan/experiment-0006.mjs).
- [RAAN-0007A — multiplicative neurons, nested cosine and tangent features](raan/experiment-0007a.md). Executed ten configurations × five seeds on the RAAN-0006 fixture; exact parent replay, analytic gradient checks, matched-parameter multiplicative nodes and matched-width geometric features. Pure multiplication achieved 100% eight-hop accuracy; tangent improved over duplicate features; nested cosine mixed. Synthetic fixture only, no equal-compute or hardware claim. [Results and final weights](raan/experiment-0007a-results.json) · [Source](../scripts/raan/experiment-0007a.mjs).
- [RAAN-0007B — rotating multipliers, shared weights, truncation and residual paths](raan/experiment-0007b.md). Executed 14 configurations × five seeds; exact parent baseline replay, numerical gradient checks, shared versus independent narrow cores, fixed coordinate frames, hard truncation and residual bypass. An 82-parameter shared core achieved 84.69% path-8 accuracy vs 11.88% for an equally parameterized conventional network at twice the weight products; arbitrary mixed frames and truncation were often detrimental. Synthetic fixture, no fresh confirmation or hardware claim. [Results and final weights](raan/experiment-0007b-results.json) · [Source](../scripts/raan/experiment-0007b.mjs).
- [RAAN-0007C — learned reversible stages, backward associations and candidate replay](raan/experiment-0007c.md). 35 new training runs; separates mathematical inversion from predictive correctness, explicitly trained backward heads, candidate replay, and group-disjoint many-to-one set recovery. Four reversible stages recover predicted states nearly exactly, but true-origin accuracy falls at depth; top-4 replay improves ranking, ambiguous exact-set recovery remains poor, and classifier abstention fails reachable queries. [Coupling data](raan/experiment-0007c-coupling-results.json) · [Reverse data](raan/experiment-0007c-reverse-results.json) · [Coupling source](../scripts/raan/experiment-0007c-coupling.mjs) · [Reverse source](../scripts/raan/experiment-0007c-reverse.mjs).
- [RAAN-0007D — regional routing and persistent structural plasticity](raan/experiment-0007d.md). 65 primary models plus 15 router heads; regional gradient quotas, post-hoc conditional routing, true sparse edge replacement and physical node-record birth/death. Mixed sparse results, failed dense-half routing and harmful forced node replacement; rollback, reverse indexes and fixed budgets verified. Neural layer-role graph only; semantic-edge restructuring and trained conditional routing remain follow-ups. [Routing data](raan/experiment-0007d-routing-results.json) · [Structural data](raan/experiment-0007d-structure-results.json) · [Routing source](../scripts/raan/experiment-0007d-routing.mjs) · [Structural source](../scripts/raan/experiment-0007d-structure.mjs).
- [RAAN-0007E — contextual regulation, hysteresis, rare-route retention and optimizer-state restoration](raan/experiment-0007e.md). 30 primary predictor runs and five context heads; new noisy-cue rare-signal fixture, matched hysteresis and culling policies, exact archive-control replay. Contextual gains and persistent-context hysteresis help; rapid switching, destructive pruning and stale optimizer state reveal limits. [Context data](raan/experiment-0007e-context-results.json) · [Archive data](raan/experiment-0007e-archive-results.json) · [Context source](../scripts/raan/experiment-0007e-context.mjs) · [Archive source](../scripts/raan/experiment-0007e-archive.mjs).
- [RAAN-0008A — multiplicative neurons × shared neural cores](raan/experiment-0008a.md). 160-run factorial with new seeds, 49-concept geometry and local/coupled tasks. Unfavorable local shared-product interaction; cross-block information loss; strong independent controls. [Summary and raw-run manifest](raan/experiment-0008a-results.json) · [Source](../scripts/raan/experiment-0008a.mjs).
- [RAAN-0008B — multiplicative neurons × tangential projections](raan/experiment-0008b.md). 100-run paired factorial on parent local/coupled tasks. Tangent improves additive path performance versus duplicate features; product-only already reaches the local endpoint ceiling. No robust coupled-task advantage. Raw8 controls replay exactly. [Summary and raw-run manifest](raan/experiment-0008b-results.json) · [Source](../scripts/raan/experiment-0008b.mjs).
- [RAAN-0008C — nested cosine × tangential differentiation](raan/experiment-0008c.md). 120-run matched-feature factorial; fixed linear anchor-profile cosine reduces exactly to Gram-metric cosine. Combined geometry yields mixed local results and no robust coupled-task benefit; near-budget wider raw control stronger. [Summary and raw-run manifest](raan/experiment-0008c-results.json) · [Source](../scripts/raan/experiment-0008c.mjs).

- [RAAN-0008D — rotation × reversible coupling](raan/experiment-0008d.md). 60 paired runs at near-matched weights and dense products; fixed permutation strongly harms the reversible partition, rotation gives mixed local effects, and coupled deep traversal remains poor. Numerical inversion is not predictive accuracy. [Summary and raw-run manifest](raan/experiment-0008d-results.json) · [Source](../scripts/raan/experiment-0008d.mjs).

- [RAAN-0008E — reverse traversal × cross-match/refeed](raan/experiment-0008e.md). 20 newly trained heads, 10 frozen forward heads, exact parent replay; bounded four-candidate replay matches exhaustive ambiguity metrics, joint scoring improves coupled reverse traversal but remains weak; refeed mixed. [Summary and raw-run manifest](raan/experiment-0008e-results.json) · [Source](../scripts/raan/experiment-0008e.mjs).

- [RAAN-0008F — gradient routing × adaptive amplitude gain](raan/experiment-0008f.md). 110 new runs, exact baseline replay, matched six-group update budgets; gain improves adaptive regional routing but harms fixed regional and global preferential routing locally; substantial update concentration, full training stronger. [Summary and raw-run manifest](raan/experiment-0008f-results.json) · [Source](../scripts/raan/experiment-0008f.mjs).

- [RAAN-0008G — utility culling × retroactive repopulation](raan/experiment-0008g.md). 100 new runs, exact baseline replay; 960 edit attempts, 230 exact rollbacks, 40 committed warm restorations. Conservative gates help versus compulsory swaps, but local dense retention remains stronger; no reliable coupled deep accuracy. [Summary and raw-run manifest](raan/experiment-0008g-results.json) · [Source](../scripts/raan/experiment-0008g.mjs).

- [RAAN-0008H — context recognition × adaptive hysteresis](raan/experiment-0008h.md). Five new heads, 750 policy-stream evaluations, 38,400 fresh observations, exact parent replay and causal prefix checks. Adaptive posterior filtering and soft output mixing improve aggregate error; additional switching margin mixed; independent contexts favor memoryless soft inference. Pairwise campaign complete: 675 newly trained models/heads. [Summary and raw manifest](raan/experiment-0008h-results.json) · [Source](../scripts/raan/experiment-0008h.mjs).

- [RAAN-0009A — independent graph instances, bilinear cross-coordinate features and bidirectional verification](raan/experiment-0009a.md). Protocol committed before execution; 180 fitted heads, 15 new graph instances with entire test concepts held out. Bilinear relation maps solve single-shear family with 100% continuous 16-hop accuracy in both directions; simpler affine maps solve local translations. Dense24 improves with bounded cross-match; arbitrary permutations remain unresolved. [Prespecified protocol](raan/experiment-0009a-protocol.md) · [Summary and raw manifest](raan/experiment-0009a-results.json) · [Source](../scripts/raan/experiment-0009a.mjs).

- [RAAN-0009B — categorical and compositional associations](raan/experiment-0009b.md). Prespecified protocol; 50 new learned models and 10 symbolic models across 10 fresh graph instances. Pairwise attribute interactions improve held-out set F1 and composition relative to dense controls with fewer weights; rare-positive recall weak, symbolic conditional mapping strong but source-gate failures; arbitrary destinations unresolved. [Protocol](raan/experiment-0009b-protocol.md) · [Summary and raw manifest](raan/experiment-0009b-results.json) · [Source](../scripts/raan/experiment-0009b.mjs).

- [RAAN-0009C — context regulation under unfamiliar dwell/noise conditions](raan/experiment-0009c.md). Prespecified; five emission calibrations, 300 policy-stream evaluations, 46,080 fresh rows. Adaptive independent noise mixture improves aggregate MSE over inherited filter and persistent joint; noise/volatility confounding reduced, common-mode bias and rare short contexts remain difficult. Parent replay and 300 causal prefix checks passed. [Protocol](raan/experiment-0009c-protocol.md) · [Summary and raw manifest](raan/experiment-0009c-results.json) · [Source](../scripts/raan/experiment-0009c.mjs).

- [RAAN-0009D — conditional inference, quantized packages and standalone benchmarking](raan/experiment-0009d.md). Prespecified; five-group replay matched geometric/categorical archive metrics and contextual results to floating-point precision. INT16-storage JSON across five full packages reduced 674,929 to 97,682 bytes; selected geometric accuracy and categorical F1 preserved, some baseline geometric decisions change. Byte-verified standalone Node 22 representative mixed workload 6.94× median throughput over dense/memoryless controls; observed peak RSS approximately 40 MiB, not lower for slim mixed workload. Typed dataset routing is not autonomous semantic classification. Physical runner, full standalone archive replay, scaling and production integration pending. [Protocol](raan/experiment-0009d-protocol.md) · [Replay](raan/experiment-0009d-replay-results.json) · [Measured benchmark](raan/experiment-0009d-benchmark-results.json) · [Runtime](../scripts/raan/conditional-runtime.mjs). Next 010A: hybrid categorical proposal/verification and rare association evidence.

- [RAAN-0010A — nested categorical residuals and verification](raan/experiment-0010a.md). Fifteen conditions, 75 fitted parameter records, audited 63,000 optimizer steps. Symbolic verification substantially improves composition precision but reduces rare recall; existence gate reduces logical evaluations, requires extra training labels, can falsely predict empty under arbitrary destination mappings. [Protocol](raan/experiment-0010a-protocol.md) · [Results and raw manifest](raan/experiment-0010a-results.json) · [Source](../scripts/raan/experiment-0010a.mjs).
- [RAAN-0010E — evolutionary micro-network method stacking](raan/experiment-0010e.md). Owner-directed pilot, 288 valid eight-hidden-node genomes, 516 actual fits and 81,840 optimizer steps; independent fresh graph confirmation. Genetic shear MSE 56.38% lower than equal-budget random search, snapped path8 36.11% vs 3.47%; local fixed product stronger, composed/random remain unresolved. No production/hardware claim. [Protocol](raan/experiment-0010e-protocol.md) · [Results and lineage manifest](raan/experiment-0010e-results.json) · [Source](../scripts/raan/experiment-0010e.mjs).

## Architecture literature and design notes

- [Architecture precedents and gradient preferential diversion (2026-12-06)](raan/architecture-precedents-2026-12-06.md). Maps owner-proposed multipliers, inversion nodes, gradient diversions and synthetic width to existing literature; distinguishes inference routing, training-gradient masks and sparse rewiring. Proposed experiment only.
- [Staged single-method and interaction testing programme](raan/staged-interaction-testing-programme.md). Prespecified isolated mechanism tranches, pairwise interactions, fresh confirmation datasets, matched resource budgets, and reproducibility contract.
