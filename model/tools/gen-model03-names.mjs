// SPDX-License-Identifier: GPL-3.0-only
// Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
//
// gen-model03-names.mjs [--root DIR] [--out DIR]
// gen-model03-names.mjs --self-test [--scratch DIR]
//
// Purpose: the names of Architecture Model 0.3's bridge to the policy layer
// (MVP M17; planning/architecture-model-0.3.md, 4.7), generated at each
// build and never committed: for te-poc and anchor, each policy object in
// the numbering of the policy layer's generator, a memory object with its
// extent and a channel object with its storage object, and the further
// grants, the view's grants of class domain. The generator computes no rule
// of its own: it calls translate, imported unedited from the policy layer's
// generator, on each scenario's file and policy, and reads each memory
// object's extent from the scenario: the window, object, page, or labeling
// entry of the object's name. Inputs, under the root (default: this
// repository), each recorded with its SHA-256 in the output's header
// comment:
//
//   model/tools/gen-policy-fixtures.mjs  imported for its translate; its
//       bytes must be the same after the import as before it;
//   mvp/scenarios/NAME/scenario.json  a v2 or v3 scenario;
//   mvp/scenarios/NAME/POLICY  the policy file that the scenario names, a
//       file of the scenario's directory, read as that generator reads it.
//
// Output: Model03Names.v in the output directory (default
// build/model/model03; it must lie under the root's build/), written only
// when its bytes change: for each scenario, <s>_memory_objects (an object's
// number and its extent), <s>_channel_objects (an object's number and its
// storage object's), and <s>_further_grants (a grant's subject, object,
// class, and permissions); one line for each scenario; and last
// BE_MODEL03_NAMES: PASS instances=2 inputs=5 sha256=<the module's, 12
// hex>. Refused, with a FAIL line and nothing written: a scenario of
// another schema; a policy named by a path; a scenario that translate
// refuses; a result of translate's not of the form read here; its objects
// not numbered 0 to n - 1 in order, of class memory or channel, each named
// once by a distinct name; a memory object with no extent of its name, or
// with two; an extent's number that is not a decimal or 0x string or a
// JSON integer below 2^53, or that is not below 2^53, where translate's
// numbers (doubles) are exact; a channel object in no view channel or in
// two, or whose storage is not a memory object; a grant of a class other
// than memory, channel, or domain; and a further grant whose subject or
// object is not one of the instance's subjects, or with a permission that
// translate does not name. --self-test runs the generator
// on copies of its inputs, with one seeded defect in each copy, in a
// scratch directory that it owns (default
// build/model/model03/names-self-test), and compiles generated modules
// with Rocq (ROCQ, default rocq) against a copy of model/proof/Binding.v.
// Exit status: 0 PASS; 1 FAIL (a refusal, a file that cannot be written,
// or a failed self-test case); 2 usage, or an input that cannot be read
// (absent, not UTF-8, not JSON, or a gen-policy-fixtures.mjs that cannot be
// imported, has no translate, or changes while it is imported).

import crypto from 'node:crypto'
import { spawnSync } from 'node:child_process'
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'

const SELF = fileURLToPath(import.meta.url)
const REPOSITORY = path.resolve(path.dirname(SELF), '..', '..')
const TAG = 'BE_MODEL03_NAMES'
const MARKER = '.gen-model03-names-self-test'
const GENERATOR = 'model/tools/gen-model03-names.mjs'
const FIXTURES = 'model/tools/gen-policy-fixtures.mjs'
const OUT = 'build/model/model03'
const MODULE = 'Model03Names.v'
const SCENARIOS = ['te-poc', 'anchor']
const SCHEMAS = { 'be-mvp-scenario-v2': 2, 'be-mvp-scenario-v3': 3 }
// Policy.v's class_memory, class_channel, and class_domain.
const MEMORY = 0
const CHANNEL = 1
const DOMAIN = 2
const EXACT = 2n ** 53n
const NUMBER = /^(0x[0-9a-f]+|[0-9]+)$/
const FILE_NAME = /^[A-Za-z0-9_][A-Za-z0-9_.-]*$/

class Refusal extends Error {}
class Unreadable extends Error {}

function refuse(condition, message) {
  if (!condition) {
    throw new Refusal(message)
  }
}

