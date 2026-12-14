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
        async lookupSelection(doc = globalThis.document) {
            const selection = documentSelection(doc)
            if (!selection) return null
            const {query, ...options} = selection
            return ask("lookup", query, options)
        },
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

// Native readers supply UTF-16 offsets into an already authorised text block.
// The worker expects Python character offsets, including for non-BMP text.
export function selectionRequest(text, start, end) {
    if (typeof text !== "string" || !Number.isInteger(start) || !Number.isInteger(end) ||
        start < 0 || end <= start || end > text.length || end - start > 256) return null
    const raw = text.slice(start, end)
    const query = raw.trim()
    if (!query || [...query].length > 80 || /[\r\n\uFFFC]/u.test(query)) return null
    start += raw.length - raw.trimStart().length
    end = start + query.length
    const left = text.slice(Math.max(0, start - 512), start).split(/[\r\n\uFFFC]/u).pop()
    const right = text.slice(end, end + 512).split(/[\r\n\uFFFC]/u)[0]
    const before = left.split(/(?<=[.!?])\s+/u)
    const after = right.split(/(?<=[.!?])\s+/u)
    let prefix = before.at(-1), suffix = after[0]
    if ((prefix + query + suffix).trim().split(/\s+/u).length < 5) {
        prefix = before.slice(-2).join(" ")
        suffix = after.slice(0, 2).join(" ")
    }
    prefix = prefix.trimStart()
    suffix = suffix.trimEnd()
    if (!prefix && !suffix) return {query}
    const offset = [...prefix].length
    return {query, context: prefix + query + suffix, span: [offset, offset + [...query].length]}
}

const privateArea = "input,textarea,select,[contenteditable],[role=textbox],[data-lexcore-private],script,style,noscript,[hidden],[aria-hidden=true]"
const boundary = "p,li,td,th,blockquote,pre,figcaption,h1,h2,h3,h4,h5,h6,div,article,section,body"

// Called only on a host's lookup action. No listeners, clipboard or storage.
export function documentSelection(doc = globalThis.document) {
    const selected = doc?.getSelection?.()
    if (!selected || selected.rangeCount !== 1 || selected.isCollapsed ||
        doc.designMode === "on" || doc.activeElement?.closest(privateArea)) return null
    const range = selected.getRangeAt(0)
    const {startContainer: start, endContainer: end} = range
    if (start.nodeType !== 3 || end.nodeType !== 3 ||
        start.getRootNode() !== doc || end.getRootNode() !== doc) return null
    const block = start.parentElement.closest(boundary)
    if (!block || block !== end.parentElement.closest(boundary) || block.closest(privateArea)) return null

    // Walk outwards from the selection, stopping at a paragraph, hidden
    // text or a form. Avoid copying a whole book into a temporary string.
    function safe(node) {
        if (node.parentElement.closest(boundary) !== block || node.parentElement.closest(privateArea)) return false
        for (let el = node.parentElement; el; el = el.parentElement) {
            const style = doc.defaultView.getComputedStyle(el)
            if (style.display === "none" || style.visibility !== "visible" ||
                (style.webkitTextSecurity && style.webkitTextSecurity !== "none")) return false
        }
        return true
    }
    if (!safe(start) || !safe(end)) return null
    const walker = doc.createTreeWalker(block, 5) // SHOW_ELEMENT | SHOW_TEXT
    walker.currentNode = start
    for (let i = 0; walker.currentNode !== end; i++) {
        const node = walker.nextNode()
        if (!node || i >= 64 || (node.nodeType === 1 ? node.matches(privateArea + ",br") : !safe(node))) return null
    }
    const raw = range.toString()
    if (!raw || raw.length > 256 || raw.trim() !== selected.toString().trim()) return null
    function around(backwards) {
        const anchor = backwards ? start : end
        const index = backwards ? range.startOffset : range.endOffset
        let result = backwards ? anchor.data.slice(Math.max(0, index-512), index) : anchor.data.slice(index, index+512)
        walker.currentNode = anchor
        for (let i = 0; i < 128 && result.length < 512; i++) {
            const node = backwards ? walker.previousNode() : walker.nextNode()
            if (!node) break
            if (node.nodeType === 1) {
                if (node.matches(privateArea + ",br," + boundary)) break
                continue
            }
            if (!safe(node)) break
            const room = 512 - result.length
            result = backwards ? node.data.slice(-room) + result : result + node.data.slice(0, room)
        }
        return result
    }
    const prefix = around(true)
    return selectionRequest(prefix + raw + around(false), prefix.length, prefix.length + raw.length)
}
