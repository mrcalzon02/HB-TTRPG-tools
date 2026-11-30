import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import engine from "../../world-detail-engine.js";

const cli = fileURLToPath(new URL("cli.mjs", import.meta.url));
function invoke(operation, request, limit = 4096) {
  return spawnSync(process.execPath, [cli, operation, "--max-bytes", String(limit)], {
    input: typeof request === "string" ? request : JSON.stringify(request)
  });
}

const context = {
  settlement: { name: "Silt Mill", type: "hamlet" },
  person: { id: "mara", name: "Mara", occupation: "baker" },
  observer: { id: "mara" },
  facts: [
    { id: "rain", text: "Rain coats the mill wheel.", status: "observed", visibility: "public", salience: 3 },
    { id: "reserve", text: "A concealed reserve.", status: "canon", visibility: "narrator", salience: 4 }
  ]
};
const examples = {
  describe: { context, audience: "resident", level: 2 },
  expand: { context, kind: "fact", hook: "rain" },
  dayInLife: { context, level: 0, maxNodes: 2 },
  dependencies: { roots: ["flour"], maxDepth: 1, maxNodes: 3 },
  consequences: { roots: ["flour"], failed: ["grain"], maxDepth: 1, maxNodes: 3 }
};
for (const [op, request] of Object.entries(examples)) {
  const result = invoke(op, request);
  assert.equal(result.status, 0, result.stderr.toString());
  assert.deepEqual(JSON.parse(result.stdout), engine[op](request), op);
}
const graph = invoke("dependencies", examples.dependencies);
assert.deepEqual(JSON.parse(graph.stdout).nodes.map(n => n.id), ["flour", "grain", "mill"]);
assert.equal(invoke("dependencies", examples.dependencies, graph.stdout.length).status, 0);
const tooSmall = invoke("dependencies", examples.dependencies, graph.stdout.length - 1);
assert.equal(tooSmall.status, 2);
assert.equal(tooSmall.stdout.length, 0);
assert(!invoke("describe", examples.describe).stdout.toString().includes("concealed"));
for (const bad of [invoke("toString", {}), invoke("describe", "bad"), invoke("describe", " ".repeat(65537))]) {
  assert.equal(bad.status, 2);
  assert.equal(bad.stdout.length, 0);
}
console.log(`Five CLI operations match the canonical engine. Flour dependency response: ${graph.stdout.length} bytes.`);