function sha256(bytes) {
  return crypto.createHash('sha256').update(bytes).digest('hex')
}

function within(child, parent) {
  const relative = path.relative(parent, child)
  return relative === '' || (relative.split(path.sep)[0] !== '..' && !path.isAbsolute(relative))
}

function isFile(file) {
  return fs.statSync(file, { throwIfNoEntry: false })?.isFile() ?? false
}

function isIndex(value, count) {
  return Number.isInteger(value) && value >= 0 && value < count
}

function json(data, relative) {
  let text
  try {
    text = new TextDecoder('utf-8', { fatal: true }).decode(data)
  } catch {
    throw new Unreadable(`${relative}: not UTF-8`)
  }
  try {
    return JSON.parse(text)
  } catch (error) {
    throw new Unreadable(`${relative}: not JSON: ${error.message}`)
  }
}

// A number of the scenario's, as a BigInt: a decimal or 0x string, or a
// JSON integer that is the number written (below 2^53); and below 2^53,
// so that translate, which reads it as a double, matches extents exactly.
function natural(value, where) {
  refuse(
    (typeof value === 'string' && NUMBER.test(value)) ||
      (Number.isSafeInteger(value) && value >= 0),
    `${where} is not a decimal or 0x string, or a JSON integer below 2^53: ` +
      `${JSON.stringify(value)}`,
  )
  const result = BigInt(value)
  refuse(result < EXACT, `${where} is not below 2^53: ${value}`)
  return result
}

// Each name's extents in the scenario, from the rows that translate reads
// as memory: the windows (by translate's name for a window that no
// labeling entry names), the objects, a v3 scenario's pages, and the
// labeling's memory entries. translate has read each of these rows, and
// refuses a scenario whose rows are not lists of objects.
function extents(name, scenario, version) {
  const found = new Map()
  const add = (key, row, where) => {
    const extent = [
      natural(row.hpa, `${name}: ${where}.hpa`),
      natural(row.bytes, `${name}: ${where}.bytes`),
    ]
    found.set(key, [...(found.get(key) ?? []), extent])
  }
  scenario.domains.forEach((d, i) => add(`window_${d.name}`, d.window, `domains[${i}].window`))
  for (const field of version === 3 ? ['objects', 'pages'] : ['objects']) {
    scenario[field].forEach((row, i) => add(row.name, row, `${field}[${i}]`))
  }
  scenario.labeling.objects.forEach((entry, i) => {
    if (entry.class === 'memory') {
      add(entry.name, entry, `labeling.objects[${i}]`)
    }
  })
  return found
}

function names(translate, name, scenario, version, policy) {
  let translated
  try {
    translated = translate(policy, scenario)
  } catch (error) {
    throw new Refusal(`${name}: translate: ${error.message}`)
  }
  const instance = translated?.instance
  const read = [instance?.labeling?.subjects, instance?.labeling?.objects,
    instance?.view?.channels, instance?.view?.grants, translated?.names?.objects,
    translated?.names?.perms]
  refuse(
    read.every(Array.isArray) && read[4].every((label) => typeof label === 'string'),
    `${name}: translate's result is not of the form read here`,
  )
  const [subjects, objects, rows, grants, labels, perms] = read
  objects.forEach((o, index) =>
    refuse(
      o?.object === index && (o.cls === MEMORY || o.cls === CHANNEL),
      `${name}: translate's object ${index} is not object ${index} of class memory or channel`,
    ),
  )
  refuse(
    labels.length === objects.length,
    `${name}: translate names ${labels.length} objects for ${objects.length}`,
  )
  const twice = labels.find((label, index) => labels.indexOf(label) !== index)
  refuse(twice === undefined, `${name}: two objects are named ${twice}`)
  const found = extents(name, scenario, version)
  const memory = objects
    .filter((o) => o.cls === MEMORY)
    .map((o) => {
      const label = labels[o.object]
      const candidates = found.get(label) ?? []
      refuse(candidates.length > 0, `${name}: no extent for the object ${label}`)
      const [base, size] = candidates[0]
      refuse(
        candidates.every(([b, s]) => b === base && s === size),
        `${name}: two extents for the object ${label}`,
      )
      return [o.object, base, size]
    })
  const channels = objects
    .filter((o) => o.cls === CHANNEL)
    .map((o) => {
      const held = rows.filter((c) => c?.object === o.object)
      refuse(
        held.length === 1,
        `${name}: the channel object ${o.object} is in ${held.length} of the view's channels`,
      )
      const storage = held[0].storage
      refuse(
        objects.some((m) => m.object === storage && m.cls === MEMORY),
        `${name}: the channel object ${o.object} stores in ${storage}, which is not a memory object`,
      )
      return [o.object, storage]
    })
  grants.forEach((g) =>
    refuse(
      [MEMORY, CHANNEL, DOMAIN].includes(g?.cls),
      `${name}: a grant of class ${g?.cls}, which the bridge neither rebuilds nor takes as further`,
    ),
  )
  const further = grants
    .filter((g) => g.cls === DOMAIN)
    .map((g) => {
      refuse(
        isIndex(g.subject, subjects.length) && isIndex(g.object, subjects.length),
        `${name}: the further grant of ${g.subject} on ${g.object} names no subject`,
      )
      refuse(
        Array.isArray(g.perms) && g.perms.every((perm) => isIndex(perm, perms.length)),
        `${name}: the further grant of ${g.subject} on ${g.object} has a permission ` +
          'that translate does not name',
      )
      return [g.subject, g.object, g.cls, [...g.perms]]
    })
  return { memory, channels, further }
}

