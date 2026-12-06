import assert from 'node:assert/strict'
import { EADMIN_MODULES, moduleForPage } from '../src/lib/eadmin-modules'

assert.equal(EADMIN_MODULES.length, 15)
assert.equal(new Set(EADMIN_MODULES.map(m => m.id)).size, 15)
assert.equal(new Set(EADMIN_MODULES.map(m => m.name)).size, 15)
const pages = EADMIN_MODULES.flatMap(m => [...m.pages])
assert.equal(new Set(pages).size, pages.length)
for (const module of EADMIN_MODULES) {
  assert.ok(module.name.startsWith('eAdmin '))
  if (module.status === 'planned') assert.equal(module.pages.length, 0)
  for (const page of module.pages) assert.equal(moduleForPage(page)?.id, module.id)
}
assert.equal(moduleForPage('login'), undefined)
assert.equal(moduleForPage('ged')?.name, 'eAdmin GED')
console.log('eAdmin module identity contract passed')
