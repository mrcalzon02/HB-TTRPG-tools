#!/usr/bin/env node
/** Invoke the repository's canonical world-detail engine with a complete, bounded JSON response. */
import engine from "../../world-detail-engine.js";

const operations = ["describe", "expand", "dayInLife", "dependencies", "consequences"];
const usage = "node tools/world-detail/cli.mjs <" + operations.join("|") + "> [--max-bytes N] < request.json";
const inputLimit = 64 * 1024;
const outputLimit = 64 * 1024;

async function readRequest() {
  const chunks = [];
  let length = 0;
  for await (const chunk of process.stdin) {
    length += chunk.length;
    if (length > inputLimit) throw new Error("Request exceeds 65536 UTF-8 bytes");
    chunks.push(chunk);
  }
  let request;
  try {
    request = JSON.parse(new TextDecoder("utf-8", { fatal: true }).decode(Buffer.concat(chunks)));
  } catch {
    throw new Error("Supply a valid UTF-8 JSON object on stdin");
  }
  if (request === null || Array.isArray(request) || typeof request !== "object") {
    throw new Error("Supply a JSON object on stdin");
  }
  return request;
}

async function main(args) {
  if (args.length === 1 && args[0] === "--help") {
    process.stdout.write(usage + "\nDefault response budget: 4096 UTF-8 bytes; maximum: 65536.\n");
    return;
  }
  const [op, flag, value] = args;
  if (!operations.includes(op) || !(args.length === 1 || (args.length === 3 && flag === "--max-bytes"))) {
    throw new Error(usage);
  }
  const budget = value === undefined ? 4096 : Number(value);
  if ((value !== undefined && !/^[1-9][0-9]{0,4}$/.test(value)) || budget > outputLimit) {
    throw new Error("--max-bytes accepts an integer from 1 to 65536");
  }
  const result = JSON.stringify(engine[op](await readRequest()));
  const size = Buffer.byteLength(result);
  if (size > budget) throw new Error(`Complete response needs ${size} UTF-8 bytes; budget is ${budget}`);
  process.stdout.write(result);
}

main(process.argv.slice(2)).catch(error => {
  process.stderr.write(error.message + "\n");
  process.exitCode = 2;
});
