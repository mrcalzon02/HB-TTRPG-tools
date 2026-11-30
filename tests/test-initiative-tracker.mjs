import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {runInNewContext} from "node:vm";
import {webcrypto} from "node:crypto";
import {test} from "node:test";

const html = readFileSync(new URL("../tools/initiative-tracker.html", import.meta.url), "utf8");
const source = html.match(/<script id="initiative-core">([\s\S]+?)<\/script>/)[1];
const core = runInNewContext(source + "\nInitiative;", {crypto:webcrypto});
function fixture(direction="high") {
  const state=core.fresh();
  state.direction=direction;
  for (const [name, score] of [["clerk",12],["mate",-2],["captain",12],["pilot",8.5]]) {
    core.add(state,name,score);
  }
  return state;
}

test("a GM resolves the tie, starts in supplied direction, and resumes the same turn", () => {
  for(const direction of ["high","low"]) {
    const s=fixture(direction);
    assert.throws(()=>core.step(s),/confirm every tie/);
    core.move(s,"captain",-1);
    core.confirm(s,12);
    const expected=direction==="high"?["captain","clerk","pilot","mate"]:["mate","pilot","captain","clerk"];
    for(const id of expected) {
      core.step(s);
      assert.equal(s.current,id);
      assert.equal(s.round,1);
      const copy=core.valid(JSON.parse(JSON.stringify(s)));
      assert.equal(JSON.stringify(copy),JSON.stringify(s));
    }
    core.step(s);
    assert.equal(s.current,expected[0]);assert.equal(s.round,2);
  }
});

test("deactivation respects the current turn and round across a wrap", () => {
  const s=fixture();
  core.confirm(s,12);core.step(s);core.step(s);
  assert.equal(s.current,"captain");
  core.deactivate(s,"clerk");
  assert.equal(s.current,"captain");
  core.deactivate(s,"captain");
  assert.equal(s.current,"pilot");
  core.step(s);
  assert.equal(s.current,"mate");
  core.deactivate(s,"mate");
  assert.equal(s.current,"pilot");assert.equal(s.round,2);
  core.deactivate(s,"pilot");
  assert.equal(s.phase,"closed");assert.equal(s.current,null);
  assert.equal(s.actors.length,4);assert.equal(core.valid(s).phase,"closed");
});

test("changed tie groups require fresh GM order; incompatible saves are rejected", () => {
  const s=fixture();
  core.confirm(s,12);core.add(s,"guard",12);
  assert.throws(()=>core.step(s));
  assert.throws(()=>core.add(s,"guard",0),/unique/);
  core.confirm(s,12);core.step(s);
  const saved=JSON.parse(JSON.stringify(s));
  assert.throws(()=>core.valid({...saved,current:"ghost"}),/inconsistent/);
  assert.throws(()=>core.valid({...saved,approvedTies:[]}),/inconsistent/);
  assert.throws(()=>core.valid({...saved,actors:[...saved.actors,saved.actors[0]]}),/duplicate/);
  assert.equal(s.current,"clerk");
});
