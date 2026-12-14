/**
 * A host supplies one asynchronous JSON request/reply operation.
 * The caller owns transport, storage and scheduling. No network or platform imports.
 */
export function lexCore(request) {
    if (typeof request !== "function") throw new TypeError("Expected a request function")
    async function ask(action, query, options) {
        if (typeof query !== "string") throw new TypeError("Expected a string query")
        const reply = await request({...options, action, query})
        if (reply?.error) throw new Error(reply.error)
        if (reply?.version !== 1) throw new Error("Incompatible LexCore response")
        return reply
    }
    return Object.freeze({
        lookup: (query, options) => ask("lookup", query, options),
        async *lookupProgressively(query, options) {
            const full = {...options}
            delete full.preview
            const first = await ask("lookup", query, {...full, preview: true})
            const pending = first.refinementPending
            yield first
            if (pending) yield await ask("lookup", query, full)
        },
        suggest: (query, options) => ask("suggest", query, options),
        analyze: query => ask("analyze", query),
        pronounce: (query, options) => ask("pronounce", query, options),
        synonyms: (query, options) => ask("synonyms", query, options),
        reverse: (description, options) => ask("reverse", description, options),
        study: async (query, options) => (await ask("study", query, options)).card
    })
}