function render(scenarios, inputs) {
  const lines = [
    '(* SPDX-License-Identifier: GPL-3.0-only *)',
    '(*',
    ' * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>',
    ' *)',
    '',
    '(*',
    ` * Generated by ${GENERATOR} at each build; do not edit,`,
    " * and do not commit. The names of Architecture Model 0.3's bridge to the",
    ' * policy layer (planning/architecture-model-0.3.md, 4.7): for each',
    " * scenario, each policy object in translate's numbering, a memory object",
    ' * with its extent and a channel object with its storage object, and the',
    " * further grants, the view's grants of class domain, each its subject,",
    ' * object, class, and permissions. The inputs, each with its SHA-256:',
    ...inputs.map(([relative, digest]) => ` *   ${digest}  ${relative}`),
    ' *)',
    '',
    'From Stdlib Require Import List NArith.',
    'Require Binding.',
    'Import ListNotations.',
  ]
  const items = (rows) => (rows.length === 0 ? '[]' : `[${rows.join(';\n   ')}]`)
  for (const [name, version, { memory, channels, further }] of scenarios) {
    const ident = name.replaceAll('-', '_')
    lines.push(
      '',
      `(* ${name} (scenario schema v${version}): ${memory.length + channels.length} policy ` +
        `objects, ${memory.length} of class memory`,
      `   and ${channels.length} of class channel; further grants: ${further.length}. *)`,
      `Definition ${ident}_memory_objects : list (nat * Binding.extent) :=`,
      `  ${items(
        memory.map(
          ([object, base, size]) =>
            `(${object}, {| Binding.extent_base := 0x${base.toString(16)}%N; ` +
            `Binding.extent_size := 0x${size.toString(16)}%N |})`,
        ),
      )}.`,
      `Definition ${ident}_channel_objects : list (nat * nat) :=`,
      `  ${items(channels.map(([object, storage]) => `(${object}, ${storage})`))}.`,
      `Definition ${ident}_further_grants : list (nat * nat * nat * list nat) :=`,
      `  ${items(
        further.map(
          ([subject, object, cls, perms]) =>
            `(${subject}, ${object}, ${cls}, [${perms.join('; ')}])`,
        ),
      )}.`,
    )
  }
  return `${lines.join('\n')}\n`
}

