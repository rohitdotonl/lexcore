# LexCore selection lookup for Linux Chromium

The popup uses a local Python installation of LexCore. Confirm that `/usr/bin/python3 -c 'import lexcore'` works. The browser must allow unpacked extensions and native messaging. No changes to browser policy are required or recommended.

1. From the LexCore checkout, run `python3 clients/chromium/build.py --build "$HOME/lexcore-selection"`. Choose a new directory and keep it in place.
2. In Chromium's extensions page, load that directory as an unpacked extension and copy the generated ID.
3. Run `python3 clients/chromium/build.py --register EXTENSION_ID`, replacing the last argument with that ID. For Google Chrome's standard Linux profile add `--browser google-chrome`. Registration copies the host into `~/.local/lib/lexcore-selection/` and writes a browser manifest restricted to that extension ID.
4. Select ordinary visible text on a webpage and invoke the toolbar action or Alt+Shift+L if available. Try selecting *bank* in “We sat by the river bank.” The first contextual lookup can take several seconds while the local models load. Later lookups reuse the same local process, which exits after five minutes without a request. After updating the dictionary, wait for it to exit or reload the extension.

The action runs only when invoked. It uses activeTab, scripting and nativeMessaging. It has no clipboard, browsing history or permanent website access. It reads a selection and nearby text in the top document, keeps at most 512 UTF-16 units on each side, and sends only the lookup to the local worker. It saves no history. It skips form fields, editable content and marked private areas. Sensitive text in ordinary prose cannot be recognised automatically. Embedded frames, browser-internal pages, built-in PDF viewers and scanned images are outside this prototype.

To update an earlier build, delete its directory, build again at the same path and reload the extension. Then repeat step 3 to install the new host. An older host still works, but starts again for every lookup.

To remove it, remove the extension through the browser and delete its `org.lexcore.selection.json` manifest under `~/.config/chromium/NativeMessagingHosts/` or the corresponding Google Chrome directory. Remove the host script when no browser uses it.
