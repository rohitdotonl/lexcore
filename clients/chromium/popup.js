async function show() {
    const status = document.querySelector("#status")
    let selection
    try {
        const [tab] = await chrome.tabs.query({active: true, currentWindow: true})
        const [frame] = await chrome.scripting.executeScript({
            target: {tabId: tab.id}, files: ["selection.js"]
        })
        selection = frame.result
    } catch {
        status.textContent = "This page does not allow selection lookup."
        return
    }
    if (!selection) {
        status.textContent = "Select a word in regular page text and try again."
        return
    }
    document.querySelector("#word").textContent = selection.query
    status.textContent = "Looking up locally…"
    try {
        const answer = await chrome.runtime.sendNativeMessage("org.lexcore.selection", selection)
        if (answer.error) throw new Error()
        status.textContent = answer.meanings.length
            ? (selection.context ? "With sentence context" : "Word only")
            : "No entry found."
        for (const meaning of answer.meanings) {
            const item = document.createElement("li")
            item.textContent = meaning
            document.querySelector("#meanings").append(item)
        }
    } catch {
        status.textContent = "Local lookup failed. Check the LexCore installation and browser host."
    }
}
show()