async function generate(root) {
  const inputs = []
  const read = (relative) => {
    let data
    try {
      data = fs.readFileSync(path.join(root, relative))
    } catch (error) {
      throw new Unreadable(`${relative}: ${error.message}`)
    }
    inputs.push([relative, sha256(data)])
    return data
  }
  const before = read(FIXTURES)
  let imported
  try {
    imported = await import(pathToFileURL(path.join(root, FIXTURES)).href)
  } catch (error) {
    throw new Unreadable(`${FIXTURES}: ${error.name}: ${error.message}`)
  }
  if (typeof imported.translate !== 'function') {
    throw new Unreadable(`${FIXTURES}: has no function translate`)
  }
  let after
  try {
    after = fs.readFileSync(path.join(root, FIXTURES))
  } catch (error) {
    throw new Unreadable(`${FIXTURES}: ${error.message}`)
  }
  if (!after.equals(before)) {
    throw new Unreadable(`${FIXTURES}: changed while it was imported`)
  }
  const scenarios = []
  const summaries = []
  for (const name of SCENARIOS) {
    const directory = `mvp/scenarios/${name}`
    const scenario = json(read(`${directory}/scenario.json`), `${directory}/scenario.json`)
    const version = SCHEMAS[scenario?.schema]
    refuse(version !== undefined, `${name}: schema is not ${Object.keys(SCHEMAS).join(' or ')}`)
    refuse(
      typeof scenario.policy === 'string' && FILE_NAME.test(scenario.policy),
      `${name}: policy is not the name of a file of its scenario's directory`,
    )
    // As the policy layer's generator reads a policy: its bytes as ASCII.
    const policy = read(`${directory}/${scenario.policy}`).toString('ascii')
    const named = names(imported.translate, name, scenario, version, policy)
    scenarios.push([name, version, named])
    summaries.push(
      `${TAG}: ${name} schema=v${version} ` +
        `objects=${named.memory.length + named.channels.length} memory=${named.memory.length} ` +
        `channels=${named.channels.length} further_grants=${named.further.length}`,
    )
  }
  return { module: render(scenarios, inputs), summaries, count: inputs.length }
}

async function run(root, out) {
  let generated
  try {
    generated = await generate(root)
  } catch (error) {
    if (!(error instanceof Refusal || error instanceof Unreadable)) {
      throw error
    }
    console.log(`${TAG}: FAIL ${error.message}`)
    return error instanceof Unreadable ? 2 : 1
  }
  const data = Buffer.from(generated.module, 'utf8')
  const target = path.join(out, MODULE)
  try {
    fs.mkdirSync(out, { recursive: true })
    if (!(isFile(target) && fs.readFileSync(target).equals(data))) {
      const temporary = path.join(out, `.${MODULE}.${process.pid}.tmp`)
      try {
        fs.writeFileSync(temporary, data, { flag: 'wx' })
        fs.renameSync(temporary, target)
      } finally {
        fs.rmSync(temporary, { force: true })
      }
    }
  } catch (error) {
    console.log(`${TAG}: FAIL ${target}: ${error.message}`)
    return 1
  }
  for (const line of generated.summaries) {
    console.log(line)
  }
  console.log(
    `${TAG}: PASS instances=${SCENARIOS.length} inputs=${generated.count} ` +
      `sha256=${sha256(data).slice(0, 12)}`,
  )
  return 0
}

// The self-test's seeded defects, each an edit of the copied inputs.
function editScenario(name, change) {
  return (files) => {
    const relative = `mvp/scenarios/${name}/scenario.json`
    const scenario = JSON.parse(files[relative])
    change(scenario)
    files[relative] = `${JSON.stringify(scenario, null, 1)}\n`
  }
}

function replaceOnce(relative, old, replacement) {
  return (files) => {
    refuse(files[relative].split(old).length === 2, `${JSON.stringify(old)} not once in ${relative}`)
    files[relative] = files[relative].replace(old, () => replacement)
  }
}

function setFile(relative, contents) {
  return (files) => {
    files[relative] = contents
  }
}

// te-poc's staging object and its labeling entry, changed alike, so that
// translate still matches the one with the other.
function staging(change) {
  return editScenario('te-poc', (s) => {
    for (const row of [...s.objects, ...s.labeling.objects]) {
      if (row.name === 'staging') {
        change(row)
      }
    }
  })
}

