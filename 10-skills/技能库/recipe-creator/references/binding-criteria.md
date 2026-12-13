# Bindings, events, activity, and host data

## Decide bindings at mint time

A card button does not ask a language model to fill in missing arguments. Wire
an action only when its arguments are known when the card is minted, or come
from a small declared user input slot. Burn in a snapshot when the answer is
already known; let the user enter a value when only they can decide it.

Write the Recipe's portable requirement as intent, such as “refresh weather
from the declared weather service for this city.” The Hana mint may map that
intent to a concrete tool. Do not place one host's arbitrary tool schema in a
portable Recipe promise.

The smallest Hana binding with no input is `time.now`:

```json
{ "toolBindings": { "stamp-time": { "tool": "time.now" } } }
```

If a weather binding needs a specific remote host, declare the host in its
binding input and call it with a concrete URL, for example:

```json
{
  "toolBindings": {
    "refresh-weather": {
      "tool": "fetch.request",
      "input": { "hosts": ["api.open-meteo.com"] }
    }
  }
}
```

The card then supplies a URL under that declared host. A vague weather example
without `input.hosts` is not a usable Hana fetch binding.

## Four different channels

- **`card.state`** remembers the card’s readable state. A chat-sourced pin shares it with the original card; edits saved on either surface update the other. `[data-persist]` controls backfill automatically without interrupting active editing. For a custom view, subscribe with `card.state.onChange(update)` to redraw from the full new state.
- **`card.invoke(bindingId, input?)`** runs a declared binding and returns its
  result envelope. A side-effecting action belongs here when the card needs an
  outcome.
- **`card.emit(name, payload?, to?)`** tells the current conversation about a
  meaningful user action that needs the Agent to respond. `ok: true` means the
  host accepted delivery, not that the Agent replied. `name` matches
  `^[a-z0-9][a-z0-9._-]{0,63}$`; `payload` is JSON-serializable and at most
  8192 UTF-8 bytes when serialized. Omit `to` unless the user explicitly chose
  another session. With no route, present the failure envelope rather than
  pretending the Agent received it.
- **`card.track(name, payload?)`** writes a quiet per-card activity record for
  later inspection. It does not wake the Agent, run a binding, or replace state.

Use `emit` for “the Agent should react now,” `track` for “keep a record,” and
state for “show this again when the card opens.”

## Negotiate before optional work

Bridge requests return a Promise of an envelope and do not reject:

```js
const envelope = await window.card.capabilities();
const capabilities = envelope.ok === true ? envelope.result.capabilities : null;
```

Core capabilities such as `state`, `invoke`, and `emit` use string state words.
Hana extensions can use descriptors such as `{ status: "available" }`. Do not
assume an extension exists. Check the documented operation and proceed only
when its string or `status` is `available` or `local_fallback`; otherwise keep
the snapshot useful and make the unavailable interaction clear.

Host data is an extension with two distinct names: `data` describes the
feature, while `data.get` is the operation. After negotiation,
`await window.card.data.get()` reads the current host-owned document. Calling
`window.card.data.onChange(callback)` only subscribes to later replacement
documents; it does not immediately call `callback`, and it returns an
unsubscribe function. `window.card.state.onChange(callback)` likewise listens for later state updates and returns an unsubscribe function. Use `state.get()` for the initial state and remove subscriptions when the view no longer needs updates.

Tell the user when a binding can change the outside world. Hana asks for
authorization at the appropriate time; a card should present a short usable
failure state if permission or a capability is unavailable.
