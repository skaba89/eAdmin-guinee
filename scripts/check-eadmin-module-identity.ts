import assert from 'node:assert/strict'
import { EADMIN_MODULES, moduleForPage } from '../src/lib/eadmin-modules'

assert.equal(EADMIN_MODULES.length, 15)
assert.equal(new Set(EADMIN_MODULES.map(m => m.id)).size, 15)
assert.equal(new Set(EADMIN_MODULES.map(m => m.name)).size, 15)
const pages = EADMIN_MODULES.flatMap(m => [...m.pages])
assert.equal(new Set(pages).size, pages.length)
for (const entry of EADMIN_MODULES) {
  assert.ok(entry.name.startsWith('eAdmin '))
  if (entry.status === 'planned') assert.equal(entry.pages.length, 0)
  for (const page of entry.pages) assert.equal(moduleForPage(page)?.id, entry.id)
}
assert.equal(moduleForPage('login'), undefined)
assert.equal(moduleForPage('ged')?.name, 'eAdmin GED')
console.log('eAdmin module identity contract passed')
