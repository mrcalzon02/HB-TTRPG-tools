const engine=require('../world-detail-engine.js');
console.log(JSON.stringify(engine.selfTest(),null,2));

require('./validate-world-economy.cjs');