// (case, edits, the exit status, what the FAIL line says).
const CASES = [
  ['schema', [editScenario('te-poc', (s) => (s.schema = 'be-mvp-scenario-v4'))], 1,
    'te-poc: schema is not be-mvp-scenario-v2 or be-mvp-scenario-v3'],
  ['policy-path', [editScenario('te-poc', (s) => (s.policy = '../anchor/policy.te'))], 1,
    "te-poc: policy is not the name of a file of its scenario's directory"],
  ['translate-refusal',
    [replaceOnce('mvp/scenarios/te-poc/policy.te', 'type monitor_t;', 'type monitor_t; %')], 1,
    'te-poc: translate: policy: "%" is not in the notation'],
  ['result-form', [replaceOnce(FIXTURES, 'perms: [...V1_PERMS, ...permExtras.keys()],',
    "perms: 'v1',")], 1, "te-poc: translate's result is not of the form read here"],
  ['object-order', [replaceOnce(FIXTURES,
    'cls: cls(o.cls) }))\n        .sort(byObject),\n      labels,',
    'cls: cls(o.cls) })),\n      labels,')], 1, "te-poc: translate's object 2 is not object 2"],
  ['label-unmatched', [editScenario('anchor', (s) => s.labeling.objects.push(
    { name: 'spare', class: 'memory', hpa: '0x200000000', bytes: '0x1000', type: 'monitor_mem_t' },
  ))], 1, 'anchor: translate names '],
  ['name-twice', [editScenario('te-poc', (s) => {
    s.labeling.objects = s.labeling.objects.filter((e) => e.name !== 'g1_window')
    s.labeling.objects.find((e) => e.name === 'g0_window').name = 'window_G1'
  })], 1, 'te-poc: two objects are named window_G1'],
  ['extent-two', [editScenario('te-poc', (s) => s.objects.push(
    { name: 'window_G0', class: 'memory', hpa: '0x200000000', bytes: '0x1000', owner: 'monitor' },
  ))], 1, 'te-poc: two extents for the object window_G0'],
  ['extent-absent', [replaceOnce(FIXTURES, '    objects,\n  }\n  return { instance, names }',
    '    objects: objects.map((name) => `${name}_x`),\n  }\n  return { instance, names }')], 1,
    'te-poc: no extent for the object g0_window_x'],
  ['number-large', [staging((row) => (row.hpa = '0x20000000000000'))], 1,
    'te-poc: objects[4].hpa is not below 2^53: 0x20000000000000'],
  ['number-unsafe', [staging((row) => (row.bytes = 2 ** 53))], 1,
    'te-poc: objects[4].bytes is not a decimal or 0x string, or a JSON integer below 2^53: ' +
      '9007199254740992'],
  ['number-form', [replaceOnce(FIXTURES, '/^(0x[0-9a-f]+|[0-9]+)$/.test(String(value))',
    '/^(0[xX][0-9a-f]+|[0-9]+)$/.test(String(value))'),
  staging((row) => (row.hpa = '0X108000000'))], 1,
  'te-poc: objects[4].hpa is not a decimal or 0x string, or a JSON integer below 2^53: ' +
    '"0X108000000"'],
  ['channel-twice', [replaceOnce(FIXTURES, 'channels: config.channels.map((c) => ({',
    'channels: [...config.channels, ...config.channels].map((c) => ({')], 1,
    "is in 2 of the view's channels"],
  ['channel-storage', [replaceOnce(FIXTURES, 'storage: objectOf(`object:${c.object}`),',
    'storage: objectOf(`channel:${c.name}`),')], 1, 'which is not a memory object'],
  ['grant-class', [replaceOnce(FIXTURES,
    "grant(d.name, `window:${d.name}`, 'memory', ['map', ...d.rights])",
    "grant(d.name, `window:${d.name}`, 'manifest', ['map', ...d.rights])")], 1,
    'te-poc: a grant of class 3'],
  ['grant-subject', [replaceOnce(FIXTURES, '? subjectOf(g.object.slice(8))',
    '? subjectOf(g.object.slice(8)) + 7')], 1, 'anchor: the further grant of 1 on 9 names no subject'],
  ['grant-permission', [replaceOnce(FIXTURES, 'perms: [...V1_PERMS, ...permExtras.keys()],',
    'perms: [...V1_PERMS.slice(0, 8), ...permExtras.keys()],')], 1,
    'has a permission that translate does not name'],
  ['fixtures-absent', [setFile(FIXTURES, null)], 2, `${FIXTURES}: ENOENT`],
  ['fixtures-unimportable', [replaceOnce(FIXTURES, "\nimport crypto from 'node:crypto'\n",
    "\nimport crypto from 'node:crypto'\nthrow new RangeError('seeded')\n")], 2,
    `${FIXTURES}: RangeError: seeded`],
  ['fixtures-no-translate', [replaceOnce(FIXTURES, 'export function translate(',
    'export function translated(')], 2, `${FIXTURES}: has no function translate`],
  ['fixtures-changed', [(files) => {
    files[FIXTURES] += "fs.appendFileSync(fileURLToPath(import.meta.url), '// changed\\n')\n"
  }], 2, `${FIXTURES}: changed while it was imported`],
  ['fixtures-removed', [(files) => {
    files[FIXTURES] += 'fs.rmSync(fileURLToPath(import.meta.url))\n'
  }], 2, `${FIXTURES}: ENOENT`],
  ['not-json', [setFile('mvp/scenarios/te-poc/scenario.json', '{,\n')], 2,
    'mvp/scenarios/te-poc/scenario.json: not JSON'],
  ['not-utf8', [setFile('mvp/scenarios/anchor/scenario.json', Buffer.from([0x7b, 0xff, 0x7d]))], 2,
    'mvp/scenarios/anchor/scenario.json: not UTF-8'],
  ['policy-absent', [setFile('mvp/scenarios/anchor/policy.te', null)], 2,
    'mvp/scenarios/anchor/policy.te: ENOENT'],
]

