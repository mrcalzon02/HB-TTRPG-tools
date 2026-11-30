# Quantitative civilization modeling

This is the executable scenario companion to the qualitative GUARDS dependency graph. Invoke `generator.world_economy.analyze(input)` in a compatible host, or use the offline CLI. Use canonical qualitative catalog IDs when appropriate; coefficients, units and capacity must be explicitly provided. All figures in the examples are synthetic planning assumptions, not historical or d20 rates.

Four modes: simulate (resource stock balance, household demand, production, labor and facility limits, seasonal windows, trade, reserves, spoilage, shortage dates); workforce (explicit batch targets to required FTE and facility gaps); household (declared pay, paid days, expenses, taxes, savings and deficits); population (constant annual births, deaths, migration). No optimization or automatic prices. Daily order: imports, household demand, priority production, staged outputs, exports, overflow, spoilage. Intermediate output cannot feed another workshop on the same day. Fractional batches and FTE; shared labor must be explicitly allocated. No trade market clearing or automatic substitution. Full output includes balances and optionally checkpoints; compact output is bounded and explicitly fails if too large.

[Exact machine contract](../../api/ai/world-economy.json)

```sh
node tools/world-detail/economy-cli.cjs < tools/world-detail/examples/village-300.json
node tools/world-detail/economy-cli.cjs < tools/world-detail/examples/village-300-disrupted.json
node scripts/validate-world-economy.cjs
```

The two 300-person village fixtures illustrate a trade closure and reduced woodcutting capacity. They are synthetic, not historically calibrated, and ration/water units are scenario definitions. No external data is copied. The qualitative engine can expand affected resource IDs into the relevant workers, tools and suppliers. No live LCI deployment or campaign state writes.
