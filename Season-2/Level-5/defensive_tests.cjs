const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const ctx = vm.createContext({});
vm.runInContext(fs.readFileSync(__dirname + '/code.js', 'utf8'), ctx);
assert.equal(vm.runInContext(`(() => {
  let called = false;
  try { CryptoAPI.sha1.hash({toString(){called=true;return "x"}}); } catch(e) {}
  return called;
})()`,ctx),false);
assert.equal(vm.runInContext(`(() => {
  let called = false;
  CryptoAPI.sha1._round = () => { called=true; };
  CryptoAPI.sha1.hash("example");
  return called;
})()`,ctx),false);
assert.equal(vm.runInContext(`(() => {
  let called = false;
  Object.defineProperty(Array.prototype, "0", {set(){called=true}, configurable:true});
  try { CryptoAPI.sha1.hash("example"); } finally {delete Array.prototype[0];}
  return called;
})()`,ctx),false);
console.log('Three defensive API checks passed; not a cryptographic correctness test.');