// A module of Examples: each scenario's objects as translate numbers them,
// each memory object's extent its labeling entry's, each channel object's
// storage, and the further grants, as the view has them.
async function examples(root) {
  const { translate } = await import(pathToFileURL(path.join(root, FIXTURES)).href)
  const lines = ['From Stdlib Require Import List NArith.', 'Require Binding Model03Names.',
    'Import ListNotations Model03Names.']
  for (const name of SCENARIOS) {
    const directory = path.join(root, 'mvp/scenarios', name)
    const scenario = JSON.parse(fs.readFileSync(path.join(directory, 'scenario.json'), 'utf8'))
    const policy = fs.readFileSync(path.join(directory, scenario.policy)).toString('ascii')
    const { instance, names: named } = translate(policy, scenario)
    const entries = new Map(scenario.labeling.objects.map((entry) => [entry.name, entry]))
    const ident = name.replaceAll('-', '_')
    const memory = instance.labeling.objects.filter((o) => o.cls === MEMORY).map((o) => {
      const entry = entries.get(named.objects[o.object])
      return `(${o.object}, ${entry.hpa}%N, ${entry.bytes}%N)`
    })
    lines.push(
      `Example ${ident}_memory : map (fun o => (fst o, Binding.extent_base (snd o), ` +
        `Binding.extent_size (snd o))) ${ident}_memory_objects = [${memory.join('; ')}] ` +
        ':= eq_refl.',
      `Example ${ident}_channels : ${ident}_channel_objects = [${instance.view.channels
        .map((c) => `(${c.object}, ${c.storage})`).join('; ')}] := eq_refl.`,
      `Example ${ident}_further : ${ident}_further_grants = [${instance.view.grants
        .filter((g) => g.cls === DOMAIN)
        .map((g) => `(${g.subject}, ${g.object}, ${g.cls}, [${g.perms.join('; ')}])`)
        .join('; ')}] := eq_refl.`,
    )
  }
  return `${lines.join('\n')}\n`
}

