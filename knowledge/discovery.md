# Discovery: what starting documents need
Checked for: App Store, Google Play and Chrome Web Store rules on 2027-01-01

For `/discover`. Each line is something to check in the project's design and documents. It becomes a question only if it fits this product and nothing answers it yet. `(setup)` means it was missing when a real project started.

## What good starting documents hold
From the process itself, so without a source per line. An agent with no history needs:
- **Why and who:** the user's situation, and what they do today instead.
- **First version:** everything in it by name, everything left out by name, agreed by the owner.
- **Each feature:** what the user can do after it, its screens, and which features have to exist before it.
- **What features share:** accounts, data and where it is kept, money, platforms and their oldest version, languages, limits as numbers.
- **Facts:** stack, commands, what is unsafe to touch, and how QA sees a result without the owner's own account.
- **Open questions:** each with the feature it blocks.

## What they tend to miss
- **Put every screen of the design next to the first version, and ask about each one that isn't in it.** Finished screens showed features the requirements had under "Later", and some they never mentioned. (setup)
- **Get a yes for each item of the first version.** The list stayed "proposed", and the design was drawn for a different one. (setup)
- **Give every platform limit a source and a date, and check it again when the design ignores it.** The requirements called something impossible that the design was built on. (setup)
- **List the screens the first version needs and nobody drew,** such as setup, sign-in, settings, waiting and errors. Of 16 finished screens, one showed the app itself. (setup)
- **For every number or status a screen shows, ask what calculates it, where, and from which system version.** One was possible only on the newest system, and one of its states came from the server. (setup)
- **Read the notes beside the screens.** Risks, store rules and sizes stood there and in no document. (setup)
- **When a feature rests on something unofficial, ask what happens the day it stops working,** and whether the first version can do without it. (setup)
- **When the product already exists on another platform, ask for each feature what is different here.** A method that worked with a hardware keyboard gave wrong results on a touch screen. (setup)
- **Check that what the documents call built is on the main branch.** A finished part was only on a side branch, and new work starts from main. (setup)
- **Ask which accounts, memberships and keys the first version needs, and whether the owner has them.** It was still open whether the app could be released at all. (setup)
- **Sort open questions by what they block.** One that stops the first feature stood in the same list as one that only matters at release. (setup)

## Accounts and personal data
- **Ask how an account is deleted and what happens to its data.** Both app stores require it inside the app, Google Play also on the web. ([App Store 5.1.1](https://developer.apple.com/app-store/review/guidelines/#5.1.1), [Google Play](https://support.google.com/googleplay/android-developer/answer/13327111))
- **Ask what works without an account.** The App Store wants no sign-in where the features don't need one. ([App Store 5.1.1](https://developer.apple.com/app-store/review/guidelines/#5.1.1))
- **Ask which personal data is kept, why, and for how long.** In the EU people can ask to have it erased and to get a copy. ([GDPR 17](https://gdpr-info.eu/art-17-gdpr/), [GDPR 20](https://gdpr-info.eu/art-20-gdpr/))

## Phone app
- **Ask first who gets the first version:** the owner's phone, testers, or everyone in the store. Most store rules below count only for the last one. (setup)
- **Ask what the user can still do after refusing each permission.** The App Store asks for another way where one is possible. ([App Store 5.1.1](https://developer.apple.com/app-store/review/guidelines/#5.1.1))
- **Ask how it earns money before the screens are agreed.** Digital features and subscriptions normally need in-app purchase, and the exceptions depend on the country. ([App Store 3.1](https://developer.apple.com/app-store/review/guidelines/#3.1))
- **If people sign in with Google, Facebook or similar, ask which private option stands next to it.** The App Store requires an equal one, with few exceptions. ([App Store 4.8](https://developer.apple.com/app-store/review/guidelines/#4.8))
- **Ask how the store's reviewer gets in.** An app with sign-in needs a demo account and a running server. ([App Store 2.1](https://developer.apple.com/app-store/review/guidelines/#2.1))
- **Keyboard extension: ask what works without full access, and how the user gets to the next keyboard.** It must work without it, and may open no app except Settings. ([App Store 4.4.1](https://developer.apple.com/app-store/review/guidelines/#4.4.1))

## Browser extension
- **Ask for the one sentence that covers every feature.** An extension must have a single purpose, and unrelated features belong in a second one. ([Chrome](https://developer.chrome.com/docs/webstore/program-policies/quality-guidelines))
- **Ask which sites and permissions the first version needs, and which feature needs each.** Asking ahead for later features isn't allowed, and an update that adds a permission with a warning switches the extension off until the user agrees. ([policy](https://developer.chrome.com/docs/webstore/program-policies/permissions), [warnings](https://developer.chrome.com/docs/extensions/develop/concepts/permission-warnings))
- **Ask what page content is collected or sent, and where the user agrees to it.** It has to be shown in the product itself, a privacy policy alone isn't enough. ([Chrome](https://developer.chrome.com/docs/webstore/program-policies/user-data-faq))

## Web app
- **Ask which accessibility level it has to reach, then check the design's colours against it.** AA needs 4.5:1 for text and 3:1 for controls. Everything has to work with the keyboard already at level A. ([WCAG 2.2](https://www.w3.org/TR/WCAG22/))

## Desktop app
- **Ask how people get it: a store or a download.** A download for macOS has to be signed with a Developer ID and checked by Apple (notarization). ([Apple](https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution))

## API
- **Ask which requests a client may send twice.** Clients shouldn't repeat a `POST` on their own unless they know it is safe, so a lost answer needs a rule. ([RFC 9110, 9.2.2](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2))
