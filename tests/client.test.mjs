import {test} from "node:test"
import assert from "node:assert/strict"
import {spawn} from "node:child_process"
import {createInterface} from "node:readline"
import {lexCore} from "../clients/lexcore.mjs"

test("a host can keep one worker open across lookups, cards and errors", {timeout: 20000}, async t => {
    const child = spawn("python3", ["-B", "-m", "lexcore", "serve"], {stdio: ["pipe", "pipe", "inherit"]})
    t.after(() => child.stdin.end())
    const replies = createInterface({input: child.stdout})[Symbol.asyncIterator]()
    const client = lexCore(async job => {
        child.stdin.write(JSON.stringify(job) + "\n")
        return JSON.parse((await replies.next()).value)
    })
    const lookup = await client.lookup("bank", {context: "river"})
    const sense = lookup.groups[0].senses[0]
    const card = await client.study("bank", {sense_id: sense.id})
    assert.equal(card.sense.id, sense.id)
    assert.equal(await client.study("bank", {sense_id: "missing"}), null)
    await assert.rejects(client.reverse("animal", {limit: -1}))
    const match = await client.reverse("fear of heights")
    assert.equal(match.results[0].word, "acrophobia")
    assert.ok((await client.suggest("aff")).suggestions.includes("affect"))
    assert.ok((await client.pronounce("dictionary", {region: "UK"})).regions[0].ipa)
})

test("unknown reply formats fail explicitly", async () => {
    const client = lexCore(async () => ({version: 2}))
    await assert.rejects(client.lookup("test"), /Incompatible/)
})

test("progressive lookup requests refinement only on demand", async () => {
    const jobs = []
    const client = lexCore(async job => {
        jobs.push(job)
        return {version: 1, refinementPending: Boolean(job.preview && job.context)}
    })
    const options = {context: "She took a seat.", limit: 1}
    const results = client.lookupProgressively("seat", options)
    assert.equal((await results.next()).value.refinementPending, true)
    assert.deepEqual(jobs, [{action: "lookup", query: "seat", ...options, preview: true}])
    assert.equal((await results.next()).value.refinementPending, false)
    assert.equal((await results.next()).done, true)
    assert.deepEqual(jobs[1], {action: "lookup", query: "seat", ...options})
    for await (const result of client.lookupProgressively("seat", options)) {
        assert.ok(result.refinementPending)
        break
    }
    for await (const result of client.lookupProgressively("seat")) {
        assert.equal(result.refinementPending, false)
    }
    assert.equal(jobs.length, 4)
})

import {selectionRequest} from "../clients/lexcore.mjs"

test("selection offsets identify the second reading after non-BMP text", () => {
    const text = "🌿 We saw the bank on the river bank yesterday."
    const i = text.lastIndexOf("bank")
    assert.deepEqual(selectionRequest(text, i, i + 5), {query:"bank", context:text, span:[31,35]})
})

test("selections are bounded, paragraph-local and optional", async () => {
    const text = "private\nWe sat by the river bank. Next sentence.\nsecret"
    const i = text.indexOf("bank")
    assert.deepEqual(selectionRequest(text, i, i+4),
        {query:"bank", context:"We sat by the river bank.", span:[20,24]})
    assert.deepEqual(selectionRequest("book",0,4), {query:"book"})
    assert.equal(selectionRequest(text,-1,4), null)
    assert.equal(selectionRequest("a".repeat(81),0,81), null)
    const client = lexCore(() => assert.fail("no selection must send nothing"))
    assert.equal(await client.lookupSelection(), null)
})