async function selfTest(scratch) {
  const label = `${TAG}_SELF_TEST`
  if (within(REPOSITORY, scratch) ||
      (within(scratch, REPOSITORY) && !within(scratch, path.join(REPOSITORY, 'build')))) {
    console.log(`${label}: FAIL ${scratch} would hold the source`)
    return 1
  }
  if (fs.statSync(scratch, { throwIfNoEntry: false })?.isDirectory() &&
      fs.readdirSync(scratch).length > 0 && !isFile(path.join(scratch, MARKER))) {
    console.log(`${label}: FAIL ${scratch} is not empty and not this self-test's own`)
    return 1
  }
  fs.rmSync(scratch, { recursive: true, force: true })
  fs.mkdirSync(scratch, { recursive: true, mode: 0o700 })
  fs.writeFileSync(path.join(scratch, MARKER), '', { flag: 'wx' })
  const rocqCommand = process.env.ROCQ ?? 'rocq'
  const sources = { [FIXTURES]: fs.readFileSync(path.join(REPOSITORY, FIXTURES), 'utf8') }
  for (const name of SCENARIOS) {
    const relative = `mvp/scenarios/${name}/scenario.json`
    sources[relative] = fs.readFileSync(path.join(REPOSITORY, relative), 'utf8')
    const policy = `mvp/scenarios/${name}/${JSON.parse(sources[relative]).policy}`
    sources[policy] = fs.readFileSync(path.join(REPOSITORY, policy), 'utf8')
  }
  const results = []
  const check = (name, passed, detail = '') => {
    results.push(Boolean(passed))
    console.log(`${passed ? 'ok  ' : 'FAIL'} ${name}${passed ? '' : `: ${String(detail).trim().slice(-600)}`}`)
  }
  const tree = (name, edits = []) => {
    const root = path.join(scratch, name)
    const files = { ...sources }
    for (const edit of edits) {
      edit(files)
    }
    for (const [relative, contents] of Object.entries(files)) {
      if (contents !== null) {
        fs.mkdirSync(path.dirname(path.join(root, relative)), { recursive: true })
        fs.writeFileSync(path.join(root, relative), contents)
      }
    }
    return root
  }
  const command = (root, ...options) => {
    const done = spawnSync(process.execPath, [SELF, '--root', root, ...options], { encoding: 'utf8' })
    return [done.status, `${done.stdout ?? ''}${done.stderr ?? ''}`]
  }
  const rocq = (directory, ...modules) => {
    for (const module of modules) {
      const done = spawnSync(rocqCommand, ['compile', '-q', '-R', path.join(scratch, 'lib'), '',
        '-R', directory, '', `${module}.v`], { cwd: directory, encoding: 'utf8' })
      if (done.error || done.status !== 0) {
        return [done.status ?? 127, `${done.error ?? ''}${done.stdout ?? ''}${done.stderr ?? ''}`]
      }
    }
    return [0, '']
  }
  const stamp = (file) => (isFile(file) ? fs.statSync(file, { bigint: true }).mtimeNs : null)

  const good = tree('good')
  const module = path.join(good, OUT, MODULE)
  let [code, out] = command(good)
  const data = isFile(module) ? fs.readFileSync(module) : Buffer.alloc(0)
  const lines = out.trim().split('\n')
  check('generate', code === 0 && lines.length === SCENARIOS.length + 1 &&
    lines.at(-1) === `${TAG}: PASS instances=${SCENARIOS.length} inputs=` +
      `${Object.keys(sources).length} sha256=${sha256(data).slice(0, 12)}` &&
    SCENARIOS.every((name, index) => lines[index].startsWith(`${TAG}: ${name} schema=v`)), out)
  const recorded = [...data.toString('utf8').matchAll(/^ \* {3}([0-9a-f]{64}) {2}(\S+)$/gm)]
    .map((match) => `${match[2]} ${match[1]}`)
  check('inputs-recorded', recorded.join() === Object.keys(sources)
    .map((relative) => `${relative} ${sha256(fs.readFileSync(path.join(good, relative)))}`)
    .join(), recorded)
  const before = stamp(module)
  ;[code, out] = command(good)
  check('unchanged', code === 0 && before !== null && stamp(module) === before, out)
  ;[code, out] = command(good, '--out', path.join(good, 'build/second'))
  const second = path.join(good, 'build/second', MODULE)
  check('deterministic', code === 0 && isFile(second) && fs.readFileSync(second).equals(data), out)
  ;[code, out] = command(good, '--out', path.join(scratch, 'outside'))
  check('out-outside-build', code === 2 && out.includes('must lie under') &&
    !fs.existsSync(path.join(scratch, 'outside')), out)
  // Made here, not by the generator: a generator that fails on the good
  // tree then fails the cases below by their checks, and the summary prints.
  fs.mkdirSync(path.join(good, 'build'), { recursive: true })
  fs.writeFileSync(path.join(good, 'build/blocked'), 'a file, not a directory\n')
  ;[code, out] = command(good, '--out', path.join(good, 'build/blocked'))
  check('out-unwritable', code === 1 && out.trim().split('\n').length === 1 &&
    out.startsWith(`${TAG}: FAIL ${path.join(good, 'build/blocked', MODULE)}`), out)
  const usages = [['--bogus', good], ['--root'], ['--root', good, '--root', good],
    ['--scratch', path.join(scratch, 'unused')]].map((args) =>
    spawnSync(process.execPath, [SELF, ...args], { encoding: 'utf8' }))
  check('usage', usages.every((done) => done.status === 2 &&
    done.stderr.includes('\nusage: node gen-model03-names.mjs')),
  usages.map((done) => `${done.status} ${done.stdout}${done.stderr}`).join(''))
  for (const [name, edits, status, cause] of CASES) {
    let root
    try {
      root = tree(`case-${name}`, edits)
    } catch (error) {
      check(name, false, error.message)
      continue
    }
    ;[code, out] = command(root)
    check(name, code === status && out.trim().split('\n').length === 1 &&
      out.startsWith(`${TAG}: FAIL `) && out.includes(cause) &&
      !fs.existsSync(path.join(root, OUT, MODULE)), out)
  }
  fs.mkdirSync(path.join(scratch, 'lib'))
  fs.copyFileSync(path.join(REPOSITORY, 'model/proof/Binding.v'), path.join(scratch, 'lib/Binding.v'))
  ;[code, out] = rocq(path.join(scratch, 'lib'), 'Binding')
  check('rocq-library', code === 0, out)
  const directory = path.join(good, OUT)
  fs.mkdirSync(directory, { recursive: true })
  let text = ''
  try {
    text = await examples(good)
    fs.writeFileSync(path.join(directory, 'Check.v'), text)
    ;[code, out] = rocq(directory, 'Model03Names', 'Check')
  } catch (error) {
    ;[code, out] = [1, error.message]
  }
  check('rocq-names', code === 0, out)
  const first = text.indexOf('_memory_objects = [(')
  fs.writeFileSync(path.join(directory, 'Wrong.v'), first < 0 ? '' :
    `${text.slice(0, first)}_memory_objects = [(1${text.slice(first + 20)}`)
  ;[code, out] = rocq(directory, 'Wrong')
  check('rocq-wrong-value-refused', first >= 0 && code !== 0 && code !== 127 &&
    out.includes('eq_refl'), out)
  const passed = results.every(Boolean)
  if (passed) {
    fs.rmSync(scratch, { recursive: true, force: true })
  }
  console.log(`${label}: ${passed ? 'PASS' : 'FAIL'} cases=${results.length}` +
    `${passed ? '' : ` failed=${results.filter((result) => !result).length}`}`)
  return passed ? 0 : 1
}

