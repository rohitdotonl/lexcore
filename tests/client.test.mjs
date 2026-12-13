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
