// Keep one local host open so later lookups reuse its loaded dictionary and
// models. The host exits when idle. The next lookup then starts another.
let port = null
let last = 0
const waiting = new Map()

function connect() {
    const current = chrome.runtime.connectNative("org.lexcore.selection")
    current.onMessage.addListener(answer => {
        const {requestId, ...result} = answer
        // A host registered by an earlier version replies once, without an ID.
        const key = requestId ?? waiting.keys().next().value
        waiting.get(key)?.reply(result)
        waiting.delete(key)
    })
    current.onDisconnect.addListener(() => {
        void chrome.runtime.lastError
        if (port === current) port = null
        const lost = [...waiting]
        waiting.clear()
        for (const [, job] of lost) {
            // The host can reach its idle limit just as a request is sent.
            if (job.retried) job.reply({error: true})
            else send({...job, retried: true})
        }
    })
    return current
}

function send(job) {
    const requestId = ++last
    waiting.set(requestId, job)
    port ??= connect()
    port.postMessage({...job.selection, requestId})
}

chrome.runtime.onMessage.addListener((selection, sender, reply) => {
    send({selection, reply, retried: false})
    return true
})