function usage(message) {
  console.error(`${message}\nusage: node gen-model03-names.mjs [--root DIR] [--out DIR]\n` +
    '       node gen-model03-names.mjs --self-test [--scratch DIR]')
  return 2
}

async function main(argv) {
  const options = {}
  for (let index = 0; index < argv.length; index += 1) {
    const flag = argv[index]
    const key = flag.slice(2)
    if (key in options || !['--root', '--out', '--scratch', '--self-test'].includes(flag)) {
      return usage(`${flag}: not an option, or given twice`)
    }
    if (flag === '--self-test') {
      options[key] = true
    } else if (index + 1 < argv.length) {
      options[key] = path.resolve(argv[(index += 1)])
    } else {
      return usage(`${flag} needs a directory`)
    }
  }
  if (options['self-test']) {
    if (options.root || options.out) {
      return usage('--self-test takes only --scratch')
    }
    return selfTest(options.scratch ?? path.join(REPOSITORY, OUT, 'names-self-test'))
  }
  if (options.scratch) {
    return usage('--scratch goes with --self-test')
  }
  const root = options.root ?? REPOSITORY
  const out = options.out ?? path.join(root, OUT)
  if (!within(out, path.join(root, 'build'))) {
    return usage(`--out ${out} must lie under ${path.join(root, 'build')}`)
  }
  return run(root, out)
}

if (process.argv[1] && path.resolve(process.argv[1]) === SELF) {
  process.exitCode = await main(process.argv.slice(2))
}
